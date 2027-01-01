"""Bảy bản đồ kể chuyện: thế giới, gia phả, 1258, cớ mượn đường, hè 1285, 1287, 1294.
Hình chạy theo lời: Told.at("Cao Ly") là giây người kể đọc tới chữ ấy, nên câu dài ngắn ra sao hình cũng theo kịp."""
import functools, math, os, re, sys
from mapkit import *
import context as ctx
import arrival
from context import YUAN, dashes, dream, haze
sys.path.insert(0, EP)
import storyboard
CRIMSON, AMBER, JADE = (.07, .05, .46), (.08, .36, .62), (.46, .42, .22)      # màu vùng: giặc, ta, Chiêm Thành
spots = lambda L: [(at(p)[0], r) for p, r in L]


def thread(L, n=4):      # chêm điểm giữa các vùng cho màu liền một dải, khỏi thành chuỗi hạt
    return [((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n), r + (q - r) * i / n) for (a, r), (b, q) in zip(L, L[1:]) for i in range(n)] + [L[-1]]


VIET, CHAM = thread(ctx.VIET), thread(ctx.CHAM)
TL, VK, BD, DBD = (at(p)[0] for p in ((21.035, 105.855), (21.148, 106.330), (20.9362, 106.7805), (21.044, 105.862)))


def setup(north):
    global WORLD, REGION, ARRIVE, NORTH, UNDER, FAR
    WORLD, REGION, ARRIVE, NORTH = Plate("ctx", 306), Plate("ctx", 326), Plate("ctx", 346), north; UNDER = sill(WORLD, TL); FAR = Space(WORLD)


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


def scene(plate, cam, t, clear=(), under=None, edge=0.):      # nền sáng mơ của bản đồ nào cũng như nhau; mây tránh nước ta, Chiêm Thành và những chỗ kể thêm. under: tấm lót khi máy đang bay giữa hai tấm
    bed = Over(plate, under, edge) if under else plate
    if plate is NORTH: return dream(bed, cam, t, CLEAR + list(clear))
    if plate in (REGION, ARRIVE) or (isinstance(plate, Over) and plate.top is REGION): return dream(bed, cam, t, REGION_CLEAR + list(clear))
    return dream(bed, cam, t, ctx.WORLD_CLEAR + list(clear))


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


def river_glow(t):
    c = told("world"); return float(sst(t, c.at("Bạch Đằng") - .1, c.at("Bạch Đằng") + .5)), 1 - .75 * float(sst(t, c.at("trị vì"), c.at("trị vì") + .8))


def beacon(im, cam, t): k, then = river_glow(t); light(im, cam, BD, GOLD, k * then * (1 + .15 * math.sin(2.4 * t)), 8); label(im, cam, BD, "sông Bạch Đằng", k * float(sst(then, .3, 1)), "right", 27)


def arrive(done, t):
    """Khung cuối của bản đồ thế giới; done() vẽ bản đồ đã chấm màu, chỉ gọi khi cần. Đoạn đầu là hình 3D của cú `earth` đi tiếp, rồi tan ra thành bản đồ. Chưa dựng cú ấy thì bản đồ hiện ngay."""
    c = told("world"); melt = c.at("phải lùi"); k = float(sst(t, melt, melt + 2.4))
    if k >= 1: return done()
    f = arrival.frame_at(t); cam = arrival.orbit(f); im = arrival.picture(f, cam)
    if im is None: return done()
    beacon(im, cam, t); return (np.clip(im if k <= 0 else im * (1 - k) + done().astype("f4") / 255 * k, 0, 1) * 255 + .5).astype("u1")


