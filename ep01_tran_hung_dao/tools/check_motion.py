"""Tìm lỗi chỉ lộ ra khi hình chạy: đèn chớp, vật nhảy chỗ, khung hỏng. Đọc bản xem chuyển động hoặc khung cuối.

    python check_motion.py [nguồn ...] [--final]

Chia khung hình thành ô, so độ sáng của mỗi ô với trung bình khung trước và khung sau.
CHỚP: cả khung sáng tối thất thường. GIẬT: một chỗ đổi đột ngột trong một khung rồi thôi. Lửa và sóng làm sai số nền cao hơn nên ngưỡng tính theo từng cú máy."""
import argparse
import os
import re
import sys

import cv2
import numpy as np

EP = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, EP)
import storyboard  # noqa: E402

GRID = (16, 7)
FLASH, JUMP = .055, .16  # phần độ sáng (0–1) lệch khỏi hai khung bên cạnh


def folder(source, final):
    tries = [f"{EP}/render/frames/{source}"] if final else [f"{EP}/render/frames/motion/{source}"]
    return next((t for t in tries if os.path.isdir(t)), None)


def cells(path):
    return cv2.resize(cv2.imread(path, cv2.IMREAD_GRAYSCALE), GRID, interpolation=cv2.INTER_AREA).astype("f4") / 255


def examine(frames):
    """[(khung, lỗi, mức)] của một cú máy liền mạch."""
    keys = sorted(frames)
    if len(keys) < 5:
        return []
    a = np.stack([cells(frames[k]) for k in keys])
    odd = np.abs(a[1:-1] - (a[:-2] + a[2:]) / 2)
    whole = np.abs(a[1:-1].mean((1, 2)) - (a[:-2].mean((1, 2)) + a[2:].mean((1, 2))) / 2)
    usual = np.median(odd.max((1, 2)))
    out = [(keys[i + 1], "CHỚP", float(w)) for i, w in enumerate(whole) if w > FLASH]
    out += [(keys[i + 1], "GIẬT", float(m)) for i, m in enumerate(odd.max((1, 2))) if m > max(JUMP, 4 * usual)]
    return out


def main():
    sys.stdout.reconfigure(encoding="utf8")
    a = argparse.ArgumentParser()
    a.add_argument("sources", nargs="*")
    a.add_argument("--final", action="store_true")
    a = a.parse_args()
    seen = 0
    for shot in storyboard.SHOTS:
        where = folder(shot.source, a.final)
        if not where or a.sources and shot.source not in a.sources:
            continue
        frames = {int(m[1]): f"{where}/{m[0]}" for m in (re.fullmatch(r"f_(\d+)\.jpg", f) for f in os.listdir(where)) if m and shot.first <= int(m[1]) <= shot.last}
        seen += 1
        found = examine(frames)
        if found:
            print(f"{shot.source:28s} " + ", ".join(f"{kind} {k} ({level:.2f})" for k, kind, level in found[:8]) + (f" … {len(found)} chỗ" if len(found) > 8 else ""))
    print("đã xem", seen, "cú máy")


if __name__ == "__main__":
    main()
