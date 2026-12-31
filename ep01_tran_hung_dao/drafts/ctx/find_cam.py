import sys, math, itertools; sys.path.insert(0, sys.argv[1]); from mapkit import *
sys.stdout.reconfigure(encoding="utf8")
P = dict(Pest=(47.5, 19.04), Kiev=(50.45, 30.5), Karakorum=(47.2, 102.8), Kaesong=(37.97, 126.55), LamAn=(30.25, 120.17), DaiLy=(25.6, 100.27), ThangLong=(21.035, 105.855), Vijaya=(13.93, 109.07))
X = {k: on_sphere(*at(v)[0]) for k, v in P.items()}; C = np.array([0, 0, -RE])
def cam_ll(lat, lon, az, pitch, dist, lens=22.):
    a, e = math.radians(az), math.radians(pitch); T = on_sphere(*at((lat, lon))[0]); up = (T - C) / np.linalg.norm(T - C); N = on_sphere(*at((lat + .2, lon))[0]) - T; N -= up * (N @ up); N /= np.linalg.norm(N); E = np.cross(N, up); f = N * math.cos(a) + E * math.sin(a); d = f * math.cos(e) - up * math.sin(e); p = T - d * dist / 10.
    u = (p - C) / np.linalg.norm(p - C); u = N if abs(u @ -d) > .98 else u; x = np.cross(u, -d); x /= np.linalg.norm(x); return Cam(p, np.stack([x, np.cross(-d, x), -d], 1), lens)
best = []
for lat, lon, az, pitch, dist in itertools.product((26, 30, 34, 38), (68, 74, 80, 86), (-20, -10, 0, 10), (60, 70, 80), (7000, 8500, 10000, 12000)):
    c = cam_ll(lat, lon, az, pitch, dist); m = 9
    for k, v in X.items():
        x, y, z = c.project(v); n = (v - C) / RE; f = (c.p - v) @ n / np.linalg.norm(c.p - v); m = min(m, (x - 60) / 640, (1220 - x) / 640, (y - 50) / 268, (486 - y) / 268, (f - .12) * 3) if z > 0 else -9
    a = c.project(X["Kaesong"])[0] - c.project(X["Pest"])[0]; best.append((m, a, (lat, lon, az, pitch, dist)))
for m, a, q in sorted(best, key=lambda b: -(min(b[0], .12) * 10 + b[1] / 640))[:8]: print(round(m, 2), round(float(a)), q, {k: tuple(int(round(float(t))) for t in cam_ll(*q).project(v)[:2]) for k, v in X.items()})
