"""Nền mơ của mọi bản đồ, cùng kiểu với cú máy "Ngô Quyền từng đóng cọc": đất, bờ biển và mây đều dựng bằng Blender từ chính cảnh ấy
(earth/dream_maps.py -> scenes/orbit/earth_clouds.py -> plates.py); ở đây chỉ chấm màu, cho mây rẽ ra và vẽ thêm sông phát sáng, thẳng ở cỡ hình cuối nên máy đẩy vào bao nhiêu cũng nét.
Sông: scenes/map/rivers.json, © những người đóng góp OpenStreetMap (ODbL) và Natural Earth; dòng chảy ngày nay."""
from mapkit import *
C0 = np.array([0, 0, -RE])
CYAN = np.array([.86, .80, .42], "f4")      # BGR: xanh ngọc của sông


def on_globe(cam):      # điểm ảnh nào nằm trên mặt đất
    x, y = np.meshgrid(np.arange(W) + .5, np.arange(H) + .5); D = np.stack([(x - W / 2) / (cam.k * W), (H / 2 - y) / (cam.k * W), -np.ones_like(x)], -1); D /= np.linalg.norm(D, axis=-1, keepdims=True); D = D @ cam.R.T; O = cam.p - C0; b = D @ O; return (b * b - (O @ O - RE * RE)) > 0


def dry(raw, land_):      # 1 = đất liền, 0 = biển (đọc từ màu tấm nền, làm mịn cho khỏi loang lổ)
    q = cv2.GaussianBlur(raw, (0, 0), 1.2); return land_ * (1 - sst(q[..., 0] - .92 * q[..., 1], .02, .07))


def metres_per_pixel(cam):      # ở giữa hình
    v = -cam.R[:, 2]; O = cam.p - C0; b = v @ O; d = -b - math.sqrt(max(b * b - (O @ O - RE * RE), 0)); return d * 1e4 / (cam.k * W)


# ---------------------------------------------------------------- sông
@functools.lru_cache(1)
def rivers():
    d = json.load(open(HERE + "/rivers.json", encoding="utf8"))
    def points(q, unit): a = np.cumsum(np.array(q, "f8").reshape(-1, 2), 0) / unit; x, y = land.enu(a[:, 1], a[:, 0]); return on_sphere(x, y)
    return [(w, km, points(q, 1e4)) for w, km, q in d["near"]], [(rank, points(q, 1e3)) for rank, q in d["far"]]


def river_mask(cam):
    """Mặt nạ sông 0..1, nét ở cỡ hình cuối. Nhìn gần: từng con sông miền Bắc, rộng theo bề rộng thật. Nhìn xa: chỉ còn sông lớn."""
    mpp = metres_per_pixel(cam); close = 1 - float(sst(mpp, 550, 1100)); M = np.zeros((H * SS, W * SS), "u1"); near, far = rivers(); n = cam.p - C0; horizon = RE * RE / np.linalg.norm(n); n = n / np.linalg.norm(n)
    def line(P, width, k):
        if not ((P - C0) @ n > horizon).all(): return
        x, y, z = cam.project(P, W * SS, H * SS)
        if x.max() < 0 or y.max() < 0 or x.min() > W * SS or y.min() > H * SS: return
        px = max(1, round(width * SS)); ok = (z > 0) & (np.abs(x) < 3e4) & (np.abs(y) < 3e4); cut = np.flatnonzero(np.diff(ok)) + 1      # khúc nằm sau lưng máy quay thì bỏ, chỉ giữ các khúc nhìn được
        for a, b in zip(np.r_[0, cut], np.r_[cut, len(ok)]):
            if ok[a] and b - a > 1: layers.setdefault((px, round(k, 2)), []).append(np.round(np.stack([x[a:b], y[a:b]], 1) * 16).astype("i4"))
    layers = {}
    if close > 0:
        for w, km, P in near: line(P, min(max(w / mpp * 1.1, .55 + 1.1 * float(sst(km, 60, 420))), 9), close * (.45 + .55 * float(sst(km + w / 3, 50, 260))))
    if close < 1:
        for rank, P in far: line(P, max(.5, 1.7 - .16 * rank), (1 - close) * (1 - .085 * rank))
    for (px, k), L in sorted(layers.items(), key=lambda q: q[0][1]): b = np.zeros(M.shape, "u1"); cv2.polylines(b, L, False, round(255 * k), px, cv2.LINE_AA, 4); M = cv2.max(M, b)
    return cv2.resize(M, (W, H), interpolation=cv2.INTER_AREA).astype("f4") / 255


# ---------------------------------------------------------------- ghép nền
def quiet(G, clear):
    """1 = phải quang mây: quanh các điểm `clear` [(điểm, bán kính)], và góc trên trái vì năm hiện ở đó."""
    x, y = (q.astype("f4") for q in local(G[2::4, 2::4])); px, py = np.meshgrid(np.arange(2, W, 4, dtype="f4"), np.arange(2, H, 4, dtype="f4")); m = ((1 - sst(px, 330, 560)) * (1 - sst(py, 110, 230))).astype("f4")      # vùng này mềm: tính ở 1/4 cỡ cho nhanh
    for p, r in clear: m = np.maximum(m, (1 - sst(np.hypot(x - np.float32(p[0]), y - np.float32(p[1])), r * 1.2, r * 1.4)).astype("f4"))
    return cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)


def dream(plate, cam, t, clear=(), clouds=True):
    """-> hình nền, điểm đất của từng điểm ảnh, mặt nạ đất liền. clear: những chỗ mây phải rẽ ra cho thấy đường quân và chữ."""
    G = cam.ground(); raw = plate.seen(cam, G); disc = on_globe(cam); L = dry(raw, disc); a = np.zeros((H, W), "f4")
    if clouds: m = (1 - quiet(G, clear)) * disc; more = (plate.seen(cam, G, True) - raw) * m[..., None]; raw = raw + more; a = sst(more.max(-1), .10, .34).astype("f4")      # mây thật của cú máy rơi xuống; a: chỗ mây che, sông và bờ biển không sáng đè lên
    f = np.clip(raw, 0, 1) ** 2.2; hot = np.clip(f - .55, 0, None)
    f = f + (soft(hot, 10) * .20 + soft(hot, 51) * .16) * np.array([.82, .80, .95], "f4"); o = np.clip(f, 0, 1) ** (1 / 2.2); o = o + .28 * (o * o * (3 - 2 * o) - o); g = (o * np.array([.0722, .7152, .2126], "f4")).sum(2, keepdims=True); o = g + (o - g) * 1.15      # chấm màu như grade.orbit
    o = o + .45 * (o - cv2.GaussianBlur(o, (0, 0), 1.3)); l = L.astype("f4"); shore = (1 - a) * (cv2.GaussianBlur(l, (0, 0), 2.2) * .55 + soft(l, 9) * .30) * (1 - l) * disc; o = o + shore[..., None] * np.array([.42, .38, .05], "f4") * (.9 + .1 * math.sin(.9 * t))      # bờ biển phát sáng
    if clouds: r = river_mask(cam) * (L > .5) * (1 - a); halo = cv2.GaussianBlur(r, (0, 0), 3.2); r = (r * .88)[..., None]; o = o * (1 - r) + CYAN * r + halo[..., None] * np.array([.20, .18, .03], "f4")
    return np.where(disc[..., None], o, raw).astype("f4"), G, L
