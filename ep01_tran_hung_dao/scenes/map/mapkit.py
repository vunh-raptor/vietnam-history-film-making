"""Bộ vẽ bản đồ thế trận: lấy tấm nền dựng sẵn từ Blender, tự chiếu lại theo máy quay ảo, rồi vẽ đường quân, tàu, cọc, con nước và chữ.
Đơn vị cảnh như earth_descent.py: 1 đơn vị = 10 km, gốc = bãi cọc Yên Giang, x đông, y bắc, tâm Trái Đất (0, 0, -637,1)."""
import functools, json, math, os, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator
HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
EP = os.path.dirname(os.path.dirname(HERE))
DATA = EP + "/render/map"      # tấm nền (plates.py) và hình tàu, cọc (sprites.py)
sys.path[:0] = [EP + "/earth", EP + "/tools"]
import land
RE, W, H = 637.1, 1280, 536
RED, GOLD, WHITE = np.array([.13, .10, 1.], "f4"), np.array([.16, .62, 1.], "f4"), np.array([1., 1., 1.], "f4")      # BGR
sst = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, "f8") - a) / (b - a), 0, 1))


def on_sphere(x, y, h=0.):
    x, y, h = np.broadcast_arrays(np.asarray(x, "f8"), np.asarray(y, "f8"), np.asarray(h, "f8")); d = np.hypot(x, y); q = d / land.R; r = land.R + h
    k = np.where(d > 1e-9, np.sin(q) / np.maximum(d, 1e-9), 1 / land.R); return np.stack([r * k * x, r * k * y, h * np.cos(q) - 2 * land.R * np.sin(q / 2) ** 2], -1) / 1e4


def local(P):      # điểm trên mặt cầu -> mét (đông, bắc) theo khoảng cách mặt đất
    v = P + np.array([0, 0, RE]); r = np.hypot(v[..., 0], v[..., 1]); d = np.arctan2(r, v[..., 2]) * land.R; k = np.where(r > 1e-9, d / np.maximum(r, 1e-9), land.R / RE); return v[..., 0] * k, v[..., 1] * k


def quat(q):
    w, x, y, z = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])


class Cam:
    def __init__(s, p, R, lens): s.p, s.R, s.k = np.asarray(p, "f8"), R, lens / 36.
    def project(s, P, w=W, h=H):      # -> x, y (điểm ảnh), khoảng cách
        v = (np.asarray(P, "f8") - s.p) @ s.R; z = -v[..., 2]; return .5 * w + s.k * w * v[..., 0] / z, .5 * h - s.k * w * v[..., 1] / z, z
    def ground(s, w=W, h=H):      # mỗi điểm ảnh -> điểm trên mặt cầu
        x, y = np.meshgrid(np.arange(w) + .5, np.arange(h) + .5); D = np.stack([(x - w / 2) / (s.k * w), (h / 2 - y) / (s.k * w), -np.ones_like(x)], -1); D /= np.linalg.norm(D, axis=-1, keepdims=True); D = D @ s.R.T
        O = s.p + np.array([0, 0, RE]); b = D @ O; c = O @ O - RE * RE; t = -b - np.sqrt(np.maximum(b * b - c, 0)); return s.p + D * t[..., None]
    def middle(s): d = -s.R[:, 2]; O = s.p + np.array([0, 0, RE]); b = d @ O; return s.p + d * (-b - math.sqrt(max(b * b - (O @ O - RE * RE), 0)))      # điểm đất ở giữa hình


def look(target_km, azimuth, pitch, distance_km, lens=26.):
    a, e = math.radians(azimuth), math.radians(pitch); T = on_sphere(target_km[0] * 1e3, target_km[1] * 1e3); C = np.array([0, 0, -RE]); up = (T - C) / np.linalg.norm(T - C)
    f = np.array([math.sin(a), math.cos(a), 0.]); f -= up * (f @ up); f /= np.linalg.norm(f); d = f * math.cos(e) - up * math.sin(e); P = T - d * distance_km / 10.
    u = (P - C) / np.linalg.norm(P - C); x = np.cross(u, -d); x /= np.linalg.norm(x); return Cam(P, np.stack([x, np.cross(-d, x), -d], 1), lens)


