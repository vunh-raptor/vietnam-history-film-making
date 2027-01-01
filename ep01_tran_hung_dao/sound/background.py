"""Bus nhạc nền: một bản nhạc chạy liền từ giây 35 của nó, hết thì lặp lại từ giây 35, tới hết phim. Không cắt ghép khúc nào khác.

Nhạc to đều một mức suốt phim, không lên xuống theo lời kể; chỉ vào êm ở giây đầu và tắt dần ở cuối phim.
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

LEVEL = -31.0  # nhạc to chừng nào (LUFS, trước khi nâng cả phim lên độ to cuối cùng; lời kể ở cùng thước này là -20). Muốn to hơn thì tăng, ví dụ -28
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


def score(film):
    """Thêm bus "background" vào phim, to đều một mức. Gọi sau khi mọi thứ khác đã đặt xong."""
    bus = looped(recording(find()), film.seconds)
    left = np.clip((film.seconds - np.arange(len(bus)) / SR) / ENDING, 0, 1)
    curve = gain(LEVEL - loudness(bus)) * (.5 - .5 * np.cos(np.pi * left))
    film.add_bus("background", Clip(bus * curve[:, None].astype(np.float32), frozenset({CREDIT})))
