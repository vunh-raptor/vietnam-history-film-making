"""Đường máy quay và đường bay của chim Lạc trong đoạn mở đầu và đoạn kết tập 1. Thuần numpy, chạy riêng để xem số đo:

    python flight_path.py [opening|ending]

Trục x = đông, y = bắc, z = cao (mét); gốc là công trường Mê Linh.

Máy quay là máy hành động bình thường, KHÔNG phải mắt chim: chân trời luôn thẳng, máy xoay chậm. Cảm giác nhanh chậm
đến từ độ cao và tốc độ, không đến từ xoay máy.

Đoạn mở đầu là MỘT cú bay duy nhất, không có chỗ cắt nào. Hàm route() ghi từng mốc: vị trí, tốc độ, hướng nhìn. Sáu chặng:
  bank    đầu cầu Ba Son bên Thủ Thiêm: hàng cây, mặt sông, Landmark 81; máy gần như đứng yên rồi quay về trục cầu
  bridge  đi hết chiều dài cầu, sát mặt cầu, nhìn thẳng theo trục cầu
  turn    hết sông thì rẽ trái theo nhánh N1 xuống Tôn Đức Thắng: thân máy và góc nhìn cùng quay, không trượt ngang
  mirror  đi theo trục đường; tới tòa nhà kính mới quay góc nhìn sang mặt kính, chim và quầng trống đồng hiện ra trong gương
  street  quay lại trục đường, đổ xuống Tôn Đức Thắng, sà sát đường, rồi vọt lên về phía công trường
  statue  lượn quanh tượng: mặt trời trượt ra sau đầu, rồi tới chỗ thấy mặt và tay chỉ

Suốt cú bay chỉ có một mặt trời đứng yên. Mặt đường khô, không có nước. Chim bay cùng máy nhưng không bao giờ thấy trực tiếp:
chỉ thấy ảnh trong mặt kính và bóng trên đường. Tới cú cuối cùng của phim nó mới ra khỏi gương.

Đoạn kết (film="ending") có hai cú, nối bằng cắt cứng:
  hand    bên phải tượng, nhìn về phía nắng: cánh tay chỉ là dáng đen trên trời vàng, máy vừa tiến vừa ngước
  water   máy sát mặt sông, nhìn về phía nắng, lần đầu thấy thẳng con chim: lướt qua từ sau vai trái rồi dang cánh giữa mặt trời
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

# (phương vị, độ cao) của mặt trời. Chiều 16 tháng 4 (ngày 9-4-1288 lịch Julius của trận Bạch Đằng, tính theo lịch nay), khoảng
# 4 giờ 40 chiều. Ở độ cao này nắng nằm trên sông lúc xuất phát, mặt cầu nằm trong bóng, và mặt trời đứng đúng sau đầu tượng.
EVENING = (276.5, 19.5)
SUN = dict(bank=EVENING, bridge=EVENING, turn=EVENING, mirror=EVENING, street=EVENING, statue=EVENING, hand=(276.5, 17.0), water=(276.5, 14.0))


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


def _azimuth(v):
    return np.degrees(np.arctan2(v[..., 0], v[..., 1])) % 360


BRIDGE_AZ = float(_azimuth(np.subtract(on_bridge(180, 0, 0), on_bridge(-120, 0, 0))))  # hướng trục cầu nhìn về Quận 1
TURN_FROM, TURN_RADIUS = (176.7, -6.2), 88.0  # vòng rẽ trái: bắt đầu ở đâu trên cầu, bán kính; tâm vòng nằm phía trong nhánh N1


def turning(turned, z):
    """Trên vòng rẽ trái từ cầu xuống Tôn Đức Thắng, khi đã rẽ được turned độ."""
    left = lambda az: np.array([-math.cos(math.radians(az)), math.sin(math.radians(az))])
    p = np.array(on_bridge(*TURN_FROM, 0)[:2]) + TURN_RADIUS * (left(BRIDGE_AZ) - left(BRIDGE_AZ - turned))
    return (*p, z)


# Riverfront Financial Centre: mặt kính phẳng nhìn ra sông, dài 40 m.
GLASS_A, GLASS_B = np.array([64.05, 401.24]), np.array([74.03, 440.22])
GLASS_ALONG = (GLASS_B - GLASS_A) / np.linalg.norm(GLASS_B - GLASS_A)
GLASS_OUT = np.array([GLASS_ALONG[1], -GLASS_ALONG[0]])


def before_glass(along, out, z):
    return (*(GLASS_A + GLASS_ALONG * along + GLASS_OUT * out), z)


def along_glass(p):
    """Đang ở mét thứ mấy dọc mặt kính, tính từ đầu phía nam."""
    return (p[..., :2] - GLASS_A) @ GLASS_ALONG


def in_glass(p):
    """Ảnh của p sau mặt kính; ngược lại, chỗ phải đứng thật để ảnh nằm ở p."""
    q = np.array(p, float)
    q[..., :2] -= 2 * ((q[..., :2] - GLASS_A) @ GLASS_OUT)[..., None] * GLASS_OUT
    return q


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


REVEAL_AZ = 252.0  # nhìn vào kính theo phương vị này thì soi thấy khoảng trời trống phía hạ lưu, trên bờ Thủ Thiêm thấp nhà
REVEAL = direction(2 * float(_azimuth(GLASS_ALONG)) - REVEAL_AZ, 4.6)  # cũng hướng ấy, nhìn từ máy ảo sau gương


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


# ---------------------------------------------------------------- cú bay mở đầu
HEAD = 17.0  # cao mắt tượng
STATUE_AZ, ROAD_AZ = None, "road"  # trong cột phương vị: khóa vào tượng; nhìn theo đường bay, đường rẽ tới đâu góc nhìn quay tới đó
LOOK_AHEAD = .6  # giây: nhìn vào khúc cua sớm chừng này, như người cầm lái


def sun_line(radius):
    """Độ cao để từ khoảng cách này mặt trời nằm đúng sau đầu tượng."""
    return HEAD - .25 - radius * math.tan(math.radians(EVENING[1]))


def route():
    """(chặng bắt đầu ở mốc này, vị trí, tốc độ m/s, phương vị nhìn, ngẩng). Phương vị trên 360 chỉ để số giảm đều khi quay trái."""
    deck = lambda ahead, side, above: on_bridge(ahead, side, above, True)
    turn, glass, near = turning, before_glass, around_statue
    return [
        ("bank", deck(-128.5, 8.7, 7.5), .5, 377, 2.0),
        ("", deck(-126.5, 8.6, 7.5), .7, 372, 2.1),
        ("", deck(-122, 8.2, 7.3), 2.6, 357.5, 2.3),
        ("", deck(-111, 7.2, 6.8), 6.2, 338.5, 2.6),
        ("", deck(-92, 4.6, 5.9), 11.0, 319.5, 2.8),
        ("bridge", deck(-62, .4, 4.5), 16.0, 303, 2.4),
        ("", deck(-30, -3.8, 3.0), 19.0, BRIDGE_AZ, 2.0),
        ("", deck(2, -5.3, 2.0), 21.0, BRIDGE_AZ, 1.6),
        ("", deck(50, -5.5, 1.5), 22.5, BRIDGE_AZ, 1.0),
        ("", deck(110, -5.5, 1.4), 22.5, BRIDGE_AZ, .4),
        ("", deck(150, -5.7, 1.9), 21.0, ROAD_AZ, 0),
        ("turn", turn(0, 16.0), 18.8, ROAD_AZ, -1.0),
        ("", turn(15, 19.3), 17.4, ROAD_AZ, -2.4),
        ("", turn(30, 22.0), 16.6, ROAD_AZ, -3.6),
        ("", turn(45, 23.8), 16.2, ROAD_AZ, -4.2),
        ("", turn(60, 25.0), 15.8, ROAD_AZ, -4.2),
        ("", turn(75, 25.9), 15.2, ROAD_AZ, -3.8),
        ("", turn(90, 26.4), 14.2, ROAD_AZ, -3.2),
        ("mirror", glass(83, 13.6, 26.6), 12.4, ROAD_AZ, -2.4),
        ("", glass(66, 11.6, 26.6), 9.8, 207, -.6),
        ("", glass(50, 9.8, 26.5), 7.0, 228, 2.1),
        ("", glass(38, 8.8, 26.4), 5.4, 244.5, 4.1),
        ("", glass(30, 8.4, 26.4), 4.6, REVEAL_AZ, 4.6),
        ("", glass(22, 8.2, 26.3), 4.2, REVEAL_AZ, 4.6),
        ("", glass(14.5, 8.3, 26.1), 4.6, 247.5, 4.0),
        ("", glass(6, 9.0, 25.3), 6.4, 235, 1.0),
        ("street", glass(-3.5, 11.0, 23.2), 9.2, 220, -3.6),
        ("", glass(-14, 14.8, 18.4), 13.2, 208, -7.4),
        ("", glass(-26, 19.4, 11.9), 16.8, 201, -8.4),
        ("", glass(-41, 23.0, 5.6), 19.6, 197.5, -6.6),
        ("", glass(-61, 24.4, 2.1), 21.0, 195.5, -3.2),
        ("", (66.8, 315, 1.05), 21.5, STATUE_AZ, -1.6),
        ("", (59.6, 286, .85), 21.0, STATUE_AZ, -.9),
        ("", (48.0, 242, .85), 21.0, STATUE_AZ, -.4),
        ("", (41.2, 216, .85), 20.5, STATUE_AZ, 0),
        ("", (35.9, 196, .88), 20.5, STATUE_AZ, .3),
        ("", (30.6, 175.5, 1.1), 22.0, STATUE_AZ, .3),
        ("", (25.2, 156, 2.3), 25.0, STATUE_AZ, -.2),
        ("", (19.6, 133, 5.2), 29.0, STATUE_AZ, -1.2),
        ("", (15.6, 108, 7.8), 30.0, STATUE_AZ, -1.4),
        ("", (13.2, 80, 8.6), 27.0, STATUE_AZ, -.6),
        ("", (13.2, 54, 7.4), 20.5, STATUE_AZ, 1.2),
        ("statue", (14.6, 30, 5.4), 15.0, STATUE_AZ, 4.2),
        ("", near(51, 44, 3.9), 11.5, STATUE_AZ, 8.2),
        ("", near(68, 36.5, 3.9), 8.6, STATUE_AZ, 11.4),
        ("", near(82.5, 29.5, 5.9), 6.0, STATUE_AZ, 12.6),
        ("", near(96.5, 22.5, sun_line(22.5)), 3.5, STATUE_AZ, 13.6),
        ("", near(109, 16.8, 10.7), 2.7, STATUE_AZ, 14.6),
        ("", near(121, 12.8, 11.7), 1.9, STATUE_AZ, 15.6),
        ("", near(130, 10.6, 12.0), .9, STATUE_AZ, 17.4),
    ]


def _heading_of(pos):
    """Phương vị của đường bay ở từng khung, sớm hơn LOOK_AHEAD giây; liền mạch, không nhảy ở mốc 360."""
    way = np.degrees(np.unwrap(np.radians(_azimuth(np.gradient(smooth(pos, 8), axis=0)))))
    frames = np.arange(len(pos))
    return np.interp(frames + LOOK_AHEAD * FPS, frames, way)


def take_flight():
    """Đường cong trơn qua mọi mốc của route(), chạy đúng tốc độ ghi ở từng mốc."""
    names, points, speed, look_az, look_pitch = zip(*route())
    points = np.array(points, float)
    knots = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1) ** .5)]
    line = CubicSpline(knots, points, bc_type="natural")(np.linspace(0, knots[-1], 40000))
    way = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
    way_at = np.interp(knots, np.linspace(0, knots[-1], 40000), way)
    pace = 1 / PchipInterpolator(way_at, speed)(way)
    clock = np.r_[0, np.cumsum(np.diff(way) * .5 * (pace[1:] + pace[:-1]))]
    marks = np.interp(way_at, way, clock)  # giây đi qua từng mốc
    t = np.arange(int(clock[-1] * FPS)) / FPS
    pos = smooth(np.stack([np.interp(np.interp(t, clock, way), way, line[:, k]) for k in range(3)], 1), 6)
    to_statue, road = (lambda p: _azimuth(np.append(STATUE, 0) - p)), _heading_of(pos)
    share = lambda kind: ease([(m, float(a is kind)) for m, a in zip(marks, look_az)], t)
    known = [to_statue(p) if a is STATUE_AZ else np.interp(m, t, road) if a is ROAD_AZ else a for m, p, a in zip(marks, points, look_az)]
    on_statue, on_road = share(STATUE_AZ), share(ROAD_AZ)
    aside = ease([(0, 0), (marks[-4], 0), (marks[-1], 8.0)], t)  # cuối cú ngắm lệch sang bàn tay, chừa trời bên phải cho tên phim
    az = smooth(ease(list(zip(marks, known)), t) * (1 - on_statue - on_road) + to_statue(pos) * on_statue + road * on_road + aside, 9)
    pitch = smooth(ease(list(zip(marks, look_pitch)), t), 9)
    look = np.array([direction(a, p) for a, p in zip(az, pitch)])
    phases = [(n, int(round(m * FPS))) for n, m in zip(names, marks) if n]
    lens = ease([(0, 25.0), (marks[names.index("statue")], 25.0), (marks[-1], 30.0)], t)
    return dict(name="flight", phases=phases, pos=pos, look=look, lens=lens, shutter=.22, marks=marks)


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


FILMS = dict(opening=[take_flight], ending=[take_hand, take_water])


# ---------------------------------------------------------------- chim Lạc
BIRD_SCALE = 1.5
MIRROR_TURN = 52  # độ: trong gương chim xoay về phía máy chừng này so với hướng bay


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
    """Vị trí, hướng (phương vị, dốc, nghiêng), nhịp cánh của chim trong một chặng, và cách chim được thấy."""
    p, n, name = take["pos"], len(take["pos"]), take["name"]
    t, k = np.arange(n) / FPS, np.linspace(0, 1, n)  # k: phần đã đi của chặng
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
    elif name in ("bank", "bridge", "turn", "hand"):  # chưa có dấu hiệu gì
        q = p + np.array([0, 0, 60.0])
    elif name == "mirror":  # chỉ thấy trong kính. Đặt ẢNH của chim theo hướng nhìn, tính theo chỗ máy đang đứng dọc mặt kính, rồi soi ngược ra chỗ chim bay
        at = lambda *keys: ease([(-a, v) for a, v in keys], -along_glass(p))
        image_az = at((90, 272), (46, 270), (38, 261), (30, 255.5), (18, 253), (11, 246), (4, 231), (-3, 214))  # vào khung từ bên phải, ra giữa, rồi vượt lên trước về phía trục đường
        image_up = at((90, 4.6), (38, 4.0), (28, 5.0), (16, 5.0), (4, 3.0), (-3, 2.0))
        away = at((90, 27), (46, 25), (34, 20.0), (27, 17.8), (17, 17.4), (10, 19.5), (-3, 34))
        q = in_glass(p + np.array([direction(a, e) for a, e in zip(image_az, image_up)]) * away[:, None])
        flap = at((90, .95), (36, .85), (28, .40), (23, .10), (17, .12), (11, .8), (-3, 1.1))
        raised = int(np.argmin(abs(along_glass(p) - 22.0))) / (n - 1)  # tới lúc ngắm thì cánh đang giương cao và lượn
        halo = at((90, 0), (33, 0), (25.5, 1), (15, 1), (6, 0), (-3, 0))
        halo_pos = q + REVEAL * 2.4
        seen["mirror"] = True
    elif name == "street":  # bay thấp phía trước: chỉ còn cái bóng khi qua vệt nắng
        q = _beside(take, ease([(0, 15), (.35, 20), (1, 20)], k), ease([(0, 2.4), (.35, .4), (.6, -1.2), (1, .6)], k), ease([(0, 4.5), (.35, 3.0), (1, 3.2)], k), 0.0)
        flap = ease([(0, .7), (1, 1.0)], k)
        seen["shadow"] = True
    else:  # statue: bóng cánh quét ngang dải nắng trước bệ tượng một lần rồi đi
        s = sun("statue")
        away = np.array([-s[0], -s[1]]) / np.linalg.norm(s[:2])
        across = np.array([away[1], -away[0]])
        ground = STATUE + away * ease([(0, 14), (3.2, 8.5), (12.5, 8.5)], t)[:, None] + across * ease([(0, -26), (3.6, 16), (12.5, 130)], t)[:, None]
        q = _casting(ground, ease([(0, 9), (12.5, 10)], t), s)
        seen["shadow"] = True
    yaw, pit = _heading(np.gradient(q, axis=0) * FPS)
    if name == "mirror":  # nghiêng ba phần tư vào kính, dang ngực; lúc vượt lên trước thì lại bay thẳng
        turn = at((90, 0), (40, .4), (29, 1), (15, 1), (4, .2), (-3, 0))
        yaw, pit = yaw + math.radians(MIRROR_TURN) * turn, pit * (1 - turn) + math.radians(15) * turn
    if name == "water":  # nghiêng cánh vào vòng lượn, để máy thấy cả sải cánh
        speed = np.linalg.norm(np.gradient(q, axis=0), axis=1) * FPS
        bank = smooth(np.clip(-1.7 * np.gradient(yaw) * FPS * speed / 9.8, -.75, .75), 5)
        pit = pit + ease([(0, 0), (3.6, 0), (5.6, .55), (8.0, .60)], t)  # ngửng lên trước mặt trời: thấy trọn cánh, cổ, đuôi như trên mặt trống
    phase = 2 * math.pi * np.cumsum(flap) / FPS
    if raised is not None:
        phase += math.pi / 2 + .35 - phase[int(raised * (n - 1))]
    q[:, 2] += .10 * np.sin(phase)  # thân nhún theo nhịp cánh
    return dict(pos=q, yaw=yaw, pitch=pit, bank=bank, phase=phase, halo=halo, halo_pos=halo_pos, glow=glow, seen=seen)


# ---------------------------------------------------------------- ghép
def _phases(take):
    """Chia một cú máy liền thành các chặng để đặt chim và ánh sáng; đường máy không đổi."""
    if "phases" not in take:
        return [take]
    starts = [f for _, f in take["phases"]] + [len(take["pos"])]
    return [dict(name=n, pos=take["pos"][a:b], look=take["look"][a:b]) for (n, a), b in zip(take["phases"], starts[1:])]


def build(statue_xy=None, film="opening"):
    """Trả về mọi mảng theo từng khung.

    cuts: khung đầu (tính từ 0) của mỗi cú máy, chỗ hình cắt thật. Đoạn mở đầu chỉ có một cú.
    phases, starts, count: tên, khung đầu, độ dài của từng chặng. Máy đi liền qua các chặng; chỉ những thứ đang khuất hình
    (chim, quầng trống, dải lá) mới được đổi ở đầu chặng."""
    global STATUE
    if statue_xy is not None:
        STATUE = np.array(statue_xy, float)
    takes = [f() for f in FILMS[film]]
    parts = [q for k in takes for q in _phases(k)]
    birds = [bird_for(q) for q in parts]
    first = lambda items: [0, *np.cumsum([len(k["pos"]) for k in items])[:-1].tolist()]
    span = lambda key, src: np.concatenate([np.full(len(k["pos"]), k[key]) if np.isscalar(k[key]) else k[key] for k in src])
    return dict(film=film, frames=sum(len(k["pos"]) for k in takes), cuts=first(takes), phases=[q["name"] for q in parts], starts=first(parts), count=[len(q["pos"]) for q in parts],
                **{key: span(key, takes) for key in ("pos", "look", "lens", "shutter")},
                bird=dict({key: span(key, birds) for key in ("pos", "yaw", "pitch", "bank", "halo", "halo_pos", "phase", "glow")}, seen=[b["seen"] for b in birds]))


def per_frame(path, table, soft=1.2):
    """Giá trị ghi theo chặng thành giá trị theo khung. Trong cùng một cú máy thì chuyển êm (soft: giây), qua chỗ cắt thì đổi ngay.
    Một chặng có thể ghi một số, hoặc một dãy số rải đều từ đầu tới cuối chặng."""
    spread = lambda v, n: np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(v)), v) if hasattr(v, "__len__") else np.full(n, float(v))
    raw = np.concatenate([spread(table[name], n) for name, n in zip(path["phases"], path["count"])])
    edges = [*path["cuts"], path["frames"]]
    return np.concatenate([smooth(raw[a:b], int(soft * FPS / 2)) if raw[a:b].min() < raw[a:b].max() else raw[a:b] for a, b in zip(edges, edges[1:])])


def report(path):
    """Số đo độ êm theo từng chặng: tốc độ, tốc độ xoay hướng nhìn, độ trôi của nền xa."""
    print(f"{path['frames']} khung, {path['frames'] / FPS:.1f} giây, {len(path['cuts'])} cú máy")
    print(f"{'chặng':<8}{'từ':>7}{'dài':>6}{'m/s':>12}{'thấp nhất m':>13}{'xoay °/s':>10}{'nền xa px/khung':>17}{'mm':>5}")
    for name, c, n in zip(path["phases"], path["starts"], path["count"]):
        p, d, f = path["pos"][c:c + n], path["look"][c:c + n], path["lens"][c] / SENSOR * 1280
        v = np.linalg.norm(np.diff(p, axis=0), axis=1) * FPS
        w = np.degrees(np.arccos(np.clip((d[1:] * d[:-1]).sum(1), -1, 1))) * FPS
        print(f"{name:<8}{c / FPS:>6.1f}s{n / FPS:>5.1f}s{v.min():>6.1f}-{v.max():<5.1f}{p[:, 2].min():>12.2f}{w.max():>10.1f}{np.radians(w.max()) / FPS * f:>17.1f}{path['lens'][c]:>5.0f}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    report(build(film=sys.argv[1] if len(sys.argv) > 1 else "opening"))
