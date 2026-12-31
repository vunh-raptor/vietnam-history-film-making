"""Đất nặn số: khối đặc trên lưới đều, mỗi ô ghi khoảng cách tới bề mặt (âm = bên trong). Chỉ cần numpy và scipy.

solid()      lưới da (kể cả khi các ngón cắm vào nhau) -> khối đặc
Clay         đắp, khoét, làm phồng trên khối đó
look()       xem khối bằng dò tia: nắng có bóng đổ và chỗ khuất tối, không cần Blender
"""
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree


def unit(v):
    return np.asarray(v, float) / np.linalg.norm(v)


def step(a, b, x):
    """0 -> 1 êm khi x đi từ a tới b (a > b thì đi ngược)."""
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def join(a, b, k):
    q = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - q * q * k * .25


# ---------------------------------------------------------------- lưới -> khối đặc
def smooth_quads(V, quads):
    """Chia nhỏ Catmull–Clark một lần; lưới hở vẫn được."""
    edges, back, count = np.unique(np.sort(np.concatenate([quads[:, [i, (i + 1) % 4]] for i in range(4)]), 1), axis=0, return_inverse=True, return_counts=True)
    back, nq, nv, ne = back.ravel(), len(quads), len(V), len(edges)
    faces, mids = V[quads].mean(1), V[edges].mean(1)
    around = np.zeros((ne, 3))
    np.add.at(around, back, np.tile(faces, (4, 1)))
    on_edge = np.where((count == 2)[:, None], (V[edges].sum(1) + around) / 4, mids)
    n, F, R = np.bincount(quads.ravel(), minlength=nv)[:, None], np.zeros((nv, 3)), np.zeros((nv, 3))
    np.add.at(F, quads.ravel(), np.repeat(faces, 4, 0))
    np.add.at(R, edges.ravel(), np.repeat(mids, 2, 0))
    n = np.maximum(n, 1)
    moved = (F / n + 2 * R / np.maximum(np.bincount(edges.ravel(), minlength=nv), 1)[:, None] + (n - 3) * V) / n
    rim, S = edges[count == 1], np.zeros((nv, 3))
    np.add.at(S, rim[:, 0], V[rim[:, 1]])
    np.add.at(S, rim[:, 1], V[rim[:, 0]])
    on_rim = np.unique(rim)
    moved[on_rim] = (S[on_rim] + 6 * V[on_rim]) / 8
    e, f = back.reshape(4, nq).T + nv, np.arange(nq) + nv + ne
    return np.concatenate([moved, on_edge, faces]), np.concatenate([np.stack([quads[:, i], e[:, i], f, e[:, (i + 3) % 4]], 1) for i in range(4)])


def closed_triangles(V, quads):
    """Tam giác của lưới, thêm quạt tam giác bịt chỗ hở (đầu cẳng tay)."""
    edges = {tuple(e) for e in np.concatenate([quads[:, [i, (i + 1) % 4]] for i in range(4)]).tolist()}
    after = {b: a for a, b in edges if (b, a) not in edges}
    V, fans = list(V), []
    while after:
        a, b = after.popitem()
        loop = [a, b]
        while b in after:
            b = after.pop(b)
            loop.append(b)
        loop = list(dict.fromkeys(loop))
        fans += [(p, q, len(V)) for p, q in zip(loop, loop[1:] + loop[:1])]
        V.append(np.mean([V[i] for i in loop], 0))
    return np.array(V), np.concatenate([quads[:, [0, 1, 2]], quads[:, [0, 2, 3]], np.array(fans, int).reshape(-1, 3)])


