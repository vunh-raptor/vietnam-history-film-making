"""Gom bản thu nhỏ của những thứ chỉ có trên máy dựng (earth/, render/) thành một tệp zip nhẹ, để phiên làm việc trên mây thử đúng hình thật.
    python scripts/pack_samples.py            tạo ep01_tran_hung_dao/render/mau_local.zip
    python scripts/pack_samples.py --push     tạo xong thì đẩy tệp ấy lên nhánh mau-local (kho công khai thì ai cũng xem được)
Chỉ đọc, không sửa hay xóa gì trong earth/ và render/."""
import os
os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
os.environ["OPENCV_IO_MAX_IMAGE_PIXELS"] = str(2 ** 32)
import subprocess, sys, tempfile, time, zipfile
import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = os.path.join(ROOT, "ep01_tran_hung_dao")
OUT = os.path.join(EP, "render", "mau_local.zip")
BRANCH = "mau-local"
IMAGES = (".png", ".jpg", ".jpeg", ".exr")


def inventory():
    """Mỗi thư mục một dòng; thư mục ít tệp thì kể từng tệp."""
    lines = []
    for top in ("earth", "render", "models"):
        for folder, subs, files in os.walk(os.path.join(EP, top)):
            subs.sort()
            if not files:
                continue
            info = [(f, os.stat(os.path.join(folder, f))) for f in sorted(files)]
            day = time.strftime("%Y-%m-%d %H:%M", time.localtime(max(s.st_mtime for _, s in info)))
            lines.append(f"{os.path.relpath(folder, EP).replace(os.sep, '/')}/  {len(info)} tệp  {sum(s.st_size for _, s in info) / 1e6:.1f} MB  mới nhất {day}  {info[0][0]} … {info[-1][0]}")
            if len(info) <= 40:
                lines += [f"    {f}  {s.st_size / 1e6:.2f} MB  {time.strftime('%Y-%m-%d %H:%M', time.localtime(s.st_mtime))}" for f, s in info]
    return "\n".join(lines) + "\n"


def small(path, width):
    """-> (ảnh thu nhỏ dạng JPEG giữ đủ màu từng kênh, cỡ gốc)"""
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if im is None:
        return None, None
    size = im.shape[1], im.shape[0]
    if size[0] > width:
        im = cv2.resize(im, (width, max(1, round(size[1] * width / size[0]))), interpolation=cv2.INTER_AREA)
    if im.ndim == 3 and im.shape[2] == 4:  # nền trong suốt: đặt lên xám cho thấy mép
        top = {"uint8": 255., "uint16": 65535.}.get(im.dtype.name, 1.)
        a = im[..., 3:].astype("f4") / top
        im = im[..., :3].astype("f4") / top * (a if top > 1 else 1.) + .35 * (1 - a)  # EXR đã nhân sẵn độ trong
    if im.dtype == np.uint16:
        im = im.astype("f4") / 65535
    if im.dtype != np.uint8:
        im = (np.clip(im, 0, 1) * 255 + .5).astype("u1")
    ok, data = cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 92, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    return (data.tobytes() if ok else None), size


def wanted():
    """Từng tệp cần gom: (đường dẫn trong tập phim, bề rộng thu nhỏ hoặc 0 = giữ nguyên)."""
    def files(folder):
        full = os.path.join(EP, folder)
        return sorted(f"{folder}/{f}" for f in os.listdir(full) if os.path.isfile(os.path.join(full, f))) if os.path.isdir(full) else []
    for f in files("earth/maps"):
        if f.lower().endswith(IMAGES):
            yield f, 4096 if any(k in f for k in ("cloud2", "shore", "country")) else 2048
    for f in files("earth/clouds")[:40]:
        if f.lower().endswith(IMAGES):
            yield f, 1408
    for f in files("render/map/plates"):
        yield f, 0
    for f in files("render/map/sprites")[:20]:
        yield f, 0
    for folder in ("render/frames/earth", "render/frames/motion/earth"):  # cú máy rơi xuống: dày ở chỗ nối với bản đồ, thưa ở chỗ khác
        have = {int(f[-8:-4]): f for f in files(folder) if f.endswith(".jpg") and f[-8:-4].isdigit()}
        pick = [k for k in have if k in (1, 40, 80) or 100 <= k <= 156 or (156 < k <= 276 and k % 12 == 0)]
        for k in sorted(pick):
            yield have[k], 0
        if pick:
            break


def pack():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        notes = []
        for name, width in wanted():
            path = os.path.join(EP, name)
            try:
                if width:
                    data, size = small(path, width)
                    if data is None:
                        notes.append(f"KHÔNG ĐỌC ĐƯỢC {name}")
                        continue
                    z.writestr(name.rsplit(".", 1)[0] + "__" + name.rsplit(".", 1)[1] + ".jpg", data)
                    notes.append(f"{name}  gốc {size[0]}×{size[1]}")
                else:
                    z.write(path, name)
            except Exception as e:  # một tệp hỏng không làm mất cả gói
                notes.append(f"LỖI {name}: {e}")
            print(name, flush=True)
        z.writestr("danh_sach.txt", inventory())
        z.writestr("ghi_chu.txt", "\n".join(notes) + "\n")
    print(f"\nXong: {OUT}  {os.path.getsize(OUT) / 1e6:.1f} MB")


def push():
    """Kho git tạm ở ngoài, nên thư mục đang làm việc không bị đụng tới."""
    url = subprocess.check_output(["git", "-C", ROOT, "remote", "get-url", "origin"], text=True).strip()
    who = [subprocess.run(["git", "-C", ROOT, "config", k], capture_output=True, text=True).stdout.strip() for k in ("user.name", "user.email")]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        with zipfile.ZipFile(OUT) as z:
            z.extractall(d)
        git = lambda *a: subprocess.run(["git", "-C", d, "-c", f"user.name={who[0] or 'mau'}", "-c", f"user.email={who[1] or 'mau@localhost'}", "-c", "core.autocrlf=false", *a], check=True)
        git("init", "-q")
        git("checkout", "-q", "-b", BRANCH)
        git("add", "-A", "-f")
        git("commit", "-q", "-m", "Bản thu nhỏ của hình chỉ có trên máy dựng")
        git("push", "-f", url, BRANCH)
    print(f"Đã đẩy lên nhánh {BRANCH}")


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf8")
    pack()
    if "--push" in sys.argv:
        push()
