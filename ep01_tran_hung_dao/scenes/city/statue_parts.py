"""Phần tượng có lưới mịn hơn thân: đọc khối đã tạc sẵn (tools/sculpt_hands.py) rồi nối êm vào thân thô. Dùng trong statue_sdf.py.

Mỗi khối (Vol) có danh sách sinks: những chỗ phải chìm xuống để khối khác hiện ra. Để riêng, không trộn vào khối,
vì độ lồi lõm (màu đồng sáng ở cạnh) phải đo trên bề mặt thật; đo sau khi chìm thì chỗ nối hiện thành một vạch sáng.
"""
import numpy as np


def load_hand(path):
    z = np.load(path)
    return dict(lo=z["lo"], h=float(z["h"]), d=z["d"].astype(np.float32), cuff=z["cuff"])


def resample(body, lo, shape, h):
    """Đọc khối thô trên lưới mịn, nội suy lần lượt từng trục."""
    where = [(lo[ax] + np.arange(shape[ax]) * h - body.lo[ax]) / body.h for ax in range(3)]
    first = [int(np.clip(t[0], 0, n - 2)) for t, n in zip(where, body.n)]
    d = body.d[tuple(slice(a, int(np.clip(t[-1], 0, n - 2)) + 2) for a, t, n in zip(first, where, body.n))]
    for ax, t in enumerate(where):
        i = np.clip(t.astype(int), 0, body.n[ax] - 2)
        f = np.clip(t - i, 0, 1).astype(np.float32).reshape([-1 if j == ax else 1 for j in range(3)])
        d = np.take(d, i - first[ax], ax) * (1 - f) + np.take(d, i - first[ax] + 1, ax) * f
    return d


def edge_fade(lo, hi, axes, width):
    """0 ở sát mặt hộp lo..hi, lên 1 êm khi vào sâu hơn width mét."""
    w = 1.0
    for a in range(3):
        w = np.minimum(w, np.clip((np.minimum(axes[a] - lo[a], hi[a] - axes[a]) - .012) / width, 0, 1))
    return (w * w * (3 - 2 * w)).astype(np.float32)


def make_room(body, lo, hi, width):
    """Thân chìm xuống bên trong hộp của phần mịn."""
    where, axes = body.box(lo, hi)
    body.sinks.append((where, (.06 * np.clip((edge_fade(lo, hi, axes, width) - .12) / .25, 0, 1)).astype(np.float32)))


def attach(body, hand, Vol, width=.09, blend=.006):
    """Khối mịn gồm bàn tay, cổ tay áo và đoạn thân quanh đó; ở rìa hộp nó trùng với thân."""
    shape = np.array(hand["d"].shape)
    part = Vol(hand["lo"], hand["lo"] + (shape - .5) * hand["h"], hand["h"])
    assert (part.n == shape).all(), (part.n, shape)
    hi = part.lo + shape * part.h
    base = resample(body, part.lo, shape, part.h)
    q = np.maximum(blend - np.abs(base - hand["d"]), 0) / blend
    fade = edge_fade(part.lo, hi, part.box(part.lo - 1, hi + 1)[1], width)
    part.d = base + (np.minimum(base, hand["d"]) - q * q * blend * .25 - base) * fade
    part.sinks.append(((slice(None),) * 3, .05 * np.clip(1 - fade / .07, 0, 1)))
    make_room(body, part.lo, hi, width)
    return part


def surface(volume):
    """Khối đem ra lưới: đã trừ mọi chỗ chìm."""
    d = volume.d.copy()
    for where, depth in volume.sinks:
        d[where] += depth
    return d


def _average(d, n):
    """Trung bình trong khối 2n + 1 ô, lần lượt từng trục."""
    for axis in range(3):
        total = np.cumsum(np.pad(d, [(n + 1, n) if i == axis else (0, 0) for i in range(3)], "edge"), axis, dtype=np.float64)
        ahead, behind = [slice(None)] * 3, [slice(None)] * 3
        ahead[axis], behind[axis] = slice(2 * n + 1, None), slice(0, -2 * n - 1)
        d = ((total[tuple(ahead)] - total[tuple(behind)]) / (2 * n + 1)).astype(np.float32)
    return d


def to_mesh(volume, name, adaptivity=.05):
    """Khối -> vật thể Blender. Thuộc tính điểm "loi": lồi (+) hay lõm (-) so với mặt đã làm mịn; chất liệu đồng dùng nó để tô cạnh sáng, khe tối."""
    import bpy
    import openvdb

    h = volume.h
    grid = openvdb.FloatGrid(4 * h)
    grid.copyFromArray(np.clip(surface(volume), -4 * h, 4 * h))
    grid.gridClass = openvdb.GridClass.LEVEL_SET
    grid.transform = openvdb.createLinearTransform(h)
    points, triangles, quads = grid.convertToPolygons(0, adaptivity)
    points = points.astype(np.float64)
    around = _average(np.clip(volume.d, -.12, .12), max(2, int(max(.020, 3.2 * h) / h)))
    cell = np.clip((points / h).round().astype(int), 0, np.array(volume.d.shape) - 1)
    raised = np.clip(around[tuple(cell.T)] / .013, -1, 1).astype(np.float32)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata((points + volume.lo).tolist(), [], [f[::-1] for f in triangles.tolist()] + [f[::-1] for f in quads.tolist()])
    mesh.polygons.foreach_set("use_smooth", np.ones(len(mesh.polygons), bool))
    mesh.attributes.new("loi", "FLOAT", "POINT").data.foreach_set("value", raised)
    print(name, len(mesh.polygons))
    return bpy.data.objects.new(name, mesh)
