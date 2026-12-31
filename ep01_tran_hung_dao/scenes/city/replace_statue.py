"""Thay lưới và chất liệu tượng trong tệp thành phố bằng tượng mới dựng (models/statue.blend); giữ nguyên chỗ đặt.
Dùng khi chỉ sửa tượng hay chất liệu đồng (bronze.py), khỏi dựng lại cả thành phố. Chạy qua scripts/replace_statue.sh.

    blender -b models/city_base.blend --python scenes/city/replace_statue.py -- out=models/city_base_new.blend
"""
import os
import sys

import bpy

EP = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path[:0] = [os.path.join(EP, "..", "lib"), os.path.dirname(os.path.abspath(__file__))]
import bronze

options = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a)

statue = bpy.data.objects["tuong"]
old = statue.data
print("tượng cũ:", len(old.polygons), "mặt | chất liệu", [m.name for m in old.materials], "| chỗ đặt", [round(v, 3) for v in statue.matrix_world.translation], "| modifier", [m.type for m in statue.modifiers])

before = set(bpy.data.materials)
with bpy.data.libraries.load(EP + "/models/statue.blend") as (source, target):
    target.objects = ["tuong"]
new = target.objects[0]
mesh = new.data
statue.data = mesh
bpy.data.objects.remove(new, do_unlink=True)
bpy.data.meshes.remove(old)
mesh.name = "tuong"
mesh.materials.clear()
for material in set(bpy.data.materials) - before:      # chất liệu kèm theo tệp tượng: bỏ, dựng thẳng từ bronze.py cho chắc là bản mới nhất
    bpy.data.materials.remove(material)
mesh.materials.append(bronze.make())
print("tượng mới:", len(mesh.polygons), "mặt | chất liệu", [m.name for m in mesh.materials], "| số nút", len(mesh.materials[0].node_tree.nodes), "| thuộc tính", [a.name for a in mesh.attributes])
assert "loi" in mesh.attributes and mesh.materials

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(EP, options["out"]), copy=True, compress=False)
print("DONE", options["out"])
