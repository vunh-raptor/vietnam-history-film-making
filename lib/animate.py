"""Đặt keyframe từng khung cho nhiều cú máy nối bằng cắt cứng.

Nhòe chuyển động lấy mẫu quanh khung hình, nên ở chỗ cắt phải có khóa nửa khung; nếu không, khung cuối và khung đầu
của hai cú bị kéo thành một vệt nối hai nơi."""
from bpy_extras import anim_utils


def _curves(owner, path):
    """Các đường cong của đúng thuộc tính này; owner có thể là phần con của một khối dữ liệu (render, nút, ống kính)."""
    data = owner.id_data.animation_data
    if not data or not data.action:
        return []
    bag = anim_utils.action_get_channelbag_for_slot(data.action, data.action_slot)
    full = owner.path_from_id(path)
    return [fc for fc in bag.fcurves if fc.data_path == full] if bag else []


def bake(owner, path, values, cuts=(), step=1):
    """values[i] là giá trị ở khung i+1. cuts: chỉ số khung đầu của mỗi cú (0 không cần)."""
    n = len(values)
    scalar = not hasattr(values[0], "__len__")
    cast = float if scalar else (lambda v: tuple(float(x) for x in v))
    starts = {c for c in cuts if 0 < c < n}
    keep = set(range(0, n, step)) | {n - 1} | starts | {c - 1 for c in starts}
    for i in sorted(keep):
        if i in starts and i + 1 < n:  # khóa nửa khung trước: kéo ngược theo vận tốc của cú mới
            a, b = values[i], values[i + 1]
            setattr(owner, path, cast(a - (b - a) * .5 if scalar else [x - (y - x) * .5 for x, y in zip(a, b)]))
            owner.keyframe_insert(path, frame=i + .5)
        setattr(owner, path, cast(values[i]))
        owner.keyframe_insert(path, frame=i + 1)
    for fc in _curves(owner, path):
        for k in fc.keyframe_points:
            k.interpolation = "CONSTANT" if round(k.co.x) in starts and abs(k.co.x - round(k.co.x)) < .01 else "LINEAR"


def steps(owner, path, by_take, cuts):
    """Một giá trị cho mỗi cú máy, đổi đúng chỗ cắt."""
    for c, v in zip(cuts, by_take):
        setattr(owner, path, v)
        owner.keyframe_insert(path, frame=c + (.5 if c else 1))
    for fc in _curves(owner, path):
        for k in fc.keyframe_points:
            k.interpolation = "CONSTANT"
