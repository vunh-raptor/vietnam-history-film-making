"""Tấm nền bản đồ: chạy cảnh earth_descent.py của phim nhưng ghi ảnh và máy quay ra thư mục nháp, không đụng earth/labels.json.
    blender -b --python plates.py -- frames=190,268 out=<thư mục> lens=22 pct=100 spp=16 cl=0 ..."""
import json, os, sys
SRC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scenes", "orbit", "earth_descent.py"))
opts = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a)
out = opts["out"]; os.makedirs(out, exist_ok=True)
sys.argv += ["norender=1"]
code = open(SRC, encoding="utf8").read()
assert "open(EP+'/earth/labels.json','w')" in code
code = code.replace("open(EP+'/earth/labels.json','w')", "open(os.devnull,'w')")
if opts.get("camera"):      # đặt máy riêng: đoạn mã sửa CAMERA_HEIGHTS, LOG_HEIGHTS, CAMERA_PATH, CQ
    mark = "camera_data=bpy.data.cameras.new('cam')"
    assert mark in code
    code = code.replace(mark, open(opts["camera"], encoding="utf8").read() + "\n" + mark, 1)
g = {"__file__": SRC, "__name__": "__main__"}
exec(compile(code, SRC, "exec"), g)
import time, bpy
s = bpy.context.scene
cams = {}
for f in [int(v) for v in opts["frames"].split(",")]:
    s.frame_set(f); s.render.use_overwrite = True; s.render.image_settings.quality = 97
    s.render.filepath = os.path.join(out, f"{opts.get('name', 'p')}_{f:04d}.jpg"); t = time.time()
    bpy.ops.render.render(write_still=True)
    cams[f] = dict(p=[float(v) for v in g["CAMERA_PATH"][f - 1]], q=[float(v) for v in g["CQ"][f - 1]], lens=float(g["camera_data"].lens), h=float(g["CAMERA_HEIGHTS"][f - 1]))
    print("PLATE", f, round(time.time() - t, 1), "s", flush=True)
json.dump(cams, open(os.path.join(out, f"{opts.get('name', 'p')}_cam.json"), "w"))
print("DONE plates", flush=True)
