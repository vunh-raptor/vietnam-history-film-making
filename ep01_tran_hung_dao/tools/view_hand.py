"""Xem nhanh bàn tay chỉ của tượng: khối vừa tạc, chất liệu đồng, đúng máy quay và nắng của phim, khỏi mở cả thành phố (~15 giây).

    blender -b --python tools/view_hand.py -- [fr=110,144] [film=ending] [spp=48] [pct=100] [out=view_hand] [side=right]
    -> render/stills/<out>_####.jpg. Nền trời là màu phẳng, chỉ để xem khối và vân.
"""
import os
import sys

EPISODE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path[:0] = [os.path.join(EPISODE, "..", "lib")] + [os.path.join(EPISODE, "scenes", d) for d in ("city", "flight")]
import bpy
import numpy as np

import bronze
import core
import flight_camera
import flight_light
import flight_path
import statue_parts

STATUE_TURN = 115.0      # độ xoay của tượng trong thành phố


class Volume:
    def __init__(self, hand):
        self.lo, self.h, self.d, self.sinks = hand["lo"], hand["h"], hand["d"], []


def use_cycles(scene, samples):
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    scene.render.engine = "CYCLES"
    scene.cycles.device, scene.cycles.samples, scene.cycles.use_denoising = "GPU", samples, True


def main():
    arg = core.argv
    film = arg("film", "ending")
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    scene = bpy.context.scene
    hand = statue_parts.to_mesh(Volume(statue_parts.load_hand(f"{EPISODE}/data/melinh/hand_{arg('side', 'right')}.npz")), "hand")
    hand.location, hand.rotation_euler[2] = (*flight_path.STATUE, 11.01), np.radians(STATUE_TURN)
    hand.data.materials.append(bronze.make())
    only = bpy.data.collections.new("statue_only")
    scene.collection.children.link(only)
    only.objects.link(hand)

    path = flight_camera.place(scene, tuple(flight_path.STATUE), film)
    look = flight_light.PALETTES[film]
    flight_light._statue_rim(scene, only, look["rim"])
    flight_light._hand_sun(scene, only, look["rim"])
    world = scene.world or bpy.data.worlds.new("world")
    scene.world = world
    world.use_nodes = True
    background = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    background.inputs[0].default_value, background.inputs[1].default_value = (.62, .50, .38, 1), .55

    use_cycles(scene, int(arg("spp", "48")))
    r = scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1280, 536, int(arg("pct", "100"))
    r.image_settings.file_format, r.image_settings.quality = "JPEG", 95
    scene.view_settings.view_transform, scene.view_settings.look = "AgX", "AgX - Medium High Contrast"
    for frame in [int(f) for f in arg("fr", "110,144").split(",")]:
        scene.frame_set(frame)
        r.filepath = f"{EPISODE}/render/stills/{arg('out', 'view_hand')}_{frame:04d}.jpg"
        bpy.ops.render.render(write_still=True)
        print("STILL", frame, flush=True)
    print("DONE", path["film"])


main()