def world_map(t):
    c = told("world"); north = c.at("Ở phương Bắc"); fly = between(t, north - 1.9, north + 1.7, 0., 1.); w = float(sst(fly, .30, .85)); out = 0.      # fly: máy bay một mạch từ nước ta lên cao nhìn cả châu Á
    near = c.at("Họ đòi vua"); k = between(t, north - 1.9, north + 2.6, .50, .08) + between(t, near - .4, c.S(6) + 1.2, 0., .44); cam = glide(arrival.orbit(arrival.frame_at(t)), push(WORLD.cam, UNDER, k), fly, TL); space = Over(WORLD, Over(ARRIVE, FAR, .05), .03, .03) if fly < 1 else None
    if w < 1:      # trước hết là nước ta: máy từ quỹ đạo rơi tiếp vào khúc sông, rồi Đại Việt
        im, G, L = scene(ARRIVE, cam, t, (), space, .06); gone = 1 - float(sst(t, north - 1.1, north - .5)); dv = float(sst(t, c.at("Đại Việt"), c.at("Đại Việt") + 1.2)); river_, then = river_glow(t)
        if dv > 0: haze(im, G, L, spots(VIET), AMBER, .70 * dv, .45)
        beacon(im, cam, t); k = float(sst(t, c.at("Thăng Long") - .1, c.at("Thăng Long") + .5)); light(im, cam, TL, GOLD, k * 1.2, 7); label(im, cam, TL, "Thăng Long", k * gone, "left", 25); tag(im, cam, TL, "nay là Hà Nội", gone * float(sst(t, c.at("nay là"), c.at("nay là") + .5)), -19, 25, 18, anchor="rm", weight="segoeui")
        label(im, cam, at((19.0, 105.1))[0], "Đại Việt", dv * gone, "left", 32); out = im * (1 - w)
    if w > 0:
        go = lambda a, b, tail=.5: float(sst(t, c.at(a), max(c.at(b) + tail, c.at(a) + 1.)))
        u = dict(dong_au=go("Phía tây", "Đông Âu"), cao_ly=go("Phía đông", "Cao Ly"), dai_ly=go("Rồi họ chiếm", "Đại Lý", .8), tong=0); calm = float(sst(t, near - .2, near + .8)); named = float(sst(t, north + .1, north + .8)); im = ctx.world(space or WORLD, t, u, named, named, cam)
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
    c = told("war1258"); a, b = c.at("Chúng từ"), c.at("vào được"); back = c.at("quân ta đánh bật"); fly = between(t, b - 1.2, b + 1.2, 0., 1.); w = float(sst(fly, .12, .70)); cam = glide(push(REGION.cam, at((22.4, 104.6))[0], between(t, 0, b + .9, .18, .46)), push(NORTH.cam, TL, between(t, b - 1.2, c.T, .10, .50)), fly, TL); wide = Over(REGION, Over(WORLD, FAR, .03), .05) if 0 < fly < 1 else None; out = 0.
    if w < 1:
        im, G, L = scene(wide or REGION, cam, t, [(UP_1258.at(u), 1.8e5) for u in np.linspace(0, 1, 7)] + spots([((22.8, 107.0), 2e5)])); come = float(sst(t, c.at("quân Mông Cổ") - .2, c.at("quân Mông Cổ") + 1.4)); haze(im, G, L, spots(VIET), AMBER, .42, .4)
        if come > 0: haze(im, G, L, spots([((25.6, 100.6), 4.4e5 * come), ((24.4, 102.0), 3.4e5 * come)]), CRIMSON, .75, .5)
        for i, p in enumerate(WATCH): light(im, cam, at(p)[0], GOLD, float(sst(t, c.at("Trần Hưng Đạo") + .12 * i, c.at("Trần Hưng Đạo") + .5 + .12 * i)) * (1 - .5 * float(sst(t, a, a + 1))), 7)
        u = float(np.interp(t, [a, b + .1], [0., .97]));
        if u > 0: road(im, cam, UP_1258, u, RED, t, 3.2)
        light(im, cam, TL, GOLD, 1.2, 7); label(im, cam, TL, "Thăng Long", 1 - float(sst(t, b - 1.3, b - .8)), "right", 25); label(im, cam, at((24.4, 101.0))[0], "quân Mông Cổ ở Vân Nam", come * float(sst(t, 4.3, 4.9)), "up", 25)
        hold = float(sst(t, c.at("Trần Hưng Đạo"), c.at("Trần Hưng Đạo") + .6)) * (1 - float(sst(t, a + .6, a + 1.2))); label(im, cam, at(WATCH[3])[0], "Trần Hưng Đạo giữ biên giới", hold, "right", 24)
        label(im, cam, at((21.9, 104.6))[0], "sông Hồng", float(sst(t, c.at("sông Hồng"), c.at("sông Hồng") + .5)), "left", 23, lift=-22); out = im * (1 - w)
    if w > 0:
        im, G, L = scene(NORTH, cam, t, (), wide, .25 * math.sqrt(1 - fly)); hit = c.at("ngay ở bến"); inn = float(sst(t, b - .2, b + .9)); win = float(sst(t, back, hit + .4)); out_ = float(sst(t, hit + .3, c.T - .2))
        haze(im, G, L, [(TL, 4.6e4 * inn)], CRIMSON, .85 * (1 - win), .5)
        if win > 0: haze(im, G, L, [(TL, 6.5e4)], AMBER, .7 * win, .45)
        if out_ < 1: road(im, cam, NEAR_1258, 1 - .85 * out_, RED, t, 3.2, k=1 - .75 * out_, head=out_ == 0)
        for i, p in enumerate(((20.72, 106.02), (20.86, 106.25), (21.0, 106.32))): road(im, cam, Path(np.array([at(p)[0], (at(p)[0] + DBD) / 2 + np.array([4e3, -3e3]), DBD]), 5), float(sst(t, back + .15 * i, hit + .1 + .1 * i)) * .96, GOLD, t, 3.2, k=1 - .4 * out_, flow=0)
        light(im, cam, TL, RED * (1 - win) + GOLD * win, 1.2 + 2. * beat(t, hit + .1, .5), 9); label(im, cam, TL, "Thăng Long", float(sst(t, b - .2, b + .4)), "left", 28); k = float(sst(t, hit, hit + .5)); label(im, cam, DBD, "bến Đông Bộ Đầu", k, "right", 27, lift=30); out = out + im * w
    return out


