"""Tạc hai bàn tay và cổ tay áo của tượng từ số đo đã khớp (fit_hands.py) -> data/melinh/hand_right.npz, hand_left.npz; statue_sdf.py ghép vào thân tượng.

ĐO TỪ ẢNH: tư thế, cỡ, chỗ đặt, bề dày ngón, miệng tay áo, vòng nếp thứ hai của tay áo phải, nét sần (ảnh c1 cho tay phải, n3 cho tay trái).
ĐOÁN: móng, nếp khớp, gân mu tay, nếp vải nhỏ.
    python tools/sculpt_hands.py [right] [left] [h=.0035] [sheet=1]     sheet: ảnh thật ở trên, mô hình ở dưới -> render/stills/hand_<tay>.jpg
"""
import sys

import cv2
import numpy as np
from scipy import ndimage

import hand_rig as rig
from clay import Clay, closed_triangles, join, look, smooth_quads, solid, step, unit
from fit_hands import CAMERAS, read
from mapillary import EP, OUT

BOX = dict(right=((-1.80, -2.42, 3.42), (-.80, -.95, 4.30)), left=((.42, -.98, 3.00), (1.26, .10, 3.82)))
ELBOW = dict(right=(-1.08, -.88, 4.03), left=(1.25, .70, 3.74))
# bán kính ống ngón (mét): khớp gốc, khớp giữa, khớp cuối, đầu ngón
TUBES = dict(right=dict(index=(.062, .061, .055, .046), middle=(.050, .062, .058, .050), ring=(.048, .059, .056, .048), pinky=(.046, .057, .054, .048), thumb=(.080, .070, .067, .066)),
             left=dict(index=(.050, .053, .050, .045), middle=(.050, .054, .051, .046), ring=(.049, .053, .050, .045), pinky=(.048, .051, .048, .043), thumb=(.062, .056, .054, .052)))
# rãnh giữa hai ngón kề nhau: sâu, rộng (mét)
GROOVES = dict(right=(("middle", "ring", .026, .0085), ("ring", "pinky", .026, .0085), ("index", "middle", .024, .010), ("thumb", "middle", .022, .009), ("thumb", "ring", .016, .009), ("thumb", "index", .018, .010)),
               left=(("index", "middle", .026, .0085), ("middle", "ring", .026, .0085), ("ring", "pinky", .026, .0085), ("thumb", "index", .020, .009)))


FOUR = rig.FINGERS[:4]


