"""Bảy bản đồ kể chuyện: thế giới, gia phả, 1258, cớ mượn đường, hè 1285, 1287, 1294.
Hình chạy theo lời: Told.at("Cao Ly") là giây người kể đọc tới chữ ấy, nên câu dài ngắn ra sao hình cũng theo kịp."""
import functools, math, os, re, sys
from mapkit import *
import context as ctx
from context import C0, YUAN, dashes, dry, haze, on_globe
sys.path.insert(0, EP)
import storyboard
CRIMSON, AMBER, JADE = (.07, .05, .46), (.08, .36, .62), (.46, .42, .22)      # màu vùng: giặc, ta, Chiêm Thành
spots = lambda L: [(at(p)[0], r) for p, r in L]


def thread(L, n=4):      # chêm điểm giữa các vùng cho màu liền một dải, khỏi thành chuỗi hạt
    return [((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n), r + (q - r) * i / n) for (a, r), (b, q) in zip(L, L[1:]) for i in range(n)] + [L[-1]]


VIET, CHAM = thread(ctx.VIET), thread(ctx.CHAM)
TL, VK, BD, DBD = (at(p)[0] for p in ((21.035, 105.855), (21.148, 106.330), (20.9362, 106.7805), (21.044, 105.862)))


def setup(north):
    global WORLD, REGION, NORTH, UNDER
    WORLD, REGION, NORTH = Plate("ctx", 306), Plate("ctx", 326), north; UNDER = sill(WORLD, TL)


# ---------------------------------------------------------------- giờ của lời
def weight(s): return len(re.findall(r"\w+", s)) / 4.6 + .28 * len(re.findall(r"[.,:;?!](?=\s|$)", s))


class Told:
    def __init__(s, name): c = storyboard.map_cues(f"map-{name}"); s.T, s.told = c["seconds"], c["told"]
    def at(s, words):      # giây bắt đầu đọc chữ ấy
        for a, d, q in s.told:
            i = q.lower().find(words.lower())
            if i >= 0: return a + d * weight(q[:i]) / weight(q)
        raise LookupError(f"không câu nào có “{words}”")
    def S(s, i): return s.told[i][0]
    def E(s, i): return s.told[i][0] + s.told[i][1]


told = functools.lru_cache(None)(Told)


# ---------------------------------------------------------------- máy quay và lớp vẽ
def label(im, cam, p, s, k=1., side="right", size=20, lift=0):      # như mapkit.label, nhưng chữ không bao giờ tràn khỏi khung
    if k <= .01: return im
    x, y, _ = cam.project(on_sphere(*p)); l, t, r, b = font(size).getbbox(s, anchor="lm"); w = r - l; x = float(x) + {"right": 19, "left": -19 - w}.get(side, -w / 2); y = float(y) + {"up": -20, "down": 20}.get(side, 0) - lift
    return text(im, min(max(x, 30), W - 30 - w), min(max(y, 30), H - 26), s, size, k)


def push(cam, target, k):      # tiến thẳng về một điểm: điểm ấy đứng yên trên hình, tấm nền không bao giờ hụt mép
    T = on_sphere(*target); return Cam(cam.p + (T - cam.p) * k, cam.R, cam.k * 36)


def sill(plate, p):      # điểm nằm ngay mép dưới khung, thẳng dưới p: tiến về đó thì p được nâng lên giữa hình
    cam = plate.cam; x = float(cam.project(on_sphere(*p))[0]); X, Y = local(cam.ground()[H - 1, int(np.clip(x, 0, W - 1))]); return np.array([float(X), float(Y)])


def between(t, a, b, x, y): return x + (y - x) * float(sst(t, a, b))


def scene(plate, cam, dark=.58, sat=.62):
    G = cam.ground(); raw = plate.seen(cam, G); disc = on_globe(cam); L = dry(raw, disc); return np.where(disc[..., None], night(raw, dark, sat), raw * .8).astype("f4"), G, L


