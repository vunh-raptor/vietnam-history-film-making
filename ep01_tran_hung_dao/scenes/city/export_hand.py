"""Xuất bàn tay phải của nhân vật MPFB (lưới da, xương, trọng số) cho tools/hand_rig.py uốn thành tay tượng.

blender -b --python scenes/city/export_hand.py   -> data/melinh/hand_rig.npz
"""
import os
import sys

import bpy
import numpy as np

EPISODE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(EPISODE, "..", "lib"))
import core
import people

PARTS = ("lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky")


def largest_piece(count, faces):
    """Đỉnh thuộc khối liền lớn nhất: bỏ các hộp phụ trợ đánh dấu khớp của lưới MakeHuman."""
    label = np.arange(count)
    while True:
        low = label[faces].min(1)
        new = label.copy()
        for k in range(faces.shape[1]):
            np.minimum.at(new, faces[:, k], low)
        if (new == label).all():
            return label == np.bincount(label).argmax()
        label = new


def main():
    core.reset()
    rig = people.person("TAY", age=.55, skin="middleage_asian_male", muscle=.80, weight=.62, height=.5, outfit="soldier", beard=0, headgear="none", pose_spec={}, detail=False)
    bpy.context.view_layer.update()
    body = next(o for o in rig.children if o.name.endswith("_body"))
    bones = [b for b in rig.data.bones if b.name.endswith("_r") and b.name.split("_")[0] in PARTS]
    names = [b.name for b in bones]

    keys = body.data.shape_keys
    co = lambda points: np.array([p.co[:] for p in points])
    V = co(keys.reference_key.data) if keys else co(body.data.vertices)
    for k in keys.key_blocks if keys else ():
        if k != keys.reference_key and k.value:
            V = V + k.value * (co(k.data) - co(k.relative_key.data))
    M = np.array(rig.matrix_world.inverted() @ body.matrix_world)
    V = V @ M[:3, :3].T + M[:3, 3]

    group = {g.index: g.name for g in body.vertex_groups}
    W = np.zeros((len(V), len(names)))
    for v in body.data.vertices:
        for g in v.groups:
            if group[g.group] in names:
                W[v.index, names.index(group[g.group])] = g.weight
    use = W.sum(1) > 1e-3
    quads = np.array([p.vertices[:] for p in body.data.polygons if len(p.vertices) == 4 and all(use[i] for i in p.vertices)])
    keep = np.zeros(len(V), bool)
    seen = np.unique(quads)
    index = -np.ones(len(V), int)
    index[seen] = np.arange(len(seen))
    keep[seen[largest_piece(len(seen), index[quads])]] = True
    index[:] = -1
    index[keep] = np.arange(keep.sum())
    quads = index[quads[keep[quads].all(1)]]
    W = W[keep] / W[keep].sum(1, keepdims=True)      # gần khuỷu da còn theo xương cánh tay trên; chia lại cho đủ 1
    np.savez(EPISODE + "/data/melinh/hand_rig.npz", V=V[keep], W=W, Q=quads, names=names, parent=[b.parent.name for b in bones],
             rest=np.array([np.array(b.matrix_local) for b in bones]), length=np.array([b.length for b in bones]))
    print("DONE hand rig", keep.sum(), "vertices", len(quads), "quads", flush=True)


main()