class Hand(Clay):
    def __init__(self, side, h):
        hand, q = read(side)
        if side == "left":      # bốn ngón của lưới da chỉ còn lõi mảnh; hình ngón do ống và kẽ dựng nên
            thin = rig.OWNER[:, 1:5].sum(1) * -7.0
            M = hand.pose(q)
            V, quads = hand.place(q, rig.bend(M, 1e-3 * thin)), rig.QUADS
        else:
            M, V, quads = hand.pose(q), hand.skin(q), rig.QUADS
        for _ in range(2):
            V, quads = smooth_quads(V, quads)
        lo, d = solid(*closed_triangles(V, quads), *BOX[side], h)
        super().__init__(lo, h, d)
        self.side, self.drift, self.cuff = side, hand.drift(q), hand.cuff(q)
        self.bone = {}
        for name, m in M.items():
            p = hand.place(q, np.stack([m[:3, 3]] + [m[:3, 3] + .01 * unit(m[:3, k]) for k in range(3)]))
            self.bone[name] = np.c_[np.stack([unit(a - p[0]) for a in p[1:]], 1), p[0]]
        self.tip = {f: hand.place(q, rig.along(M, f + "_03_r", 1.0))[0] for f in rig.FINGERS}
        if side == "left":
            self._close_fist(hand.sword, hand.FINGER_WIDTH)
        self.path = {f: self._path(f, TUBES[side][f][3]) for f in rig.FINGERS}
        self.tube = {f: self._along(self.path[f], TUBES[side][f]) for f in rig.FINGERS}

    def joint(self, name):
        return self.bone[name][:, 3]

    def _close_fist(self, axis, width):
        """Xếp bốn ngón thành chồng đều dọc trục kiếm như ảnh n3, chỉ giữ một phần ba độ lệch riêng của từng ngón."""
        for level in ("_01_r", "_02_r", "_03_r", None):
            P = np.stack([self.tip[f] if level is None else self.joint(f + level) for f in FOUR])
            off = P - P.mean(0)
            P = P.mean(0) + axis * (np.arange(4) - 1.5)[:, None] * width + .33 * (off - (off @ axis)[:, None] * axis)
            for f, point in zip(FOUR, P):
                if level is None:
                    self.tip[f] = point
                else:
                    self.bone[f + level][:, 3] = point
        for f in FOUR:      # quay lại trục từng đốt theo chỗ mới
            for i in (1, 2, 3):
                m = self.bone[f"{f}_0{i}_r"]
                y = unit((self.tip[f] if i == 3 else self.joint(f"{f}_0{i + 1}_r")) - m[:, 3])
                z = unit(m[:, 2] - y * (m[:, 2] @ y))
                x = np.cross(y, z)
                m[:, :3] = np.stack([x * np.sign(x @ m[:, 0]), y, z], 1)

    def _path(self, finger, end):
        """Đường tâm ngón: khớp gốc, khớp giữa, khớp cuối, tâm chỏm đầu ngón."""
        P = [self.joint(f"{finger}_0{i}_r") for i in (1, 2, 3)]
        if finger != "thumb":
            P[0] = P[0] + self.bone[finger + "_01_r"][:, 2] * .014      # lùi về phía lòng: mu bàn tay phẳng như ảnh s3, khớp gốc không nhô thành quả bóng
        return np.array(P + [self.tip[finger] - unit(self.tip[finger] - P[2]) * end * .85])

    def _along(self, P, r):
        return np.minimum.reduce([self.rod(P[i], P[i + 1], r[i], r[i + 1]) for i in range(3)])

    def web(self, a, b, radius):
        """Lấp kẽ giữa hai ngón nắm sát nhau; rãnh khắc lên sau."""
        self.add(self._along((self.path[a] + self.path[b]) / 2, [radius] * 4), .02)

    def belongs(self, finger):
        """1 ở vùng của ngón này, tắt dần sang ngón khác."""
        return step(.018, -.018, self.tube[finger] - np.minimum.reduce([t for f, t in self.tube.items() if f != finger]))

    def thicken(self, finger, bone, amount, start, full):
        along = self.local(self.bone[bone])[1]
        self.push(-amount * step(start, full, along) * self.belongs(finger) * (self.tube[finger] < .06))

    def groove(self, a, b, depth, width):
        """Rãnh chạy theo mặt cách đều hai ống ngón: đáy hẹp, miệng loe."""
        gap = np.abs(self.tube[a] - self.tube[b])
        self.push(depth * (.55 * np.exp(-(gap / (width * .62)) ** 2) + .42 * np.exp(-(gap / (width * 2.4)) ** 2)) * step(.050, .018, np.maximum(self.tube[a], self.tube[b])))

    def crease(self, finger, bone, at, depth, width, side, bow=0.0):
        """Nếp gấp vắt ngang ngón ở khớp; side = 1 phía lòng, -1 phía mu."""
        x, y, z = self.local(self.bone[bone])
        self.push(depth * np.exp(-((y - at - bow * (1 - (x / .05) ** 2)) / width) ** 2) * step(0, .75, side * z / .05) * (x * x + z * z < .095 ** 2) * (self.tube[finger] < .05))

    def nail(self, finger, width, start, end, depth=.0065):
        """Móng: phiến hơi gồ, viền là rãnh mảnh; start, end theo phần đốt cuối."""
        x, y, z = self.local(self.bone[finger + "_03_r"])
        L = np.linalg.norm(self.tip[finger] - self.joint(finger + "_03_r"))
        v = (y - L * (start + end) / 2) / (L * (end - start) / 2)
        edge = ((np.abs(x / width) ** 3 + np.abs(v) ** 3) ** (1 / 3) - 1) * width
        self.push((depth * np.exp(-(edge / .0050) ** 2) * step(1.0, .8, v) - .0022 * step(0, -.012, edge)) * (z < 0) * (self.tube[finger] < .05))

    def tendons(self, size=1.0):
        back, wrist, across = -self.bone["hand_r"][:, 2], self.joint("hand_r"), self.joint("index_01_r") - self.joint("pinky_01_r")
        for finger, t in (("index", .30), ("middle", .42), ("ring", .56), ("pinky", .70)):
            a = self.joint(finger + "_01_r") - self.bone[finger + "_01_r"][:, 2] * .046
            b = wrist + back * .115 + across * (.5 - t) * .55
            self.add_cord([a + (b - a) * u for u in np.linspace(.02, .9, 9)], np.array([.015, .012, .008]) * size, .035)

    def heel(self):
        """Gò thịt cạnh bàn tay phải, phía ngón út: ảnh s3 cho thấy chỗ này đầy, nối liền ngón út với tay áo."""
        wrist, fold = self.joint("hand_r"), self.joint("pinky_02_r")
        along, outer = unit(fold - wrist), self.joint("pinky_01_r") - self.joint("index_01_r")
        outer = unit(outer - along * (outer @ along))
        self.add_ball(wrist + (fold - wrist) * .56 + outer * .008, (.073, .186, .094), np.stack([outer, along, np.cross(outer, along)], 1), .026)

    def back_bones(self):
        """Mu bàn tay trái: bốn xương bàn tay đầy đặn chạy vào miệng tay áo."""
        wrist, across = self.joint("hand_r"), self.joint("index_01_r") - self.joint("pinky_01_r")
        for finger, t in zip(FOUR, (.36, .12, -.12, -.36)):
            self.add(self.rod(self.path[finger][0], wrist + across * t * .62, .048, .072), .05)

    def sleeve(self):
        """Ống tay áo từ miệng (đo trên ảnh) về phía khuỷu: mép có bề dày, khe tối quanh cổ tay, nếp vải chạy vòng."""
        center, axis, (wide, tall) = self.cuff
        elbow = np.array(ELBOW[self.side])
        far, back = np.linalg.norm(elbow - center), unit(elbow - center)
        across = unit(np.cross(back, [0, 0, 1]))
        u, v, t = self.local(np.c_[np.stack([across, np.cross(across, back), back], 1), center])      # v hướng lên trời, t chạy về khuỷu
        e = unit(np.cross(axis, [0, 0, 1]))
        a, b, depth = self.local(np.c_[np.stack([e, np.cross(e, axis), -axis], 1), center])      # trục riêng của miệng tay áo, depth = sâu vào trong
        v = v * (1 + (wide / tall - 1) * step(.40, 0, t))      # gần miệng thì bẹt, về khuỷu thì tròn
        rho, turn = np.sqrt(u * u + v * v), np.arctan2(v, u)
        low = step(.2, .95, -v / (rho + 1e-6))      # 1 ở mặt dưới ống tay
        fold = lambda at, width, height: height * np.exp(-((t - at) / width) ** 2)
        if self.side == "right":
            R = wide + .014 + (.25 - wide - .014) * step(0, far, t) + .014 * low * np.exp(-(depth / .11) ** 2)
            ring = .32 - .10 * np.sin(turn)      # vòng nếp thứ hai: trên gần bàn tay hơn, dưới xa hơn (ảnh n1)
            R = R + fold(ring, .024, .024) - fold(ring - .050, .022, .016) + fold(ring + .085, .050, .010)
            R = R - fold(.052 + .012 * np.sin(turn * 2), .010, .007)      # dải cuộn hẹp ở mép (ảnh c1)
            R = R + fold(.105 + .025 * np.sin(turn * 2 + 1), .020, .009) - fold(.140 + .025 * np.sin(turn * 2 + .8), .014, .008) + fold(.195 + .03 * np.sin(turn + 2), .024, .008)
            lip, hollow = .026, .030 + .12 * low      # chỉ mặt dưới mới hở sâu (ảnh n3), chỗ khác áo ôm sát cổ tay
        else:
            R = np.where(depth < .088, wide + .030 + .018 * step(.085, 0, depth), .190 + (.285 - .190) * step(.10, far * .75, t))      # băng cổ tay loe rộng 8 cm, sau nó là tay áo thụng
            R = R - .020 * np.exp(-((depth - .088) / .012) ** 2) + fold(.20 + .04 * np.sin(turn * 2), .030, .012) - fold(.25 + .04 * np.sin(turn * 2 + .4), .022, .010)
            lip, hollow = .034, .14
        shell = -join(-(rho - R) * .92, depth, .018)      # cắt phẳng ở miệng, mép bo tròn
        hole = (np.sqrt((a / (wide - lip)) ** 2 + (b / (tall - lip)) ** 2) - 1) * min(wide, tall) + .30 * np.maximum(depth, 0)
        hole = -join(-hole, hollow - depth, .02)
        self.add((-join(-shell, hole, .012)).astype(np.float32), .006)

    def rough(self, amount=1.0):
        """Mặt đồng đúc từ đất nặn, theo ảnh c1: lớp đất miết chồng nhau, thoải dần rồi hẫng xuống một cạnh sắc; vết rỗ; chỗ nhám chỗ nhẵn."""
        cloud = lambda size, seed: self.noise(size, seed) + .5 * self.noise(size / 2, seed + 1) + .25 * self.noise(size / 4, seed + 2)
        rugged = step(-.30, .35, cloud(.16, 11))
        wide, thin = cloud(.13, 21) * 2.6 % 1, cloud(.052, 31) * 2.0 % 1
        holes = step(.50, .85, self.noise(.018, 41) + .35 * self.noise(.009, 42))
        lumps = .0030 * np.abs(self.noise(.075, 1)) + .0015 * self.noise(.025, 2)
        self.push(amount * (lumps + .0042 * (1 - wide) * (.4 + .6 * rugged) + .0028 * (1 - thin) * rugged + .0046 * holes * (.35 + .65 * rugged) - .0050))

    def photo_grain(self, view, amount, fine, coarse):
        """Nét gồ ghề đọc từ sáng tối tần số cao của ảnh (từ fine tới coarse điểm ảnh), chỉ đặt lên mặt mà máy ảnh nhìn thấy."""
        cam, top = CAMERAS[view], 0
        im = np.log(cv2.cvtColor(cam.image(), cv2.COLOR_BGR2GRAY).astype(np.float32) + 12)
        grain = cv2.GaussianBlur(im, (0, 0), fine) - cv2.GaussianBlur(im, (0, 0), coarse)
        grain = np.clip(grain / (grain.std() * 2.2), -1, 1)
        cells = np.argwhere(np.abs(self.d) < 3.2 * self.h)
        inner = np.clip(cells, 1, np.array(self.d.shape) - 2)
        N = np.stack([self.d[tuple((inner + e).T)] - self.d[tuple((inner - e).T)] for e in np.eye(3, dtype=int)], 1)
        N /= np.linalg.norm(N, axis=1)[:, None] + 1e-6
        P = cells * self.h + self.lo
        depth = np.linalg.norm(P - cam.c, axis=1)
        facing = -(N * (P - cam.c)).sum(1) / depth
        uv = cam.pixel(P) + self.drift[view]
        block = ((uv - uv.min(0)) / (self.h * cam.scale(P.mean(0)) * 1.6)).astype(int)
        key = block[:, 0] * (block[:, 1].max() + 1) + block[:, 1]
        first = np.full(key.max() + 1, 1e9)
        np.minimum.at(first, key, depth)
        x, y = uv[:, 0], uv[:, 1] - top
        ok = (x > 2) & (y > 2) & (x < grain.shape[1] - 3) & (y < grain.shape[0] - 3) & (depth < first[key] + .05)
        amounts, seen = np.zeros(self.d.shape, np.float32), np.zeros(self.d.shape, np.float32)
        amounts[tuple(cells[ok].T)] = grain[y[ok].astype(int), x[ok].astype(int)]
        seen[tuple(cells[ok].T)] = np.clip((facing[ok] - .55) / .25, 0, 1)
        self.d -= amount * amounts * np.clip(ndimage.gaussian_filter(seen, .018 / self.h) * 2.6 - .35, 0, 1)      # mép vùng nhìn thấy tắt dần, không thành gờ


