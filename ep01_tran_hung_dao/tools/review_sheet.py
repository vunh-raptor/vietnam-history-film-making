"""Ghép khung thử thành một bảng để duyệt, chấm màu đúng như lúc dựng phim.

    python review_sheet.py <ảnh ra.jpg> [--cols 2] [--width 760] [--raw] <khung[=chú thích]> ...

<khung> là tên ảnh trong render/stills không có đuôi (general_waiting-face_0108) hoặc đường dẫn một file ảnh.
Đoạn mở đầu dùng màu opening, đoạn kết dùng màu ending, còn lại dùng màu history; --raw giữ nguyên ảnh máy dựng ra."""
import argparse
import os
import re
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import grade

EP = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
CITY = {"intro": "opening", "opening": "opening", "ending": "ending"}
RATIO = 536 / 1280
PAPER, INK = (16, 14, 12), (232, 228, 220)


def load(name, raw):
    """Ảnh BGR của một khung, đã chấm màu nếu tên có dạng <nguồn>_<số khung>."""
    path = name if os.path.splitext(name)[1] else f"{EP}/render/stills/{name}.jpg"
    im = cv2.imread(path)
    if im is None:
        print("THIẾU", name)
        return np.zeros((536, 1280, 3), "u1")
    found = re.match(r"(.+)_(\d{4})$", os.path.splitext(os.path.basename(path))[0])
    if raw or not found:
        return im
    source, frame = found[1], int(found[2])
    return grade.LOOKS[CITY[source]](im, frame) if source in CITY else grade.history(im, frame, source)


def main():
    sys.stdout.reconfigure(encoding="utf8")
    a = argparse.ArgumentParser()
    a.add_argument("out")
    a.add_argument("frames", nargs="+")
    a.add_argument("--cols", type=int, default=2)
    a.add_argument("--width", type=int, default=760)
    a.add_argument("--raw", action="store_true")
    a = a.parse_args()
    items = [f.partition("=")[::2] for f in a.frames]
    captioned = any(text for _, text in items)
    w, h, gap = a.width, round(a.width * RATIO), 10
    line = round(w * .046) + 14 if captioned else 0
    rows = -(-len(items) // a.cols)
    sheet = Image.new("RGB", (a.cols * (w + gap) + gap, rows * (h + line + gap) + gap), PAPER)
    draw, font = ImageDraw.Draw(sheet), ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", max(14, round(w * .030)))
    for i, (name, text) in enumerate(items):
        x, y = gap + (i % a.cols) * (w + gap), gap + (i // a.cols) * (h + line + gap)
        im = cv2.resize(load(name, a.raw), (w, h), interpolation=cv2.INTER_AREA)
        sheet.paste(Image.fromarray(im[..., ::-1]), (x, y))
        if text:
            draw.text((x + 4, y + h + 4), text, font=font, fill=INK)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    sheet.save(a.out, quality=92)


if __name__ == "__main__":
    main()
