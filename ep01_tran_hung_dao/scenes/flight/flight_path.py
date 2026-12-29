"""Đường máy quay và đường bay của chim Lạc trong đoạn mở đầu và đoạn kết tập 1. Thuần numpy, chạy riêng để xem số đo:

    python flight_path.py [opening|ending]

Trục x = đông, y = bắc, z = cao (mét); gốc là công trường Mê Linh.

Máy quay là máy hành động bình thường, KHÔNG phải mắt chim: chân trời luôn thẳng, tiêu cự cố định trong từng cú,
mắt máy khóa vào một hướng hoặc một điểm. Cảm giác nhanh chậm đến từ độ cao và tốc độ, không đến từ xoay máy.

Nắng chiều từ phía tây, sau lưng các tòa nhà: phố chìm trong bóng, chỉ có vài vệt nắng cắt ngang. Mỗi cú đi từ tối
ra sáng, để tới cuối đoạn tượng hiện ra ngược nắng, mặt trời nấp sau đầu.

Chim bay cùng máy nhưng ở đoạn mở đầu không bao giờ thấy trực tiếp: chỉ thấy bóng trên đường và ảnh trong gương, trong
vũng nước. Tới cú cuối cùng của phim nó mới ra khỏi gương.

Năm cú máy, nối bằng cắt cứng:
  river   lướt sát mặt sông về phía nắng, phố là những mảng bóng tối
  bridge  qua cổng tháp cầu Ba Son, sà xuống mặt cầu rồi chạm vệt nắng
  mirror  lại gần mặt kính, chim và quầng trống đồng hiện ra trong gương
  street  sà sát đường Tôn Đức Thắng trong bóng nhà, lao vào vệt nắng cuối đường
  statue  tiến theo đúng tia nắng: mặt trời ở sau đầu tượng, rồi vòng sang bên thấy mặt và tay chỉ

Đoạn kết (film="ending") có hai cú:
  hand    bên phải tượng, nhìn về phía nắng: cánh tay chỉ là dáng đen trên trời vàng, máy vừa tiến vừa ngước
  water   đúng chỗ đứng của cú đầu phim, nhưng giờ thấy chim: lướt qua từ sau vai trái rồi dang cánh giữa mặt trời
"""
import math
import os
import site
import sys

sys.path.append(os.environ.get("SITEPKG", site.getusersitepackages()))
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator

FPS = 24
SENSOR = 36.0
STATUE = np.array([-18.8, -17.0])  # ghi đè bằng vị trí thật khi chạy trong Blender

# Chiều 16 tháng 4 (ngày 9-4-1288 lịch Julius của trận Bạch Đằng, tính theo lịch nay), khoảng 4 giờ 15 đến 5 giờ.
# Mỗi cú một độ cao nắng trong khoảng đó, chọn để vệt nắng lọt qua khe nhà rơi đúng chỗ máy sà tới.
SUN = dict(river=(276.5, 16.5), bridge=(276.5, 28.0), mirror=(276.5, 22.0), street=(276.5, 19.5), statue=(276.5, 19.5), hand=(276.5, 17.0), water=(276.5, 14.0))


# ---------------------------------------------------------------- mốc địa hình
_BRIDGE_AXIS = np.array([(-191, 898), (-175.5, 881.5), (94.5, 629), (111.5, 615), (128, 601.5), (145, 589.5), (165, 577),
                         (185.5, 564.5), (206, 552.5), (501, 390.5), (648, 309), (668, 298)], float)
_BRIDGE_DIST = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_BRIDGE_AXIS, axis=0), axis=1))]
_DECK_PROFILE = np.array([(0, .25), (24, .8), (70, 3.6), (115, 6.0), (180, 6.9), (395, 7.6), (450, 8.6), (528, 11.2), (620, 12.9),
                          (735, 13.3), (800, 12.2), (866, 9.6), (930, 5.8), (1000, 1.6), (1055, .15)])
_TOWER_DIST = 731.0  # vị trí tháp dọc tim cầu


