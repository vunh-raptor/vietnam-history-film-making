"""Cả phim trên một trang: mỗi cú máy một ảnh, đúng thứ tự dựng, kèm thời điểm và lời.

    python film_overview.py <ảnh ra.jpg> [--cols 5] [--width 420] [--part 1/2]

Có khung đã dựng thì lấy khung đó; chưa có thì lấy cái mới hơn giữa ảnh thử nét và bản xem chuyển động. Luôn chọn khung gần giữa cú máy nhất."""
import argparse
import os
import sys
import textwrap

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

EP = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, EP)
import edit  # noqa: E402  (đổi thư mục làm việc về EP)
import storyboard as board  # noqa: E402

RATIO = 536 / 1280
PAPER, INK, DIM = (16, 14, 12), (236, 232, 224), (150, 144, 134)
FONTS = "C:/Windows/Fonts/"


def picture(shot):
    """Ảnh đại diện của một cú máy, đã chấm màu; None nếu chưa có hình nào."""
    if shot.source == "black":
        return np.zeros((*edit.FULL[::-1], 3), "u1")
    middle = shot.first + shot.frames // 2

    def best(frames):
        near = sorted(k for k in frames if shot.first - 6 <= k <= shot.last + 6)
        return [(frames[k], k) for k in [edit.nearest(near, middle)]] if near else []

    found = best(edit.numbered(f"render/frames/{shot.source}")) or best(edit.stills(shot.source)) + best(edit.numbered(f"{edit.MOTION}/{shot.source}"))
    if not found:
        return None
    path, frame = max(found, key=lambda x: os.path.getmtime(x[0]))
    return edit.graded(path, shot.source, frame, edit.FULL)


def main():
    sys.stdout.reconfigure(encoding="utf8")
    a = argparse.ArgumentParser()
    a.add_argument("out")
    a.add_argument("--cols", type=int, default=5)
    a.add_argument("--width", type=int, default=420)
    a.add_argument("--part", default="1/1")
    here = os.getcwd()
    a = a.parse_args()
    times, total = board.timeline(board.SHOTS)
    part, parts = (int(v) for v in a.part.split("/"))
    size = -(-len(times) // parts)
    size += -size % a.cols  # mỗi phần là những hàng đầy
    items = list(enumerate(times, 1))[(part - 1) * size:part * size]
    w, h, gap, text_height = a.width, round(a.width * RATIO), 12, round(a.width * .205)
    small, body = ImageFont.truetype(FONTS + "segoeui.ttf", round(w * .031)), ImageFont.truetype(FONTS + "segoeui.ttf", round(w * .036))
    rows = -(-len(items) // a.cols)
    sheet = Image.new("RGB", (a.cols * (w + gap) + gap, rows * (h + text_height + gap) + gap), PAPER)
    draw, empty = ImageDraw.Draw(sheet), []
    for i, (number, (start, shot)) in enumerate(items):
        x, y = gap + (i % a.cols) * (w + gap), gap + (i // a.cols) * (h + text_height + gap)
        im = picture(shot)
        if im is None:
            empty.append(shot.source)
            im = np.full((*edit.FULL[::-1], 3), 34, "u1")
        sheet.paste(Image.fromarray(cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)[..., ::-1]), (x, y))
        clock = start / board.FPS
        draw.text((x, y + h + 3), f"{number}   {int(clock // 60)}:{int(clock % 60):02d}   {shot.seconds:.1f} giây".replace(".", ","), font=small, fill=DIM)
        said = " ".join(l.spoken or l.shown for l in shot.lines if l.style in ("Sub", "Quote", "Loc", "Title"))
        lines = textwrap.wrap(said, round(w / (w * .036) * 1.9))[:3]
        draw.multiline_text((x, y + h + 5 + round(w * .040)), "\n".join(lines), font=body, fill=INK, spacing=2)
    out = os.path.join(here, a.out)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    sheet.save(out, quality=92)
    print(f"{out}: {len(items)} cú máy, {total / board.FPS:.0f} giây cả phim" + (f"; chưa có hình: {', '.join(empty)}" if empty else ""))


if __name__ == "__main__":
    main()
