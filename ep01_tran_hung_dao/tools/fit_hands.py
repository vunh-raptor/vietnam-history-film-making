"""Uốn bàn tay người thật cho trùng bàn tay tượng trên ảnh: hướng, cỡ và góc gập từng khớp -> data/melinh/hands_fit.json.

Tay phải (chỉ) khớp theo mốc trên bảy ảnh rồi theo đường viền trên năm ảnh. Tay trái (nắm bao kiếm) là tay phải soi gương
qua mặt x = 0, khớp theo mốc. Mỗi máy ảnh được xê dịch riêng vài điểm ảnh, vì chỗ đặt máy đo từ cả tượng còn lệch vài cm ở bàn tay.
    python tools/fit_hands.py [right] [left]
"""
import json
import sys

import cv2
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

import hand_rig as rig
from mapillary import OUT
from photo_camera import load, triangulate

CAMERAS = load()
CURLED = ("middle", "ring", "pinky")

# Mốc trên ảnh (điểm ảnh gốc): (xương, phần chiều dài) -> chỗ thấy trên từng ảnh.
RIGHT_MARKS = {
    ("index_03_r", .70): dict(c1=(256, 738), n3=(751.5, 412), n1=(366, 224.5), s2=(209.5, 371.5), s3=(495, 340.5)),
    ("index_01_r", 0.0): dict(s2=(250, 351), s3=(466, 329), n1=(397, 225)),
    ("middle_01_r", 0.0): dict(s3=(460, 328)),
    ("middle_02_r", 0.0): dict(s2=(246, 370.5), s3=(462, 344), c1=(215, 1065), n3=(746, 430)),
    ("ring_02_r", 0.0): dict(s3=(453.5, 345), c1=(135, 1205), n3=(737, 441)),
    ("pinky_02_r", 0.0): dict(s3=(445, 345), c1=(100, 1355)),
    ("thumb_03_r", .62): dict(c1=(425, 1195), n3=(760, 449), n1=(388, 246), s2=(252.5, 380), s3=(463, 350)),
    ("thumb_02_r", 0.0): dict(c1=(690, 1185), n1=(406, 231)),
}
LEFT_MARKS = {
    ("index_02_r", 0.0): dict(n3=(1049, 553), n1=(611, 253)),
    ("middle_02_r", 0.0): dict(n3=(1052, 566), n1=(611, 262), s2=(467.5, 370.5)),
    ("ring_02_r", 0.0): dict(n3=(1053, 579), n1=(612, 270.5), s2=(470, 381)),
    ("pinky_02_r", 0.0): dict(n3=(1052, 595), n1=(615, 283), s2=(473.5, 391)),
    ("index_03_r", 0.0): dict(n3=(1027, 553), n1=(600, 256)),
    ("middle_03_r", 0.0): dict(n3=(1029, 566), n1=(599, 264.5)),
    ("ring_03_r", 0.0): dict(n3=(1030, 580), n1=(600, 273)),
    ("pinky_03_r", 0.0): dict(n3=(1031, 595), n1=(603, 283)),
    ("index_01_r", 0.0): dict(n3=(1068, 557), n1=(620, 256)),
    ("middle_01_r", 0.0): dict(n3=(1070, 568), n1=(626, 263)),
    ("ring_01_r", 0.0): dict(n3=(1070, 580), n1=(631, 271)),
    ("pinky_01_r", 0.0): dict(n3=(1068, 594), n1=(634, 282)),
    ("thumb_03_r", .70): dict(c1=(2722, 2905), n3=(1022, 551)),
}
# Đường viền bàn tay phải, dò trên ảnh, khép ở cổ tay. Ảnh c1 thì tách khỏi nền trời bằng màu.
OUTLINES = dict(
    n3=[(744, 409), (746, 405.5), (751, 403.5), (757, 405), (764, 404.5), (769, 400), (772, 398.5), (776, 401), (782, 403.5), (788, 405), (800, 410), (806, 425), (806, 440), (800, 452), (788, 462), (766, 462.3), (760, 462.5), (756, 461.3), (750, 462.5), (745, 462.5), (740, 460.5), (736, 457), (733, 452.5), (731, 447), (728.7, 442), (728.5, 437.5), (731, 434), (731.5, 431), (732, 426), (735, 421.5), (740, 419), (741, 413.5), (744, 412)],
    n1=[(362.5, 223), (364, 220.5), (369, 219), (380, 219.2), (390, 218.6), (396, 218), (402, 220), (410, 222), (418, 225), (420, 262), (416, 259.5), (410, 257), (406, 258.5), (403, 257.2), (401, 259), (398, 261), (393, 261.5), (388, 260), (386, 257), (383.5, 254), (381, 250.5), (384, 248.5), (382, 246), (382, 241), (384, 236), (386, 232.5), (380, 231), (370, 230), (365, 229), (362.8, 225)],
    s3=[(437.5, 322), (445, 322.2), (452, 322), (458, 322.5), (463, 321.3), (466, 322), (468, 324), (474, 326.8), (482, 330.3), (490, 334), (496, 336.3), (498.8, 338), (498.5, 340.5), (496, 343), (493.5, 344), (488, 342.5), (480, 340.3), (474, 339.3), (469, 338), (466, 338.3), (465.8, 340.5), (468.5, 344), (469.5, 349), (468, 352.5), (465, 354.7), (462, 355.3), (458.5, 353.3), (456.5, 350.8), (453, 351), (450, 350), (446, 350), (441.5, 350), (440, 347.8), (437.5, 347)],
    s2=[(204, 369.5), (206, 367), (212, 364.5), (220, 360), (228, 356.3), (236, 352.3), (243, 348.5), (248, 345), (251, 343.5), (255, 344), (262, 343.8), (270, 343), (278, 342), (278, 381), (272, 381.8), (266, 383), (261, 382.7), (258, 383), (255.5, 385.5), (252.5, 386), (249, 383.5), (246.5, 380), (246, 376), (244.5, 374.5), (242.7, 370), (242, 366.5), (240, 365.5), (236, 366.8), (228, 370.3), (220, 373.3), (214, 375.5), (210.5, 376), (207.5, 374), (204, 370.5)])
