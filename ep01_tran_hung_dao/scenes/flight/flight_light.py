"""Ánh sáng đoạn mở đầu và đoạn kết: nắng chiều từ phía tây, sau các tòa nhà, tương phản mạnh.

Hai bộ màu. Đoạn mở đầu dùng DUSK, phối màu hoàng hôn của bản 28/12 mà chủ phim chọn lại: trời hồng đào chuyển tím khói,
nắng cam, bóng ngả tím. Đoạn kết dùng GOLD, vàng ấm theo ba ảnh mốc MOOD_*.
Chiều sâu đến từ bóng đổ: nắng ở sau các tòa nhà nên phố nằm trong bóng, vệt nắng chỉ lọt qua khe nhà. Trời sáng dần
về phía mặt trời và tối dần ở phía đối diện. Hướng nắng của từng chặng ở flight_path.SUN."""
import math

import bpy

import animate
import flight_path

# sun: màu, độ mạnh, độ lớn (độ); sky: màu trời theo độ cao; away: độ sáng trời ở phía đối diện mặt trời so với phía mặt trời;
# honey, veil: màu ánh trời hắt vào bóng; haze: mù xa; fog: sương thấp; rim: viền nắng trên tượng
DUSK = dict(
    sun=((1.0, .62, .32), 11.0, .9), glow=(1.1, .62, .26), disc=(1.0, .80, .56), away=.80, rim=(1.0, .62, .32),
    sky=[(0, (1.0, .56, .27)), (.07, (.95, .50, .30)), (.17, (.74, .40, .36)), (.33, (.44, .31, .42)), (.62, (.20, .22, .40))],
    clouds=[(0, (.34, .20, .26)), (.4, (.80, .45, .36)), (1, (1.0, .80, .55))],
    honey=(1.42, .98, .56, 1), veil=(1.05, .93, 1.06, 1), haze=(.93, .55, .36, 1), fog=(1, .90, .74, 1))
GOLD = dict(
    sun=((1.0, .66, .32), 11.0, .9), glow=(1.6, 1.05, .48), disc=(1.0, .88, .62), away=.56, rim=(1.0, .69, .34),
    sky=[(0, (1.0, .69, .34)), (.08, (.97, .66, .34)), (.18, (.86, .59, .33)), (.34, (.68, .49, .31)), (.62, (.50, .39, .28))],
    clouds=[(0, (.50, .37, .25)), (.4, (.95, .69, .41)), (1, (1.0, .86, .60))],
    honey=(1.24, .98, .66, 1), veil=(1, 1, 1, 1), haze=(.97, .70, .38, 1), fog=(1, .88, .66, 1))
PALETTES = dict(opening=DUSK, ending=GOLD)
FOG_DENSITY = dict(bank=7e-5, bridge=8e-5, turn=6e-5, mirror=4e-5, street=1.9e-4, statue=2.4e-4, hand=1.6e-4, water=7e-5)
STATUE_FILL = 1200  # ánh hắt ấm từ phía sông lên mặt tượng; nắng chính ở sau lưng
STATUE_RIM = 2600  # viền nắng trên mũ, vai, tay áo: tăng cường đúng hướng mặt trời, chỉ chiếu tượng (HƯ CẤU)
HAND_SUN = (2800, 210, 20)  # vệt nắng lướt ngang bàn tay chỉ: công suất, phương vị, độ cao. Thân tượng che hết nắng thật ở chỗ này nên phải đặt riêng, cho ngón tay nổi khối (HƯ CẤU)
RIVER_SUN = ((1.0, .48, .18), .022)  # vệt nắng trên sông ở đoạn mở đầu: màu, phần độ mạnh so với nắng chung
PHOTO_SUN = 127.9  # phương vị mặt trời trong ảnh trời kloppenheim_06


def _ramp(node, stops):
    e = node.color_ramp.elements
    while len(e) > 2:
        e.remove(e[1])
    e[0].position, e[-1].position = stops[0][0], stops[-1][0]
    e[0].color, e[-1].color = (*stops[0][1], 1), (*stops[-1][1], 1)
    for at, c in stops[1:-1]:
        e.new(at).color = (*c, 1)


def _statue_rim(scene, only, color):
    from mathutils import Vector
    center = Vector((*flight_path.STATUE, 15.4))
    lamp = bpy.data.lights.new("statue_rim", "AREA")
    lamp.energy, lamp.size, lamp.color = STATUE_RIM, 2.6, color
    o = bpy.data.objects.new("statue_rim", lamp)
    away = Vector(flight_path.direction(flight_path.SUN["statue"][0] + 6, 34))  # chung cho cú statue và cú hand
    o.location, o.rotation_euler = center + away * 9.0, away.to_track_quat("Z", "Y").to_euler()
    o.visible_camera = False
    o.light_linking.receiver_collection = only
    scene.collection.objects.link(o)


def _hand_sun(scene, only, color):
    from mathutils import Vector
    power, azimuth, height = HAND_SUN
    hand, away = Vector((*(flight_path.STATUE + flight_path.HAND[:2]), flight_path.HAND[2] - .1)), Vector(flight_path.direction(azimuth, height))
    lamp = bpy.data.lights.new("hand_sun", "SPOT")
    lamp.energy, lamp.color, lamp.shadow_soft_size, lamp.spot_size, lamp.spot_blend = power, color, .25, math.radians(17), 1.0
    o = bpy.data.objects.new("hand_sun", lamp)
    o.location, o.rotation_euler = hand + away * 8.0, away.to_track_quat("Z", "Y").to_euler()
    o.visible_camera = False
    o.light_linking.receiver_collection = only
    scene.collection.objects.link(o)