# ---------------------------------------------------------------- 4. Cớ mượn đường
SONG = [((31.0, 119.0), 5.5e5), ((28.5, 116.5), 5.5e5), ((25.5, 117.0), 4.5e5), ((24.0, 113.3), 4e5), ((27.5, 111.5), 4.5e5)]


def pretext_map(t):
    c = told("pretext"); fall = float(sst(t, c.at("diệt xong"), c.E(0) + .4)); ask = c.at("Rồi họ hỏi"); lie = c.at("Mượn đường chỉ"); cam = push(REGION.cam, at((20.0, 107.6))[0], between(t, 0, ask, .20, .27) - between(t, ask - .6, ask + 1.4, 0., .09)); im, G, L = scene(REGION, cam, t, spots([((24.4, 104.6), 1.6e5), ((23.8, 107.4), 2e5), ((25.4, 110.0), 2.4e5), ((25.0, 116.5), 2e5)]))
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
    c = told("summer1285"); cut = c.S(1); fly = between(t, cut - 1.1, cut + 1.3, 0., 1.); w = float(sst(fly, .30, .88)); cam = glide(push(NORTH.cam, TL, between(t, 0, cut + .7, .02, .20)), push(REGION.cam, at((20.3, 105.9))[0], between(t, cut - 1.1, c.T, .46, .34)), fly, TL); wide = Over(REGION, Over(WORLD, FAR, .03), .05) if 0 < fly < 1 else None; up, home = c.at("Quân ta phản công"), c.at("lấy lại"); out = 0.
    if w < 1:
        im, G, L = scene(NORTH, cam, t, (), wide, .25 * math.sqrt(fly)); win = float(sst(t, home, c.E(0) + .2)); tired = 1 - .45 * float(sst(t, c.at("mỏi mệt"), c.at("mỏi mệt") + 1.)); hold = float(sst(t, 0, .6))
        haze(im, G, L, [(TL, 7e4), (VK, 6e4), (at((20.72, 106.0))[0], 5.5e4)], CRIMSON, .85 * hold * tired * (1 - win), .5)
        if win > 0: haze(im, G, L, [(TL, 7.5e4 * win), (at((20.6, 106.1))[0], 7e4)], AMBER, .7 * win, .45); road(im, cam, HOME, float(sst(t, home + .4, c.S(1) + .7)), RED, t, 2.8, k=.8)
        for i, p in enumerate(RISE): road(im, cam, p, float(sst(t, up + .15 * i, home + .3 + .1 * i)) * .96, GOLD, t, 3.4, k=1 - .35 * win)
        light(im, cam, TL, RED * (1 - win) + GOLD * win, 1.2 + 2. * beat(t, home + .5, .5), 9); label(im, cam, TL, "Thăng Long", hold * (1 - float(sst(t, cut - 1., cut - .4))), "left", 28); label(im, cam, at((20.55, 106.42))[0], "quân ta", float(sst(t, up + .2, up + .7)) * (1 - float(sst(t, cut - 1., cut - .4))), "right", 25); out = im * (1 - w)
    if w > 0:
        im, G, L = scene(wide or REGION, cam, t); haze(im, G, L, spots(VIET), AMBER, .62, .45); light(im, cam, TL, GOLD, 1.2, 7); label(im, cam, TL, "Thăng Long", float(sst(t, cut + .3, cut + .9)), "left", 23)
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

REGION_CLEAR = [(p, max(2.3 * r, 2.6e5)) for p, r in VIET + CHAM] + spots([((17.0, 106.9), 2.6e5), ((9.8, 105.6), 2.6e5), ((19.0, 103.0), 1.5e5), ((14.9, 111.0), 1.5e5)])      # trọn dáng chữ S luôn thấy rõ
CLEAR = [(p.at(u), r) for p, r in ((LAND, 2.6e4), (SEA, 3e4), (RETREAT, 3e4), *((p, 2.2e4) for p in RISE)) for u in np.linspace(0, 1, 9)] + [(at(p)[0], 2e4) for p in VILLAGES] + [(TL, 3e4)]      # mây tránh đường quân, làng và tên đất