@functools.lru_cache(1)
def cloud_tile(n=2048):      # mây: [đám lớn, gợn nhỏ], nhiễu nhiều tầng lặp liền mép, bị gió vặn nhẹ
    r = np.random.default_rng(16041288); f = np.fft.fftfreq(n) * n; fx, fy = np.meshgrid(f, f); q = np.hypot(fx, fy)
    def noise(power, low): v = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * (q >= low * .5) / np.maximum(q, low) ** power).real; return ((v - v.mean()) / v.std()).astype("f4")
    big, fine, u, v = noise(1.95, 5), noise(1.45, 26), noise(3., 3) * 60, noise(3., 3) * 60; x, y = np.meshgrid(np.arange(n, dtype="f4"), np.arange(n, dtype="f4")); return cv2.remap(np.dstack([big, fine]), x + u, y + v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


def dream(plate, cam, t, clear):
    """Nền mơ như cú quỹ đạo: màu sáng nguyên của tấm nền, bờ biển phát sáng, mây hồng tím trôi chậm.
    clear: [(điểm, bán kính mét)] là những chỗ mây phải rẽ ra cho thấy đường quân và chữ."""
    G = cam.ground(); raw = plate.seen(cam, G); disc = on_globe(cam); L = dry(raw, disc); f = np.clip(raw, 0, 1) ** 2.2; hot = np.clip(f - .55, 0, None)
    f = f + (cv2.GaussianBlur(hot, (0, 0), 10) * .20 + cv2.GaussianBlur(hot, (0, 0), 51) * .16) * np.array([.82, .80, .95], "f4"); o = np.clip(f, 0, 1) ** (1 / 2.2); o = o + .28 * (o * o * (3 - 2 * o) - o); g = (o * np.array([.0722, .7152, .2126], "f4")).sum(2, keepdims=True); o = g + (o - g) * 1.15      # chấm màu như grade.orbit
    l = L.astype("f4"); shore = (cv2.GaussianBlur(l, (0, 0), 7) * .5 + cv2.GaussianBlur(l, (0, 0), 24) * .6) * (1 - l); o = o + shore[..., None] * np.array([.44, .38, .04], "f4") * (.9 + .1 * math.sin(.9 * t))
    x, y = local(G); m = np.zeros(x.shape, "f4")
    for p, r in clear: m = np.maximum(m, 1 - sst(np.hypot(x - p[0], y - p[1]), r * .3, r * 2.2))
    tile = cloud_tile(); n = tile.shape[0]; metres = 6.5e5; wind = (900. * t, 250. * t)
    def cloud(dx=0., dy=0.):
        u, v = ((x - wind[0] + dx) / metres * n) % n, (-(y - wind[1] + dy) / metres * n) % n; q = cv2.remap(tile, u.astype("f4"), v.astype("f4"), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); h = q[..., 0] + .42 * q[..., 1] - 3.2 * m.astype("f4"); return sst(h, .1, 1.7).astype("f4"), h
    a, h = cloud(); shade = cv2.GaussianBlur(cloud(-5e3, 3.5e3)[0], (0, 0), 3.); o = o * (1 - .45 * (shade * (1 - a))[..., None] * np.array([.7, .95, 1.], "f4"))      # bóng mây đổ xuống đất, lệch về phía khuất nắng
    lit = np.clip(.62 + .55 * (h - cloud(-2.2e3, 1.6e3)[1]), 0, 1)[..., None]; c = np.array([.82, .62, .68], "f4") * (1 - lit) + np.array([.98, .97, 1.], "f4") * lit      # mặt đón nắng trắng ngả hồng, mặt khuất tím
    a = (.93 * a)[..., None]; return np.where(disc[..., None], o * (1 - a) + c * a, raw).astype("f4"), G, L


def trace(im, cam, path, hi, width, k=1.):      # nền sáng thì lót một vệt sẫm mềm dưới đường quân cho nét đỏ nổi lên
    if hi <= 0 or k <= 0: return im
    m = cv2.GaussianBlur(stroke(cam, path.at(np.linspace(0, hi, 420)), width * 3.2), (0, 0), width * 1.5)[..., None]; im *= 1 - np.clip(m * .75 * k, 0, 1) * np.array([.85, .95, .45], "f4"); return im


def fade(a, b, k): return a * (1 - k) + b * k


def beat(t, when, fall=.5): return math.exp(-(t - when) / fall) if t >= when else 0.      # một nhịp lóe rồi tắt


def tag(im, cam, p, s, k, dx=0, dy=0, size=20, color=(1., 1., 1.), anchor="mm", weight="seguisb"): x, y, _ = cam.project(on_sphere(*p)); return text(im, x + dx, y + dy, s, size, k, color, anchor, weight)


def fleet(im, cam, path, u, n, kind, metres, color, k=1., gap=.05, spread=5e3):      # một đoàn thuyền nối đuôi
    F = []
    for i in range(n):
        v = u - i * gap
        if v <= 0: continue
        p, d = path.at(v), path.way(v); q = p + np.array([-d[1], d[0]]) * spread * ((i % 2) * 2 - 1) * (i > 0); F.append((kind, q, d, cam.k * W * metres / (cam.project(on_sphere(*q))[2] * 1e4), k * float(sst(v, 0, .04)), color))
    return ships(im, cam, F)


# ---------------------------------------------------------------- 1. Đế quốc Mông Cổ
ATTACKS = [("1258", [(25.6, 100.27), (23.6, 103.4), (22.49, 103.97), (21.035, 105.855)]), ("1285", [(26.5, 110.5), (24.0, 108.3), (22.0, 106.8), (21.035, 105.855)]), ("1287", [(23.1, 113.3), (21.3, 110.9), (20.95, 107.6), (21.035, 105.855)])]
ATTACKS = [(y, Path(at(*p), soft=20)) for y, p in ATTACKS]


def world_map(t):
    c = told("world"); north = c.at("Ở phương Bắc"); w = float(sst(t, north - .9, north + .7)); out = 0.
    if w < 1:      # trước hết là nước ta: khúc sông, rồi Đại Việt
        cam = push(REGION.cam, BD, between(t, 0, north + .7, .42, .12)); im, G, L = scene(REGION, cam); dv = float(sst(t, c.at("Đại Việt"), c.at("Đại Việt") + 1.2)); river_ = float(sst(t, c.at("Bạch Đằng") - .1, c.at("Bạch Đằng") + .5)); then = 1 - .75 * float(sst(t, c.at("phải lùi"), c.at("phải lùi") + .8))
        if dv > 0: haze(im, G, L, spots(VIET), AMBER, .70 * dv, .45)
        light(im, cam, BD, GOLD, river_ * then * (1 + .15 * math.sin(2.4 * t)), 8); label(im, cam, BD, "sông Bạch Đằng", river_ * float(sst(then, .3, 1)), "right", 27)
        k = float(sst(t, c.at("Thăng Long") - .1, c.at("Thăng Long") + .5)); light(im, cam, TL, GOLD, k * 1.2, 7); label(im, cam, TL, "Thăng Long", k, "left", 25); tag(im, cam, TL, "nay là Hà Nội", float(sst(t, c.at("nay là"), c.at("nay là") + .5)), -13, 25, 18, anchor="rm", weight="segoeui")
        label(im, cam, at((19.0, 105.1))[0], "Đại Việt", dv, "left", 32); out = im * (1 - w)
    if w > 0:
        near = c.at("Họ đòi vua"); k = between(t, north - .9, north + 2.2, .50, .08) + between(t, near - .4, c.S(6) + 1.2, 0., .44); cam = push(WORLD.cam, UNDER, k); go = lambda a, b, tail=.5: float(sst(t, c.at(a), max(c.at(b) + tail, c.at(a) + 1.)))
        u = dict(dong_au=go("Phía tây", "Đông Âu"), cao_ly=go("Phía đông", "Cao Ly"), dai_ly=go("Rồi họ chiếm", "Đại Lý", .8), tong=0); calm = float(sst(t, near - .2, near + .8)); im = ctx.world(WORLD, t, u, 1., 1., cam)
        no = c.at("Vua Trần không chịu"); light(im, cam, TL, GOLD, 2.2 * beat(t, no + .1, .8), 15)
        if t > near and t < c.S(6) + .5: dashes(im, cam, Path(at((25.6, 100.27), (23.6, 103.4), (21.035, 105.855)), soft=20), float(sst(t, near, near + 1.2)) * .9, RED, 2.4, .06, 1 - float(sst(t, no, no + .7)))
        a, b = c.S(6) + .2, max(c.at("ba lần") + .2, c.S(6) + 1.8)      # ba lần sang, mỗi lần một mũi và một con số
        for i, (year, path) in enumerate(ATTACKS):
            s = a + (b - a) * i / 2; hit = s + .65; h = float(sst(t, s, hit))
            if h > 0: road(im, cam, path, h * .97, RED, t, 2.8, k=1 - .55 * float(sst(t, hit + .2, hit + 1.2)) - .3 * float(sst(t, c.S(7), c.S(7) + 1.)), flow=0); light(im, cam, TL, RED, 1.5 * beat(t, hit, .28), 12)
            tag(im, cam, TL, year, float(sst(t, hit - .1, hit + .25)), -215 + 78 * i, 58, 27, (1., .72, .66), "lm")
        hero = float(sst(t, c.at("Trần Hưng Đạo") - .1, c.at("Trần Hưng Đạo") + .8)); light(im, cam, TL, GOLD, hero * (1.1 + .15 * math.sin(2.2 * t)), 10); out = out + im * w
    return out


# ---------------------------------------------------------------- 2. Gia phả
def family_tree(t):
    c = told("family"); return ctx.family(t, dict(cha=.05, con=.75, anh=c.at("là anh ruột"), vua=c.at("nhà vua"), vo=c.at("vợ Trần Liễu") - .1, dua=c.at("đưa bà sang"), sang=c.at("làm hoàng hậu") + .4, hoang_hau=c.at("làm hoàng hậu") + .3, han=c.at("mối hận")))


# ---------------------------------------------------------------- 3. Năm 1258
RED_RIVER = [(25.6, 100.27), (25.04, 102.72), (23.6, 103.4), (22.49, 103.97), (21.72, 104.87), (21.32, 105.40), (21.10, 105.72), (21.035, 105.855)]
UP_1258 = Path(at(*RED_RIVER), soft=10); NEAR_1258 = Path(at(*RED_RIVER[3:]), soft=10)
WATCH = [(22.75, 103.75), (22.95, 104.55), (22.90, 105.30), (22.60, 106.10)]


def war1258(t):
    c = told("war1258"); a, b = c.at("Chúng từ"), c.at("vào được"); back = c.at("quân ta đánh bật"); w = float(sst(t, b - .1, b + .4)); out = 0.
    if w < 1:
        cam = push(REGION.cam, at((22.4, 104.6))[0], between(t, 0, b + .9, .18, .46)); im, G, L = scene(REGION, cam); come = float(sst(t, c.at("quân Mông Cổ") - .2, c.at("quân Mông Cổ") + 1.4)); haze(im, G, L, spots(VIET), AMBER, .42, .4)
        if come > 0: haze(im, G, L, spots([((25.6, 100.6), 4.4e5 * come), ((24.4, 102.0), 3.4e5 * come)]), CRIMSON, .75, .5)
        for i, p in enumerate(WATCH): light(im, cam, at(p)[0], GOLD, float(sst(t, c.at("Trần Hưng Đạo") + .12 * i, c.at("Trần Hưng Đạo") + .5 + .12 * i)) * (1 - .5 * float(sst(t, a, a + 1))), 7)
        u = float(np.interp(t, [a, b + .1], [0., .97]));
        if u > 0: road(im, cam, UP_1258, u, RED, t, 3.2)
        light(im, cam, TL, GOLD, 1.2, 7); label(im, cam, TL, "Thăng Long", 1., "right", 25); label(im, cam, at((24.4, 101.0))[0], "quân Mông Cổ ở Vân Nam", come * float(sst(t, 4.3, 4.9)), "up", 25)
        hold = float(sst(t, c.at("Trần Hưng Đạo"), c.at("Trần Hưng Đạo") + .6)) * (1 - float(sst(t, a + .6, a + 1.2))); label(im, cam, at(WATCH[3])[0], "Trần Hưng Đạo giữ biên giới", hold, "right", 24)
        label(im, cam, at((21.9, 104.6))[0], "sông Hồng", float(sst(t, c.at("sông Hồng"), c.at("sông Hồng") + .5)), "left", 23, lift=-22); out = im * (1 - w)
    if w > 0:
        cam = push(NORTH.cam, TL, between(t, b - .3, c.T, .10, .50)); im, G, L = scene(NORTH, cam); hit = c.at("ngay ở bến"); inn = float(sst(t, b - .2, b + .9)); win = float(sst(t, back, hit + .4)); out_ = float(sst(t, hit + .3, c.T - .2))
        haze(im, G, L, [(TL, 4.6e4 * inn)], CRIMSON, .85 * (1 - win), .5)
        if win > 0: haze(im, G, L, [(TL, 6.5e4)], AMBER, .7 * win, .45)
        if out_ < 1: road(im, cam, NEAR_1258, 1 - .85 * out_, RED, t, 3.2, k=1 - .75 * out_, head=out_ == 0)
        for i, p in enumerate(((20.72, 106.02), (20.86, 106.25), (21.0, 106.32))): road(im, cam, Path(np.array([at(p)[0], (at(p)[0] + DBD) / 2 + np.array([4e3, -3e3]), DBD]), 5), float(sst(t, back + .15 * i, hit + .1 + .1 * i)) * .96, GOLD, t, 3.2, k=1 - .4 * out_, flow=0)
        light(im, cam, TL, RED * (1 - win) + GOLD * win, 1.2 + 2. * beat(t, hit + .1, .5), 9); label(im, cam, TL, "Thăng Long", 1., "left", 28); k = float(sst(t, hit, hit + .5)); label(im, cam, DBD, "bến Đông Bộ Đầu", k, "right", 27, lift=30); out = out + im * w
    return out


# ---------------------------------------------------------------- 4. Cớ mượn đường
SONG = [((31.0, 119.0), 5.5e5), ((28.5, 116.5), 5.5e5), ((25.5, 117.0), 4.5e5), ((24.0, 113.3), 4e5), ((27.5, 111.5), 4.5e5)]


def pretext_map(t):
    c = told("pretext"); fall = float(sst(t, c.at("diệt xong"), c.E(0) + .4)); ask = c.at("Rồi họ hỏi"); lie = c.at("Mượn đường chỉ"); cam = push(REGION.cam, at((20.0, 107.6))[0], between(t, 0, ask, .20, .27) - between(t, ask - .6, ask + 1.4, 0., .09)); im, G, L = scene(REGION, cam, .56, .60)
    haze(im, G, L, spots([YUAN[0], YUAN[1], YUAN[3]]), CRIMSON, .72, .5)
    if fall < 1: haze(im, G, L, spots(SONG), JADE, .6 * (1 - fall), .45)
    if fall > 0: haze(im, G, L, spots(SONG + [YUAN[2], YUAN[4], YUAN[5]]), CRIMSON, .6 * fall, .45)
    taken = float(sst(t, lie + .2, c.E(4))); haze(im, G, L, spots(VIET), AMBER, .62 * (1 - .8 * taken), .45)
    if taken > 0: haze(im, G, L, [(p, r * (.4 + .6 * taken)) for p, r in spots(VIET)], CRIMSON, .8 * taken, .5)
    cham = float(sst(t, c.at("Chiêm Thành") - .3, c.at("Chiêm Thành") + .5))
    if cham > 0: haze(im, G, L, spots(CHAM), JADE, .55 * cham, .45)
    # chiếu bắt sang chầu: hai lần một sợi đỏ chạy xuống Thăng Long, lần nào cũng bị khước từ
    letter = Path(at((25.2, 109.6), (23.2, 107.6), (21.035, 105.855)), soft=20)
    for s, no in ((c.at("Họ lại bắt"), c.at("thoái thác")), (c.at("Họ gửi chiếu"), c.at("hãy sửa sang"))):
        if s < t < no + .9: dashes(im, cam, letter, float(sst(t, s, s + 1.2)) * .95, RED, 2.6, .07, 1 - float(sst(t, no, no + .8)))
        light(im, cam, TL, GOLD, 1.6 * beat(t, no, .6), 12)
    a, b = c.at("Đường ấy"), c.at("nước ta. Mượn"); u = float(np.interp(t, [ask + .6, a, b + .3], [0., .22, 1.]))
    if u > 0: dashes(im, cam, Path(at(*ctx.PASS), soft=20), u, RED, 3.4, k=1 - .55 * taken)
    for i, p in enumerate(((24.4, 104.6), (23.8, 107.4), (22.0, 109.6))):      # thật ra là ba mũi nhằm vào kinh đô
        if taken > 0: road(im, cam, Path(np.array([at(p)[0], (at(p)[0] + TL) / 2 + np.array([2e4, 1e4]), TL]), 8), float(sst(taken, .1 * i, .7 + .1 * i)) * .95, RED, t, 3.0, flow=0)
    light(im, cam, TL, GOLD, 1.2 + .5 * taken * math.sin(9 * t), 7); label(im, cam, TL, "Thăng Long", 1., "left", 22)
    label(im, cam, at((25.6, 110.0))[0], "nhà Nguyên", float(sst(t, c.at("nhà Nguyên") - .1, c.at("nhà Nguyên") + .5)), "up", 30); label(im, cam, at((25.0, 116.5))[0], "Tống", (1 - fall) * float(sst(t, .3, .9)), "down", 27)
    label(im, cam, at((19.0, 105.0))[0], "Đại Việt", 1., "left", 30, lift=6); label(im, cam, at((14.9, 109.0))[0], "Chiêm Thành", cham, "right", 27); return im


# ---------------------------------------------------------------- 5. Mùa hè 1285
RISE = [[(20.28, 106.02), (20.60, 106.02), (20.86, 105.93), (21.035, 105.855)], [(20.36, 106.50), (20.62, 106.28), (20.84, 106.04), (21.035, 105.855)], [(21.14, 106.62), (21.10, 106.32), (21.05, 106.05), (21.035, 105.855)]]
RISE = [Path(at(*p), soft=16) for p in RISE]; HOME = Path(at((21.035, 105.855), (21.22, 106.18), (21.60, 106.50), (21.85, 106.76), (22.15, 107.05)), soft=16)
ESCAPE = Path(at((20.75, 106.0), (20.25, 105.98), (19.85, 105.80), (19.72, 106.10), (19.45, 106.7), (18.5, 107.6)), soft=16)


def summer1285(t):
    c = told("summer1285"); w = float(sst(t, c.S(1) - .35, c.S(1) + .15)); up, home = c.at("Quân ta phản công"), c.at("lấy lại"); out = 0.
    if w < 1:
        cam = push(NORTH.cam, TL, between(t, 0, c.S(1) + .7, .02, .20)); im, G, L = scene(NORTH, cam); win = float(sst(t, home, c.E(0) + .2)); tired = 1 - .45 * float(sst(t, c.at("mỏi mệt"), c.at("mỏi mệt") + 1.)); hold = float(sst(t, 0, .6))
        haze(im, G, L, [(TL, 7e4), (VK, 6e4), (at((20.72, 106.0))[0], 5.5e4)], CRIMSON, .85 * hold * tired * (1 - win), .5)
        if win > 0: haze(im, G, L, [(TL, 7.5e4 * win), (at((20.6, 106.1))[0], 7e4)], AMBER, .7 * win, .45); road(im, cam, HOME, float(sst(t, home + .4, c.S(1) + .7)), RED, t, 2.8, k=.8)
        for i, p in enumerate(RISE): road(im, cam, p, float(sst(t, up + .15 * i, home + .3 + .1 * i)) * .96, GOLD, t, 3.4, k=1 - .35 * win)
        light(im, cam, TL, RED * (1 - win) + GOLD * win, 1.2 + 2. * beat(t, home + .5, .5), 9); label(im, cam, TL, "Thăng Long", hold, "left", 28); label(im, cam, at((20.55, 106.42))[0], "quân ta", float(sst(t, up + .2, up + .7)), "right", 25); out = im * (1 - w)
    if w > 0:
        cam = push(REGION.cam, at((20.3, 105.9))[0], between(t, c.S(1) - .5, c.T, .46, .34)); im, G, L = scene(REGION, cam); haze(im, G, L, spots(VIET), AMBER, .62, .45); light(im, cam, TL, GOLD, 1.2, 7); label(im, cam, TL, "Thăng Long", 1., "left", 23)
        u = float(np.interp(t, [c.S(1) + .2, c.at("chạy thoát"), c.at("Hơn hai năm") + .4], [.02, .34, 1.])); gone = float(sst(t, c.at("Hơn hai năm"), c.at("Hơn hai năm") + 1.2)); road(im, cam, ESCAPE, u, RED, t, 2.2, k=.75 * (1 - .6 * gone), head=False)
        fleet(im, cam, ESCAPE, u, 1, "yuan", 9e4, RED, 1 - .55 * gone); label(im, cam, ESCAPE.at(u), "Ô Mã Nhi, một chiếc thuyền", float(sst(t, c.at("Ô Mã Nhi"), c.at("Ô Mã Nhi") + .5)) * (1 - .5 * gone), "right", 25, lift=26); out = out + im * w
    return out


# ---------------------------------------------------------------- 6. Cuối năm 1287 (giờ trong cues.json)
LAND = Path(at((22.25, 107.10), (21.85, 106.76), (21.62, 106.56), (21.40, 106.42), (21.148, 106.330)), soft=16)
SEA = Path(at((21.45, 108.55), (21.32, 108.02), (21.08, 107.62), (20.86, 107.22), (20.80, 106.98), (20.9362, 106.7805), (21.02, 106.70), (21.04, 106.55), (21.148, 106.330)), soft=12)
SUPPLY = Path(at((21.45, 108.60), (21.33, 108.10), (21.16, 107.72), (21.05, 107.46)), soft=12)
RETREAT = Path(at((21.148, 106.330), (21.04, 106.55), (21.02, 106.70), (20.9362, 106.7805), (20.82, 106.90), (20.70, 107.10)), soft=10)
TO_RIVER = float(np.argmin(np.linalg.norm(RETREAT.at(np.linspace(0, 1, 500)) - BD, axis=1))) / 499 - .03      # tới sông Bạch Đằng thì đoàn thuyền dừng trên bản đồ
VAN_DON = at((21.05, 107.44))[0]
AMBUSH = [Path(np.array([at(p)[0], (at(p)[0] + VAN_DON) / 2 + np.array([2e3, 2e3]), VAN_DON]), 5) for p in ((21.23, 107.30), (20.88, 107.36), (20.92, 107.62))]
VILLAGES = [(20.95, 106.05), (20.83, 106.22), (20.70, 106.10), (20.62, 106.35), (20.78, 106.45), (20.92, 106.35), (20.52, 106.15), (20.48, 106.45), (21.08, 106.10), (20.66, 105.92), (20.88, 105.80), (21.00, 106.22)]

CLEAR = [(p.at(u), r) for p, r in ((LAND, 2.6e4), (SEA, 3e4), (RETREAT, 3e4)) for u in np.linspace(0, 1, 9)] + [(at(p)[0], 2e4) for p in VILLAGES] + [(TL, 3e4)] + [(np.array([e, 9.3e4]), 4.5e4) for e in (-1.9e5, -1.5e5, -1.1e5)]      # mây tránh đường quân, làng, tên đất, và góc trên trái nơi hiện chữ "1287"


def campaign(t):
    c = storyboard.CUES["campaign"]; S, E, T = c["S"], c["E"], c["seconds"]; k = between(t, S["A3"], S["A4"] + 1, 0., .18) * (1 - float(sst(t, S["A5"] - .4, S["A6"]))); aim = at((21.05, 107.0))[0]; q = float(sst(t, S["A6b"], T)); cam = push(NORTH.cam, aim * (1 - q) + BD * q, k * (1 - q) + .55 * q); im, G, L = dream(NORTH, cam, t, CLEAR)
    a = float(sst(t, S["A2"], S["A3"] + .4)); b = float(sst(t, S["A2b"], S["A3"] + .7)); met = S["A3"] + .7; leave = float(sst(t, S["A6"], S["A6"] + 1.4)); cut = S["A4b"] + 1.9; lost = float(sst(t, cut, E["A4"])); hungry = float(sst(t, E["A4"] - .3, E["A5"]))
    first = float(sst(t, .3, E["A1"])); haze(im, G, L, [(LAND.at(0), 7.5e4 * first), (LAND.at(a), 5.5e4 * a), (VK, 6.5e4 * float(sst(t, met - .5, met + .8)))], CRIMSON, .62 * (1 - .55 * hungry) * (1 - .6 * leave), .5)
    after = 1 - .65 * float(sst(t, S["A4"] - .2, S["A4"] + .6)); trace(im, cam, LAND, a, 3.2, after * (1 - .6 * leave)); road(im, cam, LAND, a, RED, t, 3.2, k=after * (1 - .6 * leave), head=a < .99); trace(im, cam, SEA, b, 2.4, .8 * after * (1 - leave)); road(im, cam, SEA, b, RED, t, 2.4, k=.8 * after * (1 - leave), head=False)
    s = float(np.interp(t, [S["A4"], cut], [0., .97])); fight = float(sst(t, S["A4b"] + .5, cut))
    if s > 0: trace(im, cam, SUPPLY, s, 2., .7 * (1 - lost)); road(im, cam, SUPPLY, s, RED, t, 2., k=.7 * (1 - lost), head=False)
    for i, p in enumerate(AMBUSH):
        if fight > 0: road(im, cam, p, float(sst(fight, .1 * i, .8 + .1 * i)) * .95, GOLD, t, 3., k=1 - float(sst(t, S["A5"], S["A5"] + 1.)), flow=0)
    glim = float(sst(t, S["A4"], S["A4"] + 1.)) * (1 - float(sst(t, S["A6"], S["A6"] + 1.)))      # làng nào cũng có đèn; tới câu "giấu hết thóc" thì tắt dần
    for i, p in enumerate(VILLAGES): off = S["A5"] + (E["A5"] - S["A5"]) * i / len(VILLAGES); light(im, cam, at(p)[0], GOLD, .55 * glim * (1 - .92 * float(sst(t, off, off + .35))), 4.5)
    if b > 0 and t < S["A4"] + 1: fleet(im, cam, SEA, b, 5, "yuan", 1.9e4, RED, 1 - float(sst(t, S["A4"], S["A4"] + 1.)))
    if s > 0: fleet(im, cam, SUPPLY, s, 5, "yuan", 1.7e4, RED, 1 - lost, .09, 3.5e3)
    if 0 < fight: fleet(im, cam, AMBUSH[1], fight * .8, 2, "viet", 1.7e4, GOLD, 1 - float(sst(t, S["A5"], S["A5"] + .8)), .2, 2.5e3)
    r = TO_RIVER * float(np.interp(t, [S["A6b"], S["A7"] + .6], [0., 1.]))
    if r > 0: trace(im, cam, RETREAT, r, 3.); road(im, cam, RETREAT, r, RED, t, 3.); fleet(im, cam, RETREAT, r, 5, "yuan", 1.5e4, RED, 1., .07, 2.2e3)
    light(im, cam, VK, RED, float(sst(t, met - .5, met)) * (1 - .8 * leave) + 1.8 * beat(t, met, .5), 9); light(im, cam, VAN_DON, GOLD, 2.4 * beat(t, cut, .7), 12); wait = float(sst(t, S["A7"] + .3, S["A7b"])); light(im, cam, BD, GOLD, wait * (1.4 + .35 * math.sin(3 * t)), 11)
    light(im, cam, TL, GOLD, .9 * first * (1 - float(sst(t, S["A6"], S["A6"] + 1.))), 6)
    show = lambda x, y, d=.5: float(sst(t, x, x + d)) * (1 - float(sst(t, y, y + d)))
    label(im, cam, LAND.at(.16), "quân bộ", show(S["A2"] + .2, S["A4"]), "left", 25); label(im, cam, TL, "Thăng Long", show(.8, S["A6"]), "left", 22); label(im, cam, SEA.at(.26), "quân thủy", show(S["A2b"] + .3, S["A4"]), "right", 25, lift=-30); label(im, cam, VK, "Vạn Kiếp", show(S["A3"] + .7, S["A7"]), "left", 28)
    label(im, cam, SUPPLY.at(.45), "thuyền lương", show(S["A4"] + .3, cut + .2), "up", 25, lift=22); label(im, cam, VAN_DON, "Vân Đồn", show(S["A4b"] + 1.2, S["A6"]), "down", 27, lift=-26); label(im, cam, at((20.72, 106.32))[0], "dân giấu hết thóc", show(S["A5"] + .1, S["A6"] + .2), "down", 24, lift=-14)
    label(im, cam, RETREAT.at(max(r, .02)), "Ô Mã Nhi", show(S["A6b"] + .4, S["A7"] + .2), "up", 25, lift=24); label(im, cam, BD, "sông Bạch Đằng", wait, "right", 30, lift=-22); return im


# ---------------------------------------------------------------- 7. Năm 1294
GATHER = [Path(at(*p), soft=16) for p in ([(33.5, 108.0), (29.0, 107.0), (24.6, 106.6)], [(34.0, 113.5), (29.0, 111.5), (24.4, 108.6)], [(31.0, 119.5), (26.5, 116.0), (22.6, 112.0)])]
DADU = at((39.9, 116.4))[0]


def peace1294(t):
    c = told("peace1294"); die = c.at("vua Nguyên mất"); stop = c.at("họ bãi binh"); dark = float(sst(t, die, die + 1.)); back = float(sst(t, stop - .1, c.T - .3)); cam = push(WORLD.cam, UNDER, between(t, 0, c.T, .34, .42)); im, G, L = scene(WORLD, cam, .58, .60)
    haze(im, G, L, spots(YUAN + SONG) + spots([((35, 110), 8e5), ((40, 114), 8e5), ((47.2, 102.8), 9e5)]), CRIMSON, .72 * (1 - .55 * dark - .25 * back), .5)
    u = float(sst(t, .3, c.at("lần thứ tư") + .3))
    for p in GATHER: dashes(im, cam, p, u * (1 - back), RED, 3., .06, 1 - .3 * dark - .5 * back)
    haze(im, G, L, spots(VIET), AMBER, .55 + .25 * back, .45); light(im, cam, DADU, RED, (1 - dark) * 1.4, 10); light(im, cam, TL, GOLD, 1.2 + .9 * back, 9)
    label(im, cam, DADU, "kinh đô nhà Nguyên", float(sst(t, .4, 1.)) * (1 - .6 * dark), "up", 25); label(im, cam, TL, "Đại Việt", 1., "right", 30, lift=-12); return im