def deck_height(dist):
    return float(np.interp(dist, _DECK_PROFILE[:, 0], _DECK_PROFILE[:, 1]))


def on_bridge(ahead, side, z, above_deck=False):
    """ahead: mét tính từ tháp về phía Quận 1; side: mét lệch phải; z: cao tuyệt đối hoặc cao trên mặt cầu."""
    d = _TOWER_DIST - ahead
    at = lambda v: np.array([np.interp(v, _BRIDGE_DIST, _BRIDGE_AXIS[:, k]) for k in (0, 1)])
    t = at(d - 2) - at(d + 2)
    t /= np.linalg.norm(t)
    p = at(d) + np.array([t[1], -t[0]]) * side
    return p[0], p[1], z + (deck_height(d) if above_deck else 0)


# Riverfront Financial Centre: mặt kính phẳng nhìn ra sông.
GLASS_A, GLASS_B = np.array([64.05, 401.24]), np.array([74.03, 440.22])
GLASS_ALONG = (GLASS_B - GLASS_A) / np.linalg.norm(GLASS_B - GLASS_A)
GLASS_OUT = np.array([GLASS_ALONG[1], -GLASS_ALONG[0]])


def before_glass(along, out, z):
    return (*(GLASS_A + GLASS_ALONG * along + GLASS_OUT * out), z)


def around_statue(azimuth, radius, z):
    a = math.radians(azimuth)
    return STATUE[0] + radius * math.sin(a), STATUE[1] + radius * math.cos(a), z


def direction(azimuth, pitch):
    a, p = math.radians(azimuth), math.radians(pitch)
    return np.array([math.sin(a) * math.cos(p), math.cos(a) * math.cos(p), math.sin(p)])


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def sun(take):
    return direction(*SUN[take])


REVEAL = direction(94.5, 5.6)  # hướng nhìn (từ máy ảo sau gương) tới chỗ chim hiện ra


# ---------------------------------------------------------------- nội suy
def smooth(a, sigma):
    """Làm mượt Gauss, kéo dài thẳng ở hai đầu để không hãm đứng."""
    a = np.asarray(a, float)
    flat = a.ndim == 1
    a = a[:, None] if flat else a
    n = 3 * sigma
    k = np.exp(-.5 * (np.arange(-n, n + 1) / sigma) ** 2)
    k /= k.sum()
    head, tail = a[0] - a[1], a[-1] - a[-2]
    e = np.concatenate([a[:1] + head * np.arange(n, 0, -1)[:, None], a, a[-1:] + tail * np.arange(1, n + 1)[:, None]])
    out = np.stack([np.convolve(e[:, j], k, "valid") for j in range(a.shape[1])], 1)
    return out[:, 0] if flat else out


def curve(keys, t):
    """Vị trí: spline bậc ba qua các mốc (giây, điểm), vận tốc liền mạch."""
    kt = np.array([k for k, _ in keys], float)
    return CubicSpline(kt, np.array([p for _, p in keys], float), bc_type="natural")(t)


def ease(keys, t):
    """Giá trị vô hướng, không vọt quá mốc."""
    kt, kv = zip(*keys)
    return PchipInterpolator(kt, np.array(kv, float))(np.clip(t, kt[0], kt[-1]))


# ---------------------------------------------------------------- năm cú máy
def take_river():
    t = np.arange(int(5.0 * FPS)) / FPS
    pos = curve([(0, (270, 116, .5)), (2.5, (259.5, 118.2, .0)), (5.0, (248.5, 120.6, -.15))], t)
    look = np.array([direction(279.0, 4.0 - .1 * v) for v in t])
    return dict(name="river", pos=pos, look=look, lens=24.0, shutter=.25)


