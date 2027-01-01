"""Các cảnh bản đồ. Hình đi theo lời: S[k], E[k] là giây bắt đầu, kết thúc của từng câu, tính từ đầu cảnh.
    python mapfilm.py all                                             mọi bản đồ, vào render/frames/map-<cảnh>; chỉ vẽ lại cái đã đổi lời, đổi giờ hay đổi mã
    python mapfilm.py <cảnh> <thư mục ra> [bước khung] [t1,t2,...]    vài khung để xem thử"""
import hashlib
import json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from mapkit import *
FPS = 24
sys.path.insert(0, EP)
import storyboard
CUES = storyboard.CUES      # {cảnh: {seconds, S, E}}, đã giãn theo tiếng thật
E_ = np.array([0, 0, -RE])
rnd = np.random.default_rng(1288)

# ---------------------------------------------------------------- khúc sông (met: đông, bắc)
K = lambda *q: np.array(q, "f8") * 1000.
MAIN = K((-9, 7.4), (-6, 6.75), (-4, 6.95), (-2.6, 6.2), (-1.7, 5.2), (-1.2, 4), (-1.12, 2.4), (-1.08, 1), (-1.05, -.6), (-1.0, -2.2), (-1.35, -3.3), (-1.9, -4.3), (-2.7, -5.5), (-2.8, -6.5), (-2.4, -8.2), (-1.7, -10.5))
FLEET = K((-4, 6.95), (-2.6, 6.2), (-1.7, 5.2), (-1.2, 4), (-1.12, 2.4), (-1.08, 1.2), (-.95, .45), (-.55, -.02), (0, -.24), (.7, -.33), (1.6, -.27), (2.3, -.36))
LURE = K((1.5, -.27), (.6, -.33), (-.1, -.25), (-.7, .1), (-1.0, .8), (-1.08, 1.7), (-1.1, 2.3))
STAKES = {"Yên Giang": (K((.06, .16), (-.02, -.72)), 13), "Đồng Vạn Muối": (K((.16, -1.72), (-.34, -2.2)), 9), "Đồng Má Ngựa": (K((-.52, -2.82), (-.60, -3.42)), 8)}
HIDE = K((-1.98, 2.7), (-2.35, 1.55), (-2.0, .1), (-1.95, -1.1), (-.1, 1.75), (.55, .62), (.75, -1.05), (.25, -1.4))      # chỗ nấp: hai bên bờ, chỉ là minh họa
HIT = K((-1.05, 2.1), (-1.0, 1.35), (-1.0, .3), (-.75, -.35), (-.75, 1.0), (-.1, .0), (.25, -.45), (-.2, -.5))


@functools.lru_cache(2)
def tide_field(key):
    cam = CAMS[key]; return None


def tide(im, G, level):
    """Con nước: level 0 = cạn, các nhánh chỉ còn bùn; 1 = lớn, nước xanh đầy tới mép rừng."""
    x, y = local(G); x, y = x.astype("f4"), y.astype("f4"); d = np.hypot(x, y); E, sd = land.fields(x, y); _, s = land.flat(x, y, sd, d); near = 1 - sst(d, 15000, 19000)
    edge = 170 - 215 * level; w = sst(s, edge - 26, edge + 26) * near; deep = sst(s, edge, edge + 330)[..., None]
    water = np.array([.44, .285, .165], "f4") * (1 - deep) + np.array([.36, .215, .125], "f4") * deep; rim = np.exp(-((s - edge) / 34) ** 2) * near
    dry = ((1 - sst(s, -110, -45)) * near * .8)[..., None]; soft = cv2.GaussianBlur(im, (0, 0), 3.2); im = im * (1 - dry) + soft * dry
    im = im * (1 - w[..., None] * .92) + water * w[..., None] * .92 + rim[..., None] * np.array([.42, .34, .20], "f4") * .55; return im.astype("f4")