def _turns(V, tri, lo, h, n):
    """Số vòng lưới quấn quanh tâm mỗi ô, đếm giao điểm có dấu dọc trục z: khác 0 là bên trong, dù các ngón cắm vào nhau."""
    P = (V[tri] - lo) / h + np.array([1.234e-4, 2.345e-4, 0])
    up = np.sign(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 2])
    low = np.floor(P[:, :, :2].min(1)).astype(int)
    span = (np.ceil(P[:, :, :2].max(1)).astype(int) - low).max(1)
    hits = np.zeros((n[0], n[1], n[2] + 1), np.int16)
    for s in np.unique(span):
        t = np.where(span == s)[0]
        p = P[t]
        for i in range(s + 1):
            for j in range(s + 1):
                x, y = low[t, 0] + i, low[t, 1] + j
                area = lambda a, b: (p[:, a, 0] - x) * (p[:, b, 1] - y) - (p[:, a, 1] - y) * (p[:, b, 0] - x)
                w = np.stack([area(1, 2), area(2, 0), area(0, 1)])
                total = w.sum(0)
                ok = ((w >= 0).all(0) | (w <= 0).all(0)) & (np.abs(total) > 1e-12) & (x >= 0) & (y >= 0) & (x < n[0]) & (y < n[1])
                z = np.clip(np.ceil((w * p[:, :, 2].T).sum(0)[ok] / total[ok]), 0, n[2]).astype(int)
                np.add.at(hits, (x[ok], y[ok], z), up[t[ok]].astype(np.int16))
    return np.cumsum(hits, 2)[:, :, :-1]


def _sprinkle(V, tri, gap):
    """Rắc điểm đều trên mặt lưới, kèm pháp tuyến."""
    A, B, C = V[tri[:, 0]], V[tri[:, 1]], V[tri[:, 2]]
    N = np.cross(B - A, C - A)
    size = np.linalg.norm(N, axis=1)
    N /= size[:, None] + 1e-15
    cuts, P, M = np.maximum(np.ceil(np.sqrt(size) / gap).astype(int), 1), [], []
    for s in np.unique(cuts):
        t = cuts == s
        for i in range(s):
            for j in range(s - i):
                for c in (1 / 3, 2 / 3):
                    u, v = (i + c) / s, (j + c) / s
                    if u + v < 1:
                        P.append(A[t] + (B - A)[t] * u + (C - A)[t] * v)
                        M.append(N[t])
    return np.concatenate(P), np.concatenate(M)


def solid(V, tri, lo, hi, h, band=.05):
    """Khoảng cách có dấu tới mặt ngoài của lưới, trong hộp lo..hi, mỗi ô h mét."""
    lo = np.array(lo, float)
    n = np.ceil((np.array(hi) - lo) / h).astype(int)
    inside = _turns(V, tri, lo, h, n) != 0
    P, N = _sprinkle(V, tri, h * .8)
    cell = lambda p: tuple(np.clip(((p - lo) / h).round().astype(int), 0, n - 1).T)
    if inside[cell(P - N * h * 1.5)].mean() < .5:
        N = -N
    outer = ~inside[cell(P + N * h * 1.8)]      # bỏ phần da nằm chìm trong ngón khác
    P, N = P[outer], N[outer]
    near = np.where(inside, ndimage.distance_transform_edt(inside), ndimage.distance_transform_edt(~inside)) * h < band
    X = np.argwhere(near) * h + lo
    r, i = cKDTree(P).query(X, workers=-1)
    signed = np.where(inside[near], -r, r)
    close = r < h * 1.6
    signed[close] = ((X - P[i]) * N[i]).sum(1)[close]
    d = np.where(inside, -band, band).astype(np.float32)
    d[near] = signed
    return lo, d


