"""Đo ảnh thử / khung phim: nét, ám màu, độ rực, đen, sáng. Chạy trước khi khen một khung hình.

  python check_look.py <ảnh|thư mục|video> [...] [--mode gold|day|mist|night] [--width 1280] [--every 12] [--sheet bang.jpg]

Mọi ảnh được đưa về cùng bề ngang bản cuối (--width) rồi mới đo, nên ảnh thử nhỏ phóng to sẽ bị trừ điểm nét đúng như mắt thấy.
Số đo chỉ để bắt lỗi. Qua hết các mức vẫn phải tự nhìn ảnh ở cỡ thật."""
import sys, os, glob, argparse
import cv2, numpy as np

# Mức chấp nhận cho từng loại cảnh. Hiệu chỉnh ngày 2026-12-28 trên ảnh chụp thật của khu Mê Linh, cầu Ba Son và khung phim tập 1 (references/camera-and-light.md, mục "Mức đo").
# gold: đoạn thành phố hôm nay, hiệu chỉnh trên ba ảnh MOOD_* đã được chủ phim duyệt; ở đó một sắc nóng và độ rực cao là cố ý.
LIMITS = {
    "gold":  dict(net=.40, hong_tim=.05, am=1.1, a=14, b=(15, 24), ruc=25, den=60, sang=(0, .06)),
    "day":   dict(net=.40, hong_tim=.08, am=.85, a=6, ruc=20, den=36, sang=(0, .12)),
    "mist":  dict(net=.30, hong_tim=.08, am=.90, a=6, ruc=16, den=80, sang=(0, .25)),
    "night": dict(net=.25, hong_tim=.08, am=1.1, a=18, ruc=30, den=14, sang=(.0002, .05)),
}


def load(paths, every):
    """Trả về [(tên, ảnh BGR)] từ ảnh, thư mục, mẫu * hoặc video."""
    out = []
    for p in paths:
        files = sorted(glob.glob(p)) if any(c in p for c in "*?") else [p]
        for f in files:
            if os.path.isdir(f):
                L = sorted(x for x in os.listdir(f) if x.lower().endswith((".jpg", ".png")))
                out += [(x, cv2.imread(os.path.join(f, x))) for x in L[::every]]
            elif f.lower().endswith((".mp4", ".mov", ".mkv")):
                c = cv2.VideoCapture(f); i = 0
                while True:
                    ok, im = c.read()
                    if not ok: break
                    if i % every == 0: out.append((f"{os.path.basename(f)}@{i}", im))
                    i += 1
            else:
                out.append((os.path.basename(f), cv2.imread(f)))
    return [(n, im) for n, im in out if im is not None]


def crop_bars(im):
    """Bỏ dải đen trên dưới của bản phim đóng khung."""
    r = im.max(axis=(1, 2)) > 18
    if r.all() or r.sum() < im.shape[0] * .4: return im
    i = np.nonzero(r)[0]; return im[i[0]:i[-1] + 1]


def measure(im, width):
    im = crop_bars(im); h, w = im.shape[:2]
    if w != width: im = cv2.resize(im, (width, max(8, round(h * width / w))), interpolation=cv2.INTER_AREA if w > width else cv2.INTER_CUBIC)
    f = im.astype("f4") / 255; L = f @ np.array([.114, .587, .299], "f4")
    # nét: chi tiết cỡ 1-2 điểm ảnh so với chi tiết cỡ vừa, chỉ tính ở ô có vân
    a = cv2.GaussianBlur(L, (0, 0), .8); b = cv2.GaussianBlur(L, (0, 0), 3.); fine, mid = (L - a) ** 2, (a - b) ** 2; T = 40
    H, W = L.shape[0] // T * T, L.shape[1] // T * T; tile = lambda x: x[:H, :W].reshape(H // T, T, W // T, T).mean((1, 3))
    ef, em = np.sqrt(tile(fine)), np.sqrt(tile(mid)); ok = em > .006; r = ef[ok] / em[ok] if ok.any() else np.zeros(1)
    # màu: tỉ lệ sắc theo trọng số độ rực
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype("f4"); hue = hsv[..., 0] * 2; c = f.max(2) - f.min(2); S = c.sum() + 1e-6
    part = lambda lo, hi: float(c[(hue >= lo) & (hue < hi)].sum() / S); lab = cv2.cvtColor(f, cv2.COLOR_BGR2LAB); m = (lab[..., 0] > 20) & (lab[..., 0] < 88); m = m if m.any() else np.ones_like(m)
    hist = np.histogram(hue, 36, (0, 360), weights=c)[0]; mot = float((hist + np.roll(hist, 1) + np.roll(hist, -1) + np.roll(hist, 2) + np.roll(hist, -2)).max() / S)
    v = np.percentile(L * 255, [1, 50, 99])
    return dict(net=float(np.percentile(r, 70)), o_net=float((r > .15).mean()), a=float(lab[..., 1][m].mean()), b=float(lab[..., 2][m].mean()), ruc=float(np.hypot(lab[..., 1], lab[..., 2]).mean()),
                hong_tim=part(262, 345), do_cam=part(345, 361) + part(0, 45), lanh=part(170, 262), mot_mau=mot, den=float(v[0]), giua=float(v[1]), sang=float((L > .97).mean()), cat=float((L > .995).mean()))


