"""Ba hình bối cảnh: đế quốc Mông Cổ, cớ mượn đường, gia phả nhà Trần. Vẽ theo tiến độ 0..1 để sau này cho chạy theo lời."""
import sys, os; HERE_ = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.path.insert(0, os.path.dirname(HERE_) + "/map")
from mapkit import *
C0 = np.array([0, 0, -RE])


def arc(*pts, n=24):      # nối các điểm (vĩ, kinh) bằng cung tròn lớn -> mét
    v = lambda a, b: np.array([math.cos(math.radians(a)) * math.cos(math.radians(b)), math.cos(math.radians(a)) * math.sin(math.radians(b)), math.sin(math.radians(a))]); L = []
    for (a, b), (c, d) in zip(pts, pts[1:]):
        p, q = v(a, b), v(c, d); w = math.acos(np.clip(p @ q, -1, 1)); m = max(2, int(n * w / .25))
        for u in np.linspace(0, 1, m, endpoint=False): r = (math.sin((1 - u) * w) * p + math.sin(u * w) * q) / math.sin(w); L.append((math.degrees(math.asin(r[2])), math.degrees(math.atan2(r[1], r[0]))))
    return at(*(L + [pts[-1]]))


KHAN = (47.2, 102.8)
WAYS = dict(cao_ly=[KHAN, (44.5, 116), (41.8, 123.4), (37.97, 126.55)], dong_au=[KHAN, (48.5, 86), (46.5, 67), (50.5, 52), (51.5, 40), (50.45, 30.5), (47.5, 19.04)], dai_ly=[KHAN, (41, 103.5), (35.4, 103.9), (30.5, 100.8), (25.6, 100.27)], tong=[KHAN, (42.5, 112), (39.9, 116.4), (34.8, 114.3), (30.25, 120.17)])
WAYS = {k: Path(arc(*v), soft=14) for k, v in WAYS.items()}


def on_globe(cam):      # điểm ảnh nào nằm trên mặt đất
    x, y = np.meshgrid(np.arange(W) + .5, np.arange(H) + .5); D = np.stack([(x - W / 2) / (cam.k * W), (H / 2 - y) / (cam.k * W), -np.ones_like(x)], -1); D /= np.linalg.norm(D, axis=-1, keepdims=True); D = D @ cam.R.T; O = cam.p - C0; b = D @ O; return (b * b - (O @ O - RE * RE)) > 0


def dry(raw, land_):      # 1 = đất liền, 0 = biển (đọc từ màu tấm nền, làm mịn cho khỏi loang lổ)
    q = cv2.GaussianBlur(raw, (0, 0), 1.6); return land_ * (1 - sst(q[..., 0] - .92 * q[..., 1], .02, .07))


def haze(im, G, land_, blobs, color, k=.6, keep=.45):      # vùng màu mềm, không có đường biên
    x, y = local(G); m = np.zeros(x.shape, "f4")
    for p, r in blobs: m = np.maximum(m, 1 - sst(np.hypot(x - p[0], y - p[1]), r * .2, r))
    m = (m * land_ * k)[..., None].astype("f4"); im[:] = im * (1 - keep * m) + np.asarray(color, "f4") * m; return im


def along(path, u, r, n=16): return [(path.at(a), r) for a in np.linspace(0, u, n)]


def stamp(im, big, small, k): text(im, 54, 58, big, 34, k, weight="segoeuib"); text(im, 55, 92, small, 19, k, weight="segoeui")