def take_bridge():
    t = np.arange(int(8.6 * FPS)) / FPS
    keys = [(0, -70, 4.6, 13), (1.8, -34, 4.9, 8.8), (3.4, -1, 5.2, 5.0), (4.8, 25, 5.4, 2.4), (6.0, 45, 5.4, 1.25), (7.2, 62, 5.4, .95), (8.6, 80, 5.3, .95)]
    pos = curve([(k, on_bridge(a, s, h, True)) for k, a, s, h in keys], t)
    pitch = ease([(0, -7), (2.4, -5.5), (5.6, -2.0), (8.6, -1.0)], t)
    look = np.array([direction(-61.2, p) for p in pitch])
    return dict(name="bridge", pos=pos, look=look, lens=24.0, shutter=.18)


def take_mirror():
    t = np.arange(int(9.0 * FPS)) / FPS
    along = ease([(0, 9.0), (3.0, 13.6), (6.0, 17.4), (9.0, 18.8)], t)
    out = ease([(0, 27), (2.0, 19.5), (4.2, 12.6), (6.4, 8.2), (9.0, 6.4)], t)
    z = ease([(0, 22.6), (4.2, 25.4), (9.0, 26.6)], t)
    pos = np.array([before_glass(a, o, h) for a, o, h in zip(along, out, z)])
    look = np.array([direction(289.0 + 1.5 * min(1, v / 7), 4.4) for v in t])
    return dict(name="mirror", pos=smooth(pos, 4), look=look, lens=28.0, shutter=.25)


def take_street():
    t = np.arange(int(8.0 * FPS)) / FPS
    pos = curve([(0, (60.6, 290, 4.6)), (1.6, (54.4, 266, 2.1)), (3.2, (48.0, 242, 1.05)), (4.9, (41.2, 216, .85)), (6.4, (35.9, 196, .85)), (8.0, (30.6, 175.5, 1.1))], t)
    target = np.array([STATUE[0], STATUE[1], 11.0])
    look = unit(target - pos)
    pitch = ease([(0, -3.2), (3.0, -1.2), (8.0, .4)], t)
    az = np.degrees(np.arctan2(look[:, 0], look[:, 1]))
    look = np.array([direction(a, p) for a, p in zip(az, pitch)])
    return dict(name="street", pos=pos, look=look, lens=24.0, shutter=.18)


HEAD = 17.0  # cao mắt tượng


def take_statue():
    """Nửa đầu máy đi đúng trên đường thẳng nối mặt trời với đầu tượng nên mặt trời luôn nấp sau đầu, thành quầng sáng.
    Nửa sau vòng sang bên phải tượng: nắng viền vai và mũ, thấy mặt và cánh tay chỉ ra sông."""
    t = np.arange(int(12.5 * FPS)) / FPS
    s = sun("statue")
    away = SUN["statue"][0] - 180
    slope = math.tan(math.radians(SUN["statue"][1]))
    radius = ease([(0, 41.5), (3.0, 31.0), (5.8, 21.0), (9.0, 13.0), (12.5, 10.6)], t)
    az = away + ease([(0, 1.2), (3.4, .3), (5.2, 0), (6.6, 3.0), (9.6, 24), (12.5, 33)], t)
    ray = HEAD - .25 - radius * slope  # độ cao để mặt trời nằm đúng sau đầu
    z = ease([(0, 0), (5.6, 0), (8.6, 1), (12.5, 1)], t)
    z = ray * (1 - z) + z * ease([(0, 9.6), (8.0, 11.3), (12.5, 12.0)], t)  # đứng thấp hơn mặt tượng để nhìn lên
    pos = np.array([around_statue(a, r, max(1.5, h)) for a, r, h in zip(az, radius, z)])
    aim = np.array([around_statue(66, 1.0, 0)[:2]]) - STATUE  # về cuối ngắm lệch sang bàn tay
    w = ease([(0, 0), (7.0, 0), (11.0, 1.5), (12.5, 1.8)], t)[:, None]
    aim_z = ease([(0, 11.5), (4.0, 13.8), (8.0, 15.3), (12.5, 15.35)], t)
    look = unit(np.c_[STATUE + aim * w - pos[:, :2], aim_z - pos[:, 2]])
    return dict(name="statue", pos=smooth(pos, 6), look=unit(smooth(look, 6)), lens=30.0, shutter=.22)