def stake_row(im, cam, seg, n, drive, level, k=1., seed=0, later=None):
    """Hàng cọc: drive 0..1 = lần lượt đóng xuống; level = mực nước che dần từ chân lên đầu cọc."""
    r = np.random.default_rng(seed); a, b = seg; d = (b - a) / np.linalg.norm(b - a); nrm = np.array([-d[1], d[0]]); L = []
    for row in range(2):
        for i in range(n): L.append((a + (b - a) * ((i + .5 * row) / (n - .5)) + nrm * (row - .5) * 150 + r.normal(size=2) * 14, r.integers(0, 4), i / n * .75 + r.uniform(0, .1)))
    L.sort(key=lambda q: -cam.project(on_sphere(*q[0]))[2])
    for p, kind, when in L:
        u = float(sst(drive, when, when + .22))
        if u <= 0: continue
        x, y, z = cam.project(on_sphere(*p)); size = cam.k * W * 620 / (z * 1e4); sp = sprite(f"stake{kind}_000"); hidden = np.clip(level, 0, 1); q = sp
        if hidden > .02:      # nước ngập tới đâu thì phần ấy chìm: chỉ còn thấy mờ dưới nước
            n0 = sp.shape[0]; top, foot = .20 * n0, .70 * n0; line = foot - (foot - top + .06 * n0) * hidden; m = 1 / (1 + np.exp((np.arange(n0) - line) / 2.5)); m = (.20 + .80 * m)[:, None, None].astype("f4"); q = sp * m
        flash = max(0., 1 - abs(drive - when - .22) / .10); put = lambda im, q=q, b=1.35 + 1.2 * flash, x=float(x), y=float(y) - (1 - u) * size * .55, size=size, u=u: paste(im, q * b, x, y, size, k * u, foot=.70)
        later.append((float(z), put)) if later is not None else put(im)
    return im


def fleet_state(t, go, stop, wreck, n=11):
    """Đoàn thuyền: go(t) = đầu đoàn đi được bao nhiêu phần đường; chiếc sau nối chiếc trước."""
    path = Path(FLEET); r = np.random.default_rng(7); out = []
    for i in range(n):
        rank, side = i // 2, (i % 2) * 2 - 1; u = np.clip(go - rank * 420 / path.m - (i % 2) * 150 / path.m, 0, 1); p, d = path.at(u), path.way(u); nrm = np.array([-d[1], d[0]]); amp = 165 if u < .8 else 120; p = p + nrm * side * amp * (.75 + .3 * r.random()) + r.normal(size=2) * 28
        turn = r.uniform(-28, 28) * wreck; c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); d = np.array([c * d[0] - s * d[1], s * d[0] + c * d[1]]); out.append((p, d, float(np.clip(go * path.m - rank * 420, 0, 400) / 400)))
    return out


def cam_river(u):      # máy đẩy vào từ cả khúc sông tới cửa sông Chanh
    u = float(u); T = np.array([-1.0, -.6]) * (1 - u) + np.array([-.62, -.05]) * u; return look(T, -32 + 5 * u, 47 - 3 * u, 16.2 * (9.4 / 16.2) ** u)


def finish(im, cam, G=None): return np.clip(im, 0, 1.6)