def sculpt(side, h):
    c = Hand(side, h)
    c.d = ndimage.gaussian_filter(c.d, .005 / h)      # tròn các cạnh sắc do uốn khớp
    if side == "right":      # ngón trỏ và ngón cái dày đúng bề dày đo trên ảnh, dày đều để đầu ngón không phồng
        c.thicken("index", "index_01_r", .012, -.05, .09)
        c.thicken("thumb", "thumb_02_r", .013, -.04, .12)
    for finger in rig.FINGERS:      # ống ngón làm lõi, ngón nào cũng đầy và liền
        c.add(c.tube[finger], dict(index=.02, thumb=.03).get(finger, .012))
    for a, b in (("middle", "ring"), ("ring", "pinky")) if side == "right" else zip(FOUR, FOUR[1:]):
        c.web(a, b, .046)
    frame = c.bone["index_01_r"]
    c.add_ball(frame[:, 3] - frame[:, 2] * .012, (.050, .062, .036), frame[:, :3], .06)
    if side == "right":
        c.tendons()
        c.heel()
    else:
        c.back_bones()
    for g in GROOVES[side]:
        c.groove(*g)
    if side == "right":
        for bone in ("index_02_r", "index_03_r"):
            c.crease("index", bone, -.004, .0045, .0050, 1)
            for at, depth in ((-.016, .0022), (0, .0034), (.016, .0022)):
                c.crease("index", bone, at, depth, .0045, -1, .005)
        for at, depth in ((-.018, .0026), (.002, .0036), (.022, .0024)):
            c.crease("thumb", "thumb_03_r", at, depth, .0048, -1, .005)
        c.nail("index", .041, .46, 1.02, .0038)
        c.nail("thumb", .052, .40, 1.05, .0034)
    else:
        for finger in ("index", "middle", "ring", "pinky"):
            for at, depth in ((-.010, .0028), (.010, .0028)):
                c.crease(finger, finger + "_02_r", at, depth, .0045, -1, .004)
            c.nail(finger, .036, .50, 1.05)
        c.nail("thumb", .042, .45, 1.05)
    c.sleeve()
    c.rough()
    c.photo_grain(*(("c1", .0036, 3.5, 26) if side == "right" else ("n3", .0045, .8, 5)))
    return c


