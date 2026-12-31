"""Dựng khung thử cho các góc máy trong storyboard.py, lần lượt từng góc (máy 16 GB RAM chỉ chạy được một Blender).

    python preview_shots.py [nguồn ...] [--pct 60] [--spp 24] [--per-shot 2] [--force]

Không nêu nguồn thì làm mọi góc của phần lịch sử còn thiếu ảnh. Ảnh ra: render/stills/<nguồn>_<khung>.jpg
Ảnh thử cũ của cùng góc, ở khung khác, chuyển vào render/stills/old để bản nháp không ghép nhầm."""
import argparse
import glob
import os
import re
import subprocess
import sys
import time

EP = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, EP)
import storyboard  # noqa: E402

BLENDER = os.environ.get("BLENDER", "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe")
OTHER = {"intro", "earth", "ending", "black"}  # có bộ dựng riêng


def frames_for(source, per_shot):
    """Khung đại diện: giữa mỗi cú máy, hoặc trải đều nếu cần nhiều hơn một."""
    out = set()
    for s in storyboard.SHOTS:
        if s.source == source:
            n = 1 if s.frames < 40 else per_shot
            out |= {s.first + round(s.frames * (i + .5) / n) for i in range(n)}
    return sorted(out)


def still(source, frame):
    return f"{EP}/render/stills/{source}_{frame:04d}.jpg"


def set_aside(source, frames):
    """Cất ảnh thử của lần dựng trước, trừ những khung vừa dựng lại."""
    folder = f"{EP}/render/stills"
    os.makedirs(folder + "/old", exist_ok=True)
    for path in glob.glob(f"{folder}/{source}_[0-9][0-9][0-9][0-9].jpg"):
        if int(path[-8:-4]) not in frames:
            os.replace(path, f"{folder}/old/{os.path.basename(path)}")


def run(source, frames, pct, spp, extra=(), fresh=False):
    scene, _, cam = source.partition("-")
    log = f"{EP}/render/log/{source}.txt"
    os.makedirs(os.path.dirname(log), exist_ok=True)
    args = [BLENDER, "-b", "--python", f"{EP}/scenes/history/history_shot.py", "--", f"scene={scene}", *([f"cam={cam}"] if cam else []),
            "fr=" + ",".join(map(str, frames)), f"pct={pct}", f"spp={spp}", *extra]
    t = time.time()
    with open(log, "w", encoding="utf8", errors="replace") as f:
        subprocess.run(args, stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, timeout=1800)
    text = open(log, encoding="utf8", errors="replace").read()
    bad = [l for l in text.splitlines() if re.search(r"Error: |Error$|, line \d+, in", l) and "mpfb" not in l]
    if fresh and f"DONE {source}" in text:
        set_aside(source, frames)
    print(f"{source:26s} {frames} {time.time() - t:5.0f} s", "" if f"DONE {source}" in text else "LỖI: " + " | ".join(bad[-3:]), flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    a = argparse.ArgumentParser()
    a.add_argument("sources", nargs="*")
    a.add_argument("--pct", type=int, default=60)
    a.add_argument("--spp", type=int, default=24)
    a.add_argument("--per-shot", type=int, default=2)
    a.add_argument("--force", action="store_true")
    a.add_argument("--extra", nargs="*", default=[])
    a = a.parse_args()
    for source in a.sources or [s for s in storyboard.needed(storyboard.SHOTS) if s not in OTHER and not s.startswith("map-")]:
        frames = [f for f in frames_for(source, a.per_shot) if a.force or not os.path.exists(still(source, f))]
        if frames:
            run(source, frames, a.pct, a.spp, a.extra, fresh=a.force)