def campaign(t):
    c = storyboard.CUES["campaign"]; S, E, T = c["S"], c["E"], c["seconds"]; k = between(t, S["A3"], S["A4"] + 1, 0., .18) * (1 - float(sst(t, S["A5"] - .4, S["A6"]))); aim = at((21.05, 107.0))[0]; q = float(sst(t, S["A6b"], T)); cam = push(NORTH.cam, aim * (1 - q) + BD * q, k * (1 - q) + .55 * q); im, G, L = scene(NORTH, cam, t)
    a = float(sst(t, S["A2"], S["A3"] + .4)); b = float(sst(t, S["A2b"], S["A3"] + .7)); met = S["A3"] + .7; leave = float(sst(t, S["A6"], S["A6"] + 1.4)); cut = S["A4b"] + 1.9; lost = float(sst(t, cut, E["A4"])); hungry = float(sst(t, E["A4"] - .3, E["A5"]))
    first = float(sst(t, .3, E["A1"])); haze(im, G, L, [(LAND.at(0), 7.5e4 * first), (LAND.at(a), 5.5e4 * a), (VK, 6.5e4 * float(sst(t, met - .5, met + .8)))], CRIMSON, .62 * (1 - .55 * hungry) * (1 - .6 * leave), .5)
    after = 1 - .65 * float(sst(t, S["A4"] - .2, S["A4"] + .6)); road(im, cam, LAND, a, RED, t, 3.2, k=after * (1 - .6 * leave), head=a < .99); road(im, cam, SEA, b, RED, t, 2.4, k=.8 * after * (1 - leave), head=False)
    s = float(np.interp(t, [S["A4"], cut], [0., .97])); fight = float(sst(t, S["A4b"] + .5, cut))
    if s > 0: road(im, cam, SUPPLY, s, RED, t, 2., k=.7 * (1 - lost), head=False)
    for i, p in enumerate(AMBUSH):
        if fight > 0: road(im, cam, p, float(sst(fight, .1 * i, .8 + .1 * i)) * .95, GOLD, t, 3., k=1 - float(sst(t, S["A5"], S["A5"] + 1.)), flow=0)
    glim = float(sst(t, S["A4"], S["A4"] + 1.)) * (1 - float(sst(t, S["A6"], S["A6"] + 1.)))      # làng nào cũng có đèn; tới câu "giấu hết thóc" thì tắt dần
    for i, p in enumerate(VILLAGES): off = S["A5"] + (E["A5"] - S["A5"]) * i / len(VILLAGES); light(im, cam, at(p)[0], GOLD, .55 * glim * (1 - .92 * float(sst(t, off, off + .35))), 4.5)
    if b > 0 and t < S["A4"] + 1: fleet(im, cam, SEA, b, 5, "yuan", 1.9e4, RED, 1 - float(sst(t, S["A4"], S["A4"] + 1.)))
    if s > 0: fleet(im, cam, SUPPLY, s, 5, "yuan", 1.7e4, RED, 1 - lost, .09, 3.5e3)
    if 0 < fight: fleet(im, cam, AMBUSH[1], fight * .8, 2, "viet", 1.7e4, GOLD, 1 - float(sst(t, S["A5"], S["A5"] + .8)), .2, 2.5e3)
    r = TO_RIVER * float(np.interp(t, [S["A6b"], S["A7"] + .6], [0., 1.]))
    if r > 0: road(im, cam, RETREAT, r, RED, t, 3.); fleet(im, cam, RETREAT, r, 5, "yuan", 1.5e4, RED, 1., .07, 2.2e3)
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
    c = told("peace1294"); die = c.at("vua Nguyên mất"); stop = c.at("họ bãi binh"); dark = float(sst(t, die, die + 1.)); back = float(sst(t, stop - .1, c.T - .3)); cam = push(WORLD.cam, UNDER, between(t, 0, c.T, .34, .42)); im, G, L = scene(WORLD, cam, t, [(p.at(u), 5e5) for p in GATHER for u in (0., .5, 1.)] + [(DADU, 6e5)])
    haze(im, G, L, spots(YUAN + SONG) + spots([((35, 110), 8e5), ((40, 114), 8e5), ((47.2, 102.8), 9e5)]), CRIMSON, .72 * (1 - .55 * dark - .25 * back), .5)
    u = float(sst(t, .3, c.at("lần thứ tư") + .3))
    for p in GATHER: dashes(im, cam, p, u * (1 - back), RED, 3., .06, 1 - .3 * dark - .5 * back)
    haze(im, G, L, spots(VIET), AMBER, .55 + .25 * back, .45); light(im, cam, DADU, RED, (1 - dark) * 1.4, 10); light(im, cam, TL, GOLD, 1.2 + .9 * back, 9)
    label(im, cam, DADU, "kinh đô nhà Nguyên", float(sst(t, .4, 1.)) * (1 - .6 * dark), "up", 25); label(im, cam, TL, "Đại Việt", 1., "right", 30, lift=-12); return im