HAND = np.array([2.32, -.50, 14.87])  # khớp ngón trỏ: lệch đông, lệch bắc so với trục tượng, độ cao; theo mô hình, khớp số đo từ ảnh trong 10 cm


def take_hand():
    """Mở bằng nửa thân tượng nghiêng, khép bằng một bàn tay nằm trọn trên trời: máy vừa tiến vừa ngước, nhà cửa tụt khỏi khung."""
    t = np.arange(int(6.0 * FPS)) / FPS
    hand = np.array([*(STATUE + HAND[:2]), HAND[2]])
    away = np.array([direction(a, p) for a, p in zip(ease([(0, 318), (6.0, 320)], t), ease([(0, 6.0), (2.4, 10.0), (6.0, 23.0)], t))])
    pos = hand - away * ease([(0, 6.3), (3.6, 4.4), (6.0, 2.9)], t)[:, None]
    side = unit(np.cross(away, [0, 0, 1.0]))
    aim = hand + side * ease([(0, -.50), (6.0, .42)], t)[:, None] + np.outer(ease([(0, .95), (6.0, .12)], t), [0, 0, 1.0])
    return dict(name="hand", pos=smooth(pos, 6), look=unit(smooth(unit(aim - pos), 6)), lens=30.0, shutter=.35)


def take_water():
    t = np.arange(int(8.0 * FPS)) / FPS
    pos = curve([(0, (252, 119.6, .55)), (4.0, (245.6, 121.0, .50)), (8.0, (239.4, 122.4, .75))], t)
    look = np.array([direction(279.0, 3.0 + .25 * v) for v in t])
    return dict(name="water", pos=pos, look=look, lens=24.0, shutter=.25)


TAKES = [take_river, take_bridge, take_mirror, take_street, take_statue]
FILMS = dict(opening=TAKES, ending=[take_hand, take_water])


# ---------------------------------------------------------------- chim Lạc
BIRD_SCALE = 1.5


def _heading(vel, sigma=6):
    v = smooth(vel, sigma)
    return np.unwrap(np.arctan2(v[:, 0], v[:, 1])), np.arctan2(v[:, 2], np.linalg.norm(v[:, :2], axis=1) + .5)


def _beside(take, ahead, side, above_ground, ground):
    """Bay cùng máy: ahead, side tính theo hướng nhìn của máy; cao tính từ mặt đường."""
    f = unit(take["look"] * [1, 1, 0])
    r = np.stack([f[:, 1], -f[:, 0], 0 * f[:, 0]], 1)
    q = take["pos"] + f * ahead[:, None] + r * side[:, None]
    q[:, 2] = ground + above_ground
    return q


def _casting(shadow_xy, height, sun_dir):
    """Chỗ chim phải bay để bóng rơi đúng shadow_xy."""
    return np.c_[shadow_xy + sun_dir[:2] / sun_dir[2] * height[:, None], height]


