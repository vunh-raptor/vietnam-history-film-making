"""Hậu kỳ màu của tập 1. Mỗi bộ màu nhận ảnh BGR 8 bit và số khung (để hạt phim đổi theo khung).

    python grade.py <bộ màu> <ảnh vào> <ảnh ra> [số khung] [nguồn]     bộ màu: opening, ending, orbit, history

Số khung cho biết mặt trời nằm ở đâu trong ảnh để kéo tia nắng: đoạn mở đầu tính từ đường máy, phần lịch sử đọc
render/meta/<nguồn>.json do history_shot.py ghi ra."""
import functools
import json
import os
import sys

import cv2
import numpy as np

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scenes", "flight"))


def _linear(im):
    return (im[..., ::-1].astype("f4") / 255) ** 2.2


def _back(f):
    return (np.clip(f, 0, 1) ** (1 / 2.2) * 255 + .5).astype("u1")[..., ::-1]


def _bloom(f, start, tint, near=.12, far=.10):
    """Quang sáng của ống kính quanh chỗ rất sáng; không phủ lên cả khung."""
    w = f.shape[1]
    hot = np.clip(f - start, 0, None)
    return f + (cv2.GaussianBlur(hot, (0, 0), w * .008) * near + cv2.GaussianBlur(hot, (0, 0), w * .040) * far) * np.array(tint, "f4")


def _luma(o):
    return (o * np.array([.2126, .7152, .0722], "f4")).sum(2, keepdims=True)


def _deepen(f, black):
    """Kéo mức đen xuống mà không cắt cụt: chỗ tối dần thì tối êm, không gãy thành một vạch."""
    return f * f * (1 + black) / (f + black)


def _curve(o, strength):
    return o + strength * (o * o * (3 - 2 * o) - o)


@functools.lru_cache(8)
def _corners(h, w, vignette):
    """Bốn góc tối dần."""
    y, x = np.mgrid[:h, :w].astype("f4")
    return (1 - vignette * (((x - w / 2) / w) ** 2 + ((y - h / 2) / w) ** 2))[..., None]


def _finish(o, frame, vignette, grain, sharpen):
    h, w = o.shape[:2]
    if sharpen:
        o = o + sharpen * (o - cv2.GaussianBlur(o, (0, 0), 1.0 * w / 1280))
    o = o * _corners(h, w, vignette)
    if grain:
        g = cv2.GaussianBlur(np.random.default_rng(frame).normal(size=(h, w)).astype("f4"), (0, 0), .7)
        o = o + g[..., None] * grain * np.clip(1 - abs(2 * _luma(o) - 1), 0, 1) ** .6
    return (np.clip(o, 0, 1) * 255 + .5).astype("u1")[..., ::-1]


def _tint(o, table):
    """Dời sắc theo độ sáng: table = [(độ sáng L, thêm vào a*, thêm vào b*)]. Vùng rất rực (lá, đèn) gần như giữ nguyên."""
    lab = cv2.cvtColor(np.clip(o, 0, 1).astype("f4"), cv2.COLOR_RGB2LAB)
    level, da, db = zip(*table)
    keep = np.clip(1.6 - np.hypot(lab[..., 1], lab[..., 2]) / 38, .12, 1)
    lab[..., 1] += np.interp(lab[..., 0], level, da).astype("f4") * keep
    lab[..., 2] += np.interp(lab[..., 0], level, db).astype("f4") * keep
    return cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)


def _amber(o, amount, start=9):
    """Lửa và da dưới lửa ngả hổ phách, không ngả đỏ gạch. Vải đỏ thật (góc sắc dưới 35 độ) gần như giữ nguyên."""
    lab = cv2.cvtColor(np.clip(o, 0, 1).astype("f4"), cv2.COLOR_RGB2LAB)
    a = lab[..., 1]
    fire = np.clip((np.degrees(np.arctan2(lab[..., 2], a)) - 34) / 12, 0, 1)
    lab[..., 1] = a - amount * fire * fire * (3 - 2 * fire) * np.clip(a - start, 0, None)
    return cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)


# Đo từ ba ảnh mốc MOOD_* đã được duyệt: bóng tối ngả nâu tím (a* 10, b* 5-12), vùng sáng vàng mật (a* 3-6, b* 18).
ENDING_TINT = [(5, 4.0, -5.0), (25, 4.6, -4.0), (39, 3.6, -5.5), (53, 2.0, -5.0), (67, 1.6, .5), (81, 2.6, 6.0), (93, 1.4, 9.0), (100, 0, 6.0)]