def judge(m, mode):
    k = LIMITS[mode]; e = []
    if m["net"] < k["net"]: e.append("MỜ")
    if m["hong_tim"] > k["hong_tim"] and m["ruc"] > 5: e.append("HỒNG TÍM")
    if m["a"] > k["a"]: e.append("ÁM ĐỎ")
    if "b" in k and m["b"] < k["b"][0]: e.append("THIẾU VÀNG")
    if "b" in k and m["b"] > k["b"][1]: e.append("NGẢ NÂU")
    if m["do_cam"] > k["am"] and m["ruc"] > 12: e.append("MỘT SẮC NÓNG")
    if m["ruc"] > k["ruc"]: e.append("QUÁ RỰC")
    if m["den"] > k["den"]: e.append("ĐEN SỮA")
    if m["sang"] < k["sang"][0]: e.append("THIẾU ĐIỂM SÁNG")
    if m["sang"] > k["sang"][1]: e.append("CHÁY SÁNG")
    return e


if __name__ == "__main__":
    A = argparse.ArgumentParser(); A.add_argument("paths", nargs="+"); A.add_argument("--mode", choices=LIMITS, default="day"); A.add_argument("--width", type=int, default=1280); A.add_argument("--every", type=int, default=1); A.add_argument("--sheet"); a = A.parse_args()
    sys.stdout.reconfigure(encoding="utf8"); P = load(a.paths, a.every)
    if not P: sys.exit("Không đọc được ảnh nào")
    print(f"{'ảnh':<30}{'gốc':>6}{'nét':>6}{'ô nét':>7}{'a*':>6}{'b*':>6}{'rực':>6}{'hồng tím':>10}{'đỏ cam':>8}{'lạnh':>6}{'đen':>5}{'giữa':>6}{'sáng%':>7}  lỗi"); R = []; loi = 0
    for n, im in P:
        m = measure(im, a.width); R.append(m); e = judge(m, a.mode); loi += bool(e)
        print(f"{n[-29:]:<30}{im.shape[1]:>6}{m['net']:>6.2f}{m['o_net']:>6.0%} {m['a']:>6.1f}{m['b']:>6.1f}{m['ruc']:>6.1f}{m['hong_tim']:>10.0%}{m['do_cam']:>8.0%}{m['lanh']:>6.0%}{m['den']:>5.0f}{m['giua']:>6.0f}{m['sang']*100:>7.2f}  {', '.join(e) or 'đạt'}")
    med = {k: float(np.median([r[k] for r in R])) for k in R[0]}
    print(f"\n{len(P)} ảnh, {loi} ảnh có lỗi. Trung vị: nét {med['net']:.2f} · a* {med['a']:.1f} · rực {med['ruc']:.1f} · hồng tím {med['hong_tim']:.0%} · đỏ cam {med['do_cam']:.0%} · lạnh {med['lanh']:.0%} · đen {med['den']:.0f}")
    if a.sheet:
        W = 480; cells = [cv2.resize(crop_bars(im), (W, round(W * 536 / 1280)), interpolation=cv2.INTER_AREA) for _, im in P]
        for c, (n, _), r in zip(cells, P, R): t = f"{n[-24:]} net {r['net']:.2f} a {r['a']:.0f}"; cv2.putText(c, t, (6, 14), 0, .42, (0, 0, 0), 3); cv2.putText(c, t, (6, 14), 0, .42, (255, 255, 255), 1)
        cells += [np.zeros_like(cells[0])] * (-len(cells) % 4); cv2.imwrite(a.sheet, np.vstack([np.hstack(cells[i:i + 4]) for i in range(0, len(cells), 4)]), [1, 90])
