import cv2, numpy as np, time
from mapkit import *
pl = Plate("big", 262); t0 = time.time()
cam = Cam(pl.cam.p, pl.cam.R, 26.); G = cam.ground(); im = pl.seen(cam, G); print("nen", round(time.time() - t0, 2), "s", im.shape)
im = night(im)
for k, (x, y) in {"0,0": (0, 0), "Rut": (-1.05e3, -2.7e3), "DaBac": (-1.5e3, 5.6e3), "Gia": (-1e3, .6e3), "Chanh": (3e3, -3e3)}.items(): label(im, cam, (x, y), k, dot=GOLD)
cv2.imwrite("probe.jpg", np.clip(im * 255, 0, 255).astype("u1"), [1, 90])