# Mép miệng tay áo (hình bầu dục trong không gian), chỗ nhìn thấy trên từng ảnh, và phỏng đoán ban đầu: tâm, hướng ra bàn tay, bán kính ngang, bán kính đứng.
CUFF_MARKS = dict(
    right=dict(n3=[(800, 415), (805, 421), (808, 428), (809.5, 436), (809.5, 443), (807, 451), (800, 457), (790, 462), (780, 464.5), (768, 464)], n1=[(428, 228), (428.7, 235), (427.5, 243), (424, 250), (418, 256.5), (415, 259)],
               c1=[(252, 1557), (300, 1612), (360, 1652), (450, 1688), (560, 1700)], s3=[(434.5, 321), (436, 334), (437.5, 347)], s2=[(286, 343), (289, 350), (291.5, 358)]),
    left=dict(n3=[(1073, 568), (1077.5, 573), (1080.5, 580), (1081, 588), (1080, 597), (1077, 606), (1070, 610.5), (1062, 612)], n1=[(636, 264), (640, 268), (641.2, 274), (640.8, 281), (639, 287), (637, 291)]))
CUFF_GUESS = dict(right=[-1.29, -1.42, 3.89, -.44, -.90, .03, np.log(.20), np.log(.17)], left=[.90, -.26, 3.40, -.64, -.74, -.18, np.log(.175), np.log(.18)])
# Phần ảnh chỉ có bàn tay (bỏ tay áo): hàm của toạ độ điểm ảnh.
HAND_ONLY = dict(c1=lambda u, v: ((v - 1540) - (u - 250) * (1290 - 1540) / (760 - 250) < 0) & (u > 5), n3=lambda u, v: (u < 786) & ((v < 462.5) | (u < 760)),
                 n1=lambda u, v: u < 416, s2=lambda u, v: u < 276, s3=lambda u, v: u > 439)
READING = dict(c1=14.0, n3=1.8, n1=1.4, s2=1.4, s3=1.2)      # sai số đọc mốc (điểm ảnh)
CAMERA_DRIFT = dict(c1=70.0, n3=6.0, n1=5.0, s2=6.0, s3=5.0)  # sai số đặt máy quanh bàn tay

# Tham số: xoay 3, cổ tay 3, log cỡ 1, bốn ngón × (gập gốc, dạng, gập giữa, gập cuối), ngón cái 7, cỡ riêng năm ngón, dày thêm 3 (mm);
# sau đó là xê dịch từng máy ảnh, cuối cùng là miệng tay áo 8 (tâm, hướng, log hai bán kính).
SIZE = 7 + 16 + 7 + 5 + 3


def unit(v):
    return v / np.linalg.norm(v)