def _river_glitter(scene, sun):
    """Nắng riêng cho mặt sông, cùng hướng nhưng yếu hơn: vệt nắng còn gợn sóng, không cháy trắng thành một mảng."""
    river = [o for o in scene.objects if o.type == "MESH" and any(m and m.name == "river" for m in o.data.materials)]
    glitter = sun.copy()
    glitter.data = sun.data.copy()
    glitter.name = "sun_on_river"
    glitter.data.color, glitter.data.energy = RIVER_SUN[0], sun.data.energy * RIVER_SUN[1]
    scene.collection.objects.link(glitter)
    for lamp, state in ((sun, "EXCLUDE"), (glitter, "INCLUDE")):
        lit = bpy.data.collections.new(f"river_{state.lower()}")
        for o in river:
            lit.objects.link(o)
        for c in lit.collection_objects:
            c.light_linking.link_state = state
        lamp.light_linking.receiver_collection = lit


def _sky(scene, path, look, strength):
    tree = scene.world.node_tree
    nodes, link = tree.nodes, tree.links.new
    suns, starts = [flight_path.SUN[n] for n in path["phases"]], path["starts"]
    dome, photo, toward = nodes["Sky Texture"], nodes["Mapping.001"].inputs["Rotation"], nodes["Vector Math.001"]
    animate.steps(dome, "sun_elevation", [math.radians(el) for _, el in suns], starts)
    animate.steps(dome, "sun_rotation", [math.radians(az) for az, _ in suns], starts)
    animate.steps(photo, "default_value", [(0, 0, math.radians(az - PHOTO_SUN)) for az, _ in suns], starts)
    animate.steps(toward.inputs[1], "default_value", [tuple(flight_path.direction(*s)) for s in suns], starts)
    _ramp(nodes["Color Ramp"], look["sky"])
    _ramp(nodes["Color Ramp.001"], look["clouds"])
    nodes["Vector Math.002"].inputs[0].default_value = look["glow"]
    nodes["Mix.003"].inputs[7].default_value = look["veil"]
    nodes["Mix"].inputs[7].default_value = look["honey"]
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
    side = add("ShaderNodeMapRange", {0: facing, 1: -.6, 2: .9, 3: look["away"], 4: 1.0})
    link(add("ShaderNodeVectorMath", {0: base, "Scale": side.outputs[0]}, operation="SCALE").outputs[0], total.inputs[0])
    positive = add("ShaderNodeMath", {0: facing, 1: 0.0}, operation="MAXIMUM").outputs[0]
    disc = add("ShaderNodeMath", {0: add("ShaderNodeMath", {0: positive, 1: 14000.0}, operation="POWER").outputs[0], 1: 40.0}, operation="MULTIPLY")
    ring = add("ShaderNodeMath", {0: add("ShaderNodeMath", {0: positive, 1: 260.0}, operation="POWER").outputs[0], 1: 1.8}, operation="MULTIPLY")
    glare = add("ShaderNodeMath", {0: disc.outputs[0], 1: ring.outputs[0]}, operation="ADD")
    seen = add("ShaderNodeMath", {0: glare.outputs[0], 1: add("ShaderNodeLightPath").outputs["Is Camera Ray"]}, operation="MULTIPLY")
    color = add("ShaderNodeVectorMath", {0: look["disc"], "Scale": seen.outputs[0]}, operation="SCALE")
    link(add("ShaderNodeVectorMath", {0: total.outputs[0], 1: color.outputs[0]}, operation="ADD").outputs[0], out.inputs[0])


def apply(scene, path, sky=1.0):
    names, look = path["phases"], PALETTES[path["film"]]
    color, energy, size = look["sun"]
    for o in list(scene.objects):
        if o.type != "LIGHT":
            continue
        if o.data.type == "SUN":
            o.data.color, o.data.energy, o.data.angle = color, energy, math.radians(size)
            animate.steps(o, "rotation_euler", [(math.radians(90 - flight_path.SUN[n][1]), 0, math.radians(180 - flight_path.SUN[n][0])) for n in names], path["starts"])
            if path["film"] == "opening":
                _river_glitter(scene, o)
        elif o.data.type == "AREA":  # đồng là kim loại nên phải cho ánh hắt hiện trong phản chiếu mới thấy khối mặt
            o.data.energy, o.visible_glossy = STATUE_FILL, True
            _statue_rim(scene, o.light_linking.receiver_collection, look["rim"])
            _hand_sun(scene, o.light_linking.receiver_collection, look["rim"])
    _sky(scene, path, look, sky)
    fog = flight_path.per_frame(path, FOG_DENSITY)
    for n in scene.compositing_node_group.nodes:
        if n.type == "MIX":
            n.inputs[7].default_value = look["haze"]
    for m in bpy.data.materials:
        if m.name.startswith("mofog"):
            v = next(n for n in m.node_tree.nodes if n.type == "VOLUME_SCATTER")
            m.node_tree.animation_data_clear()
            v.inputs["Color"].default_value = look["fog"]
            animate.bake(v.inputs["Density"], "default_value", fog, path["cuts"], step=6)
