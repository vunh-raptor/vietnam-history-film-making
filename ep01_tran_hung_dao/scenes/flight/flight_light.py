"""Ánh sáng đoạn mở đầu: vàng ấm của nắng chiều từ phía tây, tương phản mạnh, không ngả hồng tím.

Tông lấy theo ba ảnh mốc MOOD_* đã được duyệt: trong ảnh, sắc vàng (b*) gấp khoảng hai lần sắc đỏ (a*).
Chiều sâu đến từ bóng đổ: nắng ở sau các tòa nhà nên phố nằm trong bóng, vệt nắng chỉ lọt qua khe nhà. Trời sáng dần
về phía mặt trời và tối dần ở phía đối diện. Hướng nắng của từng cú ở flight_path.SUN."""
import math

import bpy

import animate
import flight_path

SUN_COLOR, SUN_ENERGY, SUN_DEGREES = (1.0, .66, .32), 11.0, .9
SKY_BY_HEIGHT = [(0, (1.0, .69, .34)), (.08, (.97, .66, .34)), (.18, (.86, .59, .33)), (.34, (.68, .49, .31)), (.62, (.50, .39, .28))]
CLOUDS = [(0, (.50, .37, .25)), (.4, (.95, .69, .41)), (1, (1.0, .86, .60))]
SUN_GLOW, HAZE, FOG = (1.6, 1.05, .48), (.97, .70, .38, 1), (1, .88, .66, 1)
SUN_DISC = (1.0, .88, .62)
SKY_AWAY = .56  # độ sáng trời ở phía đối diện mặt trời, so với phía mặt trời
AMBIENT = (1.24, .98, .66, 1)
FOG_DENSITY = dict(river=7e-5, bridge=9e-5, mirror=4e-5, street=1.9e-4, statue=2.4e-4, hand=1.6e-4, water=7e-5)
STATUE_FILL = 1200  # ánh hắt ấm từ phía sông lên mặt tượng; nắng chính ở sau lưng
STATUE_RIM = 2600  # viền nắng trên mũ, vai, tay áo: tăng cường đúng hướng mặt trời, chỉ chiếu tượng (HƯ CẤU)
PHOTO_SUN = 127.9  # phương vị mặt trời trong ảnh trời kloppenheim_06


def _ramp(node, stops):
    e = node.color_ramp.elements
    while len(e) > 2:
        e.remove(e[1])
    e[0].position, e[-1].position = stops[0][0], stops[-1][0]
    e[0].color, e[-1].color = (*stops[0][1], 1), (*stops[-1][1], 1)
    for at, c in stops[1:-1]:
        e.new(at).color = (*c, 1)


def _statue_rim(scene, only):
    from mathutils import Vector
    center = Vector((*flight_path.STATUE, 15.4))
    lamp = bpy.data.lights.new("statue_rim", "AREA")
    lamp.energy, lamp.size, lamp.color = STATUE_RIM, 2.6, (1.0, .69, .34)
    o = bpy.data.objects.new("statue_rim", lamp)
    away = Vector(flight_path.direction(flight_path.SUN["statue"][0] + 6, 34))  # chung cho cú statue và cú hand
    o.location, o.rotation_euler = center + away * 9.0, away.to_track_quat("Z", "Y").to_euler()
    o.visible_camera = False
    o.light_linking.receiver_collection = only
    scene.collection.objects.link(o)


