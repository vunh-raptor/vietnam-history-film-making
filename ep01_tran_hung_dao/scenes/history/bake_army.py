"""Dựng kho quân Đại Việt (models/viet_army.blend): mỗi người lính là một lưới tĩnh, cảnh đông người chỉ việc nhân bản.

    blender -b --python bake_army.py -- [only=fighter1,stake_worker0] [sheet=1]

only: chỉ dựng thử vài người, không ghi đè kho. sheet=1: chụp cả đội thành render/stills/army.jpg để kiểm tra."""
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

import soldiers
from core import argv

COLUMNS, STEP_X, STEP_Z = 6, 1.75, 2.75


def sun(toward, energy, color):
    data = bpy.data.lights.new("sheet_sun", "SUN")
    data.energy, data.color, data.angle = energy, color, .1
    o = bpy.data.objects.new("sheet_sun", data)
    bpy.context.collection.objects.link(o)
    o.rotation_euler = (-Vector(toward)).to_track_quat("-Z", "Y").to_euler()


def contact_sheet(men, path):
    """Xếp cả đội thành hàng trước máy trực giao rồi chụp một ảnh."""
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type != "CPU"
    s.cycles.device, s.cycles.samples, s.cycles.use_denoising = "GPU", 32, True
    s.view_settings.view_transform, s.view_settings.look = "AgX", "AgX - Medium High Contrast"
    s.world = bpy.data.worlds.new("sheet_world")
    s.world.use_nodes = True
    sky = s.world.node_tree.nodes["Background"].inputs
    sky[0].default_value, sky[1].default_value = (.10, .12, .28, 1), .7
    for i, o in enumerate(men):
        o.location = (i % COLUMNS * STEP_X, 0, -(i // COLUMNS) * STEP_Z)
        o.rotation_euler.z = .45
    sun((-1, -1.2, .8), 3.2, (1, .74, .48))
    sun((1.2, 1, .6), 4, (.55, .5, 1))
    columns, rows = min(COLUMNS, len(men)), -(-len(men) // COLUMNS)
    width, height = columns * STEP_X, rows * STEP_Z
    lens = bpy.data.cameras.new("sheet_camera")
    lens.type, lens.ortho_scale = "ORTHO", max(width, height)
    s.camera = bpy.data.objects.new("sheet_camera", lens)
    s.collection.objects.link(s.camera)
    s.camera.location = ((columns - 1) * STEP_X / 2, -20, 1.2 - (rows - 1) * STEP_Z / 2)
    s.camera.rotation_euler = (math.pi / 2, 0, 0)
    s.render.resolution_x, s.render.resolution_y = 1800, int(1800 * height / width)
    s.render.image_settings.file_format, s.render.filepath = "JPEG", path
    bpy.ops.render.render(write_still=True)


only = argv("only", "")
men = soldiers.build_army(only.split(",") if only else None)
print("DONE army", len(men), "men", sum(len(o.data.polygons) for o in men), "faces", flush=True)
if argv("sheet", "0") == "1":
    contact_sheet(men, EP + "/render/stills/army.jpg")