def world(plate, t=0., u=dict(dong_au=1, cao_ly=1, dai_ly=1, tong=0), names=1., viet=1.):
    cam = plate.cam; G = cam.ground(); disc = on_globe(cam); im = plate.seen(cam, G); land_ = dry(im, disc); im = np.where(disc[..., None], night(im, .60, .62), im * .8).astype("f4")
    blobs = sum((along(WAYS[k], v, 7.2e5) for k, v in u.items() if v > 0), [(at(KHAN)[0], 9e5)]); haze(im, G, land_, blobs, (.07, .05, .46), .72, .5)
    for k, v in u.items():
        if v > 0: road(im, cam, WAYS[k], v, RED, t, 3.0)
    light(im, cam, at(KHAN)[0], RED, 1., 9); TL = at((21.035, 105.855))[0]; light(im, cam, TL, GOLD, viet * 1.3, 8)
    label(im, cam, at(KHAN)[0], "Mông Cổ", names, "up", 28, lift=4)
    label(im, cam, at((47.5, 19.04))[0], "Đông Âu", names * (u["dong_au"] > .95), "down", 22, lift=-6)
    label(im, cam, at((37.97, 126.55))[0], "Cao Ly", names * (u["cao_ly"] > .95), "right", 22)
    label(im, cam, at((25.6, 100.27))[0], "Đại Lý", names * (u["dai_ly"] > .95), "left", 22)
    if u["tong"] > .95: label(im, cam, at((30.25, 120.17))[0], "Tống", names, "right", 22)
    label(im, cam, TL, "Đại Việt", viet, "right", 27, lift=-10); return im


VIET = [((22.3, 105.0), 1.5e5), ((21.6, 106.6), 1.3e5), ((21.0, 105.7), 1.6e5), ((20.0, 105.6), 1.4e5), ((18.9, 105.3), 1.3e5), ((17.8, 106.1), 1.0e5)]
CHAM = [((16.0, 107.8), 1.1e5), ((14.9, 108.6), 1.3e5), ((13.6, 108.9), 1.3e5), ((12.3, 108.9), 1.2e5), ((11.4, 108.6), 9e4)]
YUAN = [((25.2, 102.0), 4.2e5), ((24.6, 107.5), 4.2e5), ((25.0, 113.0), 4.8e5), ((28.5, 105.0), 6e5), ((28.5, 112.0), 6e5), ((27, 118.0), 4.5e5)]
PASS = [(24.6, 108.6), (22.6, 107.0), (21.85, 106.76), (21.148, 106.33), (21.035, 105.855), (20.2, 105.9), (18.7, 105.65), (17.5, 106.5), (16.5, 107.4), (15.5, 108.3), (13.93, 109.0)]


def dashes(im, cam, path, hi, color, width=3., gap=.028, k=1.):
    M = np.zeros((H, W), "f4")
    for a in np.arange(0, hi, gap): M = np.maximum(M, stroke(cam, path.at(np.linspace(a, min(a + gap * .58, hi), 30)), width))
    if hi > .03: M = np.maximum(M, arrow(cam, path, hi, width))
    return glow(im, M * k, color)


def pretext(plate, t=0., u=1., names=1.):
    cam = plate.cam; G = cam.ground(); im = plate.seen(cam, G); land_ = dry(im, on_globe(cam)); im = night(im, .56, .60); b = lambda L: [(at(p)[0], r) for p, r in L]
    haze(im, G, land_, b(YUAN), (.07, .05, .46), .72, .5); haze(im, G, land_, b(VIET), (.08, .36, .62), .62, .45); haze(im, G, land_, b(CHAM), (.46, .42, .22), .55, .45)
    dashes(im, cam, Path(at(*PASS), soft=20), u, RED, 3.2)
    TL = at((21.035, 105.855))[0]; light(im, cam, TL, GOLD, 1.2, 7); label(im, cam, TL, "Thăng Long", names, "left", 22)
    label(im, cam, at((24.3, 112.4))[0], "nhà Nguyên", names, "up", 30, lift=-14); label(im, cam, at((19.2, 105.2))[0], "Đại Việt", names, "left", 30, lift=6); label(im, cam, at((13.93, 109.0))[0], "Chiêm Thành", names, "right", 27)
    return im