# ---------------------------------------------------------------- nặn
class Clay:
    def __init__(self, lo, h, d):
        self.lo, self.h, self.d = np.array(lo, float), h, d
        self.axes = [(self.lo[i] + np.arange(d.shape[i]) * h).astype(np.float32).reshape([-1 if j == i else 1 for j in range(3)]) for i in range(3)]

    def local(self, frame):
        """Toạ độ mọi ô trong trục riêng của một xương: ngang ngón, dọc ngón, phía lòng (+) hay phía mu (-)."""
        return [sum((self.axes[k] - float(frame[k, 3])) * float(frame[k, i]) for k in range(3)) for i in range(3)]

    def noise(self, size, seed):
        """Gồ ghề ngẫu nhiên trơn, cỡ hạt size mét, biên độ khoảng ±1."""
        grid = np.random.default_rng(seed).random([int(n * self.h / size) + 3 for n in self.d.shape], np.float32) * 2 - 1
        for ax, n in enumerate(self.d.shape):
            t = np.arange(n) * self.h / size
            i = t.astype(int)
            f = (t - i).astype(np.float32)
            f = (f * f * (3 - 2 * f)).reshape([-1 if j == ax else 1 for j in range(3)])
            grid = np.take(grid, i, ax) * (1 - f) + np.take(grid, i + 1, ax) * f
        return grid

    def rod(self, a, b, ra, rb):
        """Khoảng cách tới một thanh tròn thon từ a (bán kính ra) tới b (rb)."""
        ab = (np.asarray(b, float) - a).tolist()
        a = np.asarray(a, float).tolist()
        t = np.clip(sum((self.axes[k] - a[k]) * ab[k] for k in range(3)) / sum(v * v for v in ab), 0, 1)
        return np.sqrt(sum((self.axes[k] - a[k] - t * ab[k]) ** 2 for k in range(3))) - (float(ra) + float(rb - ra) * t)

    def add(self, shape, blend):
        self.d = join(self.d, shape, blend)

    def add_ball(self, center, radii, axes, blend):
        q = self.local(np.c_[np.asarray(axes), center])
        e = np.sqrt(sum((q[i] / float(radii[i])) ** 2 for i in range(3)))
        slope = np.sqrt(sum((q[i] / float(radii[i]) ** 2) ** 2 for i in range(3))) + 1e-6
        self.add((e * (e - 1) / slope).astype(np.float32), blend)

    def add_cord(self, points, radii, blend):
        """Sợi mềm qua các điểm, bán kính đổi dần (gân, nếp vải)."""
        r = np.interp(np.linspace(0, 1, len(points)), np.linspace(0, 1, len(radii)), radii)
        shape = self.rod(points[0], points[1], r[0], r[1])
        for i in range(1, len(points) - 1):
            shape = np.minimum(shape, self.rod(points[i], points[i + 1], r[i], r[i + 1]))
        self.add(shape, blend)

    def push(self, amount):
        """Đẩy bề mặt vào trong (amount > 0) hay phồng ra (< 0), từng ô một."""
        self.d = self.d + np.asarray(amount, np.float32)


# ---------------------------------------------------------------- xem
def look(clay, eye, rays, sun, color=(.36, .43, .52), steps=130):
    """Ảnh BGR 8 bit của khối, nhìn từ eye theo từng tia (cao × rộng × 3)."""
    d, lo, h = clay.d, clay.lo, clay.h
    at = lambda p: ndimage.map_coordinates(d, ((p - lo) / h).T, order=1, mode="nearest")
    R = rays.reshape(-1, 3)
    back = 1 / np.where(np.abs(R) < 1e-9, 1e-9, R)
    t0, t1 = (lo - eye) * back, (lo + (np.array(d.shape) - 1) * h - eye) * back
    t, end = np.maximum(np.minimum(t0, t1).max(1), 0), np.maximum(t0, t1).min(1)
    alive, hit = np.where(end > t)[0], np.zeros(len(R), bool)
    for _ in range(steps):
        v = at(eye + R[alive] * t[alive][:, None])
        touch = v < h * .15
        hit[alive[touch]] = True
        t[alive] += np.maximum(v, h * .25) * .8 * ~touch
        alive = alive[~touch & (t[alive] < end[alive])]
        if not len(alive):
            break
    out = np.full((len(R), 3), .90)
    if hit.any():
        P, view = eye + R[hit] * t[hit][:, None], R[hit]
        N = np.stack([at(P + h * e) - at(P - h * e) for e in np.eye(3)], 1)
        N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
        s, start = unit(sun), P + N * h * 2
        lit, far = np.ones(len(P)), np.full(len(P), h * 2)
        for _ in range(40):
            v = at(start + s * far[:, None])
            lit = np.minimum(lit, np.clip(v / (.035 * far + 1e-4) * .5 + .5, 0, 1))
            far += np.maximum(v, h)
        hidden = sum(np.clip((k * h * 3 - at(P + N * k * h * 3)) / (k * h * 3), 0, 1) * w for k, w in ((1, .30), (2, .28), (4, .24), (7, .22)))
        half = s - view
        half /= np.linalg.norm(half, axis=1)[:, None]
        soft = .38 * np.clip(1 - 1.05 * hidden, .08, 1) * (.92 + .38 * N[:, 2])
        out[hit] = np.array(color) * (soft + 1.75 * np.clip(N @ s, 0, 1) * lit)[:, None] + (.16 * np.clip((N * half).sum(1), 0, 1) ** 28 * lit)[:, None]
    return (np.clip(out.reshape(*rays.shape), 0, 1) ** (1 / 1.6) * 255).astype(np.uint8)
