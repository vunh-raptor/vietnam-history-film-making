"""Đặt máy quay đoạn mở đầu theo flight_path.py: năm cú máy, chân trời thẳng, nét sâu, cắt cứng."""
import bpy
from mathutils import Quaternion, Vector

import animate
import flight_path

# f/8 trên máy toàn khung: từ khoảng 1,3 m tới vô cực đều nét. Phơi sáng đặt riêng từng cú, không đổi trong cú.
SETTINGS = dict(
    river=dict(fstop=8.0, focus=60.0, exposure=.10),
    bridge=dict(fstop=8.0, focus=9.0, exposure=.15),
    mirror=dict(fstop=8.0, focus=24.0, exposure=.75),
    street=dict(fstop=8.0, focus=8.0, exposure=.85),
    statue=dict(fstop=5.6, focus=18.0, exposure=.35),
    hand=dict(fstop=8.0, focus=4.0, exposure=.25),
    water=dict(fstop=8.0, focus=40.0, exposure=.05),
)


def place(scene, statue_xy=None, film="opening"):
    """Trả về dict của flight_path.build(); máy quay tên 'bay' được dùng lại vì các lớp lá bám theo nó."""
    path = flight_path.build(statue_xy, film)
    cam = bpy.data.objects.get("bay")
    if cam:
        cam.animation_data_clear()
        cam.data.animation_data_clear()
    else:
        cam = bpy.data.objects.new("bay", bpy.data.cameras.new("bay"))
        scene.collection.objects.link(cam)
    scene.camera = cam
    lens = cam.data
    lens.sensor_width, lens.clip_start, lens.clip_end = flight_path.SENSOR, .03, 20000
    turns = []
    for d in path["look"]:
        q = Vector(d).to_track_quat("-Z", "Y")
        if turns and q.dot(turns[-1]) < 0:
            q.negate()
        turns.append(q)
    cuts = path["cuts"]
    cam.rotation_mode = "QUATERNION"
    animate.bake(cam, "location", path["pos"], cuts)
    animate.bake(cam, "rotation_quaternion", turns, cuts)
    pick = [SETTINGS[n] for n in path["names"]]
    first = [path["cuts"][i] for i in range(len(cuts))]
    animate.steps(lens, "lens", [float(path["lens"][c]) for c in first], cuts)
    lens.dof.use_dof = True
    animate.steps(lens.dof, "focus_distance", [p["focus"] for p in pick], cuts)
    animate.steps(lens.dof, "aperture_fstop", [p["fstop"] for p in pick], cuts)
    scene.render.use_motion_blur = True
    animate.steps(scene.render, "motion_blur_shutter", [float(path["shutter"][c]) for c in first], cuts)
    clear_exposure(scene)
    animate.steps(scene.view_settings, "exposure", [p["exposure"] for p in pick], cuts)
    scene.frame_start, scene.frame_end = 1, path["frames"]
    return path


def clear_exposure(scene):
    data = scene.animation_data
    if data and data.action:
        for curve in animate._curves(scene.view_settings, "exposure"):
            curve.keyframe_points.clear()


def report_hits(scene, path, step=3):
    """In ra chỗ máy xuyên vật hoặc sát vật dưới 0,5 m."""
    dg = bpy.context.evaluated_depsgraph_get()
    starts = set(path["cuts"])
    p = path["pos"]
    for i in range(0, path["frames"] - step, step):
        if any(i < c <= i + step for c in starts):
            continue
        d = Vector(p[i + step] - p[i])
        hit = scene.ray_cast(dg, Vector(p[i]), d.normalized(), distance=d.length + .4) if d.length > .01 else (False,)
        if hit[0]:
            print("PASS THROUGH", i + 1, hit[4].name, [round(v, 1) for v in hit[1]], flush=True)
        for axis in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1)):
            hit = scene.ray_cast(dg, Vector(p[i]), Vector(axis), distance=.5)
            if hit[0]:
                print("TOO CLOSE", i + 1, hit[4].name, flush=True)
                break
