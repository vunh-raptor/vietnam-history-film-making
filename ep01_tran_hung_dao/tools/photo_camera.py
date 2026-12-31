"""Máy ảnh đã chụp tượng Trần Hưng Đạo: vị trí, hướng, ống kính đo từ ảnh (data/melinh/statue_ref.json, do statue_cameras_*.py viết).

Hệ trục tượng: x = bên trái tượng, y = phía sau (ngực hướng -y, tức phương vị 65 độ), z tính từ mặt bệ; mét thật.
Tên ảnh: c1 = Commons c17515645 (rất nét, chụp từ dưới lên), n1 n3 n4 = ảnh người dùng, s1 s2 s3 = ảnh chụp xa hai bên.
"""
import json

import cv2
import numpy as np

from mapillary import OUT

FILES = dict(c1="commons/c17515645.jpg", n1="user/95E8cf57869e4ac0138f.jpg", n3="user/can-canh-cong-vien-tuong-_421646109414.jpg",
             n4="user/3E632cdc6515a94bf004.jpg", s1="user/s1.png", s2="user/s2.png", s3="user/s3.png")


class PhotoCamera:
    def __init__(self, name, data):
        self.name, self.R, self.c, self.f = name, np.array(data["R"]), np.array(data["c"]), data["f"]
        self.w, self.h = data["w"], data["h"]

    def pixel(self, points):
        """Điểm 3D (n×3) -> điểm ảnh (n×2)."""
        q = (np.atleast_2d(points) - self.c) @ self.R.T
        return np.stack([self.w / 2 + self.f * q[:, 0] / q[:, 2], self.h / 2 + self.f * q[:, 1] / q[:, 2]], 1)

    def ray(self, u, v):
        d = self.R.T @ np.array([(u - self.w / 2) / self.f, (v - self.h / 2) / self.f, 1.0])
        return d / np.linalg.norm(d)

    def scale(self, point):
        """Số điểm ảnh ứng với một mét ở gần point."""
        return self.f / np.linalg.norm(self.c - point)

    def image(self):
        return cv2.imread(str(OUT / FILES[self.name]))

    def crop(self, center, half, size):
        """Khung vuông quanh center (điểm ảnh), nửa cạnh half, phóng về size × size."""
        a = size / (2 * half)
        warp = np.array([[a, 0, -(center[0] - half) * a], [0, a, -(center[1] - half) * a]], np.float32)
        return cv2.warpAffine(self.image(), warp, (size, size), flags=cv2.INTER_CUBIC if a > 1 else cv2.INTER_AREA)

    def crop_rays(self, center, half, size):
        """Tia nhìn của từng điểm trong khung crop(): (tâm máy, size × size × 3)."""
        t = (np.arange(size) + .5) / size * 2 * half - half
        u, v = np.meshgrid(center[0] + t, center[1] + t)
        d = np.stack([(u - self.w / 2) / self.f, (v - self.h / 2) / self.f, np.ones_like(u)], -1) @ self.R
        return self.c, d / np.linalg.norm(d, axis=-1)[..., None]


def load():
    data = json.load(open(OUT / "statue_ref.json"))["user"]
    return {name: PhotoCamera(name, data[name]) for name in FILES}


def triangulate(cameras, **marks):
    """Giao tia nhìn của cùng một mốc trên nhiều ảnh: triangulate(cams, n3=(u, v), s2=(u, v))."""
    M, b = np.zeros((3, 3)), np.zeros(3)
    for name, uv in marks.items():
        d = cameras[name].ray(*uv)
        A = np.eye(3) - np.outer(d, d)
        M += A
        b += A @ cameras[name].c
    return np.linalg.solve(M, b)
