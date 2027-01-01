"""Mọi mốc giờ mà phần tiếng cần. Lấy từ bảng dựng (storyboard.py) và từ đường bay (flight_path.py), nên đổi độ dài một cú máy thì
tiếng đi theo; không giây nào của phim được gõ tay.

Riêng những việc xảy ra trong cảnh Blender (nhát vồ, tiếng thét, cọc xuyên đáy…) thì ghi số KHUNG CỦA CẢNH, kèm chỗ đã đặt ra khung ấy."""
import sys
from pathlib import Path

import numpy as np

EPISODE = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(EPISODE), str(EPISODE / "scenes" / "flight")]
import flight_path  # noqa: E402
import storyboard  # noqa: E402

FPS = storyboard.FPS
TIMES, FRAMES = storyboard.timeline(storyboard.SHOTS)
LENGTH = FRAMES / FPS

# khung của cảnh, theo mã dựng cảnh trong scenes/history
MALLET = (30, 78, 126)  # stage_battle.py, stake_driving: vồ chạm đầu cọc
SWORD_UP = (118, 140)  # stage_parade.py, parade: bắt đầu giơ gươm, giơ hết tầm
SHOUTS = (40, 92)  # stage_parade.py, tattooed_ranks: miệng mở chữ đầu; chữ sau cách 17 khung
SECOND_WORD = 17
IRON_TIP = (60, 82, 116)  # stage_court.py, iron_tip: tay bắt đầu tuốt, mũi sắt rời gậy, bàn tay mở ra
FIRST_ARROW = 84  # camera_setups.py, decoy
ENEMY_ARROWS = (89, 110)
BURST = 14  # stage_hold.py HIT: cọc xuyên đáy
JOLT = 72  # stage_battle.py, ship_strikes: thân tàu khựng
SWORD_DOWN = (82, 91)  # stage_battle.py, general_order: gươm chém xuống, chỉ thẳng
OAR_CATCH, OAR_CYCLE = 13, 44  # lib/boats.py: mái chèo bập xuống nước, rồi cứ 44 khung một nhịp
CANDLE = (65, 92)  # camera_setups.py GUTTER, CANDLE_OUT: ngọn nến 1300 bắt đầu lụi, tắt


def shot(source, first=None):
    """(giây bắt đầu, giây kết thúc) của một cú máy. Nguồn dùng nhiều lần thì nói rõ khung đầu."""
    found = [(start / FPS, (start + s.frames) / FPS) for start, s in TIMES if s.source == source and first in (None, s.first)]
    if len(found) != 1:
        raise LookupError(f"{source} (khung đầu {first}): có {len(found)} cú máy như thế trong bảng dựng")
    return found[0]


def at(source, frame):
    """Giây trong phim lúc khung ấy của cảnh hiện trên hình."""
    for start, s in TIMES:
        if s.source == source and s.first <= frame <= s.last + 1:
            return (start + frame - s.first) / FPS
    raise LookupError(f"khung {frame} của {source} không có trong phim")


def line(source, text):
    """Giây một câu chữ hiện lên trong cú máy ấy, tìm theo vài chữ trong câu."""
    found = [start / FPS + each.at for start, s in TIMES if s.source == source for each in s.lines if text in each.shown]
    if len(found) != 1:
        raise LookupError(f"{source}: có {len(found)} câu chứa “{text}”")
    return found[0]


def spoken():
    """[(giây chữ hiện lên, tên tệp tiếng, câu)] của mọi câu phải đọc, theo thứ tự phim."""
    return [(line(key.rsplit("_", 2)[0], each.shown), key, each) for key, each, _ in storyboard.spoken(storyboard.SHOTS)]


# ---------------------------------------------------------------- hai cú bay
FLIGHT = flight_path.take_flight()
PACE = next(s.slow for _, s in TIMES if s.source == "intro")  # cú bay chạy nhanh hơn lúc dựng: giây trên phim = giây của đường bay × PACE
LEGS = dict(zip((name for name, _ in FLIGHT["phases"]), (frame / FPS * PACE for _, frame in FLIGHT["phases"])))
SPEED = flight_path.smooth(np.linalg.norm(np.gradient(FLIGHT["pos"], axis=0), axis=1) * FPS / PACE, 6)  # m/s, từng khung
HEIGHT = FLIGHT["pos"][:, 2]  # mét


