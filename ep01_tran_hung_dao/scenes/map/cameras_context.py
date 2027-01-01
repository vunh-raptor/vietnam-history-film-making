# Máy riêng cho ba tấm nền bối cảnh: 306 = cả châu Á tới Đông Âu, 326 = Đại Việt và Chiêm Thành, 346 = khung 126 của chính cú máy rơi xuống (arrival.py).
def _enu(lat, lon): v = land.enu(np.array([lat]), np.array([lon])); return float(np.ravel(v[0])[0]), float(np.ravel(v[1])[0])
def _look_ll(lat, lon, azimuth, pitch, distance_km):
    a, e = math.radians(azimuth), math.radians(pitch); x, y = _enu(lat, lon); T = Vector(on_sphere(x, y, 0.)); C = Vector((0, 0, -EARTH_RADIUS)); up = (T - C).normalized()
    # phương bắc thật tại điểm nhìn: lấy một điểm nhích lên phía bắc
    x2, y2 = _enu(lat + .2, lon); north = Vector(on_sphere(x2, y2, 0.)) - T; north = (north - up * north.dot(up)).normalized(); east = north.cross(up).normalized()
    fw = (north * math.cos(a) + east * math.sin(a)).normalized(); d = (fw * math.cos(e) - up * math.sin(e)).normalized(); P = T - d * (distance_km / 10.)
    z = -d; u = (P - C).normalized(); u = north if abs(u.dot(z)) > .98 else u; xx = u.cross(z).normalized(); yy = z.cross(xx); return P, Matrix((xx, yy, z)).transposed().to_quaternion()
_arrive = (Vector(CAMERA_PATH[125]), CQ[125].copy())
for _f, _v in {306: (38., 74., 10, 60, 7000.), 326: (18.2, 107.6, 0, 66, 1750.), 346: None}.items():
    _P, _q = _look_ll(*_v) if _v else _arrive; _h = (_P - Vector((0, 0, -EARTH_RADIUS))).length - EARTH_RADIUS
    for _i in range(_f - 7, _f + 6): CAMERA_PATH[_i] = _P; CQ[_i] = _q; CAMERA_HEIGHTS[_i] = _h * METRES_PER_UNIT; LOG_HEIGHTS[_i] = math.log(_h * METRES_PER_UNIT)
    print('MAY', _f, 'cao', round(_h * 10, 1), 'km', flush=True)