def shortest_turn(a, b):
    """Ma trận xoay ngắn nhất đưa hướng a về hướng b."""
    axis, c = np.cross(a, b), a @ b
    K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


class Hand:
    FINGER_WIDTH = .094      # bề ngón tay trái (mét)

    def __init__(self, side):
        self.side, right = side, side == "right"
        self.marks = RIGHT_MARKS if right else LEFT_MARKS
        self.views = ("c1", "n3", "n1", "s2", "s3") if right else ("n3", "n1", "s2", "c1")
        self.mirror = np.array([1.0 if right else -1.0, 1, 1])
        fingers = [[14, 0, -9, -5]] + [[78, 0, 92, 48], [80, 0, 92, 48], [82, 0, 90, 48]] if right else [[62, 0, 70, 50]] * 4
        spread = [[16, 14, 2.5, 2.5]] + [[16, 7, 16, 14]] * 3 if right else [[16, 6, 14, 12]] * 4
        wrist = [-1.27, -1.36, 3.90, np.log(5.4)] if right else [.94, -.20, 3.41, np.log(4.7)]
        self.guess = np.array([0.0] * 3 + wrist + sum(fingers, []) + ([15, 0, 10, 20, 0, 25, 0] if right else [15, 25, 45, 35, 0, 35, 0]) + ([1.05, 1, 1, 1, .95] if right else [1.0] * 5) + ([1.0, 1.8, 1.0] if right else [0.0] * 3))
        self.trust = np.array([9.0] * 3 + ([.10, .10, .10, .14] if right else [.030, .035, .025, .06]) + sum(spread, []) + ([22, 16, 22, 18, 8, 18, 6] if right else [20, 16, 20, 16, 6, 16, 5])
                              + ([.10, .07, .07, .07, .10] if right else [.05] * 4 + [.08]) + ([.5, .7, .6] if right else [.05] * 3))
        if not right:      # trục kiếm: đầu chuôi và một điểm dưới bao kiếm
            top, low = triangulate(CAMERAS, n3=(1019, 449), s2=(425, 297), s3=(387, 342)), triangulate(CAMERAS, n3=(1081, 731), s2=(565, 455))
            self.sword = (low - top) / np.linalg.norm(low - top)

    def pose(self, q):
        four, thumb = q[7:23].reshape(4, 4), q[23:30]
        angles = {f"thumb_0{i}_r": a for i, a in ((1, thumb[:3]), (2, (thumb[3], 0, thumb[4])), (3, (thumb[5], 0, thumb[6])))}
        for finger, (base, spread, middle, end) in zip(rig.FINGERS, four):
            angles.update({f"{finger}_01_r": (base, 0, spread), f"{finger}_02_r": (middle, 0, 0), f"{finger}_03_r": (end, 0, 0)})
        M = rig.pose(angles, dict(zip(rig.FINGERS, q[30:35])))
        # cẳng tay bẻ ở cổ tay cho chạy thẳng vào giữa ống tay áo
        arm = np.eye(4)
        arm[:3, :3] = shortest_turn(unit(M["lowerarm_r"][:3, 3] - rig.WRIST), Rotation.from_rotvec(q[:3]).as_matrix().T @ (-unit(q[-5:-2]) * self.mirror))
        arm[:3, 3] = rig.WRIST - arm[:3, :3] @ rig.WRIST
        M["lowerarm_r"] = arm @ M["lowerarm_r"]
        return M

    @staticmethod
    def cuff(q):
        """Miệng tay áo: tâm, hướng ra bàn tay, bán kính ngang và đứng (hệ tượng)."""
        return q[-8:-5], unit(q[-5:-2]), np.exp(q[-2:])

    @staticmethod
    def ring(center, axis, radius, n=72):
        e = unit(np.cross(axis, [0, 0, 1]))
        t = np.linspace(0, 2 * np.pi, n, endpoint=False)[:, None]
        return center + e * np.cos(t) * radius[0] + np.cross(e, axis) * np.sin(t) * radius[1]

    def place(self, q, points):
        """Hệ nhân vật -> hệ tượng."""
        return ((np.atleast_2d(points) - rig.WRIST) @ Rotation.from_rotvec(q[:3]).as_matrix().T * np.exp(q[6]) + q[3:6] * self.mirror) * self.mirror

    def skin(self, q, M=None):
        index, thumb = rig.OWNER[:, 1], rig.OWNER[:, 5]
        return self.place(q, rig.bend(self.pose(q) if M is None else M, 1e-3 * (q[35] * index + q[36] * thumb + q[37] * (1 - index - thumb))))

    def drift(self, q):
        return dict(zip(self.views, q[SIZE:-8].reshape(-1, 2)))

    def residual(self, q, outline=None):
        M, drift = self.pose(q), self.drift(q)
        r = [(q[:SIZE] - self.guess) / self.trust]
        r[0][:3] = 0
        loose = 2.8 if outline else 1.2
        for (bone, t), seen in self.marks.items():
            p = self.place(q, rig.along(M, bone, t))
            r += [(CAMERAS[v].pixel(p)[0] + drift[v] - uv) / (READING[v] * loose) for v, uv in seen.items()]
        r += [drift[v] / CAMERA_DRIFT[v] for v in self.views]
        if self.side == "left":      # bốn ngón xếp chồng dọc theo bao kiếm
            a, b = (self.place(q, M[f"{f}_02_r"][:3, 3])[0] for f in ("index", "pinky"))
            s = (b - a) / np.linalg.norm(b - a)
            r += [np.cross(s, self.sword) / .22, [(1 - s @ self.sword) / .3]]
            for bone, t in (("02", 0), ("03", 0), ("03", 1)):      # ngón khít ngón: hai trục kề nhau cách đúng một bề ngón, đo trên ảnh n3
                P = self.place(q, np.stack([rig.along(M, f"{f}_{bone}_r", t) for f in rig.FINGERS[:4]]))
                gap = np.diff(P, axis=0)
                r += [(np.linalg.norm(gap, axis=1) - self.FINGER_WIDTH) / .006, (gap - (gap @ self.sword)[:, None] * self.sword).ravel() / .035]
        center, axis, radius = self.cuff(q)
        r += [(q[-8:] - CUFF_GUESS[self.side]) / [.25, .25, .25, .5, .5, .5, .15, .10], (self.place(q, rig.WRIST)[0] - (center - axis * .07)) / .035]
        rim = self.ring(center, axis, radius)
        for v, seen in CUFF_MARKS[self.side].items():
            X = CAMERAS[v].pixel(rim) + drift[v]
            e = np.roll(X, -1, 0) - X
            for uv in np.array(seen, float):
                t = np.clip(((uv - X) * e).sum(1) / ((e * e).sum(1) + 1e-9), 0, 1)
                r += [[np.linalg.norm(X + e * t[:, None] - uv, axis=1).min() / (READING[v] * loose)]]
        if outline:
            r += [outline.difference(self.skin(q, M), drift).ravel()]
        return np.concatenate(r)

    def start(self, tilt):
        """Hướng ban đầu: đốt bàn tay chạy ra trước, hàng khớp gốc xoay quanh cẳng tay một góc tilt."""
        M = rig.pose({}, {})
        frame = lambda f, a: (lambda s: np.stack([f, s, np.cross(f, s)], 1))(unit(a - f * (a @ f)))
        f0 = unit(M["middle_01_r"][:3, 3] - rig.WRIST)
        f1 = unit(np.array([-.45, -.82, -.30]) if self.side == "right" else np.array([.36, -.93, -.10]))
        across = np.array([.85, -.45, .25]) if self.side == "right" else -self.sword * self.mirror
        R = Rotation.from_rotvec(f1 * np.radians(tilt)).as_matrix() @ frame(f1, across) @ frame(f0, M["index_01_r"][:3, 3] - M["pinky_01_r"][:3, 3]).T
        q = np.r_[self.guess, np.zeros(2 * len(self.views)), CUFF_GUESS[self.side]]
        q[:3] = Rotation.from_matrix(R).as_rotvec() + 1e-3
        return q

    def fit(self):
        steps = np.r_[self.trust, np.repeat([CAMERA_DRIFT[v] for v in self.views], 2), [.05] * 3, [.2] * 3, [.1] * 2]
        tries = [least_squares(self.residual, self.start(t), x_scale=steps, loss="soft_l1", max_nfev=200) for t in (-60, 0, 60, 180)]
        print(self.side, "khớp mốc từ bốn hướng khởi đầu:", [round(float(s.cost), 1) for s in tries], flush=True)
        q = min(tries, key=lambda s: s.cost).x
        if self.side == "right":
            for strength, blur in ((1.5, 5.0), (2.5, 2.6), (3.5, 1.4)):      # đường viền: từ mờ tới nét
                outline = Outline(strength, blur)
                q = least_squares(self.residual, q, x_scale=steps, loss="soft_l1", max_nfev=25, diff_step=2e-3, kwargs=dict(outline=outline)).x
            print("trùng đường viền (IoU):", outline.overlap(self.skin(q), self.drift(q)))
        return q


