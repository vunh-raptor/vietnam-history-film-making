"""Bus nhạc nền: một bản nhạc có sẵn, giữ nguyên như bản thu, chỉ cắt đúng đầu ô nhịp rồi đặt khúc nào vào đoạn phim nấy.

    mở đầu                                 khúc dồn lên rồi vỡ ra, chỗ vỡ lần hai rơi đúng tựa phim
    giải thích, trầm ngâm, nhiều lời       các khúc nhẹ
    chiến tranh                            các khúc lớn; trận Bạch Đằng là hơn 70 giây cuối của bản nhạc, chạy liền một mạch

Bản nhạc không nằm trong kho (kho công khai, nhạc có bản quyền). Chép nó vào sound/music/music2.m4a; chưa có tệp này thì phim dùng phần nhạc cũ.
Mọi chỗ nối rơi vào đầu ô nhịp. Muốn vừa khít một đoạn phim thì cho nhạc chạy nhanh hay chậm đi chút xíu (không quá 2%)."""
import subprocess
from functools import lru_cache
from pathlib import Path

import moments as m
import numpy as np
from filmsound import SR, Clip
from filmsound.library import Source

FILE = Path(__file__).resolve().parent / "music" / "music2.m4a"
SECONDS = 190.06  # bảng ô nhịp dưới đây chỉ đúng với bản này
CREDIT = Source("nhạc nền (music2.m4a)", "nhạc do chủ phim đưa; tự kiểm quyền sử dụng trước khi đăng phim")
EARLY = (.168, 2.103, 4.091, 6.027, 7.954, 9.869, 11.788, 13.716, 15.639, 17.562, 19.478)  # mấy ô đầu chơi co giãn, đo từng ô
BAR, FIRST = 1.93539, .0875  # từ ô 11 trở đi đều tăm tắp: 124 nhịp một phút
AHEAD = .025  # cắt sớm hơn đầu ô chừng này, để nhát đầu còn nguyên

# Các khúc, đánh số theo ô nhịp: (ô đầu, ô sau cùng). Khúc nào cũng khép bằng hợp âm Sol, khúc sau mở bằng Đô, nên nối kiểu nào cũng thuận.
HUSH, RISE, SOFT, SOFTER, WAKE, SINK = (58, 64), (1, 7), (20, 26), (26, 31), (64, 69), (56, 58)
GENTLE = ((HUSH, RISE, SOFT, SOFTER, WAKE, SINK), ((22, 26), (28, 31)))  # (khúc trọn, mẩu ngắn để bù cho đủ ô)
GRAND = (((39, 45), (45, 50), (50, 56), (31, 37), (69, 75), (12, 18), (7, 12)), ((52, 56), (33, 37), (47, 50), (37, 39)))


def bar(k):
    return EARLY[k] if k < len(EARLY) else FIRST + BAR * k


def length(pieces):
    return sum(bar(b) - bar(a) for a, b in pieces)


def fill(bars, pool, first=None, last=None, apart=3):
    """Chọn các khúc trong pool, cộng lại đúng `bars` ô. Khúc vừa nghe thì phải cách ít nhất `apart` khúc mới trở lại."""
    whole, scraps = pool

    def search(done, left):
        if left == 0:
            return done if last is None or done[-1] == last else None
        turn = next((whole.index(p) + 1 for p in done[::-1] if p in whole), 0)
        for piece in [first] if first and not done else [*whole[turn:], *whole[:turn], *scraps]:
            size = piece[1] - piece[0]
            fresh = all(piece[1] <= a or b <= piece[0] for a, b in done[-apart:])
            if size <= left and fresh and (piece != last or not done or size == left) and (found := search([*done, piece], left - size)):
                return found
        return None
    if found := search([], bars):
        return found
    raise ValueError(f"không xếp được {bars} ô nhịp")


@lru_cache(maxsize=1)
def recording():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(FILE), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], stdout=subprocess.PIPE, check=True).stdout
    clip = Clip(np.frombuffer(raw, "<f4").reshape(-1, 2), frozenset({CREDIT}))
    if abs(clip.seconds - SECONDS) > .3:
        raise SystemExit(f"{FILE.name} dài {clip.seconds:.1f} giây, không phải bản {SECONDS:.1f} giây đã đo nhịp. Gửi bản nhạc mới cho Claude để đo lại.")
    return clip


