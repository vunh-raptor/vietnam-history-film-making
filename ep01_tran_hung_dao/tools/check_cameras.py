"""Đo đường máy quay của các góc trong storyboard.py trước khi render: dựng cảnh, không dựng ảnh.

    python check_cameras.py [nguồn ...] [--step 12] [--reuse]

Mỗi góc ra một dòng, chỉ tính những khung có mặt trong phim. --reuse chỉ đọc số đo có sẵn trong render/meta
(preview_motion.py ghi luôn khi dựng) và không bao giờ mở Blender: chạy được trong lúc máy đang bận dựng.
Cách đo và ngưỡng: .claude/skills/nolan-epic-style/scripts/check_camera.py. Cảnh lịch sử cố ý đứng sát người
và để hậu cảnh mềm, nên ở đây chỉ báo ba lỗi làm người xem chóng mặt: nhòe, lia nhanh, nghiêng.
Cú máy nào dùng quá khung cuối của cảnh thì báo ĐỨNG HÌNH: hết hoạt cảnh, người và nước đứng yên."""
import argparse
import json
import os
import subprocess
import sys

EP = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path[:0] = [EP, os.path.join(EP, "..", ".claude", "skills", "nolan-epic-style", "scripts")]
import storyboard  # noqa: E402
from check_camera import report  # noqa: E402
from preview_shots import BLENDER, OTHER  # noqa: E402

DIZZY = ("NHÒE", "LIA NHANH", "NGHIÊNG")


def measured(source):
    return f"{EP}/render/meta/{source}_camera.json"


def measure(source, step):
    """Dựng cảnh trong Blender rồi ghi vị trí, hướng máy và khoảng cách tới vật."""
    scene, _, cam = source.partition("-")
    log = f"{EP}/render/log/{source}_camera.txt"
    os.makedirs(os.path.dirname(log), exist_ok=True)
    args = [BLENDER, "-b", "--python", f"{EP}/scenes/history/history_shot.py", "--", f"scene={scene}", *([f"cam={cam}"] if cam else []), f"camera={step}", "cloth=0", "norender=1"]
    with open(log, "w", encoding="utf8", errors="replace") as f:
        subprocess.run(args, stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, timeout=1800)


def frozen_frames(source):
    """Số khung phim dùng vượt quá độ dài của cảnh (render/meta/<nguồn>.json do bộ dựng cảnh ghi)."""
    with open(f"{EP}/render/meta/{source}.json") as f:
        length = json.load(f)["frames"]
    last_used = max(end for _, end in storyboard.needed(storyboard.SHOTS)[source])
    return max(0, last_used - length)


def in_film(source, data):
    """Chỉ giữ các khung thật sự được cắt vào phim: chỗ nối giữa hai cú máy không phải là lia."""
    spans = [(s.first, s.first + s.frames) for s in storyboard.SHOTS if s.source == source]
    kept = {}
    for number, (first, end) in enumerate(spans):
        inside = [r for r in data["frames"] if first <= r["f"] < end]
        if len(inside) > 1:
            kept[number, first, end] = dict(data, frames=inside)
    return kept


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    a = argparse.ArgumentParser()
    a.add_argument("sources", nargs="*")
    a.add_argument("--step", type=int, default=12)
    a.add_argument("--reuse", action="store_true")
    a = a.parse_args()
    unmeasured = []
    for source in a.sources or [s for s in storyboard.needed(storyboard.SHOTS) if s not in OTHER and not s.startswith("map-")]:
        if a.reuse and not os.path.exists(measured(source)):
            unmeasured.append(source)
            continue
        if not a.reuse:
            measure(source, a.step)
        if not os.path.exists(measured(source)):
            print(f"{source:26s} KHÔNG ĐO ĐƯỢC, xem render/log/{source}_camera.txt", flush=True)
            continue
        with open(measured(source)) as f:
            data = json.load(f)
        if frozen_frames(source):
            print(f"{source:26s} ĐỨNG HÌNH {frozen_frames(source)} khung cuối", flush=True)
        for (_, first, end), part in in_film(source, data).items():
            rows, errors, _ = report(part, show=False)
            if not rows:
                continue
            found = [f"{name} {sum(name in e for e in errors)}/{len(rows)}" for name in DIZZY if any(name in e for e in errors)]
            print(f"{source:26s} {first:4d}-{end - 1:<4d} nhòe {max(r['nhoe'] for r in rows):4.1f} px  nghiêng {max(abs(r['roll']) for r in rows):4.1f}°"
                  f"  {max(r['v'] for r in rows):5.1f} m/s  gần nhất {min(r['gan'] for r in rows):5.2f} m  {', '.join(found) or 'ổn'}", flush=True)
    if unmeasured:
        print("chưa có số đo:", ", ".join(unmeasured))