def _sky(scene, path, strength):
    tree = scene.world.node_tree
    nodes, link = tree.nodes, tree.links.new
    suns, cuts = [flight_path.SUN[n] for n in path["names"]], path["cuts"]
    dome, photo, toward = nodes["Sky Texture"], nodes["Mapping.001"].inputs["Rotation"], nodes["Vector Math.001"]
    animate.steps(dome, "sun_elevation", [math.radians(el) for _, el in suns], cuts)
    animate.steps(dome, "sun_rotation", [math.radians(az) for az, _ in suns], cuts)
    animate.steps(photo, "default_value", [(0, 0, math.radians(az - PHOTO_SUN)) for az, _ in suns], cuts)
    animate.steps(toward.inputs[1], "default_value", [tuple(flight_path.direction(*s)) for s in suns], cuts)
    _ramp(nodes["Color Ramp"], SKY_BY_HEIGHT)
    _ramp(nodes["Color Ramp.001"], CLOUDS)
    nodes["Vector Math.002"].inputs[0].default_value = SUN_GLOW
    nodes["Mix.003"].inputs[7].default_value = (1, 1, 1, 1)
    nodes["Mix"].inputs[7].default_value = AMBIENT
    total, base, out = nodes["Vector Math.003"], nodes["Mix.002"].outputs[2], nodes["Vector Math.004"]
    out.inputs["Scale"].default_value *= strength

    def add(kind, inputs=None, **props):
        n = nodes.new(kind)
        for k, v in props.items():
            setattr(n, k, v)
        for k, v in (inputs or {}).items():
            link(v, n.inputs[k]) if hasattr(v, "is_output") else setattr(n.inputs[k], "default_value", v)
        return n

    facing = toward.outputs["Value"]
    side = add("ShaderNodeMapRange", {0: facing, 1: -.6, 2: .9, 3: SKY_AWAY, 4: 1.0})
    link(add("ShaderNodeVectorMath", {0: base, "Scale": side.outputs[0]}, operation="SCALE").outputs[0], total.inputs[0])
    positive = add("ShaderNodeMath", {0: facing, 1: 0.0}, operation="MAXIMUM").outputs[0]
    disc = add("ShaderNodeMath", {0: add("ShaderNodeMath", {0: positive, 1: 14000.0}, operation="POWER").outputs[0], 1: 40.0}, operation="MULTIPLY")
    ring = add("ShaderNodeMath", {0: add("ShaderNodeMath", {0: positive, 1: 260.0}, operation="POWER").outputs[0], 1: 1.8}, operation="MULTIPLY")
    glare = add("ShaderNodeMath", {0: disc.outputs[0], 1: ring.outputs[0]}, operation="ADD")
    seen = add("ShaderNodeMath", {0: glare.outputs[0], 1: add("ShaderNodeLightPath").outputs["Is Camera Ray"]}, operation="MULTIPLY")
    color = add("ShaderNodeVectorMath", {0: SUN_DISC, "Scale": seen.outputs[0]}, operation="SCALE")
    link(add("ShaderNodeVectorMath", {0: total.outputs[0], 1: color.outputs[0]}, operation="ADD").outputs[0], out.inputs[0])


def apply(scene, path, sky=1.0):
    names, cuts = path["names"], path["cuts"]
    for o in scene.objects:
        if o.type != "LIGHT":
            continue
        if o.data.type == "SUN":
            o.data.color, o.data.energy, o.data.angle = SUN_COLOR, SUN_ENERGY, math.radians(SUN_DEGREES)
            animate.steps(o, "rotation_euler", [(math.radians(90 - flight_path.SUN[n][1]), 0, math.radians(180 - flight_path.SUN[n][0])) for n in names], cuts)
        elif o.data.type == "AREA":  # đồng là kim loại nên phải cho ánh hắt hiện trong phản chiếu mới thấy khối mặt
            o.data.energy, o.visible_glossy = STATUE_FILL, True
            _statue_rim(scene, o.light_linking.receiver_collection)
    _sky(scene, path, sky)
    for n in scene.compositing_node_group.nodes:
        if n.type == "MIX":
            n.inputs[7].default_value = HAZE
    for m in bpy.data.materials:
        if m.name.startswith("mofog"):
            v = next(n for n in m.node_tree.nodes if n.type == "VOLUME_SCATTER")
            m.node_tree.animation_data_clear()
            v.inputs["Color"].default_value = FOG
            animate.steps(v.inputs["Density"], "default_value", [FOG_DENSITY[n] for n in names], cuts)