def soft(im, sigma):
    """Nhòe rộng: làm ở cỡ thu nhỏ cho nhanh, nhìn không khác."""
    k = max(1, int(sigma / 4)); h, w = im.shape[:2]
    if k == 1: return cv2.GaussianBlur(im, (0, 0), sigma)
    q = cv2.resize(im, (max(1, w // k), max(1, h // k)), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(q, (0, 0), sigma / k, borderType=cv2.BORDER_REPLICATE), (w, h), interpolation=cv2.INTER_LINEAR)


class Plate:
    """Tấm nền. Dựng lớn hơn hình cuối (PLATE_PCT) để máy đẩy vào vẫn nét; nhìn từ xa thì lấy bản thu nhỏ cho khỏi lấp lánh."""
    def __init__(s, name, frame): s.name, s.frame = name, frame; c = json.load(open(f"{DATA}/plates/{name}_cam.json"))[str(frame)]; s.cam = Cam(c["p"], quat(c["q"]), c["lens"]); s.levels = {}
    def set(s, im, cam): s.cam = cam; s.levels = {False: [im]}
    def load(s, clouds=False):      # clouds: bản có mây của cùng tấm ấy
        L = s.levels.setdefault(clouds, [])
        if not L: L.append(cv2.imread(f"{DATA}/plates/{s.name}_{s.frame:04d}{'_may' if clouds else ''}.jpg"))      # giữ 8 bit cho nhẹ: sáu tiến trình cùng vẽ
        while L[-1].shape[1] > W * 1.2: L.append(cv2.resize(L[-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
        return L
    def seen(s, cam, G, clouds=False):
        L = s.load(clouds); w0 = L[0].shape[1]; m = cam.middle(); dense = (s.cam.k * w0 / s.cam.project(m)[2]) / (cam.k * W / cam.project(m)[2]); v = float(np.clip(math.log2(max(dense, 1e-6)), 0, len(L) - 1)); i = int(v); out = 0.
        for q, k in ((i, 1 - (v - i)), (min(i + 1, len(L) - 1), v - i)):
            if k > .01: h, w = L[q].shape[:2]; x, y, _ = s.cam.project(G, w, h); out = out + np.float32(k / 255) * cv2.remap(L[q], (x - .5).astype("f4"), (y - .5).astype("f4"), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        return np.clip(out, 0, 1).astype("f4")


# ---------------------------------------------------------------- bay liền từ tấm nền này sang tấm nền kia
def glide(a, b, k, keep):
    """Máy ở giữa hai máy a và b: độ cao đổi đều theo tỉ lệ, hướng nhìn xoay đều. Hai tấm nền cùng nhìn từ máy này thì khớp nhau, không có bóng đôi.
    keep: điểm đất luôn ở trong hình, đi thẳng từ chỗ của nó trên hình a tới chỗ của nó trên hình b."""
    if k <= 0: return a
    if k >= 1: return b
    from scipy.spatial.transform import Rotation, Slerp
    c = np.array([0, 0, -RE]); u, v = a.p - c, b.p - c; ru, rv = np.linalg.norm(u), np.linalg.norm(v); w = math.acos(float(np.clip(u @ v / ru / rv, -1, 1))); d = u / ru if w < 1e-9 else (math.sin((1 - k) * w) * u / ru + math.sin(k * w) * v / rv) / math.sin(w)
    m = Cam(c + d * (RE + math.exp(math.log(ru - RE) * (1 - k) + math.log(rv - RE) * k)), Slerp([0, 1], Rotation.from_matrix(np.stack([a.R, b.R])))(k).as_matrix(), (a.k * (1 - k) + b.k * k) * 36); T = on_sphere(*keep)
    x, y = (float(p * (1 - k) + q * k) for p, q in zip(a.project(T)[:2], b.project(T)[:2])); q = m.R @ np.array([(x - W / 2) / (m.k * W), (H / 2 - y) / (m.k * W), -1.]); q /= np.linalg.norm(q); v = (T - m.p) / np.linalg.norm(T - m.p); n = np.cross(q, v); s = np.linalg.norm(n)
    if s > 1e-12: m.R = Rotation.from_rotvec(n / s * math.atan2(s, q @ v)).as_matrix() @ m.R
    return m


class Over:
    """Tấm `top` đặt trên tấm `under`: chỗ nào `top` không chụp tới thì nhìn xuống tấm dưới, mép hòa trong `edge` bề rộng tấm. Hụt mép trong khoảng `slack` thì kéo dài mép."""
    def __init__(s, top, under, edge, slack=0.): s.top, s.under, s.edge, s.slack = top, under, edge, slack
    def seen(s, cam, G, clouds=False):
        c = np.array([0, 0, -RE]); p = s.top.cam.p; x, y, z = s.top.cam.project(G, 1., H / W); d = np.minimum(np.minimum(x, 1 - x), np.minimum(y, H / W - y)); N = G - c; V = p - G; far = np.linalg.norm(V, axis=-1); r = np.linalg.norm(N, axis=-1)
        facing = (N * V).sum(-1) / (r * far); O = p - c; miss = np.sqrt(np.maximum(O @ O - ((V @ O) / far) ** 2, 0)) / RE      # mặt đất phải quay về phía tấm nền; bầu trời thì tấm nền cũng phải thấy là trời
        ok = np.where(r > RE * (1 + 1e-7), miss > 1, sst(facing, .02, .10)) * (z > 0); a = (sst(d + s.slack, 0, max(s.edge, 1e-4)) * ok).astype("f4")[..., None]; top = s.top.seen(cam, G, clouds); need = np.flatnonzero((a < .999).any((1, 2)))
        if len(need): q = slice(need[0], need[-1] + 1); top = top.copy(); top[q] = top[q] * a[q] + s.under.seen(cam, G[q], clouds) * (1 - a[q])      # chỉ nhìn xuống tấm dưới ở những hàng cần
        return top


class Space:
    """Chỗ không tấm nào chụp tới: biển xa, và quầng khí quyển lấy từ chính tấm nhìn cả địa cầu."""
    def __init__(s, plate): s.plate, s.ring = plate, None
    def seen(s, cam, G, clouds=False):
        r = np.linalg.norm(G - np.array([0, 0, -RE]), axis=-1) / RE
        if s.ring is None:
            q = np.linalg.norm(s.plate.cam.ground() - np.array([0, 0, -RE]), axis=-1) / RE; im = s.plate.seen(s.plate.cam, s.plate.cam.ground()); s.bins = np.linspace(1 + 1e-7, 1.10, 90); s.ring = np.array([np.median(im[(q >= a) & (q < b)], axis=0) if ((q >= a) & (q < b)).sum() > 20 else (.03, .01, .01) for a, b in zip(s.bins, s.bins[1:])], "f4")
        m = (s.bins[1:] + s.bins[:-1]) / 2; sky = np.stack([np.interp(r, m, s.ring[:, i]) for i in range(3)], -1); return np.where((r > 1 + 1e-7)[..., None], sky, np.array([.46, .27, .03])).astype("f4")


# ---------------------------------------------------------------- đường đi
def at(*latlon): x, y = land.enu(np.array([a for a, _ in latlon], "f8"), np.array([b for _, b in latlon], "f8")); return np.c_[x, y]


@functools.lru_cache(None)
def _rivers(names):
    O = []
    for w in json.load(open(EP + "/earth/data/osm_river.json", encoding="utf8"))["elements"]:
        if w.get("tags", {}).get("name") in names: O.append(at(*[(p["lat"], p["lon"]) for p in w["geometry"]]))
    return O


def river(p0, p1, *names):      # đường ngắn nhất dọc theo tim sông
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra; from scipy.spatial import cKDTree
    Q = _rivers(names); P = np.vstack(Q); I, J, D, b = [], [], [], 0
    for q in Q: n = len(q); I += list(range(b, b + n - 1)); J += list(range(b + 1, b + n)); D += list(np.linalg.norm(np.diff(q, axis=0), axis=1)); b += n
    T = cKDTree(P)
    for i, js in enumerate(T.query_ball_point(P, 900)):
        for j in js:
            if j > i + 1: I.append(i); J.append(j); D.append(3 * np.linalg.norm(P[i] - P[j]) + 1)
    n = len(P); G = coo_matrix((D, (I, J)), (n, n)).tocsr(); a, z = T.query(p0)[1], T.query(p1)[1]; _, pr = dijkstra(G, directed=False, indices=a, return_predecessors=True); r = [z]
    while r[-1] != a and pr[r[-1]] >= 0: r.append(pr[r[-1]])
    return P[r[::-1]]


class Path:
    """Đường mềm qua các điểm (mét); s từ 0 tới 1 theo chiều dài."""
    def __init__(s, P, soft=5, n=900):
        P = np.asarray(P, "f8"); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; keep = np.r_[True, np.diff(L) > 1]; P, L = P[keep], L[keep]; Q = PchipInterpolator(L, P, axis=0)(np.linspace(0, L[-1], n))
        k = np.exp(-.5 * (np.arange(-4 * soft, 4 * soft + 1) / soft) ** 2); k /= k.sum(); E = np.pad(Q, ((4 * soft,) * 2, (0, 0)), "edge"); Q = np.stack([np.convolve(E[:, j], k, "valid") for j in (0, 1)], 1); Q[0], Q[-1] = P[0], P[-1]
        s.L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; s.m = s.L[-1]; s.L /= s.m; s.Q = Q
    def at(s, u): u = np.clip(u, 0, 1); return np.stack([np.interp(u, s.L, s.Q[:, j]) for j in (0, 1)], -1)
    def way(s, u, e=.012): d = s.at(np.asarray(u) + e) - s.at(np.asarray(u) - e); return d / np.maximum(np.linalg.norm(d, axis=-1, keepdims=True), 1e-9)


# ---------------------------------------------------------------- vẽ
SS = 2      # vẽ nét ở cỡ gấp đôi rồi thu lại cho mịn


def stroke(cam, P, width, lo=0., hi=1.):      # mặt nạ một đường, dày width điểm ảnh
    M = np.zeros((H * SS, W * SS), "u1"); x, y, _ = cam.project(on_sphere(P[:, 0], P[:, 1]), W * SS, H * SS); n = len(P); a, b = int(lo * (n - 1)), max(int(math.ceil(hi * (n - 1))), 1)
    if b - a < 1: return np.zeros((H, W), "f4")
    q = np.round(np.stack([x, y], 1)[a:b + 1] * 16).astype("i4"); cv2.polylines(M, [q], False, 255, max(1, round(width * SS)), cv2.LINE_AA, 4); return cv2.resize(M, (W, H), interpolation=cv2.INTER_AREA).astype("f4") / 255


def glow(im, M, color, core=1., halo=1., wide=9., white=.30):
    """Cộng ánh sáng: lõi gần trắng, quầng màu tỏa ra."""
    white = white * (.35 if color[1] < .3 else 1.); g1, g2 = cv2.GaussianBlur(M, (0, 0), wide * .35), cv2.GaussianBlur(M, (0, 0), wide); hot = color * (1 - white) + WHITE * white; a = np.clip(M * core, 0, 1)[..., None]
    im *= 1 - .85 * a; im += a * hot * 1.05 + (g1 * .75 + g2 * 1.1)[..., None] * color * halo * .8; return im


def bed(im, M, width):      # nền bản đồ sáng thì lót một vệt sẫm mềm dưới đường quân cho nét đỏ, nét vàng nổi lên
    m = cv2.GaussianBlur(cv2.dilate(M, np.ones((3, 3), "u1")), (0, 0), width * 1.3)[..., None]; im *= 1 - np.clip(m * 1.1, 0, .8) * np.array([.85, .95, .45], "f4"); return im


def road(im, cam, path, hi, color, t, width=2.6, lo=0., k=1., head=True, flow=1.):
    """Đường quân đi: sáng dần từ gốc tới đầu, có các vệt chạy theo hướng đi và mũi nhọn ở đầu."""
    if hi <= lo or k <= 0: return im
    n = 420; u = np.linspace(lo, hi, n); P = path.at(u); M = stroke(cam, P, width) * .78
    if flow:
        x, y, _ = cam.project(on_sphere(P[:, 0], P[:, 1]), W * SS, H * SS); s = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))] / SS; D = np.zeros((H * SS, W * SS), "u1"); gap = 46.
        for a in np.arange(-(1 - (t * 44 / gap) % 1) * gap, s[-1], gap):
            i, j = np.searchsorted(s, [max(a, 0), max(a + 15, 0)]); q = np.round(np.stack([x, y], 1)[i:j + 1] * 16).astype("i4")
            if len(q) > 1: cv2.polylines(D, [q], False, 255, max(1, round(width * 1.25 * SS)), cv2.LINE_AA, 4)
        M = np.maximum(M, cv2.resize(D, (W, H), interpolation=cv2.INTER_AREA).astype("f4") / 255 * flow)
    if head: M = np.maximum(M, arrow(cam, path, hi, width))
    return glow(bed(im, M * k, width), M * k, color)


def arrow(cam, path, u, width):
    p, d = path.at(u), path.way(u); x, y, z = cam.project(on_sphere(*p), W * SS, H * SS); e = .02 * z * 1e4; x2, y2, _ = cam.project(on_sphere(*(p + d * e)), W * SS, H * SS); v = np.array([x2 - x, y2 - y]); v /= max(np.linalg.norm(v), 1e-6); n = np.array([-v[1], v[0]]); c = np.array([x, y]); L = width * 5.2 * SS
    M = np.zeros((H * SS, W * SS), "u1"); cv2.fillPoly(M, [np.round(np.array([c + v * L, c - v * L * .35 + n * L * .62, c - v * L * .05, c - v * L * .35 - n * L * .62]) * 16).astype("i4")], 255, cv2.LINE_AA, 4); return cv2.resize(M, (W, H), interpolation=cv2.INTER_AREA).astype("f4") / 255


def light(im, cam, p, color, k=1., px=7.):
    if k <= 0: return im
    x, y, _ = cam.project(on_sphere(*p)); r = int(px * 9); x0, y0 = int(x) - r, int(y) - r; X, Y = np.meshgrid(np.arange(2 * r) + x0 + .5 - x, np.arange(2 * r) + y0 + .5 - y); d = np.hypot(X, Y) / px
    a, b, c, e = max(0, x0), min(W, x0 + 2 * r), max(0, y0), min(H, y0 + 2 * r)
    if a >= b or c >= e: return im
    d = d[c - y0:e - y0, a - x0:b - x0]; core = np.exp(-(d / .55) ** 2)[..., None]; halo = (.75 * np.exp(-(d / 1.7) ** 2) + .22 * np.exp(-(d / 4.2) ** 2))[..., None]
    im[c:e, a:b] += (core * (color * .35 + .65) * 1.5 + halo * color).astype("f4") * k; return im


@functools.lru_cache(None)
def sprite(name):
    a = cv2.imread(f"{DATA}/sprites/{name}.png", cv2.IMREAD_UNCHANGED).astype("f4") / 255; a[..., :3] *= a[..., 3:]; return a


def paste(im, sp, x, y, size, k=1., foot=.5, tint=None):
    """Dán hình nhỏ: size = cạnh ô hình (điểm ảnh); (x, y) là điểm chạm mặt nước, nằm ở tỉ lệ foot theo chiều cao ô hình."""
    n = sp.shape[0]; s = size / n; M = np.float32([[s, 0, x - size / 2], [0, s, y - size * foot]]); a, b, c, e = max(0, int(x - size / 2) - 1), min(W, int(x + size / 2) + 2), max(0, int(y - size * foot) - 1), min(H, int(y + size * (1 - foot)) + 2)
    if a >= b or c >= e: return im
    src = cv2.GaussianBlur(sp, (0, 0), max(.35 / s, .01)) if s < .7 else sp; M[0, 2] -= a; M[1, 2] -= c; q = cv2.warpAffine(src, M, (b - a, e - c), flags=cv2.INTER_LINEAR) * k; rgb = q[..., :3] * (tint if tint is not None else 1.); im[c:e, a:b] = im[c:e, a:b] * (1 - q[..., 3:]) + rgb; return im


TINT = {"yuan": np.array([.78, .80, 1.20], "f4"), "viet": np.array([1.95, 2.35, 2.75], "f4")}
HALO = {"yuan": .50, "viet": .30}


def ships(im, cam, fleet, others=()):
    """fleet: [(loại, vị trí mét, hướng đi, cỡ ô hình, độ đậm, quầng màu)]: vẽ từ xa tới gần. others: [(khoảng cách, hàm vẽ)] xếp lẫn vào."""
    out = [(z, None, f, 0, 0, 0, 0, None) for z, f in others]
    for kind, p, d, size, k, halo in fleet:
        x, y, z = cam.project(on_sphere(*p)); e = .004 * z * 1e4; g = np.linalg.solve(np.stack([cam.R[:2, 0], cam.R[:2, 1] * 1.0], 1), np.asarray(d)); th = math.degrees(math.atan2(g[0], -g[1])) % 360; out.append((z, kind, float(x), float(y), th, size, k, halo))
    for z, kind, x, y, th, size, k, halo in sorted(out, key=lambda q: -q[0]):
        if kind is None: x(im); continue
        if k <= .01 or not (-90 < x < W + 90 and -90 < y < H + 90): continue
        if halo is not None:
            r = size * .62; a, b, c, e = max(0, int(x - r)), min(W, int(x + r)), max(0, int(y - r * .6)), min(H, int(y + r * .6))
            if a < b and c < e: X, Y = np.meshgrid(np.arange(a, b) + .5 - x, np.arange(c, e) + .5 - y); q = np.clip(1 - (X / r) ** 2 - (Y / (r * .6)) ** 2, 0, 1)[..., None] ** 1.6; im[c:e, a:b] = im[c:e, a:b] * (1 - .35 * q * k) + halo * (HALO[kind] * q * k).astype("f4")
        i = round(th / 10) % 36; paste(im, sprite(f"{kind}_{10 * i:03d}"), x, y, size, k, foot={"yuan": .69, "viet": .58}[kind], tint=TINT[kind])
    return im


@functools.lru_cache(None)
def font(size, weight="seguisb"): return ImageFont.truetype(f"C:/Windows/Fonts/{weight}.ttf", size)


def text(im, x, y, s, size=20, k=1., color=(1., 1., 1.), anchor="lm", weight="seguisb", shade=.75):
    if k <= .01: return im
    f = font(size, weight); l, t, r, b = f.getbbox(s, anchor=anchor); p = 14; w, h = int(r - l) + 2 * p, int(b - t) + 2 * p; m = Image.new("L", (w, h)); fx, fy = x - math.floor(x), y - math.floor(y); ImageDraw.Draw(m).text((p - l + fx, p - t + fy), s, font=f, fill=255, anchor=anchor); m = np.asarray(m, "f4") / 255
    x0, y0 = int(math.floor(x)) + int(l) - p, int(math.floor(y)) + int(t) - p; a, b_, c, e = max(0, x0), min(im.shape[1], x0 + w), max(0, y0), min(im.shape[0], y0 + h)
    if a >= b_ or c >= e: return im
    sh = np.clip(cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), "u1")), (0, 0), 2.6) * 1.7, 0, 1); cut = (slice(c - y0, e - y0), slice(a - x0, b_ - x0)); q = im[c:e, a:b_]; q *= 1 - sh[cut][..., None] * shade * k; q += m[cut][..., None] * k * (np.array(color, "f4")[::-1] - q); return im


def label(im, cam, p, s, k=1., side="right", size=20, small=False, dot=None, lift=0, weight="seguisb"):
    if k <= .01: return im
    x, y, _ = cam.project(on_sphere(*p))
    if dot is not None: light(im, cam, p, dot, k, 4.2)
    dx = {"right": 13, "left": -13, "up": 0, "down": 0}[side]; dy = {"up": -20, "down": 20}.get(side, 0) - lift; return text(im, x + dx, y + dy, s, 14 if small else size, k * (.75 if small else 1), anchor={"right": "lm", "left": "rm"}.get(side, "mm"), weight=weight)


def night(im, k=.62, sat=.80, tint=(1.06, .98, .93)):      # hạ nền xuống cho đường sáng nổi lên
    g = (im * np.array([.0722, .7152, .2126], "f4")).sum(2, keepdims=True); return (g + (im - g) * sat) * k * np.array(tint, "f4")
