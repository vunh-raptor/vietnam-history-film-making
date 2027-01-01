"""Bus nhạc nền: lượt đầu chạy từ giây 35 của bản nhạc tới hết bài, rồi lặp lại cả bài từ giây 0, tới hết phim. Không cắt ghép khúc nào khác.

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
FIRST, AGAIN = .168, 185.885  # giây của nhát đầu tiên trong bài, và của ô nhịp mà lượt sau vào: hợp âm cuối đang ngân, nên nhịp không hụt và không có khoảng trống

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
    """Cả phim đầy nhạc. Lượt sau vào khi lượt trước đang ngân nốt cuối; đuôi lượt trước vẫn ngân tiếp bên dưới tới hết."""
    bus = np.zeros((round(seconds * SR), 2), np.float32)
    when, since = 0., START
    while when < seconds:
        start = round(when * SR)
        part = song[round(since * SR):][:len(bus) - start].copy()
        if since:  # vào giữa bài thì vào êm
            edge = min(2 * SR, len(part))
            part[:edge] *= np.linspace(0, 1, edge, dtype=np.float32)[:, None]
        bus[start:start + len(part)] += part
        when, since = when + AGAIN - since - FIRST, 0.
    return bus


def score(film):
    """Thêm bus "background" vào phim, to đều một mức. Gọi sau khi mọi thứ khác đã đặt xong."""
    bus = looped(recording(find()), film.seconds)
    left = np.clip((film.seconds - np.arange(len(bus)) / SR) / ENDING, 0, 1)
    curve = gain(LEVEL - loudness(bus)) * (.5 - .5 * np.cos(np.pi * left))
    film.add_bus("background", Clip(bus * curve[:, None].astype(np.float32), frozenset({CREDIT})))
