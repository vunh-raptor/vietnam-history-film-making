"""Bus nhạc nền: một bản nhạc chạy liền từ giây 35 của nó, hết thì lặp lại từ giây 35, tới hết phim. Không cắt ghép khúc nào khác.

Chỗ nào có lời kể thì nhạc lùi xuống từ từ, hết lời lại dâng lên từ từ. Mấy câu sát nhau thì nhạc giữ nguyên ở mức thấp, không lên xuống theo từng câu.
Tệp nhạc không nằm trong kho (kho công khai): để ở sound/music/music2.m4a hoặc trong thư mục Downloads."""
import subprocess
from pathlib import Path

import moments as m
import numpy as np
from filmsound import SR, Clip
from filmsound.clip import gain, loudness
from filmsound.library import Source

NAME = "music2.m4a"
PLACES = (Path(__file__).resolve().parent / "music", Path.home() / "Downloads", Path.home() / "Desktop")
CREDIT = Source(f"nhạc nền ({NAME})", "nhạc do chủ phim đưa; tự kiểm quyền sử dụng trước khi đăng phim")
START = 34.9  # giây 35 của bản nhạc, lùi một chút cho trúng nhát đầu ô nhịp
LOOP = 78 * 1.93539  # 78 ô nhịp thì vòng lại, lúc hợp âm cuối đang ngân: nhịp không hụt

OPEN = -22.5  # nhạc lúc không có lời (LUFS, trước khi nâng cả phim lên độ to cuối cùng; lời kể ở cùng thước này là -20)
UNDER = -31.5  # nhạc dưới lời kể
DOWN, UP = 2.0, 3.0  # giây: nhạc lùi xuống trước câu đầu, dâng lên sau câu cuối
NEAR = 5.0  # hai câu cách nhau ít hơn chừng này giây thì nhạc ở yên mức thấp
ENDING = 6.0  # giây: nhạc tắt dần ở cuối phim


def find():
    for place in PLACES:
        if (place / NAME).exists():
            return place / NAME
    raise SystemExit(f"Chưa thấy nhạc nền {NAME}. Chép nó vào {PLACES[0]} rồi chạy lại.")


def recording(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(raw, "<f4").reshape(-1, 2)


def looped(song, seconds):
    """Cả phim đầy nhạc. Vòng lặp nào rơi gần lúc cọc xuyên đáy tàu (lệch dưới 1,5 giây) thì xê dịch cả bus cho trúng hẳn."""
    late = round(m.IMPACT / LOOP) * LOOP - m.IMPACT
    late = late if abs(late) < 1.5 else 0.
    bus = np.zeros((round(seconds * SR), 2), np.float32)
    for n in range(int((seconds + late) / LOOP) + 1):
        start = round((n * LOOP - late) * SR) if n else 0
        part = song[round((START + (0 if n else late)) * SR):][:len(bus) - start].copy()
        edge = round((.02 if n else 2.) * SR)
        part[:edge] *= np.linspace(0, 1, edge, dtype=np.float32)[:len(part), None]
        bus[start:start + len(part)] += part
    return bus


def talking(spans, times):
    """0 là không có lời, 1 là đang có lời; đi từ 0 lên 1 và về 0 theo đường cong êm."""
    blocks = []
    for a, b in sorted(spans):
        if blocks and a - blocks[-1][1] < NEAR:
            blocks[-1][1] = max(b, blocks[-1][1])
        else:
            blocks.append([a, b])
    ramp = np.zeros_like(times)
    for a, b in blocks:
        ramp = np.maximum(ramp, np.interp(times, [a - DOWN, a, b, b + UP], [0, 1, 1, 0]))
    return .5 - .5 * np.cos(np.pi * ramp)


def score(film, spans):
    """Thêm bus "background" vào phim. spans: [(giây bắt đầu, giây hết)] của từng câu đọc. Gọi sau khi mọi thứ khác đã đặt xong."""
    bus = looped(recording(find()), film.seconds)
    step = SR // 20
    power = (bus[:len(bus) // step * step].reshape(-1, step, 2) ** 2).mean((1, 2))
    window = np.hanning(8 * 20 + 1)
    slow = 10 * np.log10(np.convolve(power, window, "same") / np.convolve(np.ones_like(power), window, "same") + 1e-9)  # bản nhạc to nhỏ thế nào, tính trung bình chừng tám giây
    whole = loudness(bus)
    slow += whole - 10 * np.log10(power.mean())
    times = (np.arange(len(power)) + .5) / 20
    free = np.full_like(times, OPEN - whole)
    low = np.minimum(free, UNDER - slow)  # dưới lời thì khúc to lùi nhiều, khúc vốn đã khẽ để yên
    level = free + (low - free) * talking([*spans, *film.silences], times)
    fade = .5 - .5 * np.cos(np.pi * np.clip((film.seconds - times) / ENDING, 0, 1))
    curve = np.interp(np.arange(len(bus)) / SR, times, gain(level) * fade)
    film.add_bus("background", Clip(bus * curve[:, None].astype(np.float32), frozenset({CREDIT})))