def family(t=9.):
    """Gia phả: hai anh em, một người vợ bị đưa từ anh sang em, và người con. t = giây trong cảnh."""
    import os as _o; keep = _o.getcwd(); sys.path.insert(0, EP); import edit; bg = edit.graded(f"{EP}/render/frames/father_room-candle/f_0084.jpg", "father_room-candle", 84, (W, H)).astype("f4") / 255; _o.chdir(keep)
    im = cv2.GaussianBlur(np.roll(bg, 0, 1), (0, 0), 26) * .26; k = lambda a, d=.6: float(sst(t, a, a + d)); xa, xb, y1, y2 = 300, 980, 170, 392; warm = np.array([.45, .72, .98], "f4")
    def line(p, q, u):
        if u <= 0: return
        M = np.zeros((H * SS, W * SS), "u1"); e = (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u); cv2.line(M, tuple(int(v * SS) for v in p), tuple(int(v * SS) for v in e), 255, 3, cv2.LINE_AA); glow(im, cv2.resize(M, (W, H), interpolation=cv2.INTER_AREA).astype("f4") / 255 * .75, warm, halo=.5, wide=6)
    line((xa, 92), (xb, 92), k(0, .8)); line((xa, 92), (xa, y1 - 36), k(.5, .4)); line((xb, 92), (xb, y1 - 36), k(.5, .4)); line((xa, y1 + 46), (xa, y2 - 34), k(6.6, .7))
    name = lambda x, y, big, small, a, c=(1., .96, .88): (text(im, x, y, big, 33, k(a), c, "mm", "cambriab"), text(im, x, y + 32, small, 18, k(a + .2) * .85, (1., 1., 1.), "mm", "segoeui"))
    name(xa, y1, "Trần Liễu", "anh", .4); name(xb, y1, "Trần Thái Tông", "em  ·  làm vua", .9); name(xa, y2, "Trần Hưng Đạo", "con trai Trần Liễu", 6.9, (1., .84, .45))
    u = float(sst(t, 3.2, 5.0)); x = (xa + 185) * (1 - u) + (xb - 215) * u; y = y1 + 1
    if t > 2.2:
        M = np.zeros((H, W), "f4")
        for a in np.arange(xa + 118, x - 92, 15): cv2.line(M, (int(a), y + 1), (int(a + 8), y + 1), 1., 2, cv2.LINE_AA)
        glow(im, M * .8, RED, halo=.5, wide=5); text(im, x, y, "vợ Trần Liễu", 25, k(2.2), (1., .80, .74), "mm", "cambriai")
        text(im, xb - 215, y + 31, "1237: thành hoàng hậu", 18, k(4.4), (1., .80, .74), "mm", "segoeui")
    return im


def grade(im, seed=1):
    hot = np.clip(im - .80, 0, None); im = im + cv2.GaussianBlur(hot, (0, 0), 10) * .35 + cv2.GaussianBlur(hot, (0, 0), 38) * .22; y, x = np.mgrid[:H, :W].astype("f4"); v = 1 - .55 * (((x - W / 2) / W) ** 2 + ((y - H / 2) / W) ** 2) * 1.6; im = im * v[..., None]
    g = cv2.GaussianBlur(np.random.default_rng(seed).normal(size=(H, W)).astype("f4"), (0, 0), .7)[..., None] * .008; return (np.clip(im + g, 0, 1) * 255 + .5).astype("u1")


if __name__ == "__main__":
    A, B = Plate("ctx", 306), Plate("ctx", 326); im = world(A, .4); stamp(im, "Thế kỷ 13", "đế quốc Mông Cổ", 1.); cv2.imwrite(HERE_ + "/mau_the_gioi.png", grade(np.clip(im, 0, 1.6)))
    im = pretext(B, .4); stamp(im, "1279 – 1284", "cớ mượn đường đánh Chiêm Thành", 1.); cv2.imwrite(HERE_ + "/mau_muon_duong.png", grade(np.clip(im, 0, 1.6)))
    cv2.imwrite(HERE_ + "/mau_gia_pha.png", grade(np.clip(family(), 0, 1.6)))