class Background:
    """beats: giây trên phim của từng phách nhạc đang nghe thấy, để trống và mõ của phim gõ cùng nhịp."""
    def __init__(self, film):
        self.film, self.beats, self.downbeats, self.report, self.half = film, [], [], [], BAR / 8
        film.add_bus("background")

    def lay(self, name, start, end, pieces, lufs=None, gain=None, volume=None, rise=0., tail=.35, ring=0., drums=0.):
        """Nối các khúc nhạc cho vừa khít từ start tới end.

        lufs: mỗi khúc to đúng chừng ấy; hoặc gain: nâng hạ cả đoạn, giữ nguyên to nhỏ của bản nhạc. ring: sau khúc cuối để nhạc tự ngân tiếp chừng này giây.
        drums: nâng vùng tiếng trống trầm chừng này dB."""
        speed = length(pieces) / (end - start)
        song, runs, now = recording(), [], start
        for a, b in pieces:
            if runs and runs[-1][1][-1][1] == a:
                runs[-1][1].append((a, b))
            else:
                runs.append((now, [(a, b)]))
            self.beats += [now + (bar(k) - bar(a) + (bar(k + 1) - bar(k)) * q / 4) / speed for k in range(a, b) for q in range(4)]
            self.downbeats += [now + (bar(k) - bar(a)) / speed for k in range(a, b)]
            now += (bar(b) - bar(a)) / speed
        for n, (when, run) in enumerate(runs):
            last = n == len(runs) - 1
            a, b, after = bar(run[0][0]) - AHEAD, bar(run[-1][1]) - AHEAD, ring if last and ring else tail
            clip = song.cut(max(0, a), b - max(0, a) + after)
            if drums:
                clip = clip.bell(75, drums, 1.3)
            if lufs is not None:  # khúc nọ sang khúc kia thì đổi độ lớn từ từ
                marks = [(bar(x) + e, lufs - song.cut(bar(x), bar(y) - bar(x)).loudness) for x, y in run for e in (.3, bar(y) - bar(x) - .3)]
                level = np.interp(max(0, a) + np.arange(len(clip.samples)) / SR, *zip(*marks))
                clip = clip._new(clip.samples * (10 ** (level / 20))[:, None].astype(np.float32))
            clip = clip.fade(rise if n == 0 and rise else AHEAD, after).pitch(12 * np.log2(speed))
            self.film.add(name, clip if gain is None else clip.gain(gain), when - (bar(run[0][0]) - max(0, a)) / speed, volume=volume, bus="background")
        self.report.append(f"  nhạc {start:7.2f} – {end:7.2f}  {name}: ô {', '.join(f'{a}–{b}' for a, b in pieces)}; chạy {100 * (speed - 1):+.1f}%")

    def between(self, start, end, step=1.):
        """Giây của từng phách trong khoảng ấy; step .5 là móc đơn."""
        beats = np.array(sorted(self.beats))
        finer = np.interp(np.arange(0, len(beats) - 1, step), np.arange(len(beats)), beats)
        return [float(t) for t in finer if start - .01 <= t < end - .01]

    def in_bar(self, when):
        """Cách đầu ô mấy phách."""
        return (when - max(t for t in self.downbeats if t <= when + .02)) / (BAR / 4)

    def starts_bar(self, when):
        return any(abs(when - t) < .02 for t in self.downbeats)

    def nearest(self, when):
        return min(self.beats, key=lambda t: abs(t - when))