@functools.lru_cache(None)
def _city_path(film):
    import flight_path
    return flight_path, flight_path.build(film=film)


def sun_on_screen(frame, film="opening"):
    """Vị trí mặt trời trong khung của đoạn thành phố, theo tỉ lệ bề ngang và bề cao ảnh; None nếu ở sau máy hoặc quá xa khung."""
    ip, path = _city_path(film)
    i = min(max(frame, 1), path["frames"]) - 1
    phase = path["phases"][np.searchsorted(path["starts"], i, "right") - 1]
    f = path["look"][i]
    r = np.cross(f, [0, 0, 1.0])
    r /= np.linalg.norm(r)
    s = ip.sun(phase)
    depth = s @ f
    if depth < .35:
        return None
    k = path["lens"][i] / ip.SENSOR
    x, y = .5 + k * (s @ r) / depth, .5 - k * (s @ np.cross(r, f)) / depth * 1280 / 536
    return (x, y) if -.25 < x < 1.25 and -.5 < y < 1.3 else None


def _shafts(f, sun, strength, color=(1.0, .76, .42), threshold=.45, over_dark=1.0):
    """Tia nắng: kéo vùng trời sáng quanh mặt trời ra xa theo phương tỏa tròn; vật chắn nắng để lại dải tối.
    over_dark < 1: người và vật đen đứng gần máy giữ nguyên độ đen, tia nắng chỉ nằm trên trời, sương và nước."""
    h, w = f.shape[:2]
    cx, cy = sun[0] * w, sun[1] * h
    y, x = np.mgrid[:h, :w].astype("f4")
    near = np.exp(-(((x - cx) ** 2 + (y - cy) ** 2) / (.17 * w) ** 2))
    ray = np.clip((_luma(f)[..., 0] - threshold) / .4, 0, 1) * near
    for k in range(7):  # 128 mẫu chồng nhau, kéo dài khoảng 0,6 bề ngang ảnh
        z = 1 + .0085 * 2 ** k
        ray = .5 * (ray + cv2.warpAffine(ray, np.array([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)]], "f4"), (w, h)))
    if over_dark < 1:
        light = cv2.GaussianBlur(_luma(f), (0, 0), w * .0012)
        ray = ray * (over_dark + (1 - over_dark) * np.clip((light - .015) / .10, 0, 1))
    return f + strength * ray[..., None] * np.array(color, "f4") * (1 - np.clip(f, 0, 1))


def _plum_and_honey(o):
    """Lớp chấm màu gốc của bản 28/12: bóng ngả tím mận, vùng sáng ngả mật ong."""
    f, w = np.clip(o, 0, 1) ** 2.2, o.shape[1]
    hot = np.clip(f - .55, 0, None)
    f = f + sum(cv2.GaussianBlur(hot, (0, 0), w * k) for k in (.005, .018, .05)) / 3 * np.array([.60, .40, .20], "f4")
    level = np.clip(f.mean(2, keepdims=True) / .35, 0, 1) ** .6
    plum, honey = np.array([1.06, .90, 1.12], "f4"), np.array([1.08, .99, .84], "f4")
    f = f * ((1 - level) * plum + level * honey) + (1 - level) * np.array([.006, .002, .007], "f4")
    return np.clip(f, 0, 1) ** (1 / 2.2)


def opening(im, frame=0):
    """Hoàng hôn hồng tím của bản 28/12, chủ phim chọn lại: trời hồng đào chuyển tím khói, nắng cam, bóng ngả tím.
    Khác bản cũ ở hai chỗ: quang sáng hẹp hơn nên ảnh vẫn nét, và tương phản cao hơn."""
    f = _linear(im)
    sun = sun_on_screen(frame, "opening") if frame else None
    if sun:
        f = _shafts(f, sun, .40, (1.0, .66, .44), over_dark=.35)
    f = _bloom(f, .42, (.52, .42, .40), .30, .30)
    o = np.clip(f, 0, 1) ** (1 / 2.2)
    o = _curve(.55 * _plum_and_honey(o) + .45 * o, .30)
    mean = o.mean(2, keepdims=True)
    height = np.linspace(1, 0, o.shape[0], dtype="f4")[:, None, None] ** 1.3
    k = .55 * np.clip((mean - .25) / .5, 0, 1) * height  # trời phía trên ngả hồng tím
    o = o * (1 - k) + k * o * np.array([1.03, .93, 1.16], "f4")
    mean = o.mean(2, keepdims=True)
    o = o + (1 - np.clip(mean / .45, 0, 1)) * np.array([.018, .004, .030], "f4")
    mean = o.mean(2, keepdims=True)
    return _finish(mean + (o - mean) * 1.30, frame, .40, .010, .40)