def section(im, level, k, enter, stuck):
    """Hình cắt ngang ở góc phải: cọc, mực nước, và con tàu nổi trên nước rồi hạ xuống đầu cọc."""
    if k <= .01: return
    x0, x1, y0, y1 = W - 232, W - 34, 66, 232; bed, tip = y1 - 14, y1 - 82; yl = bed - 12 - (bed - 12 - (y0 + 34)) * level; box = np.zeros((H, W), "f4"); box[y0:y1, x0:x1] = 1; box = cv2.GaussianBlur(box, (0, 0), 1.2)[..., None]
    im[:] = im * (1 - .58 * box * k); wa = np.zeros((H, W), "f4"); yi = int(yl); wa[yi + 1:y1, x0:x1] = 1; wa[yi, x0:x1] = 1 - (yl - yi); wa = wa[..., None]
    for i in range(6): paste(im, sprite(f"stake{i % 4}_000") * 1.45, x0 + 22 + i * 31, bed + 3, 142, k, foot=.70)
    e = float(enter); sx = x0 - 30 + (x0 + 104 - x0 + 30) * e; sy = min(yl + 3, tip + 6); tilt = 9 * float(stuck)
    if e > 0:
        sp = sprite("yuan_090"); n = sp.shape[0]; M = cv2.getRotationMatrix2D((n / 2, n * .66), -tilt, 1.); q = cv2.warpAffine(sp, M, (n, n)) * TINT["yuan"].tolist()[0:0] if False else cv2.warpAffine(sp, M, (n, n)); q = q.copy(); q[..., :3] *= TINT["yuan"] * 1.15; clip = im[:, :x0 - 1].copy(); paste(im, q, sx, sy, 132, k * float(sst(e, 0, .25)), foot=.69); im[:, :x0 - 1] = clip
    im[:] = im * (1 - wa * .40 * k) + np.array([.62, .40, .20], "f4") * wa * .40 * k; yb = y1 - 14; mud = np.zeros((H, W), "f4"); mud[yb:y1, x0:x1] = 1; mud = mud[..., None]; im[:] = im * (1 - mud * .9 * k) + np.array([.10, .17, .26], "f4") * mud * .9 * k
    ln = np.zeros((H, W), "u1"); cv2.line(ln, (x0, round(yl * 16) // 16), (x1 - 1, round(yl * 16) // 16), 255, 2, cv2.LINE_AA); im += ln[..., None].astype("f4") / 255 * np.array([.9, .8, .6], "f4") * k
    say = "nước lớn: thuyền lướt qua" if level > .5 else "nước rút: cọc giữ thuyền" if stuck > 0 or enter > 0 else "nước cạn: cọc trơ ra"; text(im, (x0 + x1) / 2, y1 + 19, say, 19, k * abs(2 * level - 1) ** .5, anchor="mm")


def plan(t):
    """Bản đồ B: kế đánh. Nước cạn -> đường giặc -> cọc -> phục binh -> nước lớn, nhử -> nước rút, đổ ra."""
    c = CUES["plan"]; S, E, T = c["S"], c["E"], c["seconds"]; q = float(np.interp(t, [0, S["B3"], E["B4"], S["B5"] + 1.2, E["B5"], T], [0, .16, .34, .52, .93, 1.])); cam = cam_river(q)
    im, G, _ = dream(RIVER, cam, t, clouds=False); hi = sst(t, S["B5"] + .1, S["B5"] + 1.3) * (1 - sst(t, S["B6"] - .05, S["B6"] + 1.35)); im = tide(im, G, hi)
    main = Path(MAIN); way = float(sst(t, S["B2"] + .1, E["B2"] - .1)); dim = 1 - .72 * sst(t, S["B3"] - .2, S["B3"] + .6); gone = 1 - sst(t, S["B5"] - .2, S["B5"] + .5); road(im, cam, main, way, RED, t, 3.0, k=dim * gone * .9)
    later = []
    for i, (name, (seg, n)) in enumerate(STAKES.items()):
        a = S["B3"] + .25 + i * .5; im = stake_row(im, cam, seg, n, sst(t, a, a + 1.7) * 1.0, hi, seed=i, later=later)
        k = sst(t, a + .5, a + 1.0) * (1 - sst(t, S["B5"] + .1, S["B5"] + .7)); label(im, cam, seg.mean(0) + np.array([420, -120]), f"bãi cọc {name}", k, size=20)
    show = sst(t, S["B4"], S["B4"] + .7); calm = 1 - .72 * sst(t, E["B4"] + .1, E["B4"] + .9); rush = float(sst(t, S["B6b"] - .1, E["B6"] - .1)); boats = []
    for i, (h, g) in enumerate(zip(HIDE, HIT)):
        kk = float(sst(t, S["B4"] + i * .09, S["B4"] + i * .09 + .5)); light(im, cam, h, GOLD, kk * (calm + rush) * (.62 + .1 * math.sin(t * 2.2 + i * 1.7)) * (1 - .6 * rush), 6.5)
    if rush > 0:
        for h, g in zip(HIDE, HIT): m = (h + g) / 2 + np.array([-(g - h)[1], (g - h)[0]]) * .12; road(im, cam, Path(np.array([h, m, g]), 3), rush, GOLD, t, 3.4, lo=max(0., rush - .8), k=.95, flow=0)
    out = float(np.interp(t, [S["B5"] + 1.0, S["B5"] + 2.5], [0, 1])); back = float(sst(t, S["B5"] + 2.75, E["B5"] + .15)); lure = Path(LURE)
    if out > 0:
        for j in range(3):
            if back <= 0: u = np.clip(sst(out, 0, 1) * 1.0 - j * .10, 0, 1); d = lure.way(u)
            else: u = np.clip(1 - back * 1.02 - (2 - j) * .02 + .0, 0, 1) * (1 - j * .05); d = -lure.way(u)
            nr = np.array([-d[1], d[0]]); boats.append(("viet", lure.at(u) + nr * (j - 1) * 135, d, "small", float(sst(out, .02 + j * .05, .2 + j * .05)) * (1 - .65 * float(sst(t, S["B6"] + .3, S["B6"] + 1.1))), GOLD))
    go = float(np.interp(t, [S["B5"] + 1.3, S["B5"] + 2.7, E["B5"], S["B6"] + .7], [.02, .42, .80, .885])) if t < S["B6"] + .7 else .885; seen = float(sst(t, S["B5"] + 1.2, S["B5"] + 1.9)); wreck = float(sst(t, S["B6"] + .6, S["B6"] + 1.5))
    if seen > 0: boats += [("yuan", p, d, "big", seen * a, RED) for p, d, a in fleet_state(t, go, None, wreck)]
    def px(kind, p): z = cam.project(on_sphere(*p))[2]; return cam.k * W * {"big": 700, "small": 560}[kind] / (z * 1e4)
    ships(im, cam, [(k, p, d, px(s, p), a, h) for k, p, d, s, a, h in boats], later)
    if rush > 0: ships(im, cam, [("viet", h + (g - h) * .86 * rush, (g - h) / np.linalg.norm(g - h), px("small", h), float(sst(rush, .02, .2)), GOLD) for h, g in zip(HIDE, HIT)])
    label(im, cam, K((-1.35, 3.3))[0], "sông Bạch Đằng", sst(t, .4, 1.1) * (1 - sst(t, S["B4"] - .3, S["B4"] + .3)), "left", 27); label(im, cam, K((-2.25, -4.7))[0], "ra biển", sst(t, E["B2"] - .6, E["B2"]) * (1 - sst(t, S["B3"] + .2, S["B3"] + .8)), "left", 23)
    label(im, cam, K((-2.6, 6.2))[0], "giặc rút về", sst(t, S["B2"] + .1, S["B2"] + .6) * (1 - sst(t, S["B3"] + .2, S["B3"] + .8)), "right", 23)
    label(im, cam, K((-2.35, .75))[0], "quân ta nấp", sst(t, S["B4"] + .5, S["B4"] + 1.0) * (1 - sst(t, S["B5"] + .2, S["B5"] + .8)), "left", 23); label(im, cam, K((.95, .95))[0], "quân ta nấp", sst(t, S["B4"] + .8, S["B4"] + 1.3) * (1 - sst(t, S["B5"] + .2, S["B5"] + .8)), "right", 23)
    section(im, hi, sst(t, S["B5"] - .1, S["B5"] + .5), sst(t, S["B5b"] + .6, E["B5"] - .1), wreck); note(im, "Bờ sông vẽ theo bản đồ ngày nay. Tàu, cọc phóng to. Chỗ nấp là minh họa.", sst(t, .5, 1.) * (1 - sst(t, 5.2, 5.8))); return finish(im, cam)


def gauge(im, level, k):      # thước nước ở góc phải: vạch nước lên xuống bên một cây cọc
    if k <= .01: return
    x, y0, y1 = W - 92, 96, 236; m = np.zeros((H, W), "f4"); yl = y1 - 8 - (y1 - y0 - 6) * level; b = np.zeros((H, W), "u1"); cv2.rectangle(b, (x - 34, int(yl)), (x + 34, y1), 255, -1, cv2.LINE_AA); b = b.astype("f4") / 255
    im[:] = im * (1 - b[..., None] * .62 * k) + np.array([.62, .42, .22], "f4") * b[..., None] * .62 * k; ln = np.zeros((H, W), "u1"); cv2.line(ln, (x - 34, int(yl)), (x + 34, int(yl)), 255, 2, cv2.LINE_AA); im += ln[..., None].astype("f4") / 255 * .8 * k
    for dx in (-14, 14): paste(im, sprite("stake1_000") * 1.35, x + dx, y1 - 6, 168, k, foot=.70)
    text(im, x, y1 + 18, "nước lớn" if level > .5 else "nước rút", 18, k * abs(2 * level - 1) ** .5, anchor="mm")


def note(im, s, k): text(im, W - 26, H - 18, s, 16, k * .85, anchor="rm", weight="segoeui")


# ---------------------------------------------------------------- miền Bắc, 1285
TL, VK, TT = at((21.035, 105.855))[0], at((21.148, 106.330))[0], at((20.45, 106.20))[0]
NORTH_E = np.vstack([at((22.10, 107.05), (21.85, 106.76), (21.62, 106.56), (21.40, 106.42), (21.148, 106.330))]); NORTH_W = np.vstack([at((22.25, 106.45), (21.92, 106.70), (21.60, 106.50), (21.36, 106.20), (21.18, 106.15), (21.148, 106.330))])
TO_CAPITAL = np.vstack([at((21.148, 106.330), (21.10, 106.18), (21.07, 106.02), (21.035, 105.855))]); DOWN = np.vstack([at((21.035, 105.855), (20.85, 105.93), (20.66, 106.03), (20.53, 106.14))])
SMALL = at((20.45, 106.20), (20.50, 106.42), (20.47, 106.64), (20.56, 106.90), (20.70, 107.20), (20.84, 107.50), (21.00, 107.67), (21.15, 107.62), (21.25, 107.42))      # tới sông Tam Trĩ (Ba Chẽ)
ROYAL = at((20.45, 106.20), (20.47, 106.40), (20.38, 106.66), (20.42, 107.08), (20.62, 107.62), (20.95, 108.00), (21.24, 108.12), (21.42, 107.99))      # tới Ngọc Sơn, gần Móng Cái


def cam_north(t, c):      # một cú liền: kinh thành -> chỗ hai vua dừng -> theo hai chiếc thuyền ra biển
    S, E, T = c["S"], c["E"], c["seconds"]; a = float(sst(t, S["C3"] - .6, S["C4"] + .4)); b = float(sst(t, S["C5"] - .5, S["C5b"] + 1.6)); s = t / T
    P = np.array([[4., 14.], [-4., -4.], [30., -6.]]); w = [(1 - a) * (1 - b), a * (1 - b), b]; tgt = sum(k * q for k, q in zip(w, P)); dist = sum(k * q for k, q in zip(w, (262., 226., 215.))) - 8 * s; return look(tgt, -9 * w[0] - 9 * w[1] - 6 * w[2], 50, dist)


def flood(im, G, L, k, centers):      # vùng giặc chiếm: màu đỏ lan ra
    x, y = local(G); m = np.zeros(x.shape, "f4")
    for (p, r) in centers:
        if r > 1: m = np.maximum(m, 1 - sst(np.hypot(x - p[0], y - p[1]), r * .25, r))
    m = (m * L * k)[..., None]; im[:] = im * (1 - .55 * m) + np.array([.10, .06, .42], "f4") * m; return im


def flight(t):
    """Bản đồ C, đầu năm 1285: mất kinh thành, thuyền nhỏ chở hai vua, thuyền rồng đi hướng khác."""
    c = CUES["flight"]; S, E, T = c["S"], c["E"], c["seconds"]; cam = cam_north(t, c); im, G, L = dream(NORTH, cam, t, hm.CLEAR + [(Path(q).at(u), 2.6e4) for q in (SMALL, ROYAL, DOWN) for u in np.linspace(0, 1, 7)])
    r1 = float(sst(t, S["C2"] + .4, S["C2b"] - .1)); r2 = float(sst(t, S["C2b"] - .4, E["C2b"] - .7)); r3 = float(sst(t, S["C3"] - .1, S["C3"] + 1.5)); fall = float(sst(t, E["C2"] - .5, E["C2"] + .5)); leave = float(sst(t, S["C5"], S["C5"] + .5)); calm = 1 - .55 * float(sst(t, S["C5"] - .6, S["C5"] + .4))
    flood(im, G, L, .85 * calm, [(NORTH_E[0] * (1 - r1) + VK * r1, 6e4 * r1), (VK * (1 - r2) + TL * r2, 6.5e4 * r2), (TL * (1 - r3) + DOWN[-1] * r3, 6.2e4 * r3)])
    road(im, cam, Path(NORTH_E), r1, RED, t, 3.0, k=calm, head=r1 < .99); road(im, cam, Path(NORTH_W), r1, RED, t, 2.4, k=calm, head=r1 < .99); road(im, cam, Path(TO_CAPITAL), r2, RED, t, 3.2, k=calm, head=r2 < .99); road(im, cam, Path(DOWN), r3 * .90, RED, t, 3.0, k=calm)
    light(im, cam, TL, GOLD * (1 - fall) + RED * fall, sst(t, .1, .7) * (1 + 1.2 * math.exp(-((t - E["C2"]) / .35) ** 2)) * calm, 7)
    ask = float(sst(t, S["C3b"] - .2, S["C3b"] + .6)); oath = math.exp(-max(0., t - S["C4"] - .7) / 1.4) * float(sst(t, S["C4"] + .35, S["C4"] + .8)); light(im, cam, TT, GOLD, ask * (1 + 1.5 * oath) * (1 - .8 * leave), 8 + 6 * oath)
    a = float(sst(t, S["C5"] + .1, S["C5b"] + 2.6)); b = float(sst(t, S["C5b"], T - .6)); ps, pr = Path(SMALL), Path(ROYAL); size = lambda p, m: cam.k * W * m / (cam.project(on_sphere(*p))[2] * 1e4)
    ch = float(np.clip(b - .13, 0, 1)); hunt = float(sst(t, S["C5b"] + 1.5, S["C5b"] + 2.2))      # giặc bám theo thuyền rồng
    road(im, cam, ps, a, GOLD, t, 2.0, k=.8, head=False); road(im, cam, pr, b, GOLD, t, 1.6, k=.55, head=False)
    if hunt > 0 and ch > .24: road(im, cam, pr, ch, RED, t, 2.8, lo=max(.20, ch - .42), k=.95 * hunt)
    F = [("viet", ps.at(a), ps.way(a), size(ps.at(a), 21000), leave, GOLD)]
    if b > 0: F.append(("viet", pr.at(b), pr.way(b), size(pr.at(b), 34000), float(sst(b, .0, .05)), GOLD))
    ships(im, cam, F)
    label(im, cam, TL, "Thăng Long", sst(t, .3, .9) * (1 - leave), "left", 26); label(im, cam, NORTH_E[1], "quân Nguyên", sst(t, S["C2"] + .4, S["C2"] + 1.) * (1 - leave), "right", 23)
    label(im, cam, TT, "hai vua và Trần Hưng Đạo", ask * (1 - leave), "right", 24)
    if a > .02: label(im, cam, ps.at(a), "thuyền nhỏ chở hai vua", sst(t, S["C5"] + .5, S["C5"] + 1.1), "up", 24, lift=12)
    if b > .02: label(im, cam, pr.at(b), "thuyền rồng, để lừa giặc", sst(t, S["C5b"] + .4, S["C5b"] + 1.0), "down", 24, lift=-16)
    stamp(im, "1285", "giặc sang lần thứ hai", sst(t, .15, .6) * (1 - sst(t, S["C3b"], S["C3b"] + .6))); return finish(im, cam)


def stamp(im, big, small, k): text(im, 54, 58, big, 34, k, weight="segoeuib"); text(im, 55, 92, small, 19, k, weight="segoeui")


import history_maps as hm      # bảy bản đồ còn lại
from context import dream
SHOTS = {"plan": plan, "flight": flight, "world": hm.world_map, "family": hm.family_tree, "war1258": hm.war1258, "pretext": hm.pretext_map, "summer1285": hm.summer1285, "campaign": hm.campaign, "peace1294": hm.peace1294}


@functools.lru_cache(None)
def shown(name):      # (giờ trên phim, giờ trong cues): câu trước đọc lấn sang thì cả bản đồ lùi theo
    told, S = storyboard.map_cues(f"map-{name}")["told"], CUES[name]["S"]; own = [S[k] for k in storyboard.SAID[name]]; return [0.] + [a for a, _, _ in told[-len(own):]], [0.] + own


def moment(name, t):
    if name not in storyboard.SAID: return t
    a, b = shown(name); return float(np.interp(t, a, b)) if t < a[-1] else t - a[-1] + b[-1]


def grade(im, frame):      # bloom nhẹ, tối góc, hạt phim: cùng tinh thần cú quỹ đạo
    hot = np.clip(im - .80, 0, None); im = im + soft(hot, 10) * .35 + soft(hot, 38) * .22; y, x = np.mgrid[:H, :W].astype("f4"); v = 1 - .55 * (((x - W / 2) / W) ** 2 + ((y - H / 2) / W) ** 2) * 1.6
    im = im * v[..., None]; g = cv2.GaussianBlur(np.random.default_rng(frame).normal(size=(H, W)).astype("f4"), (0, 0), .7)[..., None] * .008; return (np.clip(im + g, 0, 1) * 255 + .5).astype("u1")


def setup():
    global RIVER, NORTH
    RIVER, NORTH = Plate("map", 306), Plate("map", 326); hm.setup(NORTH)


def one(job):
    name, out, i = job; cv2.setNumThreads(1); draw_ = lambda: grade(np.clip(SHOTS[name](moment(name, i / FPS)), 0, 1.6), i); im = hm.arrive(draw_, i / FPS) if name == "world" else draw_(); cv2.imwrite(f"{out}/tmp_{i + 1:04d}.jpg", im, [1, 95]); os.replace(f"{out}/tmp_{i + 1:04d}.jpg", f"{out}/f_{i + 1:04d}.jpg"); return i


def length(name): return next(s.frames for s in storyboard.SHOTS if s.source == f"map-{name}")


def signature(name):      # lời, giờ, mã vẽ và tấm nền của bản đồ này
    h = hashlib.sha1(json.dumps([storyboard.map_cues(f"map-{name}"), CUES.get(name), length(name)], ensure_ascii=False).encode())
    for f in ("mapfilm.py", "mapkit.py", "context.py", "history_maps.py", "dreamscape.py", "arrival.py", "rivers.json"): h.update(open(f"{HERE}/{f}", "rb").read())
    for d in ("plates", "sprites"):      # đổi tấm nền hay hình tàu cũng phải vẽ lại
        for f in sorted(os.listdir(f"{DATA}/{d}")): h.update(f.encode()); h.update(open(f"{DATA}/{d}/{f}", "rb").read())
    if name == "world": h.update(json.dumps({k: os.path.getsize(p) for k, p in hm.arrival.sources().items()}).encode())      # cú `earth` dựng thêm khung thì đoạn nối cũng vẽ lại
    if name == "family": h.update(str(os.path.exists(f"{EP}/render/frames/father_room-candle/f_0084.jpg")).encode())
    return h.hexdigest()


def draw(name, out, todo):
    t0 = time.time()
    with ProcessPoolExecutor(min(6, os.cpu_count() or 1), initializer=setup) as pool: done = list(pool.map(one, [(name, out, i) for i in todo], chunksize=4))
    print(f"map-{name}: {len(done)} khung, {time.time() - t0:.0f} s", flush=True)


def draw_all():
    for source in dict.fromkeys(s.source for s in storyboard.SHOTS if s.source.startswith("map-")):
        name = source[4:]; out = f"{EP}/render/frames/{source}"; os.makedirs(out, exist_ok=True); note_ = f"{out}/signature.txt"; sig = signature(name)
        if not os.path.exists(note_) or open(note_).read() != sig:      # khung cũ vẽ theo lời hay giờ khác: bỏ, vẽ lại
            for f in os.listdir(out):
                if f.endswith(".jpg"): os.remove(f"{out}/{f}")
            open(note_, "w").write(sig)
        have = set(os.listdir(out)); todo = [i for i in range(length(name)) if f"f_{i + 1:04d}.jpg" not in have]
        if todo: draw(name, out, todo)
        else: print(f"{source}: đã đủ", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8"); name = sys.argv[1]
    if name == "all": draw_all(); sys.exit()
    out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    draw(name, out, [round(float(v) * FPS) for v in sys.argv[4].split(",")] if len(sys.argv) > 4 else range(0, length(name), int(sys.argv[3]) if len(sys.argv) > 3 else 1))
