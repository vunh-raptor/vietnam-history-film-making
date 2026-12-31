"""Bàn tay phải của người thật (data/melinh/hand_rig.npz, do scenes/city/export_hand.py xuất) và cách uốn từng khớp bằng numpy.

Trục riêng của mỗi xương: x = trục gập (góc dương là nắm vào), y = dọc xương ra đầu ngón, z = phía lòng bàn tay.
"""
import numpy as np
from scipy.spatial.transform import Rotation

from mapillary import OUT

FINGERS = ("index", "middle", "ring", "pinky", "thumb")
_z = np.load(OUT / "hand_rig.npz")
SKIN, WEIGHTS, QUADS, REST = _z["V"], _z["W"], _z["Q"], _z["rest"]
NAMES = _z["names"].tolist()
PARENT, LENGTH = dict(zip(NAMES, _z["parent"].tolist())), dict(zip(NAMES, _z["length"].tolist()))
TRIANGLES = np.concatenate([QUADS[:, [0, 1, 2]], QUADS[:, [0, 2, 3]]])
WRIST = REST[NAMES.index("hand_r")][:3, 3]
_UNDO = np.linalg.inv(REST)


def _normals():
    n = np.zeros_like(SKIN)
    face = np.cross(SKIN[TRIANGLES[:, 1]] - SKIN[TRIANGLES[:, 0]], SKIN[TRIANGLES[:, 2]] - SKIN[TRIANGLES[:, 0]])
    for i in range(3):
        np.add.at(n, TRIANGLES[:, i], face)
    n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    return n if ((SKIN - SKIN.mean(0)) * n).sum() > 0 else -n


NORMALS = _normals()
OWNER = np.zeros((len(SKIN), 6))      # tổng trọng số theo nhóm: 0 lòng bàn tay, 1..5 theo FINGERS
for _i, _n in enumerate(NAMES):
    OWNER[:, 1 + FINGERS.index(_n.split("_")[0]) if _n.split("_")[0] in FINGERS else 0] += WEIGHTS[:, _i]


def pose(angles, sizes):
    """angles: tên xương -> (x, y, z) độ; sizes: ngón -> hệ số cỡ. Trả ma trận 4×4 của từng xương."""
    M = {"lowerarm_r": REST[NAMES.index("lowerarm_r")]}
    for name in ["hand_r"] + [f"{f}_0{i}_r" for f in FINGERS for i in (1, 2, 3)]:
        turn = np.eye(4)
        turn[:3, :3] = Rotation.from_euler("xyz", angles.get(name, (0, 0, 0)), degrees=True).as_matrix()
        if "_01_" in name:
            s = sizes.get(name.split("_")[0], 1.0)
            turn = turn @ np.diag([s, s, s, 1.0])
        M[name] = M[PARENT[name]] @ _UNDO[NAMES.index(PARENT[name])] @ REST[NAMES.index(name)] @ turn
    return M


def bend(M, thicker=0.0):
    """Da tay theo tư thế M; thicker = độ dày thêm (mét người thật), một số hoặc một giá trị cho mỗi đỉnh."""
    points = SKIN + NORMALS * np.reshape(thicker, (-1, 1))
    A = np.stack([M[n] @ _UNDO[i] for i, n in enumerate(NAMES)])
    return np.einsum("vb,bij,vj->vi", WEIGHTS, A, np.c_[points, np.ones(len(points))])[:, :3]


def along(M, bone, t):
    """Điểm nằm ở t phần chiều dài xương (0 = khớp gốc, 1 = đầu xương)."""
    return (M[bone] @ np.array([0, LENGTH[bone] * t, 0, 1.0]))[:3]
