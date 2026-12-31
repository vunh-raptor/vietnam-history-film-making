"""Xem thử chuyển động cỡ nhỏ trước khi dựng bản cuối: ảnh tĩnh không cho thấy đèn chớp, vật giật hay máy lia quá nhanh.

    python preview_motion.py [nguồn ...] [--pct 60] [--spp 8] [--every 2] [--blur] [--force]

Khung ra: render/frames/motion/<nguồn>/f_####.jpg; "edit.py draft" tự dùng khi cú máy chưa có khung cuối.
Mỗi nguồn dựng cảnh một lần, đo luôn đường máy (xem bằng check_cameras.py --reuse). Đã có đủ khung thì bỏ qua.
Mặc định tắt nhòe chuyển động: nhanh gấp đôi, và chỗ giật lộ rõ hơn. Phần lớn thời gian là đặt lại cảnh cho mỗi khung, nên cỡ 60% chỉ lâu hơn 36% chút ít."""
import argparse
import os
import shutil
import subprocess
import sys
import time

EP = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, EP)
import storyboard  # noqa: E402
from preview_shots import BLENDER, OTHER  # noqa: E402

FOLDER = f"{EP}/render/frames/motion"


def missing(source, spans, every):
    folder = f"{FOLDER}/{source}"
    have = set(os.listdir(folder)) if os.path.isdir(folder) else set()
    return [f for a, b in spans for f in range(a, b + 1, every) if f"f_{f:04d}.jpg" not in have]


def render(source, spans, a):
    scene, _, camera = source.partition("-")
    log = f"{EP}/render/log/{source}_motion.txt"
    os.makedirs(os.path.dirname(log), exist_ok=True)
    args = [f"scene={scene}", *([f"cam={camera}"] if camera else []), "span=" + ",".join(f"{x}-{y}" for x, y in spans), "out=frames/motion",
            f"pct={a.pct}", f"spp={a.spp}", f"step={a.every}", f"mb={int(a.blur)}", "camera=12"]
    with open(log, "w", encoding="utf8", errors="replace") as f:
        subprocess.run([BLENDER, "-b", "--python", f"{EP}/scenes/history/history_shot.py", "--", *args], stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, timeout=3600)


def main():
    sys.stdout.reconfigure(encoding="utf8")
    a = argparse.ArgumentParser()
    a.add_argument("sources", nargs="*")
    a.add_argument("--pct", type=int, default=60)
    a.add_argument("--spp", type=int, default=8)
    a.add_argument("--every", type=int, default=2)
    a.add_argument("--blur", action="store_true", help="bật nhòe chuyển động như bản cuối")
    a.add_argument("--force", action="store_true", help="xóa bản xem chuyển động cũ của các nguồn này rồi dựng lại")
    a = a.parse_args()
    for source, spans in storyboard.needed(storyboard.SHOTS).items():
        if source in OTHER or source.startswith("map-") or a.sources and source not in a.sources:
            continue
        if a.force:
            shutil.rmtree(f"{FOLDER}/{source}", ignore_errors=True)
        todo = missing(source, spans, a.every)
        if not todo:
            continue
        start = time.time()
        render(source, spans, a)
        left = missing(source, spans, a.every)
        print(f"{source:28s} {len(todo) - len(left)}/{len(todo)} khung, {time.time() - start:.0f} s" + (f"  THIẾU, xem render/log/{source}_motion.txt" if left else ""), flush=True)


if __name__ == "__main__":
    main()