class Outline:
    """So bóng bàn tay với bóng trên ảnh, trên lưới 80 × 80 ô, mỗi ô 11 mm."""
    CELL, N, CENTER = .011, 80, np.array([-1.47, -1.92, 3.74])
    FACES = rig.TRIANGLES[(rig.WEIGHTS[:, 1:].sum(1) > .35)[rig.TRIANGLES].all(1)]

    def __init__(self, strength, blur):
        self.strength, self.soft = strength, lambda m: cv2.GaussianBlur(m, (0, 0), blur)
        self.views = ("c1", "n3", "n1", "s2", "s3")
        self.target = {v: self.soft(self._from_sky() if v == "c1" else self._from_line(v)) for v in self.views}
        yy, xx = np.mgrid[0:self.N, 0:self.N]
        self.weight = {}
        for v in self.views:
            cam = CAMERAS[v]
            u, w = ((np.stack([xx, yy], -1).reshape(-1, 2) - self.N / 2) * cam.scale(self.CENTER) * self.CELL + cam.pixel(self.CENTER)[0]).T
            self.weight[v] = HAND_ONLY[v](u, w).reshape(self.N, self.N).astype(np.float32)

    def _cells(self, view, pixels):
        cam = CAMERAS[view]
        return (np.asarray(pixels, float) - cam.pixel(self.CENTER)[0]) / (cam.scale(self.CENTER) * self.CELL) + self.N / 2

    def _from_line(self, view):
        m = np.zeros((self.N * 4, self.N * 4), np.uint8)
        cv2.fillPoly(m, [np.round(self._cells(view, OUTLINES[view]) * 64).astype(np.int32)], 255, shift=4)
        return cv2.resize(m, (self.N, self.N), interpolation=cv2.INTER_AREA).astype(np.float32) / 255

    def _from_sky(self):
        cam = CAMERAS["c1"]
        im = cam.image()[560:1900, 0:1100].astype(int)
        sky = cv2.morphologyEx((im[:, :, 0] - im[:, :, 2] > 18).astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
        s, c = cam.scale(self.CENTER) * self.CELL, cam.pixel(self.CENTER)[0]
        warp = np.array([[s, 0, c[0] - self.N / 2 * s], [0, s, c[1] - self.N / 2 * s - 560]], np.float32)
        return cv2.warpAffine(cv2.GaussianBlur((1 - sky).astype(np.float32), (0, 0), s / 2.5), warp, (self.N, self.N), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)

    def shadow(self, view, skin, drift):
        m = np.zeros((self.N * 2, self.N * 2), np.uint8)
        for t in np.round(self._cells(view, CAMERAS[view].pixel(skin) + drift)[self.FACES] * 32).astype(np.int32):
            cv2.fillConvexPoly(m, t, 255, shift=4)
        return self.soft(cv2.resize(m, (self.N, self.N), interpolation=cv2.INTER_AREA).astype(np.float32) / 255)

    def difference(self, skin, drift):
        return np.stack([self.strength * (1.7 if v == "c1" else 1.0) * self.weight[v] * (self.shadow(v, skin, drift[v]) - self.target[v]) for v in self.views])

    def overlap(self, skin, drift):
        out = {}
        for v in self.views:
            a, b, w = self.shadow(v, skin, drift[v]) > .5, self.target[v] > .5, self.weight[v] > 0
            out[v] = round(float((a & b & w).sum() / ((a | b) & w).sum()), 2)
        return out


def read(side):
    """(Hand, tham số đã khớp) để tạc."""
    return Hand(side), np.array(json.load(open(OUT / "hands_fit.json"))[side])


if __name__ == "__main__":
    path = OUT / "hands_fit.json"
    saved = json.load(open(path)) if path.exists() else {}
    for side in sys.argv[1:] or ("right", "left"):
        hand = Hand(side)
        q = hand.fit()
        saved[side] = q.tolist()
        json.dump(saved, open(path, "w"))
        print(side, "miệng tay áo: tâm %s hướng %s bán kính %s" % tuple(np.round(v, 3) for v in hand.cuff(q)))
        print(side, "cổ tay", q[3:6].round(3), "cỡ so với người thật %.2f" % np.exp(q[6]), "xê dịch máy", {v: d.round(1).tolist() for v, d in hand.drift(q).items()})