def bird_for(take):
    """Vị trí, hướng (phương vị, dốc, nghiêng), nhịp cánh của chim trong một cú máy, và cách chim được thấy."""
    p, n, name = take["pos"], len(take["pos"]), take["name"]
    t = np.arange(n) / FPS
    seen = dict(mirror=False, shadow=False)
    halo, halo_pos = np.zeros(n), p + np.array([0, 0, 200.0])
    bank, glow = np.zeros(n), np.ones(n)
    flap, raised = np.full(n, .8), None
    if name == "water":  # lần đầu thấy thẳng: lướt qua từ sau vai trái, sát nước, lượn một vòng rồi bay vào giữa mặt trời
        s = sun("water")
        flat = np.array([s[0], s[1]]) / np.linalg.norm(s[:2])
        right = np.array([flat[1], -flat[0]])
        route = curve([(0, (-7, -9.5, 4.4)), (.8, (1.8, -6.4, 3.5)), (1.8, (10, -2.6, 2.9)), (3.0, (18, 1.7, 2.9)), (4.4, (27, 3.3, 5.0)), (5.8, (35, .8, 9.2)), (8.0, (45, 0, 12.0))], t)
        q = np.c_[p[:, :2] + flat * route[:, :1] + right * route[:, 1:2], route[:, 2]]
        flap = ease([(0, .55), (1.8, .75), (4.0, 1.0), (6.0, .60), (8.0, .45)], t)
        glow = ease([(0, 1), (2.3, 1), (3.1, .14), (4.0, .03), (8.0, .02)], t)  # vào giữa mặt trời thì bụi vàng cũng thành bóng đen
        seen.update(mirror=True, shadow=True, direct=True)
    elif name in ("river", "hand"):  # chưa có dấu hiệu gì
        q = p + np.array([0, 0, 60.0])
    elif name == "bridge":  # ánh vàng lướt trong vũng nước phía trước; vào vệt nắng thì bóng cánh quét qua đường
        deck = np.array([deck_height(_TOWER_DIST - a) for a in _along_bridge(p)])
        spot = _beside(take, ease([(0, 50), (1.8, 34), (3.4, 23), (4.8, 15), (6.0, 12), (8.6, 13)], t), ease([(0, -2.5), (3.4, -.8), (8.6, .8)], t), 0 * t, deck)  # xa theo độ cao máy để bóng luôn nằm trong khung
        q = _casting(spot[:, :2], ease([(0, 6), (3.4, 4.6), (8.6, 4.2)], t), sun("bridge"))
        q[:, 2] += deck
        flap = ease([(0, .75), (8.6, .95)], t)
        seen.update(mirror=True, shadow=True)
    elif name == "mirror":  # trên đường nối máy ảo sau gương với một điểm trời phía đông, lớn dần
        out3 = np.array([*GLASS_OUT, 0])
        virtual = p - 2 * ((p[:, :2] - GLASS_A) @ GLASS_OUT)[:, None] * out3
        path = ease([(0, 120), (3.0, 66), (5.2, 36), (7.2, 22.0), (9.0, 17.6)], t)
        q = virtual + REVEAL * path[:, None]
        q[:, :2] += GLASS_ALONG * ease([(0, -7), (4, -2.6), (9.0, .4)], t)[:, None]
        flap = ease([(0, .95), (5.4, .8), (7.0, .42), (9.0, .10)], t)
        raised = math.pi / 2 + .35  # tới lúc ngắm thì cánh đang giương cao và lượn
        halo = ease([(0, 0), (4.4, 0), (7.2, 1), (9.0, 1)], t)
        halo_pos = virtual + REVEAL * (path[:, None] + 2.4)
        seen["mirror"] = True
    elif name == "street":  # bay thấp phía trước: ảnh trong vũng nước, bóng khi qua vệt nắng
        q = _beside(take, ease([(0, 15), (3.0, 17), (8.0, 19)], t), ease([(0, 2.4), (3.0, .4), (5.6, -1.2), (8.0, .6)], t), ease([(0, 4.5), (3.0, 3.0), (8.0, 3.2)], t), 0.0)
        flap = ease([(0, .7), (8.0, 1.0)], t)
        seen.update(mirror=True, shadow=True)
    else:  # statue: bóng cánh quét ngang dải nắng trước bệ tượng một lần rồi đi
        s = sun("statue")
        away = np.array([-s[0], -s[1]]) / np.linalg.norm(s[:2])
        across = np.array([away[1], -away[0]])
        ground = STATUE + away * ease([(0, 14), (3.2, 8.5), (12.5, 8.5)], t)[:, None] + across * ease([(0, -26), (3.6, 16), (12.5, 130)], t)[:, None]
        q = _casting(ground, ease([(0, 9), (12.5, 10)], t), s)
        seen["shadow"] = True
    if name == "mirror":  # nghiêng ba phần tư vào kính, dang ngực
        yaw, pit = np.full(n, math.atan2(-GLASS_ALONG[0], -GLASS_ALONG[1]) + math.radians(20)), np.full(n, math.radians(15))
    else:
        yaw, pit = _heading(np.gradient(q, axis=0) * FPS)
    if name == "water":  # nghiêng cánh vào vòng lượn, để máy thấy cả sải cánh
        speed = np.linalg.norm(np.gradient(q, axis=0), axis=1) * FPS
        bank = smooth(np.clip(-1.7 * np.gradient(yaw) * FPS * speed / 9.8, -.75, .75), 5)
        pit = pit + ease([(0, 0), (3.6, 0), (5.6, .55), (8.0, .60)], t)  # ngửng lên trước mặt trời: thấy trọn cánh, cổ, đuôi như trên mặt trống
    phase = 2 * math.pi * np.cumsum(flap) / FPS
    if raised is not None:
        phase += raised - phase[-1]
    q[:, 2] += .10 * np.sin(phase)  # thân nhún theo nhịp cánh
    return dict(pos=q, yaw=yaw, pitch=pit, bank=bank, phase=phase, halo=halo, halo_pos=halo_pos, glow=glow, seen=seen)


