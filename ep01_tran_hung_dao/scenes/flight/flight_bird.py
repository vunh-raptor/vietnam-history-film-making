"""Chim Lạc bằng bụi sáng bay cùng máy, quầng trống đồng, mặt đường ẩm và lá nhìn gần ở đoạn mở đầu.

Dáng chim theo chim Lạc trên mặt trống Ngọc Lũ: mỏ dài thẳng, mào bay ra sau, cánh xòe có sọc lông, đuôi dài xòe.
Tất cả lớp này là biểu tượng, HƯ CẤU. Ở đoạn mở đầu không bao giờ thấy chim trực tiếp, chỉ thấy bóng trên đường và ảnh
trong gương, trong vũng nước. Tới cú cuối phim nó mới ra khỏi gương (flight_path.bird_for cho biết chặng nào thấy cách nào).
Chim, quầng trống và dải lá chỉ đổi chỗ ở đầu chặng, lúc đang khuất hình."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

import animate
import flight_path
from geonodes import GeoTree, add_attributes, point_cloud
from shadernodes import Shader

TAU = math.tau
FPS = flight_path.FPS
GOLD, WHITE, AMBER, HONEY, JADE = (np.array(c) for c in ((1, .68, .28), (1, .91, .66), (1, .52, .16), (1, .60, .26), (.55, .95, .80)))
RNG = np.random.default_rng(938)
BODY = np.array([0, -.90, -.22])  # tâm thân trong hệ của chim (mắt ở gốc, +y là phía trước)


# ================================================================ 1. dáng chim trong hệ của nó
class Dust:
    """Gom hạt bụi: vị trí, thuộc cánh nào (-1, 0, 1), độ tơi, màu, độ sáng, cỡ hạt."""

    def __init__(self):
        self.parts = []

    def add(self, p, side=0.0, loose=0.0, color=GOLD, bright=1.0, size=1.0):
        p = np.atleast_2d(np.asarray(p, float))
        n = len(p)
        full = lambda v: np.broadcast_to(np.asarray(v, float), (n,)).copy()
        self.parts.append((p, full(side), full(loose), np.broadcast_to(np.asarray(color, float), (n, 3)).copy(), full(bright), full(size)))

    def arrays(self):
        return [np.concatenate([q[i] for q in self.parts]) for i in range(6)]


def ellipsoid(center, radii, n):
    v = RNG.normal(size=(n, 3))
    v /= np.linalg.norm(v, axis=1)[:, None]
    return np.array(center) + v * np.array(radii) * RNG.uniform(.82, 1.0, n)[:, None]


def tube(points, radii, n):
    points = np.array(points, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    u = RNG.uniform(0, d[-1], n)
    c = np.stack([np.interp(u, d, points[:, k]) for k in range(3)], 1)
    r, a = np.interp(u, d, radii) * RNG.uniform(.75, 1, n), RNG.uniform(0, TAU, n)
    return c + np.stack([r * np.cos(a), 0 * a, r * np.sin(a)], 1), u / d[-1]


def feather(root, tip, width, n, arch=(0, 0, 0)):
    """Một chiếc lông: sống giữa và hai mép dày hạt như nét khắc trên trống, trong lòng thưa."""
    root, tip = np.array(root, float), np.array(tip, float)
    axis = tip - root
    across = np.cross(axis / np.linalg.norm(axis), (0, 0, 1.0))
    across /= np.linalg.norm(across) + 1e-9
    t = RNG.random(n) ** .9
    w = width * np.sin(np.pi * np.minimum(1, t * .92 + .08)) ** .6
    kind = RNG.random(n)
    off = np.where(kind < .30, RNG.normal(size=n) * .05, np.where(kind < .78, np.sign(RNG.random(n) - .5) * RNG.uniform(.86, 1.0, n), RNG.uniform(-1, 1, n)))
    return root + axis * t[:, None] + across * (off * w)[:, None] + np.array(arch) * (4 * t * (1 - t))[:, None] + RNG.normal(size=(n, 3)) * .003, t


SHOULDER, ELBOW, WRIST, HAND = (np.array(v) for v in ((.12, -.70, -.25), (.52, -.50, -.22), (1.02, -.42, -.22), (1.42, -.60, -.23)))


def wing_feathers():
    """Danh sách (gốc, ngọn, bề rộng, cong, loại) cho cánh phải."""
    out = []
    for i in range(13):
        k = i / 12
        b = SHOULDER + (ELBOW - SHOULDER) * min(1, k * 2) + (WRIST - ELBOW) * max(0, k * 2 - 1)
        out.append((b, b + np.array([.10 + .16 * k, -.74 - .10 * k, -.02]), .044, (0, 0, -.03), "inner"))
    for i in range(10):
        k = i / 9
        b, a = WRIST + (HAND - WRIST) * k, math.radians(-78 + 58 * k)
        out.append((b, b + np.array([math.cos(a), math.sin(a), 0]) * (.88 + .22 * math.sin(k * math.pi * .8)), .040, (0, 0, .05 * k), "outer"))
    return out


def tail_feathers():
    out = []
    for i in range(9):
        a = (i - 4) / 4
        out.append((np.array([.055 * a, -1.42, -.37]), np.array([.62 * a, -2.95 + .34 * abs(a) ** 1.4, -.40 - .05 * (1 - abs(a))]), .060, (0, 0, .10 * (1 - abs(a)))))
    return out


def bird_dust():
    d = Dust()
    fade = lambda a, b, t: a * (1 - t[:, None]) + b * t[:, None]
    d.add(ellipsoid((0, -.035, 0), (.062, .105, .078), 2600), color=WHITE, bright=1.5)
    p, _ = tube([(0, .05, -.005), (0, .30, -.02), (0, .66, -.055)], [.034, .021, .004], 2600)  # mỏ dài
    d.add(p, color=WHITE, bright=1.7, size=.8)
    for s in (-1, 1):
        d.add(ellipsoid((s * .050, 0, .012), (.013, .016, .014), 260), color=(1, 1, .95), bright=6, size=1.1)  # mắt
    for dx, dz, length in ((0, .30, .80), (.05, .21, .70), (-.05, .21, .70), (.025, .12, .58), (-.025, .12, .58)):  # mào
        t = RNG.random(1500) ** .8
        z = .065 + dz * np.sin(np.pi * .62 * t) + .05 * t
        w = .016 + .022 * np.sin(np.pi * t)
        x = dx * (1 + 1.5 * t) + RNG.normal(size=1500) * .006
        d.add(np.stack([x, -.03 - length * t, z + w * np.sign(RNG.normal(size=1500)) * (RNG.random(1500) < .75)], 1), loose=.10 * t ** 2, color=fade(GOLD, AMBER, t * .6), bright=1.4, size=.85)
    p, u = tube([(0, -.10, -.02), (0, -.27, -.10), (0, -.45, -.24), (0, -.66, -.31)], [.050, .052, .075, .135], 5200)  # cổ
    d.add(p, color=fade(WHITE, GOLD, u * .5), bright=1.15)
    d.add(ellipsoid((0, -1.02, -.35), (.155, .50, .150), 8200))
    d.add(ellipsoid((0, -1.02, -.35), (.17, .54, .17), 1500), loose=.35, color=AMBER, bright=.8)
    for root, tip, w, arch in tail_feathers():
        p, t = feather(root, tip, w, 1500, arch)
        d.add(p, loose=.32 * t ** 2.2, color=fade(GOLD, AMBER, t), bright=1.25 - .4 * t)
        d.add(tip + ellipsoid((0, .09, .05), (.040, .055, .012), 240), color=WHITE, bright=1.8)  # vòng tròn chót đuôi như hoa văn
    for s in (-1, 1):  # chân duỗi ra sau
        p, _ = tube([(s * .07, -1.12, -.47), (s * .075, -1.6, -.60), (s * .06, -2.25, -.62)], [.026, .014, .010], 700)
        d.add(p, bright=.9)
    for s in (-1, 1):
        m = np.array([s, 1, 1])
        p, _ = tube([SHOULDER * m, ELBOW * m, WRIST * m, HAND * m], [.075, .055, .036, .018], 3600)
        d.add(p, side=s, color=WHITE, bright=1.15)
        for root, tip, w, arch, kind in wing_feathers():
            p, t = feather(root * m, tip * m, w, 1050 if kind == "inner" else 1350, arch)
            loose, dim = (.26 * t ** 2.5, .35) if kind == "inner" else (.42 * t ** 2.2, .5)
            d.add(p, side=s, loose=loose, color=fade(GOLD, AMBER if kind == "inner" else HONEY, t * .7), bright=(1.2 if kind == "inner" else 1.35) - dim * t)
            if kind == "inner":
                p, _ = feather((root + [0, 0, .02]) * m, (root + (tip - root) * .42 + [0, 0, .025]) * m, .038, 420)
                d.add(p, side=s, color=WHITE, bright=1.2)
    n = 9000  # bụi quanh mình
    pick = RNG.random((n, 1))
    d.add(RNG.normal(size=(n, 3)) * [1.0, .85, .42] + [0, -.95, -.2], loose=RNG.uniform(.6, 1.6, n), color=np.where(pick < .06, JADE, np.where(pick < .5, WHITE, GOLD)), bright=RNG.uniform(.3, 1.5, n), size=RNG.uniform(.5, 1.3, n))
    n = 5200  # dải bụi sau đuôi
    d.add(np.stack([RNG.normal(size=n) * .32, -1.6 - RNG.exponential(1.5, n), RNG.normal(size=n) * .22 - .3], 1), loose=RNG.uniform(.5, 1.2, n), color=np.where(RNG.random((n, 1)) < .6, GOLD, HONEY), bright=RNG.uniform(.3, 1.1, n), size=RNG.uniform(.5, 1.1, n))
    return d.arrays()


def bird_silhouette():
    """Lưới kín đơn giản cùng dáng, chỉ dùng để đổ bóng xuống đường."""
    verts, side, faces = [], [], []

    def quad(a, b, c, e, s=0.0):
        k = len(verts)
        verts.extend([a, b, c, e])
        side.extend([s] * 4)
        faces.append((k, k + 1, k + 2, k + 3))

    def blade(root, tip, w, s=0.0):
        root, tip = np.array(root, float), np.array(tip, float)
        x = np.cross((tip - root) / np.linalg.norm(tip - root), (0, 0, 1.0))
        x /= np.linalg.norm(x) + 1e-9
        mid = root + (tip - root) * .55
        quad(root - x * w * .5, root + x * w * .5, mid + x * w, mid - x * w, s)
        quad(mid - x * w, mid + x * w, tip + x * w * .25, tip - x * w * .25, s)

    blade((0, -.02, 0), (0, .66, -.05), .040)
    blade((0, .08, 0), (0, -.62, -.28), .075)
    blade((0, -.50, -.30), (0, -1.60, -.38), .17)
    for z, length in ((.30, .80), (.21, .70), (.12, .58)):
        blade((0, -.03, .065), (0, -.03 - length, .065 + z * .9), .030)
    for root, tip, w, _ in tail_feathers():
        blade(root, tip, w * 1.05)
    for s in (-1, 1):
        m = np.array([s, 1, 1])
        for a, b in ((SHOULDER, ELBOW), (ELBOW, WRIST), (WRIST, HAND)):
            blade(a * m, b * m, .075, s)
        for root, tip, w, _, _ in wing_feathers():
            blade(root * m, tip * m, w * 1.25, s)
    return np.array(verts), np.array(side), faces


# ================================================================ 2. chuyển động cánh (chung cho bụi và bóng)
def flap(g, motion):
    """Vị trí sau khi vỗ cánh. motion: vật rỗng giữ (pha, biên độ, tốc độ bay)."""
    phase, amp, speed = g.split(g.location_of(motion))
    x, y, z = g.split(g.attr("rest", "FLOAT_VECTOR"))
    side = g.attr("side")
    out = g.math("SUBTRACT", g.math("ABSOLUTE", x), .12)
    inner, outer = g.math("MINIMUM", out, .88), g.math("MAXIMUM", g.math("SUBTRACT", out, .88), 0.0)
    a1 = g.math("MULTIPLY_ADD", amp, g.math("SINE", phase), .10)
    a2 = g.math("MULTIPLY_ADD", g.math("MULTIPLY", amp, 1.35), g.math("SINE", g.math("SUBTRACT", phase, .95)), .04)
    lift = g.math("ADD", z, .25)
    wx = g.math("ADD", .12, g.math("SUBTRACT", g.math("ADD", g.math("MULTIPLY", inner, g.math("COSINE", a1)), g.math("MULTIPLY", outer, g.math("COSINE", a2))), g.math("MULTIPLY", lift, g.math("SINE", a1))))
    wz = g.math("ADD", -.25, g.math("ADD", g.math("ADD", g.math("MULTIPLY", inner, g.math("SINE", a1)), g.math("MULTIPLY", outer, g.math("SINE", a2))), g.math("MULTIPLY", lift, g.math("COSINE", a1))))
    wy = g.math("SUBTRACT", y, g.math("MULTIPLY", outer, g.math("MULTIPLY", g.math("MULTIPLY", amp, .45), g.math("ADD", g.math("COSINE", phase), 1.0))))
    wing = g.join(g.math("MULTIPLY", side, wx), wy, wz)
    back = g.math("MAXIMUM", g.math("SUBTRACT", g.math("MULTIPLY", y, -1.0), 1.3), 0.0)
    body = g.join(g.math("ADD", x, g.math("MULTIPLY", back, g.math("MULTIPLY", .05, g.math("SINE", g.math("MULTIPLY", g.seconds(), 1.7))))), y,
                  g.math("ADD", z, g.math("MULTIPLY", back, g.math("MULTIPLY", g.math("MULTIPLY", amp, .17), g.math("SINE", g.math("SUBTRACT", phase, 2.2))))))
    mix = g.node("ShaderNodeMix", data_type="VECTOR")
    g.put(mix.inputs[0], g.math("ABSOLUTE", side))
    g.put(mix.inputs[4], body)
    g.put(mix.inputs[5], wing)
    return mix.outputs[1], speed


def dust_material(name, strength):
    z = Shader.new(name, empty=True)
    color, bright = z.node("Attribute", attribute_name="color"), z.node("Attribute", attribute_name="bright")
    gain = z.node("Math", {0: bright.outputs["Fac"], 1: strength}, operation="MULTIPLY", name="gain")
    e = z.node("Emission")
    z.wire(e.inputs[0], color.outputs["Color"])
    z.wire(e.inputs[1], gain.outputs[0])
    z.wire(z.surface, e.outputs[0])
    return z.material


def to_points(g, position, radius, material):
    moved = g.node("GeometryNodeSetPosition", {"Geometry": g.input, "Position": position})
    points = g.node("GeometryNodeMeshToPoints", {"Mesh": moved.outputs[0], "Radius": radius})
    paint = g.node("GeometryNodeSetMaterial", {0: points.outputs[0]})
    paint.inputs["Material"].default_value = material
    g.put(g.output, paint.outputs[0])


def only_in_mirror(o):
    o.visible_camera = o.visible_diffuse = o.visible_shadow = o.visible_volume_scatter = False
    o.visible_glossy = o.visible_transmission = True


def only_shadow(o):
    o.visible_camera = o.visible_glossy = o.visible_diffuse = o.visible_transmission = o.visible_volume_scatter = False
    o.visible_shadow = True


# ================================================================ 3. quầng trống đồng
def drum_dust():
    parts = []
    polar = lambda r, a: np.stack([r * np.cos(a), r * np.sin(a)], 1)

    def add(p, color=GOLD, bright=1.0, spin=1.0, loose=.02):
        n = len(p)
        parts.append((p, np.broadcast_to(color, (n, 3)).copy(), np.full(n, float(bright)), np.full(n, float(spin)), np.full(n, float(loose))))

    n = 5200  # ngôi sao 14 cánh: mặt trời giữa mặt trống
    a = RNG.uniform(0, TAU, n)
    tip = .17 + .33 * np.abs(2 * ((a / TAU * 14) % 1) - 1)
    add(polar(tip * np.where(RNG.random(n) < .6, 1, np.sqrt(RNG.random(n))), a), WHITE, .9, .35)
    for r, n, k in ((.56, 1500, .9), (.60, 1500, .9), (.84, 1800, .8), (.88, 1800, .8), (1.34, 2500, .9), (1.38, 2500, .9), (1.62, 2600, .6), (1.67, 2600, .6)):
        add(polar(r + RNG.normal(size=n) * .006, RNG.uniform(0, TAU, n)), bright=k)
    for r0, r1, teeth, spin in ((.62, .70, 72, 1), (1.40, 1.50, 120, -1), (1.60, 1.51, 120, -1)):  # răng cưa
        a = RNG.uniform(0, TAU, 2600)
        add(polar(r0 + (r1 - r0) * np.abs(2 * ((a / TAU * teeth) % 1) - 1), a), GOLD, .9, spin)
    for i in range(40):  # vòng tròn chấm giữa
        a = TAU * i / 40
        c, t = np.array([.77 * math.cos(a), .77 * math.sin(a)]), RNG.uniform(0, TAU, 80)
        add(np.concatenate([c + .036 * np.stack([np.cos(t), np.sin(t)], 1), c + RNG.normal(size=(16, 2)) * .004]), bright=.9)
    for i in range(18):  # 18 chim Lạc bay ngược kim đồng hồ
        a = TAU * i / 18
        q = _flat_bird(26) * .205
        out, tangent = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        add(out * 1.10 + tangent * q[:, :1] + out * q[:, 1:], bright=1.5)
    add(polar(1.75 + RNG.exponential(.42, 5000), RNG.uniform(0, TAU, 5000)), HONEY, .7, .4, 1.0)
    return [np.concatenate([q[i] for q in parts]) for i in range(5)]


def _flat_bird(n):
    out = []
    line = lambda a, b, k, w=.012: out.append(np.array(a) + (np.array(b) - a) * RNG.random((k, 1)) + RNG.normal(size=(k, 2)) * w)
    line((.40, .06), (.98, 0), n, .010)
    out.append(np.array([.36, .07]) + RNG.normal(size=(n, 2)) * .030)
    for j in range(3):
        line((.33, .12), (-.09, .28 - .05 * j), n // 2, .010)
    line((.33, .03), (.12, -.06), n, .022)
    out.append(np.array([-.12, -.08]) + RNG.normal(size=(2 * n, 2)) * [.13, .045])
    for b, k in (((-.95, -.20), -.10), ((-.98, -.07), -.07), ((-.93, .05), -.05)):
        line((-.22, k), b, n, .016)
    line((-.2, -.16), (-.62, -.33), n // 2, .010)
    for j in range(5):
        line((.06 - .09 * j, -.05), (-.18 - .13 * j, .62 - .10 * j), n // 2, .012)
    line((.08, -.02), (-.18, .64), n, .012)
    return np.concatenate(out)


# ================================================================ 4. đưa vào cảnh
def empty(name, scene):
    o = bpy.data.objects.new(name, None)
    scene.collection.objects.link(o)
    return o


def feather_material():
    """Lông vũ màu đồng cũ, mỏng: ngược nắng thì tối, mép và chót lông ngả hổ phách."""
    z = Shader.new("bird_feathers", empty=True)
    body = z.node("BsdfDiffuse", {"Color": (.050, .024, .010, 1)})
    glow = z.node("BsdfTranslucent", {"Color": (.95, .46, .12, 1)})
    mix = z.node("MixShader", {0: .42})
    z.wire(mix.inputs[1], body.outputs[0])
    z.wire(mix.inputs[2], glow.outputs[0])
    z.wire(z.surface, mix.outputs[0])
    return z.material


def fade_glow(material, levels):
    """Độ sáng của bụi theo từng khung."""
    gain = material.node_tree.nodes["gain"].inputs[1]
    full = gain.default_value
    for i in range(0, len(levels), 3):
        gain.default_value = full * float(levels[i])
        gain.keyframe_insert("default_value", frame=i + 1)


def add_bird(scene, path, strength=1.7, grain=.0036):
    bird, starts, seen = path["bird"], path["starts"], path["bird"]["seen"]
    n_frames = path["frames"]
    rest, side, loose, color, bright, size = bird_dust()
    n = len(rest)
    motion = empty("bird_motion", scene)
    speed = np.minimum(np.linalg.norm(np.gradient(bird["pos"], axis=0), axis=1) * FPS, 14)
    animate.bake(motion, "location", np.stack([bird["phase"], np.full(n_frames, .64), speed], 1), starts)
    dust = point_cloud("bird_mirror", n, rest=rest, side=side, loose=loose, color=color, bright=bright * RNG.uniform(.6, 1.4, n), grain=grain * size * RNG.uniform(.55, 1.5, n), phase=RNG.uniform(0, TAU, n), twinkle=RNG.uniform(2, 9, n))
    g = GeoTree("bird_dust")
    flown, velocity = flap(g, motion)
    now, scatter = g.seconds(), g.attr("loose")
    trail = g.join(0.0, g.math("MULTIPLY", g.math("MULTIPLY", scatter, velocity), -.030), g.math("MULTIPLY", scatter, -.05))
    swirl = g.vec("SCALE", g.noise(g.vec("ADD", flown, g.join(0.0, g.math("MULTIPLY", now, .55), g.math("MULTIPLY", now, -.22))), 1.5), scale=g.math("MULTIPLY", scatter, 1.9))
    shiver = g.vec("SCALE", g.noise(g.vec("ADD", flown, g.join(g.math("MULTIPLY", now, .3), 0.0, now)), 7.0), scale=.035)
    place = g.vec("ADD", g.vec("ADD", flown, g.vec("ADD", trail, swirl)), shiver)
    blink = g.math("MULTIPLY_ADD", .35, g.math("SINE", g.math("MULTIPLY_ADD", now, g.attr("twinkle"), g.attr("phase"))), .8)
    gold = dust_material("bird_dust", strength)
    to_points(g, place, g.math("MULTIPLY", g.attr("grain"), blink), gold)
    g.attach(dust)
    only_in_mirror(dust)
    verts, vside, faces = bird_silhouette()
    mesh = bpy.data.meshes.new("bird_shadow")
    mesh.from_pydata(verts.tolist(), [], faces)
    add_attributes(mesh, rest=verts, side=vside)
    shadow = bpy.data.objects.new("bird_shadow", mesh)
    scene.collection.objects.link(shadow)
    g = GeoTree("bird_shadow")
    moved = g.node("GeometryNodeSetPosition", {"Geometry": g.input, "Position": flap(g, motion)[0]})
    g.put(g.output, moved.outputs[0])
    g.attach(shadow)
    only_shadow(shadow)
    turns = []
    for a, p, b in zip(bird["yaw"], bird["pitch"], bird["bank"]):
        q = Quaternion((0, 0, 1), -float(a)) @ Quaternion((1, 0, 0), float(p)) @ Quaternion((0, 1, 0), -float(b))
        if turns and q.dot(turns[-1]) < 0:
            q.negate()
        turns.append(q)
    scale = flight_path.BIRD_SCALE
    origin = np.array([bird["pos"][i] - np.array(turns[i] @ Vector(BODY * scale)) for i in range(n_frames)])
    for o, how in ((dust, "mirror"), (shadow, "shadow")):
        o.rotation_mode, o.scale = "QUATERNION", (scale,) * 3
        animate.bake(o, "location", origin, starts)
        animate.bake(o, "rotation_quaternion", turns, starts)
        animate.steps(o, "hide_render", [not k[how] for k in seen], starts)
    if any(k.get("direct") for k in seen):
        mesh.materials.append(feather_material())
        fade_glow(gold, bird["glow"])
        for o in (dust, shadow):
            o.visible_camera = o.visible_glossy = True
    print("bird", n, "grains", flush=True)
    return dust


def add_halo(scene, path, strength=1.5, scale=1.9):
    """Quầng trống đồng sau lưng chim, ngôi sao ở giữa trống là mặt trời; quay mặt về máy ảo sau gương."""
    p, color, bright, spin, loose = drum_dust()
    n = len(p)
    show = empty("halo_motion", scene)
    amount = path["bird"]["halo"]
    animate.bake(show, "location", np.stack([amount, np.arange(path["frames"]) / FPS * .06, 0 * amount], 1), path["starts"], step=2)
    halo = point_cloud("bird_halo", n, rest=np.c_[p, RNG.normal(size=n) * .012], color=color, bright=bright * RNG.uniform(.5, 1.5, n), spin=spin, loose=loose, grain=.0050 * RNG.uniform(.5, 1.5, n), phase=RNG.uniform(0, TAU, n), twinkle=RNG.uniform(1, 7, n), order=np.hypot(*p.T) / 1.9 + RNG.uniform(-.06, .06, n))
    g = GeoTree("bird_halo")
    amount_, turn, _ = g.split(g.location_of(show))
    now = g.seconds()
    x, y, z = g.split(g.attr("rest", "FLOAT_VECTOR"))
    a = g.math("MULTIPLY", g.attr("spin"), turn)
    ca, sa = g.math("COSINE", a), g.math("SINE", a)
    turned = g.join(g.math("SUBTRACT", g.math("MULTIPLY", x, ca), g.math("MULTIPLY", y, sa)), g.math("ADD", g.math("MULTIPLY", x, sa), g.math("MULTIPLY", y, ca)), z)
    hidden = g.math("SUBTRACT", 1.0, amount_)
    spread = g.math("MULTIPLY_ADD", g.math("MULTIPLY", hidden, hidden), 1.5, g.math("MULTIPLY", g.attr("loose"), .30))
    drift = g.vec("SCALE", g.noise(g.vec("ADD", turned, g.join(0.0, g.math("MULTIPLY", now, -.25), g.math("MULTIPLY", now, .2))), 1.7), scale=spread)
    grow = g.smoothstep(g.math("SUBTRACT", g.math("MULTIPLY", amount_, 1.6), g.attr("order")), 0.0, .45)  # hiện từ sao ở giữa lan ra
    blink = g.math("MULTIPLY_ADD", .45, g.math("SINE", g.math("MULTIPLY_ADD", now, g.attr("twinkle"), g.attr("phase"))), .75)
    to_points(g, g.vec("ADD", turned, drift), g.math("MULTIPLY", g.math("MULTIPLY", g.attr("grain"), blink), grow), dust_material("halo_dust", strength))
    g.attach(halo)
    only_in_mirror(halo)
    line = flight_path.REVEAL
    right = np.cross((0, 0, 1.0), line)
    right /= np.linalg.norm(right)
    up = np.cross(line, right)
    halo.rotation_mode, halo.scale = "QUATERNION", (scale,) * 3
    halo.rotation_quaternion = Matrix(np.stack([right, up, line], 1).tolist()).to_quaternion()
    animate.bake(halo, "location", path["bird"]["halo_pos"], path["starts"])
    animate.steps(halo, "hide_render", [name != "mirror" for name in path["phases"]], path["starts"])
    return halo


def clear_glass(name, tint, roughness=.010):
    """Kính thật ở dãy này phản chiếu tối và hơi mờ; ở cảnh soi gương cho kính trong hơn (HƯ CẤU)."""
    z = Shader.edit(name)
    for n in z.nodes:
        if n.type == "MIX" and n.data_type == "RGBA" and n.blend_type == "MULTIPLY" and not n.inputs[6].is_linked:
            n.inputs[6].default_value = (*tint, 1)
            r = z.bsdf.inputs["Roughness"]
            for link in list(r.links):
                z.links.remove(link)
            r.default_value = roughness
            return
    print("no glass tint node in", name, flush=True)


def damp_road(names, spots):
    """Mặt đường ẩm sau mưa đêm quanh hai chỗ sà thấp: vũng nông phản chiếu trời, đá dăm rõ hạt khi nhìn sát."""
    for name in names:
        z = Shader.edit(name)
        if not z or not z.bsdf:
            continue
        dry = z.surface.links[0].from_socket
        at = z.position()
        x, y, _ = z.node("SeparateXYZ", {0: at}).outputs
        flat = z.node("CombineXYZ", {0: x, 1: y}).outputs[0]
        near = None
        for (cx, cy), radius in spots:
            d = z.node("VectorMath", {0: flat, 1: (cx, cy, 0)}, operation="DISTANCE").outputs["Value"]
            q = z.remap(d, radius * .45, radius, 1, 0)
            near = q if near is None else z.math("MAXIMUM", near, q)
        level = z.math("SUBTRACT", z.math("ADD", z.math("MULTIPLY", z.noise(.42, 3), .8), z.math("MULTIPLY", z.noise(2.6, 4), .2)), z.math("SUBTRACT", .66, z.math("MULTIPLY", near, .13)))
        puddle = z.math("MULTIPLY", z.remap(level, 0, .035), z.remap(near, 0, .1))
        damp = z.math("MULTIPLY", z.math("MULTIPLY", z.remap(level, -.10, .02), near), .55)
        ripple = z.node("Bump", {"Height": z.node("TexNoise", {"Vector": at, "Scale": 5.5, "Detail": 1}).outputs[0], "Strength": .10, "Distance": .010})
        water = z.node("BsdfPrincipled", {"Base Color": (.012, .012, .012, 1), "Roughness": .018, "IOR": 1.52, "Normal": ripple.outputs[0]})
        z.put("Roughness", z.math("MULTIPLY", z.get("Roughness"), z.math("SUBTRACT", 1, damp)))
        z.put("Base Color", z.mix(damp, z.get("Base Color"), (.013, .012, .011, 1)))
        bump = z.bsdf.inputs["Normal"].links[0].from_node if z.bsdf.inputs["Normal"].links else None
        if bump and bump.type == "BUMP" and bump.inputs["Height"].links:
            stones = z.math("ADD", z.math("MULTIPLY", z.node("TexVoronoi", {"Vector": at, "Scale": 150}).outputs["Distance"], -1.1), z.math("MULTIPLY", z.node("TexVoronoi", {"Vector": at, "Scale": 310}).outputs["Distance"], -.45))
            z.wire(bump.inputs["Height"], z.node("Mix", {0: z.math("MINIMUM", z.math("MULTIPLY", near, 3), 1), 2: bump.inputs["Height"].links[0].from_socket, 3: stones}).outputs[0])
        mix = z.node("MixShader", {0: puddle, 1: dry, 2: water.outputs[0]})
        z.wire(z.surface, mix.outputs[0])


# ---------------------------------------------------------------- lá rụng nhìn gần
def leaf_mesh(name, width, curl, teeth, taper, material):
    """Phiến lá 20 x 6 ô có cuống, mép răng cưa, cong queo; tọa độ 'vein' để vẽ gân."""
    rows, cols, verts, coords, faces = 20, 6, [], [], []
    for i in range(rows + 1):
        x = i / rows
        w = width * math.sin(math.pi * min(1, x * .97 + .03) ** taper) ** .85
        for j in range(cols + 1):
            v = j / cols * 2 - 1
            edge = 1 + (teeth * (1 if i % 2 else -1) if j in (0, cols) else 0)
            verts.append((2 * x - 1, w * v * edge, curl * ((2 * x - 1) ** 2 - .4) + .16 * width * abs(v) ** 1.4 + .05 * math.sin(5 * x + 3 * v) * abs(v)))
            coords.append((x, v, 0))
        if i:
            k = (cols + 1) * i
            faces += [(k - cols - 1 + j, k - cols + j, k + j + 1, k + j) for j in range(cols)]
    b = len(verts)
    verts += [(-1, -.014, curl * .6), (-1.5, -.01, curl + .12), (-1.5, .01, curl + .12), (-1, .014, curl * .6)]
    coords += [(0, 0, 0)] * 4
    faces.append((b, b + 1, b + 2, b + 3))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    add_attributes(mesh, vein=np.array(coords))
    for f in mesh.polygons:
        f.use_smooth = True
    mesh.materials.append(material)
    return mesh


def leaf_material():
    z = Shader.new("near_leaf")
    ramp = z.node("ValToRGB", {0: z.node("ObjectInfo").outputs["Random"]})
    e = ramp.color_ramp.elements
    e[0].color, e[1].color = (.36, .045, .012, 1), (.58, .36, .055, 1)
    for at, c in ((.3, (.52, .095, .014)), (.55, (.62, .20, .020)), (.8, (.68, .33, .034))):
        e.new(at).color = (*c, 1)
    u, v, _ = z.node("SeparateXYZ", {0: z.node("Attribute", attribute_name="vein").outputs["Vector"]}).outputs
    out = z.math("ABSOLUTE", v)
    vein = z.math("MINIMUM", z.remap(out, 0, .05), z.remap(z.math("PINGPONG", z.math("ADD", z.math("MULTIPLY", u, 9), z.math("MULTIPLY", out, -2.4)), .5), 0, .07))
    c = z.mix(z.remap(vein, 0, 1, .45, 0), ramp.outputs[0], (.78, .52, .18, 1))
    z.put("Base Color", z.mix(z.remap(z.noise(38, 4), .5, .72, 0, .55), c, (.12, .040, .010, 1)))
    z.put("Roughness", .42)
    z.put("Specular IOR Level", .45)
    z.put("Normal", z.node("Bump", {"Height": vein, "Strength": .5, "Distance": .004}).outputs[0])
    return z.material


def scatter_leaves(scene, spots):
    """spots: mảng (n, 3) trên mặt đường. Lá thật có gân thay cho lá bốn cạnh, chỉ ở vùng máy sà thấp."""
    m = leaf_material()
    box = bpy.data.collections.new("near_leaves")
    scene.collection.children.link(box)
    for k in (("leaf_oval", .44, .24, .05, .85), ("leaf_long", .30, .34, 0, .8), ("leaf_round", .58, .16, .09, .75)):
        o = bpy.data.objects.new(k[0], leaf_mesh(*k, m))
        box.objects.link(o)
        o.location, o.hide_render = (0, 0, -500), True
    n = len(spots)
    size = RNG.uniform(.028, .056, n)
    spots = spots + np.stack([0 * size, 0 * size, .004 + size * RNG.uniform(.08, .3, n)], 1)
    tilt = np.stack([RNG.normal(size=n) * .22 + np.where(RNG.random(n) < .45, math.pi, 0), RNG.normal(size=n) * .22, RNG.uniform(0, TAU, n)], 1)
    cloud = point_cloud("leaves_near_road", n, rest=spots, tilt=tilt, size=size)
    g = GeoTree("leaves_near_road")
    moved = g.node("GeometryNodeSetPosition", {"Geometry": g.input, "Position": g.attr("rest", "FLOAT_VECTOR")})
    pick = g.node("GeometryNodeCollectionInfo", {"Separate Children": True, "Reset Children": True})
    pick.inputs[0].default_value = box
    turn = g.node("FunctionNodeEulerToRotation", {0: g.attr("tilt", "FLOAT_VECTOR")})
    inst = g.node("GeometryNodeInstanceOnPoints", {"Points": moved.outputs[0], "Instance": pick.outputs[0], "Pick Instance": True, "Rotation": turn.outputs[0], "Scale": g.attr("size")})
    g.put(g.output, inst.outputs[0])
    g.attach(cloud)
    print("near leaves", n, flush=True)


DECK = (90, 200, -10.2, -.9)  # đoạn máy sà trên cầu: từ mét, tới mét (tính từ tháp), từ mép làn trái tới dải giữa
SKIM = np.array([68.0, 318.0]), np.array([27.0, 160.0])  # đoạn máy sà trên đường Tôn Đức Thắng


def leaf_spots(per_m2=4.5):
    """Chỗ rải lá: dọc hai đoạn sà, thành đám như gió lùa."""
    out = []
    clump = lambda x, y: math.sin(x * .55 + 1.7 * math.sin(y * .31)) * math.sin(y * .47 + x * .2) + RNG.normal() * .5 > -.25
    a0, a1, s0, s1 = DECK
    for _ in range(int((a1 - a0) * (s1 - s0) * per_m2)):
        x, y, z = flight_path.on_bridge(RNG.uniform(a0, a1), RNG.uniform(s0, s1), 0, True)
        if clump(x, y):
            out.append((x, y, z))
    a, b = SKIM
    length = np.linalg.norm(b - a)
    f = (b - a) / length
    r = np.array([f[1], -f[0]])
    for _ in range(int(length * 10 * per_m2)):
        p = a + f * RNG.uniform(0, length) + r * RNG.uniform(-5, 5)
        if clump(*p):
            out.append((*p, 0.0))
    return np.array(out), (a, f, r, length)


def remove_rough_leaves(scene, strip):
    """Bỏ lá bốn cạnh thô trong dải mà máy bay qua ở độ cao dưới 1 m."""
    a, f, r, length = strip
    for o in [o for o in scene.objects if o.name.startswith("mo_") and o.type == "MESH"]:
        mesh = o.data
        co = np.empty(len(mesh.vertices) * 3, "f")
        mesh.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        if len(co) % 4:
            continue
        q = co[:, :2] - a
        inside = ((q @ f > -2) & (q @ f < length + 2) & (abs(q @ r) < 5.5)).reshape(-1, 4).any(1)
        keep = np.nonzero(~np.repeat(inside, 4))[0]
        m2 = bpy.data.meshes.new(mesh.name)
        k = np.arange(len(keep) // 4) * 4
        m2.from_pydata(co[keep].tolist(), [], np.concatenate([np.stack([k, k + 1, k + 2], 1), np.stack([k, k + 2, k + 3], 1)]).tolist())
        for m in mesh.materials:
            m2.materials.append(m)
        o.data = m2


# ---------------------------------------------------------------- dải lụa lá
def guide_ribbon(scene, path):
    """Dải lụa lá của lớp romance: chạy uốn lượn trước máy từ lúc rời gương, tới công trường thì cuộn xoắn ốc lên quanh tượng.

    Vòng xoắn được chọn sao cho lá tạt sát ống kính ở giây 58-60 rồi quang hẳn, để mặt tượng và tựa phim không bị che."""
    ribbon, curve, progress = (bpy.data.objects.get(n) for n in ("lm_rib", "lm_path", "lm_prog"))
    if not (ribbon and curve and progress):
        return
    if "street" not in path["phases"]:  # đoạn kết không có dải lá
        ribbon.animation_data_clear()
        ribbon.hide_render = True
        return
    c, n = (path[k][path["phases"].index("street")] for k in ("starts", "count"))
    way = path["pos"][c:c + n:3] + np.array([0, 0, .25])
    center = flight_path.STATUE
    start = way[-1][:2] - center
    a0, r0 = math.atan2(start[1], start[0]), np.linalg.norm(start)
    end = []
    for i in range(1, 281):
        t = i / 280
        a, r = a0 - t * TAU * 5, 5.6 + (r0 - 5.6) * (1 - t) ** 3.65
        end.append((center[0] + r * math.cos(a), center[1] + r * math.sin(a), way[-1][2] * (1 - t) ** 4 + 1.4 + 23.4 * t ** .8))
    way = flight_path.smooth(np.vstack([way, np.array(end)]), 4)
    data = curve.data
    data.splines.clear()
    spline = data.splines.new("POLY")
    spline.points.add(len(way) - 1)
    spline.points.foreach_set("co", np.c_[way, np.ones(len(way))].astype("f").ravel())
    length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))]
    along = np.zeros(path["frames"])
    along[c:c + n] = np.interp(np.arange(n), np.arange(0, n, 3), length[:len(range(0, n, 3))]) + np.linspace(3, 16, n)
    rest = path["frames"] - c - n  # quanh tượng: dải lá chậm dần từ tốc độ của máy xuống tốc độ gió, không giật
    pace = np.interp(np.arange(rest), [0, 2 * FPS, rest], [along[c + n - 1] - along[c + n - 2], 12.3 / FPS, 9.1 / FPS])
    along[c + n:] = along[c + n - 1] + np.cumsum(pace)
    progress.animation_data_clear()
    animate.bake(progress, "location", np.stack([along, np.full(len(along), .92), 0 * along], 1), path["starts"][:path["phases"].index("street") + 1], step=2)
    animate.steps(ribbon, "hide_render", [name not in ("street", "statue") for name in path["phases"]], path["starts"])
    _weave(path, c + n)


def _weave(path, statue):
    """Dải lá lượn nhanh và mảnh hơn bản gốc. Máy bay ngay sau dải lá, nhìn dọc theo nó: lượn thưa thì lá dồn thành một đống giữa đường."""
    nodes = bpy.data.node_groups["lm_rib"].nodes
    side_from, up_from, side_rate, up_rate = (nodes[k].inputs[i] for k, i in (("Map Range.001", 2), ("Map Range.002", 2), ("Math.016", 1), ("Math.025", 1)))
    side_from.default_value = up_from.default_value = .06  # lượn hết biên độ ngay từ 11 m đầu
    side_rate.default_value, up_rate.default_value = .16, .13  # số vòng lượn theo mét
    nodes["Math.008"].inputs[1].default_value = nodes["Math.008"].inputs[2].default_value = .35  # độ dày dải lá
    nodes["Math.027"].inputs[1].default_value = 1.1
    t = np.clip((np.arange(path["frames"]) - statue - 146) / 80, 0, 1)
    animate.bake(nodes["Math.018"].inputs[1], "default_value", 3.4 - 1.6 * t * t * (3 - 2 * t), path["cuts"], step=6)


# ---------------------------------------------------------------- cành lá làm khung
def frame_branches(scene, path):
    """Cành lá ở mép khung trong cú mặt sông của đoạn kết, như ba ảnh mốc. Cây là thêm vào, không có thật ở đó.
    Đoạn mở đầu không cần: máy bay giữa những hàng cây có sẵn."""
    if "water" not in path["phases"]:
        return
    i = path["starts"][path["phases"].index("water")]
    p, d = path["pos"][i], path["look"][i]
    f = flight_path.unit(d * [1, 1, 0])
    r = np.array([f[1], -f[0], 0])
    o = bpy.data.objects.new("frame_water", bpy.data.meshes["me_1"])
    o.location = p + f * 9.0 + r * -8.6 + np.array([0, 0, -4.6])
    o.rotation_euler, o.scale = (0, 0, .6), (.95,) * 3
    scene.collection.objects.link(o)
    animate.steps(o, "hide_render", [n != "water" for n in path["phases"]], path["starts"])


def keep_moving(scene, path):
    """Cảnh dựng sẵn chỉ đặt khóa cho 1060 khung đầu. Cây đu đưa tiếp; đàn chim xa hết đường bay thì ẩn đi, không đứng im giữa trời."""
    for o in scene.objects:
        data = o.animation_data
        if not data or not data.action:
            continue
        curves = animate._curves(o, "rotation_euler")
        if o.name.startswith("x"):
            for fc in curves:
                if not fc.modifiers:
                    m = fc.modifiers.new("CYCLES")
                    m.mode_before = m.mode_after = "MIRROR"
        elif o.name.startswith("bw") and curves:
            last = int(max(k.co.x for fc in curves for k in fc.keyframe_points))
            if last < path["frames"]:
                o.hide_render = False
                o.keyframe_insert("hide_render", frame=1)
                o.hide_render = True
                o.keyframe_insert("hide_render", frame=last)


def add_all(scene, path):
    add_bird(scene, path)
    if "mirror" in path["phases"]:
        add_halo(scene, path)
    clear_glass("g_rfc", (.42, .39, .35))
    clear_glass("g_rbk", (.36, .385, .36) if path["film"] == "opening" else (.20, .24, .21))  # mở đầu: sáng gần bằng kính bên cạnh để chim đọc rõ
    fins = bpy.data.materials.get("finp")  # nẹp đứng của mặt kính: bỏ ánh tím, để kim loại xám ấm
    if fins:
        z = Shader(fins)
        for name, value in (("Base Color", (.20, .175, .15, 1)), ("Metallic", .6), ("Roughness", .42)):
            for link in list(z.bsdf.inputs[name].links):
                z.links.remove(link)
            z.bsdf.inputs[name].default_value = value
    spots, strip = leaf_spots()
    remove_rough_leaves(scene, strip)
    scatter_leaves(scene, spots)
    damp_road(("deckroad", "asphalt2", "patch"), [(np.array(flight_path.on_bridge(143, -5.0, 0)[:2]), 90), (np.array([48.0, 243.0]), 125)])
    guide_ribbon(scene, path)
    frame_branches(scene, path)
    keep_moving(scene, path)
    c = scene.cycles
    c.transparent_max_bounces, c.glossy_bounces, c.max_bounces = max(16, c.transparent_max_bounces), max(4, c.glossy_bounces), max(6, c.max_bounces)
