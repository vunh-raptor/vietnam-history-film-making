"""Từ quỹ đạo rơi vào bản đồ, liền một cú: cú `earth` dừng ở khung 108 thì bản đồ `world` đi tiếp đúng đường máy ấy từ khung 109, chậm dần rồi lơ lửng.
Hình vẫn là khung 3D thật của cú `earth`; tới chữ "phải lùi lại hơn bảy trăm năm" thì mây và viền sáng của nước ta hôm nay mới tan ra thành bản đồ, máy không hề nhảy."""
import glob
from mapkit import *
import grade as look_      # tools/grade.py
C0 = np.array([0, 0, -RE])
FIRST, FPS = 109, 24

# Đường máy của scenes/orbit/earth_descent.py (LOG_HEIGHTS, Dk, azimuth_at, LOOK), khi còn cao hơn 200 km. Đổi bên ấy thì đổi cả ở đây.
_ln = lambda v: np.log(np.array(v, "f8"))
_KEYS = _ln([2.0, 10, 100, 1e3, 1e4, 1e5, 2.5e5, 6e5, 1e6, 1.8e6, 3e6])
_AWAY = PchipInterpolator(_KEYS, _ln([17, 70, 514, 3270, 17300, 1e5, 2.4e5, 5.75e5, 9.5e5, 1.55e6, 2.18e6]))
_TURN = PchipInterpolator(_KEYS, [-67, -67, -65, -56, -42, -25, -17, -11.5, -9, -5, -2])
_s = np.interp(np.arange(542), [0, 72, 104, 160, 206, 407, 484, 542], [.0012, .0028, .0125, .0290, .0396, .0411, .0149, .0011]); _w = np.r_[0, np.cumsum((_s[1:] + _s[:-1]) / 2)]
_LOG = math.log(3e6) + (math.log(2.9) - math.log(3e6)) * _w / _w[-1]


def orbit(f):
    """Máy quay của cú `earth` ở khung f (đếm từ 1, lẻ cũng được)."""
    q = float(np.interp(f - 1, np.arange(542), _LOG)); d, a = math.exp(_AWAY(q)), math.radians(float(_TURN(q))); p = on_sphere(-d * math.sin(a), -d * math.cos(a), math.exp(q)); up = (p - C0) / np.linalg.norm(p - C0)
    go = on_sphere(*(at((15.9, 108.4))[0] * float(sst(q, math.log(5.5e5), math.log(3e6))))) - p; z = -go / np.linalg.norm(go); x = np.cross(up, z); x /= np.linalg.norm(x); return Cam(p, np.stack([x, np.cross(z, x), z], 1), 26.)


SETTLE, DRIFT = 3.2, .02      # giây máy thôi rơi; sau đó chỉ trôi rất chậm (phần của tốc độ lúc đầu)


def frame_at(t):
    """Khung (lẻ) của đường máy ở giây t của bản đồ: nối đúng tốc độ cú trước, chậm dần."""
    u = (np.arange(400) + .5) / 400 * max(t, 0.); f = FIRST + FPS * max(t, 0.) * float(np.mean(DRIFT + (1 - DRIFT) * (1 - sst(u, .15, SETTLE))))
    return float(f)


# ---------------------------------------------------------------- khung 3D của cú `earth`
@functools.lru_cache(1)
def sources():      # {số khung: tệp}; bản nháp chưa dựng khung lớn thì lấy bản xem chuyển động
    for folder in ("frames/earth", "frames/motion/earth"):
        F = {int(os.path.basename(p)[2:-4]): p for p in glob.glob(f"{EP}/render/{folder}/f_*.jpg")}; near = [k for k in F if FIRST - 2 <= k <= FIRST + 62]
        if len(near) >= 15: return {k: F[k] for k in sorted(near)}
    return {}


@functools.lru_cache(3)
def _photo(k):
    p = Plate.__new__(Plate); im = cv2.imread(sources()[k]); p.set(im.astype("f4") / 255, orbit(k)); return p


def picture(f, cam):
    """Hình 3D nhìn từ máy `cam` ở khung lẻ f: lấy hai khung thật hai bên, dời theo mặt đất cho khớp rồi hòa vào nhau. None nếu chưa có khung."""
    K = list(sources())
    if not K or f < K[0] - 1 or f > K[-1] + 1: return None
    b = next((k for k in K if k >= f), K[-1]); a = max((k for k in K if k <= f), default=K[0]); w = (f - a) / (b - a) if b > a else 0.
    if b - a > 6: return None
    G = cam.ground(); im = _photo(a).seen(cam, G)
    if w > .01: im = im * (1 - w) + _photo(b).seen(cam, G) * w
    return look_.orbit(np.clip(im * 255 + .5, 0, 255).astype("u1"), round(f)).astype("f4") / 255
