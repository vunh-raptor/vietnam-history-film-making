"""Xem thử một nhân vật trong ánh đèn studio.

    blender -b --python preview_character.py -- who=thd frame=face|half|full expression=resolve:1 [spp=64] [out=tên]

expression=resolve:1/shout:1 cho một ảnh mỗi biểu cảm. gaze=x,y hướng mắt. pose=<tên trong people.POSES>.
Trang phục: robe="dict(color=(.2,.03,.03))" crown=1 hat=1 | armor=1 helmet=1 cloak=0 | loincloth=1 headband=1.
extra="dict(...)" chuyển thẳng cho heroes.character. save=<tên>.blend lưu cảnh vào models/."""
import math
import os
import site
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(EP, "..", "lib"))
sys.path.append(os.environ.get("SITEPKG", site.getusersitepackages()))
import addon_utils
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("bl_ext.blender_org.mpfb")
from mathutils import Vector

import armor
import heroes
import people
from core import argv
from node_builder import NB, hexl

s = bpy.context.scene


def on(name, default=""):
    return argv(name, default) not in ("", "0")


def table(name):
    """Tham số dạng dict viết ngay trên dòng lệnh."""
    return eval(argv(name, "{}"))


def use_gpu(samples):
    s.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type != "CPU"
    s.cycles.device, s.cycles.samples, s.cycles.max_bounces = "GPU", samples, 6
    s.cycles.use_denoising, s.cycles.denoiser = True, "OPENIMAGEDENOISE"
    s.view_settings.view_transform, s.view_settings.look = "AgX", "AgX - Medium High Contrast"


def backdrop():
    s.world = bpy.data.worlds.new("backdrop")
    s.world.use_nodes = True
    z = NB(s.world.node_tree)
    up = z.xyz(z.n("ShaderNodeTexCoord").outputs["Window"])[1]
    color = z.ramp(up, [(0., hexl("#0B1030")), (.45, hexl("#3A2A6A")), (.75, hexl("#1E3480")), (1., hexl("#0A1238"))])
    seen = z.n("ShaderNodeLightPath").outputs[0]
    sky = s.world.node_tree.nodes["Background"]
    z.set(sky.inputs[0], color)
    z.set(sky.inputs[1], z.m("ADD", .32, z.m("MULTIPLY", seen, .35)))


def lamp(offset, target, energy, color, size):
    data = bpy.data.lights.new("studio", "AREA")
    data.energy, data.color, data.size = energy, color, size
    o = bpy.data.objects.new("studio", data)
    s.collection.objects.link(o)
    o.location = target + Vector(offset)
    o.rotation_euler = (-Vector(offset)).to_track_quat("-Z", "Y").to_euler()


def dress(rig):
    """Mặc đồ và tạo dáng; trả về khung bắt đầu tính vải."""
    pose = argv("pose", "")
    start = -60 if on("robe") else -30
    if on("armor"):
        heroes.battle_dress(rig, helmet=on("helmet"), cloak=on("cloak", "1"), **table("armor_options"))
        armor.wind((-.8, .55, .12), float(argv("wind", "32")))
    if on("loincloth"):
        heroes.loincloth(rig)
        if on("headband"):
            heroes.headband(rig)
    if on("robe"):
        heroes.robe(rig, f0=start, nf=60, **table("robe"))
        if on("crown"):
            heroes.topknot_crown(rig)
        if on("hat"):
            heroes.cloth_hat(rig)
        heroes.settle_into_pose(rig, eval(pose) if "{" in pose else people.POSES[pose or "stand"], start, start + 28)
        s.frame_set(1)
    elif pose:
        people.pose(rig, eval(pose) if "{" in pose else people.POSES[pose])
        people.ground(rig)
    return start


def camera(rig, framing):
    bpy.context.view_layer.update()
    face = rig.matrix_world @ rig.pose.bones["head"].head + Vector((0, -.05, .085))
    turn = math.radians(float(argv("angle", "18")))
    away = Vector((math.sin(turn), -math.cos(turn), float(argv("height", "-.02")))).normalized()
    target, distance, lens = {"face": (face, .95, 85), "half": (face + Vector((0, 0, -.28)), 2.0, 70), "full": (Vector((0, 0, .95)), 4.6, 60)}[framing]
    data = bpy.data.cameras.new("studio")
    s.camera = bpy.data.objects.new("studio", data)
    s.collection.objects.link(s.camera)
    s.camera.location = target + away * distance
    s.camera.rotation_euler = (-away).to_track_quat("-Z", "Y").to_euler()
    data.lens, data.sensor_width = lens, 36
    data.dof.use_dof, data.dof.aperture_fstop = True, 4. if framing == "face" else 3.2
    data.dof.focus_distance = (face - s.camera.location).length - .02
    s.render.resolution_x, s.render.resolution_y = (800, 1200) if framing == "full" else (900, 1000)
    lamp((-1.1, -1.15, .75), face, 42, (1., .70, .42), .55)
    lamp((1.5, 1.1, .65), face, 95, (.52, .46, 1.), .7)
    lamp((-1.4, 1.3, .4), face, 34, (1., .45, .38), .5)
    lamp((.9, -1.6, -.2), face, 5, (.45, .60, 1.), 1.2)


who = argv("who", "thd")
use_gpu(int(argv("spp", "64")))
backdrop()
rig = heroes.character(who.upper(), heroes.CHARACTERS[who], **table("extra"))
first_frame = dress(rig)
faces = [{k: float(v) for k, v in (e.split(":") for e in one.split(",") if e)} for one in argv("expression", "").split("/")]
heroes.express(rig, [(i + 1, e) for i, e in enumerate(faces)])
heroes.gaze(rig, [(1, [float(v) for v in argv("gaze", "0,0").split(",")])])
camera(rig, argv("frame", "face"))
s.render.resolution_percentage = int(argv("pct", "80"))
s.render.image_settings.file_format, s.render.image_settings.quality = "JPEG", 93
if on("armor") or on("robe"):  # vải phải được tính lần lượt từng khung
    for f in range(first_frame, 1):
        s.frame_set(f)
name = argv("out", who)
for i in range(len(faces)):
    s.frame_set(i + 1)
    s.render.filepath = f"{EP}/render/stills/char_{name}{i if len(faces) > 1 else ''}.jpg"
    bpy.ops.render.render(write_still=True)
if argv("save", ""):
    bpy.ops.wm.save_as_mainfile(filepath=f"{EP}/models/{argv('save')}")
print("DONE character", who, flush=True)
