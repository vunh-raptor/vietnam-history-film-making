"""Hình nhỏ nền trong suốt cho bản đồ: tàu Nguyên, thuyền Đại Việt, thuyền rồng, cọc. Máy nhìn chếch 35 độ, tàu xoay 36 hướng.
    blender -b --python sprites.py -- out=<thư mục>"""
import sys, os, math, time
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")); sys.path[:0] = [R + r"\lib"]
import site; sys.path.append(os.environ.get("SITEPKG", site.getusersitepackages()))
import bpy, core, random
from mathutils import Vector
opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a); out = opts["out"]; os.makedirs(out, exist_ok=True)
s = core.reset(); import boats, people
col = s.collection
def group(name, build):
    before = set(bpy.data.objects); build(); root = bpy.data.objects.new(name, None); col.objects.link(root)
    for o in set(bpy.data.objects) - before - {root}:
        if o.parent is None: o.parent = root
    return root, [o for o in set(bpy.data.objects) - before]
def stake(k):
    def build():
        r = random.Random(k); m = core.pbr("coc", "bark_brown_02", .8, (1.25, .95, .70), rough=.85)
        boats.beam((0, 0, -.6), (r.uniform(-.16, .16), r.uniform(-.1, .1), 2.3 + r.uniform(-.25, .3)), .17, m, 12, .13)
    return build
kinds = {"yuan": (lambda: boats.yuan_ship(None, seed=1, sails=True, flag=(.75, .03, .03)), 34, 7.2),
         "viet": (lambda: boats.viet_boat(None, None, seed=2, L=15, oars=8, flag=True), 19, 1.6),
         **{f"stake{k}": (stake(k), 4.2, 1.0) for k in range(4)}}
cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; co = bpy.data.objects.new("c", cam); col.objects.link(co); s.camera = co
e = math.radians(35)
sun = bpy.data.lights.new("s", "SUN"); sun.energy = 4.6; sun.angle = math.radians(2); sun.color = (1, .80, .58); so = bpy.data.objects.new("s", sun); col.objects.link(so)
a, el = math.radians(-70), math.radians(38); d = Vector((math.sin(a) * math.cos(el), math.cos(a) * math.cos(el), math.sin(el))); so.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
f2 = bpy.data.lights.new("f", "SUN"); f2.energy = 1.5; f2.color = (.62, .74, 1); fo = bpy.data.objects.new("f", f2); col.objects.link(fo); fo.rotation_euler = Vector((-.3, .85, -.55)).to_track_quat("-Z", "Y").to_euler()
core.flatworld(s, (.45, .55, .75), .55)
s.render.engine = "CYCLES"; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(q, "use", q.type == "OPTIX") for q in p.devices]
c = s.cycles; c.device = "GPU"; c.samples = 24; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; s.render.film_transparent = True
s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"; s.render.resolution_x = s.render.resolution_y = 256; s.render.use_persistent_data = True
s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.view_settings.exposure = .4
roots = {n: group(n, b) for n, (b, _, _) in kinds.items()}
for n, (_, scale, up) in kinds.items():
    for k, (_, objs) in roots.items():
        for o in objs: o.hide_render = k != n
    cam.ortho_scale = scale; t = Vector((0, 0, up)); co.location = t + Vector((0, -math.cos(e), math.sin(e))) * 80; co.rotation_euler = (math.pi / 2 - e, 0, 0); t0 = time.time()
    for i in range(1 if n.startswith("stake") else 36):
        roots[n][0].rotation_euler = (0, 0, math.radians(10 * i)); s.render.filepath = os.path.join(out, f"{n}_{10 * i:03d}.png"); bpy.ops.render.render(write_still=True)
    print("SPRITE", n, round(time.time() - t0, 1), "s", flush=True)
print("DONE sprites", flush=True)