def _along_bridge(p):
    a, b = np.array(on_bridge(0, 0, 0)[:2]), np.array(on_bridge(100, 0, 0)[:2])
    return (p[:, :2] - a) @ ((b - a) / np.linalg.norm(b - a))


# ---------------------------------------------------------------- ghép
def build(statue_xy=None, film="opening"):
    """Trả về mọi mảng theo từng khung. cuts: khung đầu (tính từ 0) của mỗi cú máy."""
    global STATUE
    if statue_xy is not None:
        STATUE = np.array(statue_xy, float)
    takes = [f() for f in FILMS[film]]
    birds = [bird_for(k) for k in takes]
    count = [len(k["pos"]) for k in takes]
    cuts = [0, *np.cumsum(count)[:-1].tolist()]
    span = lambda key, src: np.concatenate([np.full(c, k[key]) if np.isscalar(k[key]) else k[key] for k, c in zip(src, count)])
    return dict(frames=sum(count), cuts=cuts, names=[k["name"] for k in takes], count=count, pos=span("pos", takes), look=span("look", takes),
                lens=span("lens", takes), shutter=span("shutter", takes),
                bird=dict(pos=span("pos", birds), yaw=span("yaw", birds), pitch=span("pitch", birds), bank=span("bank", birds), halo=span("halo", birds), halo_pos=span("halo_pos", birds), phase=span("phase", birds), glow=span("glow", birds),
                          seen=[b["seen"] for b in birds]))


def report(path):
    """Số đo độ êm: tốc độ, tốc độ xoay hướng nhìn, độ trôi của nền xa, theo từng cú máy."""
    print(f"{path['frames']} khung, {path['frames'] / FPS:.1f} giây")
    print(f"{'cú máy':<8}{'từ':>7}{'dài':>6}{'m/s':>12}{'thấp nhất m':>13}{'xoay °/s':>10}{'nền xa px/khung':>17}{'mm':>5}")
    for name, c, n in zip(path["names"], path["cuts"], path["count"]):
        p, d, f = path["pos"][c:c + n], path["look"][c:c + n], path["lens"][c] / SENSOR * 1280
        v = np.linalg.norm(np.diff(p, axis=0), axis=1) * FPS
        w = np.degrees(np.arccos(np.clip((d[1:] * d[:-1]).sum(1), -1, 1))) * FPS
        print(f"{name:<8}{c / FPS:>6.1f}s{n / FPS:>5.1f}s{v.min():>6.1f}-{v.max():<5.1f}{p[:, 2].min():>12.2f}{w.max():>10.1f}{np.radians(w.max()) / FPS * f:>17.1f}{path['lens'][c]:>5.0f}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    report(build(film=sys.argv[1] if len(sys.argv) > 1 else "opening"))
