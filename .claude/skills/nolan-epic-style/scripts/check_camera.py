"""Đo đường máy quay TRƯỚC khi render: nhòe chuyển động, lia quá nhanh, nghiêng, sát vật, nền mờ, giật.

  python check_camera.py duong_may.json [--width 1280] [--blur 3] [--roll 3] [--near 1.2]

duong_may.json do camera_export.py ghi từ Blender. Trong Python có thể gọi thẳng report(data) với cùng cấu trúc.
Cách tính: chiếu lại lưới 5x3 điểm của khung f sang khung f+1 bằng khoảng cách thật, ra số điểm ảnh dịch chuyển; nhân với độ mở màn trập ra vệt nhòe."""
import sys, json, math, argparse
import numpy as np


def rot(q):
    w, x, y, z = q; n = math.sqrt(w * w + x * x + y * y + z * z); w, x, y, z = w / n, x / n, y / n, z / n
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])


def report(D, width=1280, blur=3., roll=3., near=1.2, show=True):
    F = {r['f']: r for r in D['frames']}; g = D['grid']; asp = D['h'] / D['w']; H = width * asp; R = []
    xy = np.array([(((i + .5) / g[0] - .5) * width, ((j + .5) / g[1] - .5) * H) for j in range(g[1]) for i in range(g[0])])
    for f, a in sorted(F.items()):
        b = F.get(f + 1)
        if 'd' not in a or not b: continue
        A, B = rot(a['q']), rot(b['q']); fa, fb = [r['lens'] / r['sensor'] * width for r in (a, b)]; d = np.array(a['d'])
        v = np.c_[xy / fa, -np.ones(len(xy))]; v /= np.linalg.norm(v, axis=1)[:, None]; X = np.array(a['p']) + (v * d[:, None]) @ A.T
        c = (X - np.array(b['p'])) @ B; ok = c[:, 2] < -1e-3; uv = c[:, :2] / -np.where(ok, c[:, 2], -1)[:, None] * fb; m = np.linalg.norm(uv - xy, axis=1)[ok]
        m = m if len(m) else np.zeros(1); sh = a['shutter']; up = A[2, 1]; right = A[2, 0]; ro = math.degrees(math.atan2(right, max(1e-6, up)))
        sp = np.linalg.norm(np.array(b['p']) - a['p']) * D['fps']; an = 2 * math.degrees(math.acos(min(1, abs(np.dot(a['q'], b['q']) / np.linalg.norm(a['q']) / np.linalg.norm(b['q']))))) * D['fps']
        foc, N, fl = a['focus'] * 1000, a['fstop'], a['lens']; nen = 0. if not N or foc <= fl else fl * fl / (N * (foc - fl)) / a['sensor'] * width      # vòng mờ của vật ở vô cực
        R.append(dict(f=f, t=(f - 1) / D['fps'], v=sp, xoay=an, roll=ro, lens=fl, gan=float(d.min()), giua=float(np.median(d)), dich=float(np.median(m)), nhoe=float(np.median(m) * sh), nhoe_max=float(m.max() * sh), nen=float(nen)))
    lim = width / (7 * D['fps']); E = []
    for r in R:
        e = []
        if r['nhoe'] > blur * width / 1280: e.append('NHÒE')
        if r['dich'] > lim: e.append('LIA NHANH')
        if abs(r['roll']) > roll: e.append('NGHIÊNG')
        if r['gan'] < near: e.append('SÁT VẬT')
        if r['nen'] > 3 * width / 1280: e.append('NỀN MỜ')
        E.append(e)
    if show:
        print(f"{'khung':>6}{'giây':>7}{'m/s':>7}{'xoay°/s':>9}{'nghiêng°':>10}{'mm':>5}{'gần m':>8}{'giữa m':>8}{'dịch px':>9}{'nhòe px':>9}{'nền mờ px':>11}  lỗi")
        for r, e in zip(R, E): print(f"{r['f']:>6}{r['t']:>7.1f}{r['v']:>7.1f}{r['xoay']:>9.1f}{r['roll']:>10.1f}{r['lens']:>5.0f}{r['gan']:>8.1f}{r['giua']:>8.0f}{r['dich']:>9.1f}{r['nhoe']:>9.1f}{r['nen']:>11.1f}  {', '.join(e)}")
    n = max(1, len(R)); q = lambda k: float(np.median([r[k] for r in R])); tl = lambda w: sum(w in e for e in E) / n
    S = dict(nhoe=q('nhoe'), dich=q('dich'), roll_max=max(abs(r['roll']) for r in R), v_max=max(r['v'] for r in R), gan_min=min(r['gan'] for r in R), sach=sum(not e for e in E) / n)
    if show: print(f"\n{len(R)} mẫu · nhòe giữa {S['nhoe']:.1f} px · nghiêng lớn nhất {S['roll_max']:.0f}° · nhanh nhất {S['v_max']:.0f} m/s · gần nhất {S['gan_min']:.1f} m\nkhông lỗi {S['sach']:.0%} · nhòe {tl('NHÒE'):.0%} · lia nhanh {tl('LIA NHANH'):.0%} · nghiêng {tl('NGHIÊNG'):.0%} · sát vật {tl('SÁT VẬT'):.0%} · nền mờ {tl('NỀN MỜ'):.0%}   (ngưỡng lia: {lim:.1f} px mỗi khung = 7 giây qua hết khung hình)")
    return R, E, S


if __name__ == '__main__':
    A = argparse.ArgumentParser(); A.add_argument('json'); A.add_argument('--width', type=int, default=1280); A.add_argument('--blur', type=float, default=3.); A.add_argument('--roll', type=float, default=3.); A.add_argument('--near', type=float, default=1.2); a = A.parse_args()
    sys.stdout.reconfigure(encoding='utf8'); report(json.load(open(a.json)), a.width, a.blur, a.roll, a.near)
