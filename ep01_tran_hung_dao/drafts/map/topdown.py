from mapkit import *
n = 1200; a = 9000.; X, Y = np.meshgrid(np.linspace(-a, a, n), np.linspace(a, -a, n)); X, Y = X.astype("f4"), Y.astype("f4")
E, sd = land.fields(X, Y); g, s = land.flat(X, Y, sd, np.hypot(X, Y)); print(s.min(), s.max(), g.min(), g.max())
im = np.zeros((n, n, 3), "f4"); im[:] = (.25, .42, .28); im[s > -30] = (.25, .45, .70); im[s > 165] = (.75, .45, .20); im = im * (1 + np.clip(E, 0, 200)[..., None] / 260)
im = np.clip(im * 255, 0, 255).astype("u1")
px = lambda x, y: (int((x * 1000 + a) / (2 * a) * n), int((a - y * 1000) / (2 * a) * n))
for k in range(-9, 10):
    cv2.line(im, px(k, -9), px(k, 9), (255, 255, 255) if k == 0 else (150, 150, 150), 1); cv2.line(im, px(-9, k), px(9, k), (255, 255, 255) if k == 0 else (150, 150, 150), 1); cv2.putText(im, str(k), px(k + .04, .06), 0, .45, (255, 255, 255), 1, cv2.LINE_AA); cv2.putText(im, str(k), px(.04, k + .06), 0, .45, (0, 255, 255), 1, cv2.LINE_AA)
cv2.imwrite("topdown.jpg", im, [1, 90]); c = n // 2; r = 270; cv2.imwrite("topdown_zoom.jpg", cv2.resize(im[c - r:c + r, c - r - 60:c + r - 60], None, fx=2, fy=2), [1, 90])