def score(film):
    """Xếp cả bản nhạc vào phim. Trả về None nếu chưa có tệp nhạc."""
    if not FILE.exists():
        print(f"  chưa có {FILE.relative_to(m.EPISODE)}: dùng phần nhạc cũ")
        return None
    bus, shot = Background(film), m.shot
    bars = lambda seconds: round(seconds / BAR)

    # mở đầu: nguyên 35 ô đầu của bản nhạc, lùi cho chỗ vỡ ra lần hai (ô 31) trúng tựa phim
    title, world, son = m.line("intro", "CON NƯỚC"), shot("map-world")[0], shot("father_son-son")[0]
    gentle = title + BAR * bars(world - title - .4)
    opening = [(0, 31), (31, 31 + bars(world - title - .4))]
    bus.lay("mở đầu: cao trào", title - bar(31) + bar(0), gentle, opening, gain=-7.5, tail=1.6, volume=[(title + 3, 0), (gentle, -4)])

    # bản đồ thế giới, gia phả, lời trối; hợp âm cuối bỏ lửng rồi im bặt trên mặt người con
    deathbed = shot("father_room-son_back")[0]
    bus.lay("giải thích: nhẹ nhàng", gentle, son, fill(bars(son - gentle), GENTLE, first=HUSH, last=HUSH), lufs=-31, volume=[(deathbed - 1, 0), (deathbed + 4, -5)])

    # 1258 thì hùng hồn, cớ gây chiến thì nhẹ, rồi dâng lên cuộc duyệt binh: gươm giơ hết tầm đúng đầu ô 10
    war, pretext, summer = shot("map-war1258")[0], shot("map-pretext")[0], shot("map-summer1285")[0]
    parade = m.at("parade-general", m.SWORD_UP[1]) - (bar(10) - bar(7))
    whole, loud = bars(parade - war), fill(bars(pretext - war), GRAND)
    quiet = fill(whole - sum(b - a for a, b in loud), GENTLE, last=RISE)
    turn = war + length(loud) * (parade - war) / length(loud + quiet)
    bus.lay("1258: hùng hồn", war, turn, loud, lufs=-24, rise=.4, tail=1.6, drums=3)
    bus.lay("cớ gây chiến: nhẹ nhàng", turn, parade, quiet, lufs=-31, volume=[(parade - 6, 0), (parade, 5)])

    # duyệt binh, đoàn tàu giặc, Thăng Long thất thủ: cao trào; chạy giặc, mũi sắt, câu hỏi bên lửa: nhẹ
    loud = [(7, 12), (12, 18)]
    quiet = fill(bars(summer - parade) - 11, GENTLE, first=HUSH, last=RISE)
    turn = parade + length(loud) * (summer - parade) / length(loud + quiet)
    flight = shot("map-flight")[0]
    bus.lay("duyệt binh: cao trào", parade, turn, loud, gain=-7.5, tail=1.6, volume=[(flight - .5, 0), (flight + 1, -4)], drums=3)
    bus.lay("nước loạn: nhẹ nhàng", turn, summer, quiet, lufs=-31, volume=[(summer - 6, 0), (summer, 4)])

    # mùa hè 1285 và chiến dịch 1287: hùng hồn; đóng cọc, bày kế, chờ nước: nhẹ
    impact, stakes = m.IMPACT, shot("earth", 109)[0]
    hush = impact - (bar(83) - bar(58))  # từ đây tới hết trận là hơn 70 giây cuối của bản nhạc, không cắt chỗ nào
    whole, loud = bars(hush - summer), fill(bars(stakes - summer), GRAND)
    quiet = fill(whole - sum(b - a for a, b in loud), (GENTLE[0][1:], GENTLE[1]), first=SOFT)
    turn = summer + length(loud) * (hush - summer) / length(loud + quiet)
    bus.lay("phản công, chiến dịch 1287: hùng hồn", summer, turn, loud, lufs=-24, tail=1.6, drums=3)
    bus.lay("đóng cọc, bày kế: nhẹ nhàng", turn, hush, quiet, lufs=-31)

    # trận Bạch Đằng: lặng lúc nằm chờ, dồn dần khi giặc đuổi, nín lại dưới đáy tàu, vỡ ra đúng lúc cọc xuyên đáy; hợp âm cuối ngân dưới mặt ông rồi im bặt
    decoy, breath, still, calm = shot("decoy-look_back")[0], shot("under_hull", 107)[0], shot("general_order-still")[0], shot("battle_wide-quiet")[0]
    bus.lay("mai phục rồi nhử giặc", hush, impact, [(58, 83)], gain=-7.5, drums=3,
            volume=[(hush, -5), (bar(64) - bar(58) + hush - .5, -5), (bar(64) - bar(58) + hush + .5, -11), (decoy - 2, -9), (decoy + 3, -3), (breath - .3, -1), (breath, -18), (impact - .05, -18), (impact, 0)])
    bus.lay("trận đánh: hùng hồn, cao trào", impact, still, [(83, 95)], gain=-9.5, ring=calm - still + .3, drums=4)

    # sau trận tới ngọn nến cuối: nhẹ, tắt trước ngọn nến
    red, out = shot("red_river-back")[0], m.at("last_counsel-candle", m.CANDLE[0])
    bus.lay("sau trận: nhẹ nhàng", red, out, fill(bars(out - red), GENTLE, first=HUSH, last=HUSH), lufs=-31, rise=.8, tail=.5, volume=[(shot("last_counsel-king_back")[0], 0), (out - 8, -3), (out, -8)])

    # đoạn kết: dâng dần dưới lời kể, vỡ ra ở tựa phim, rồi hợp âm cuối ngân tới hết
    start, name = shot("ending", 1)[0], m.line("black", "CON NƯỚC")
    bus.lay("đoạn kết: dâng lên", name - (bar(7) - bar(1)), name, [RISE], gain=-14, rise=1.5, volume=[(start, 0), (name - 2, 1), (name, 5)])
    bus.lay("tựa phim cuối", name, name + bar(95) - bar(90), [(90, 95)], gain=-10, ring=min(6., m.LENGTH - name - bar(95) + bar(90) - .05))
    print("\n".join(bus.report))
    return bus