SHEET = dict(right=dict(c1=((520, 1400), 800), n3=((790, 440), 68), n1=((412, 245), 52), s2=((245, 364), 46), s3=((446, 336), 56)),
             left=dict(n3=((1056, 580), 62), n1=((626, 274), 40), s2=((500, 376), 60), c1=((2700, 3000), 420)))
SUNS = dict(c1=(-.9, -.2, .9), n3=(.4, -.5, 1.2), n1=(.3, -.4, 1.2), s2=(.2, -.2, 1.0), s3=(-.4, -.3, .8))


def film_rays(target, azimuth, up, distance, width, size):
    """Máy quay phim nhìn vào target theo phương vị thật; width = bề ngang thấy được ở target (mét)."""
    a, e = np.radians(azimuth - 65), np.radians(up)
    ahead = np.array([-np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)])
    right = unit(np.cross(ahead, [0, 0, 1]))
    x, y = np.meshgrid((np.arange(size) + .5) / size - .5, .5 - (np.arange(size) + .5) / size)
    rays = ahead * distance + (right * x[..., None] + np.cross(right, ahead) * y[..., None]) * width
    return np.array(target) - ahead * distance, rays / np.linalg.norm(rays, axis=-1)[..., None]


def sheet(c, size=460):
    real, model = [], []
    for name, (center, half) in SHEET[c.side].items():
        cam = CAMERAS[name]
        real.append(cam.crop(center, half, size))
        model.append(look(c, *cam.crop_rays(np.array(center) - c.drift[name], half, size), SUNS[name]))
        cv2.putText(real[-1], name, (10, 30), 0, .9, (0, 255, 255), 2)
    views = [film_rays(c.joint("middle_01_r"), az, up, 4.0, 1.15, size) for az, up in ((320, 23), (300, 5), (340, -10), (245, 10), (200, 5))[:len(real)]]
    film = [look(c, *v, (-.35, .85, .75)) for v in views]
    cv2.imwrite(f"{EP}/render/stills/hand_{c.side}.jpg", np.vstack([np.hstack(real), np.hstack(model), np.hstack(film)]), [1, 92])


if __name__ == "__main__":
    options = dict(a.split("=") for a in sys.argv[1:] if "=" in a)
    for side in [a for a in sys.argv[1:] if "=" not in a] or ("right", "left"):
        c = sculpt(side, float(options.get("h", ".0035")))
        np.savez_compressed(OUT / f"hand_{side}.npz", d=np.clip(c.d, -.06, .06).astype(np.float16), lo=c.lo, h=c.h, cuff=c.cuff[0])
        if options.get("sheet", "1") == "1":
            sheet(c)
        print(side, "xong, lưới", c.d.shape, "khớp gốc ngón trỏ", c.joint("index_01_r").round(3), "đầu ngón trỏ", c.tip["index"].round(3), flush=True)