def along(values, step=.25):
    """Mỗi khung một giá trị thành [(giây, giá trị)] thưa hơn, để làm đường âm lượng."""
    seconds = np.arange(len(values)) / FPS * PACE
    wanted = np.arange(0, seconds[-1], step)
    return list(zip(wanted.tolist(), np.interp(wanted, seconds, values).tolist()))


def drum_in_glass():
    """Lúc quầng trống đồng hiện trọn trong mặt kính."""
    mirror = next(p for p in flight_path._phases(FLIGHT) if p["name"] == "mirror")
    return LEGS["mirror"] + int(np.argmax(flight_path.bird_for(mirror)["halo"] > .99)) / FPS * PACE


def low_run():
    """(lúc máy vừa sà sát mặt đường Tôn Đức Thắng, lúc nó vọt lên)."""
    low = np.flatnonzero((HEIGHT < 1.6) & (np.arange(len(HEIGHT)) > LEGS["street"] * FPS / PACE))
    return low[0] / FPS * PACE, low[-1] / FPS * PACE


def last_flight():
    """Cú cuối: (lúc cánh quạt xuống mạnh nhất ở từng nhịp vỗ, lúc chim gần máy nhất, lúc nó nằm trọn trong mặt trời)."""
    take = flight_path.take_water()
    bird = flight_path.bird_for(take)
    start = shot("ending", 145)[0]
    beats = [start + float(k) / FPS for k in np.where(np.diff(np.floor((bird["phase"] - np.pi) / (2 * np.pi))) > 0)[0]]
    to_bird = flight_path.unit(bird["pos"] - take["pos"])
    off_sun = np.degrees(np.arccos(np.clip(to_bird @ flight_path.sun("water"), -1, 1)))
    distance = np.linalg.norm(bird["pos"] - take["pos"], axis=1)
    return beats, start + int(np.argmin(distance)) / FPS, start + int(np.argmax(off_sun < 1.5)) / FPS


# ---------------------------------------------------------------- đồng hồ của con nước
IMPACT = at("ship_hold", BURST)


def tide_knocks(first_gap=2.0, last_gap=.5):
    """Giây của từng tiếng mõ. Nhịp bắt đầu bằng nhát vồ cuối cùng thấy trên hình, mỗi tiếng gần nhau thêm một chút,
    và tiếng cuối cùng rơi đúng vào lúc cọc xuyên đáy tàu: từ đó phim không còn tiếng mõ nào nữa."""
    start = at("stake_driving-foot", MALLET[-1])
    grow = np.log(first_gap / last_gap) / (IMPACT - start)
    count = round((1 / last_gap - 1 / first_gap) / grow)
    scale = count * grow / (np.exp(grow * (IMPACT - start)) - 1)  # số tiếng mõ phải chẵn
    return [start + float(np.log(1 + n * grow / scale) / grow) for n in range(count + 1)]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    knocks = tide_knocks()
    beats, close, sun = last_flight()
    print(f"phim {LENGTH:.2f} giây; các chặng bay: " + ", ".join(f"{n} {t:.2f}" for n, t in LEGS.items()))
    print(f"trống đồng hiện trọn trong kính {drum_in_glass():.2f}; tựa phim {line('intro', 'CON NƯỚC'):.2f}")
    print("nhát vồ", [round(at(s, f), 2) for s, f in (("stake_driving-mallet", 30), ("stake_driving-back", 78), ("stake_driving-back", 126), ("stake_driving-foot", 78), ("stake_driving-foot", 126))])
    print("tiếng thét", [round(at(*k), 2) for k in (("tattooed_ranks-tattoo", 40), ("tattooed_ranks-tattoo", 57), ("tattooed_ranks-row", 92), ("tattooed_ranks-row", 109))])
    print("mũi sắt", [round(at("iron_tip-hands", f), 2) for f in IRON_TIP], "nến 1300", [round(at("last_counsel-candle", f), 2) for f in CANDLE])
    print(f"cọc xuyên đáy {IMPACT:.2f}; mõ {len(knocks)} tiếng, đầu {knocks[0]:.2f} cách {knocks[1] - knocks[0]:.2f}, cuối {knocks[-1]:.2f} cách {knocks[-1] - knocks[-2]:.2f}")
    print("cánh chim", [round(b, 2) for b in beats], f"gần nhất {close:.2f}, nằm trong mặt trời {sun:.2f}")
