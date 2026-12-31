"""Dựng bản cuối: chỉ những khung mà storyboard.py dùng tới, lần lượt từng nguồn (máy 16 GB RAM chỉ chạy được một Blender).

    python render_shots.py [nguồn ...] [--spp 32] [--plan]

--plan chỉ in ra còn thiếu bao nhiêu khung. Chạy lại lúc nào cũng được: khung đã có không dựng lại, không xóa gì.
Khung ra: render/frames/<nguồn>/f_####.jpg, cỡ 1280×536. Cảnh Trái Đất dựng bằng scripts/render_earth.sh."""
import argparse
import os
import subprocess
import sys
import time

EP = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, EP)
import storyboard  # noqa: E402

BLENDER = os.environ.get("BLENDER", "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe")
CITY = {"intro": "opening", "ending": "ending"}  # nguồn khung -> đoạn bay trong scenes/flight
ELSEWHERE = {"black", "earth"}
TRIES = 3  # card đồ họa thỉnh thoảng hết bộ nhớ giữa chừng


def missing(source, span):
    folder = f"{EP}/render/frames/{source}"
    have = set(os.listdir(folder)) if os.path.isdir(folder) else set()
    return [f for f in range(span[0], span[1] + 1) if f"f_{f:04d}.jpg" not in have]


def command(source, span, samples):
    only = f"span={span[0]}-{span[1]}"
    if source in CITY:
        return [f"{EP}/scenes/flight/flight_shot.py", "--", f"film={CITY[source]}", "all=1", only, f"spp={samples}", "pct=100"]
    scene, _, camera = source.partition("-")
    return [f"{EP}/scenes/history/history_shot.py", "--", f"scene={scene}", *([f"cam={camera}"] if camera else []), only, f"spp={samples}", "pct=100"]


def render(source, span, samples):
    log = f"{EP}/render/log/{source}_final.txt"
    os.makedirs(os.path.dirname(log), exist_ok=True)
    start = time.time()
    with open(log, "a", encoding="utf8", errors="replace") as f:
        subprocess.run([BLENDER, "-b", "--python", *command(source, span, samples)], stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
    return time.time() - start


def main():
    sys.stdout.reconfigure(encoding="utf8")
    a = argparse.ArgumentParser()
    a.add_argument("sources", nargs="*")
    a.add_argument("--spp", type=int, default=32)
    a.add_argument("--plan", action="store_true")
    a = a.parse_args()
    total = 0
    for source, spans in storyboard.needed(storyboard.SHOTS).items():
        if source in ELSEWHERE or source.startswith("map-") or a.sources and source not in a.sources:
            continue
        for span in spans:
            for attempt in range(TRIES):
                left = missing(source, span)
                if not left:
                    break
                if a.plan:
                    total += len(left)
                    print(f"{source:28s} {span[0]}-{span[1]}: còn {len(left)} khung")
                    break
                seconds = render(source, (left[0], left[-1]), a.spp)
                print(f"{source:28s} {left[0]}-{left[-1]}: {len(left)} khung, {seconds:.0f} s", flush=True)
            else:
                print(f"{source}: vẫn thiếu {len(missing(source, span))} khung sau {TRIES} lần, xem render/log/{source}_final.txt", flush=True)
    if a.plan:
        print("tổng cộng", total, "khung")


if __name__ == "__main__":
    main()