def ending(im, frame=0):
    """Vàng ấm: nắng vàng mật, bóng ngả nâu tím trung tính, không hồng, không đỏ cả khung."""
    f = _linear(im)
    sun = sun_on_screen(frame, "ending") if frame else None
    if sun:
        f = _shafts(f, sun, .52, over_dark=.35)  # tượng đứng trước mặt trời phải là một khối đen đặc
    f = _bloom(f, .62, (1.0, .78, .48), .24, .22)
    o = _curve(np.clip(f, 0, 1) ** (1 / 2.2), .40)
    return _finish(_tint(o, ENDING_TINT), frame, .42, .012, .35)


def orbit(im, frame=0):
    """Trái Đất: giữ màu thật của ảnh vệ tinh, chỉ thêm quang sáng nhẹ và tương phản."""
    f = _bloom(_linear(im), .55, (.95, .80, .82), .20, .16)
    o = _curve(np.clip(f, 0, 1) ** (1 / 2.2), .28)
    y = _luma(o)
    return _finish(y + (o - y) * 1.10, frame, .50, .008, .25)


META = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "render", "meta")


@functools.lru_cache(None)
def shot_meta(source):
    """Kiểu ánh sáng và vị trí mặt trời theo khung của một nguồn khung phần lịch sử."""
    path = os.path.join(META, source + ".json")
    if not os.path.exists(path):
        return dict(look="overcast", sun=None)
    with open(path, encoding="utf8") as f:
        return json.load(f)


def _history_sun(meta, frame):
    if not meta.get("sun"):
        return None
    i = min((frame - 1) // meta["step"], len(meta["sun"]) - 1)
    sun = meta["sun"][i]
    return tuple(sun) if sun and -.3 < sun[0] < 1.3 and -.9 < sun[1] < 1.2 else None


# Phần lịch sử gần trung tính: bóng ngả lạnh rất nhẹ, vùng sáng giữ chất ấm của da và lửa.
STEEL_TINT = [(5, -.4, -2.4), (25, -.6, -2.8), (45, -.5, -1.4), (65, 0, .6), (85, .4, 2.6), (100, 0, 1.6)]
FIRE_TINT = [(5, .2, -2.6), (20, .4, -1.4), (45, 0, .8), (70, 0, 1.2), (100, 0, .8)]
# (tương phản, giữ màu, tia nắng, quang sáng, mức đen kéo xuống)
HISTORY = {
    "mist": (.42, .90, .16, .18, .028), "overcast": (.52, .90, .22, .18, .018), "break": (.52, .92, .30, .22, .018),
    "dusk": (.55, .92, .44, .24, .024), "window": (.40, .80, .10, .26, .018), "fire": (.34, .90, 0, .30, .003), "candle": (.34, .88, 0, .30, .003),
}

AMBER = .24  # quá .35 thì da ngả xanh ô-liu


def history(im, frame=0, source=""):
    """Phim sử: xám thép, nâu bùn, da và lửa ấm. Tương phản mạnh, đen thật, không phủ một lớp màu."""
    meta = shot_meta(source)
    contrast, keep, shafts, bloom, black = HISTORY.get(meta["look"], HISTORY["overcast"])
    night = meta["look"] in ("fire", "candle")
    f = _deepen(_linear(im), black)
    sun = _history_sun(meta, frame) if frame and shafts else None
    if sun:
        f = _shafts(f, sun, shafts, (1.0, .88, .70), .50, over_dark=.12)
    f = _bloom(f, .55 if night else .70, (1.0, .72, .42) if night else (1.0, .92, .80), bloom, bloom * .8)
    o = _curve(np.clip(f, 0, 1) ** (1 / 2.2), contrast)
    y = _luma(o)
    o = y + (o - y) * keep
    if night:
        o = _amber(o, AMBER)
    return _finish(_tint(o, FIRE_TINT if night else STEEL_TINT), frame, .50, .016 if night else .013, .30)


LOOKS = dict(opening=opening, ending=ending, orbit=orbit, history=history)

if __name__ == "__main__":
    frame, rest = int(sys.argv[4]) if len(sys.argv) > 4 else 0, sys.argv[5:6]
    cv2.imwrite(sys.argv[3], LOOKS[sys.argv[1]](cv2.imread(sys.argv[2]), frame, *rest), [1, 95])
