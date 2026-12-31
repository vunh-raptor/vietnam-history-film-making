# Đặt máy riêng cho hai tấm nền (chạy trong không gian tên của earth_descent.py, ngay trước khi tạo máy quay).
# Mỗi máy giữ yên 13 khung quanh khung tên để các giá trị chạy theo khung đứng im.
def _look(target_km, azimuth, pitch, distance_km):      # nhìn vào điểm target (km, đông/bắc) theo phương azimuth, chúc xuống pitch độ, cách distance_km
    a, e = math.radians(azimuth), math.radians(pitch); T = Vector(on_sphere(target_km[0] * 1e3, target_km[1] * 1e3, 0.)); up = (T - Vector((0, 0, -EARTH_RADIUS))).normalized()
    fw = Vector((math.sin(a), math.cos(a), 0)); fw = (fw - up * fw.dot(up)).normalized(); d = (fw * math.cos(e) - up * math.sin(e)).normalized(); P = T - d * (distance_km / 10.)
    z = -d; u = (P - Vector((0, 0, -EARTH_RADIUS))).normalized(); xx = u.cross(z).normalized(); yy = z.cross(xx); return P, Matrix((xx, yy, z)).transposed().to_quaternion()
for _f, _v in {306: ((-1.0, -.6), -32, 47, 16.5), 326: ((4., 18.), -9, 50, 275.)}.items():
    _P, _q = _look(*_v); _h = (_P - Vector((0, 0, -EARTH_RADIUS))).length - EARTH_RADIUS
    for _i in range(_f - 7, _f + 6): CAMERA_PATH[_i] = _P; CQ[_i] = _q; CAMERA_HEIGHTS[_i] = _h * METRES_PER_UNIT; LOG_HEIGHTS[_i] = math.log(_h * METRES_PER_UNIT)
    print('MAY', _f, 'cao', round(_h * 10, 1), 'km', flush=True)
