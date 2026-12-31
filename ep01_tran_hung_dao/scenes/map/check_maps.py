"""Vẽ vài khung mỗi bản đồ bằng tấm nền thật của máy này, ghép thành một ảnh để xem trước. Không đụng tới khung của phim.

    python ep01_tran_hung_dao/scenes/map/check_maps.py          → render/map/check/sheet.jpg"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "render", "map", "check")
STEP = 120  # cứ 5 giây lấy một khung
MAPS = "world family war1258 pretext flight summer1285 campaign peace1294".split()

try:
    import cv2
    import numpy as np
    import scipy  # noqa: F401
    from PIL import Image  # noqa: F401
except ImportError as missing:
    base = getattr(sys, "_base_executable", "")
    if sys.prefix != sys.base_prefix and base:  # đang bật .venv-sound hay .venv-voice: bản đồ cần Python chung của máy
        sys.exit(subprocess.run([base, os.path.abspath(__file__)]).returncode)
    sys.exit(f"Python thiếu gói ({missing.name}). Chạy: python -m pip install --user numpy scipy opencv-python pillow")


def main():
    sys.stdout.reconfigure(encoding="utf8")
    data = os.path.join(HERE, "..", "..", "render", "map")
    need = [f"plates/{n}_{f}" for n in ("map", "ctx") for f in ("0306.jpg", "0326.jpg", "cam.json")] + ["sprites/yuan_000.png", "sprites/viet_000.png"]
    if lost := [f for f in need if not os.path.exists(os.path.join(data, f))]:
        sys.exit(f"Thiếu trong {os.path.normpath(data)}: {', '.join(lost)}")
    rows = []
    for name in MAPS:
        folder = os.path.join(OUT, name)
        os.makedirs(folder, exist_ok=True)
        for f in os.listdir(folder):  # ảnh của lần xem trước
            if f.endswith(".jpg"):
                os.remove(os.path.join(folder, f))
        subprocess.run([sys.executable, os.path.join(HERE, "mapfilm.py"), name, folder, str(STEP)], check=True)
        for f in sorted(os.listdir(folder)):
            im = cv2.resize(cv2.imread(os.path.join(folder, f)), (640, 268), interpolation=cv2.INTER_AREA)
            cv2.putText(im, f"{name} {(int(f[2:6]) - 1) / 24:.0f}s", (8, 260), 0, .5, (255, 255, 255), 1, cv2.LINE_AA)
            rows.append(im)
    rows += [np.zeros_like(rows[0])] * (-len(rows) % 3)
    sheet = os.path.normpath(os.path.join(OUT, "sheet.jpg"))
    cv2.imwrite(sheet, np.vstack([np.hstack(rows[i:i + 3]) for i in range(0, len(rows), 3)]))
    print("XONG:", sheet)
    if sys.platform == "win32":
        os.startfile(sheet)


if __name__ == "__main__":
    main()
