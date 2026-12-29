"""Đoạn mở đầu và đoạn kết (film=ending): mở cảnh thành phố dựng sẵn (models/city_base.blend) rồi thêm máy quay, nắng vàng và chim Lạc.

    blender -b --python flight_shot.py -- fr=1,150 [pct=100] [spp=24] [out=intro]   khung xem thử -> render/stills/<out>_####.jpg
    blender -b --python flight_shot.py -- all=1 [span=1-120] [out=intro]            cả đoạn, hoặc một khúc -> render/frames/<out>
    bản xem chuyển động cỡ nhỏ: all=1 out=motion/intro pct=36 spp=5 every=2 blur=0 (đoạn kết: film=ending out=motion/ending)
    thêm check=1 để dò va chạm, bird=0 để tắt lớp chim và lá gần, path=<file.json> để ghi đường máy cho check_camera.py"""
import os
import sys

EPISODE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ROOT = os.path.dirname(EPISODE)
sys.path[:0] = [os.path.join(ROOT, "lib"), os.path.join(EPISODE, "scenes", "flight")]
import bpy

import core
import flight_bird
import flight_camera
import flight_light

arg = core.argv
NAMES = dict(opening="intro", ending="ending")  # nguồn khung trong storyboard.py


def use_gpu(scene, samples):
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    scene.cycles.device, scene.cycles.samples = "GPU", samples


def main():
    film = arg("film", "opening")  # opening | ending
    bpy.ops.wm.open_mainfile(filepath=EPISODE + "/models/city_base.blend", load_ui=False)
    scene = bpy.context.scene
    use_gpu(scene, int(arg("spp", "24")))
    path = flight_camera.place(scene, tuple(scene.get("statue_xy") or scene["lac_c0"]), film)
    flight_light.apply(scene, path)
    if arg("bird", "1") == "1":
        flight_bird.add_all(scene, path)
    r = scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1280, 536, int(arg("pct", "100"))
    r.image_settings.file_format, r.image_settings.quality = "JPEG", 95
    r.use_overwrite, r.use_persistent_data = False, arg("all", "0") == "1"
    scene.frame_set(1)
    if arg("check", "0") == "1":
        flight_camera.report_hits(scene, path)
    if arg("path"):
        tool = os.path.join(ROOT, ".claude/skills/nolan-epic-style/scripts/camera_export.py")
        space = {"KHONG_CHAY": True, "__name__": "tool"}
        exec(compile(open(tool, encoding="utf8").read(), tool, "exec"), space)
        space["export_camera"](scene, arg("path"), step=int(arg("step", "8")), skip=("lm_", "bird_", "leaves_", "mofog", "fl", "Cube"))
    frames = [int(f) for f in arg("fr", "").split(",") if f]
    r.use_overwrite = bool(frames)
    for f in frames:
        scene.frame_set(f)
        r.filepath = f"{EPISODE}/render/stills/{arg('out', NAMES[film])}_{f:04d}.jpg"
        bpy.ops.render.render(write_still=True)
        print("STILL", f, flush=True)
    if arg("all", "0") == "1":
        if arg("span"):
            scene.frame_start, scene.frame_end = (int(f) for f in arg("span").split("-"))
        scene.frame_step, r.use_motion_blur = int(arg("every", "1")), arg("blur", "1") == "1"
        r.filepath = f"{EPISODE}/render/frames/{arg('out', NAMES[film])}/f_"
        bpy.ops.render.render(animation=True)
    print("DONE intro", flush=True)


main()
