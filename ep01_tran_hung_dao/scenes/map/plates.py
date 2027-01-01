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
# Tấm nền bản đồ: dựng lớn hơn hình cuối thì bản mờ dành cho nhìn xa cũng phải lùi lại theo; và không thắp đường biên giới ngày nay, vì bản đồ kể chuyện thế kỷ 13
for old, new in (("fp=z.m('MULTIPLY',dc,.0009)", f"fp=z.m('MULTIPLY',dc,{.09 / float(opts.get('pct', 75)):.7f})"),
                 ("cn=z.xyz(z.img('country.png',uv,'Non-Color'))", "cn=(.6,0.,0.)")):
    assert code.count(old) == 1, old
    code = code.replace(old, new)
g = {"__file__": SRC, "__name__": "__main__"}
exec(compile(code, SRC, "exec"), g)
import time, bpy
s = bpy.context.scene
cams = {}
# Mây là mây thật của cú máy rơi xuống (scenes/orbit/earth_clouds.py, dựng từ earth/dream_maps.py). Mỗi tấm dựng hai lần, quang mây và có mây, để bản đồ cho mây rẽ ra ở chỗ có quân và chữ.
clouds = [o for o in map(bpy.data.objects.get, ("may", "bong")) if o]
for o in clouds: o.animation_data_clear()
for f in [int(v) for v in opts["frames"].split(",")]:
    s.frame_set(f); s.render.use_overwrite = True; s.render.image_settings.quality = 97
    for tag in ("", "_may") if clouds and g["CAMERA_HEIGHTS"][f - 1] > 6e4 else ("",):
        for o in clouds: o.hide_render = not tag
        s.render.filepath = os.path.join(out, f"{opts.get('name', 'p')}_{f:04d}{tag}.jpg"); t = time.time()
        bpy.ops.render.render(write_still=True)
        print("PLATE", f, tag or "quang", round(time.time() - t, 1), "s", flush=True)
    cams[f] = dict(p=[float(v) for v in g["CAMERA_PATH"][f - 1]], q=[float(v) for v in g["CQ"][f - 1]], lens=float(g["camera_data"].lens), h=float(g["CAMERA_HEIGHTS"][f - 1]))
cams["pct"] = int(opts.get("pct", 75))
json.dump(cams, open(os.path.join(out, f"{opts.get('name', 'p')}_cam.json"), "w"))
print("DONE plates", flush=True)
