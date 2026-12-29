"""Trời, sương, nắng, đêm của các cảnh lịch sử, theo skill nolan-epic-style.

Trời là ảnh chụp thật (assets/hdri), xoay cho mặt trời trong ảnh trùng phương vị mặt trời tính cho đúng ngày giờ.
Sương lấy màu từ chính tấm trời đó nên vật ở xa tan vào chân trời, không phủ một lớp màu. Đêm gần như đen: lửa là nguồn
chính, trăng chỉ có khi đêm ấy có trăng thật.

Phần thật: ảnh trời, hướng nắng, hướng trăng, sao. Phần chọn cho phim: tấm trời nào, độ dày sương, độ sáng.
"""
import hashlib
import math
import os
from dataclasses import asdict, dataclass, replace

import bpy
import cv2
import numpy as np
from mathutils import Vector

from node_builder import NB

EPISODE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
HDRI = os.path.join(EPISODE, "..", "assets", "hdri")
STARS = os.path.join(EPISODE, "earth", "maps", "stars.hdr")
CACHE = os.path.join(EPISODE, "render", "cache")


@dataclass(frozen=True)
class Look:
    photo: str = "overcast_soil"
    gain: float = .60  # độ sáng tấm trời; quanh 0,5 là trời xám vừa
    saturation: float = .55
    tint: tuple = (1.0, 1.0, 1.0)
    glow: tuple = (.9, 1.6, 3.0)  # quầng sáng quanh mặt trời: rộng 26°, vừa 9°, lõi 2,2°
    glow_color: tuple = (1.0, .84, .62)  # đêm có trăng: quầng này nằm quanh mặt trăng
    ambient: float = .75  # ánh trời hắt lên vật
    sun: float = 1.4
    sun_size: float = 5.0  # góc mở (độ): mây dày thì lớn, bóng mềm
    sun_color: tuple = None  # None: tính theo độ cao mặt trời
    glint: float = 1.0  # phần nắng soi thành vệt trên mặt nước; mặt trời khuất sau sương thì gần bằng 0, vệt sáng đến từ ảnh trời
    fog_start: float = 18.0
    fog_distance: float = 1500.0
    fog_height: float = 0.0  # sương nằm thấp trên mặt nước: độ cao tan (m); 0 = dày đều
    horizon: float = 5.0  # chân trời hòa vào sương trong khoảng góc này (độ)
    exposure: float = 0.0
    fill: float = .35  # hệ số cho các đèn phụ đặt sẵn trong cảnh
    night: bool = False
    stars: float = 0.0
    moon: float = 0.0
    embers: bool = False


LOOKS = {
    # sáng sớm trên sông, trời phủ mây, giặc hiện ra từ sương
    "mist": Look(gain=.42, saturation=.40, ambient=.85, sun=.7, sun_size=9.0, glow=(1.0, 1.5, 1.6), glint=.02, fog_distance=200.0, fog_height=34.0, horizon=10.0, exposure=.0),
    # ngày u ám, mây dày, ánh sáng đục sau lưng thuyền
    "overcast": Look(gain=.52, ambient=.62, sun=1.6, sun_size=4.0, glow=(.9, 1.7, 2.6), glint=.06, fog_distance=1700.0, exposure=.05),
    # chiều: nắng thấp xuyên khe mây, bóng dài
    "break": Look(photo="kloppenheim_06", gain=.20, saturation=.42, glow=(.45, 1.9, 16.0), ambient=.85, sun=4.6, sun_size=1.0, glint=.25, fog_distance=2300.0, exposure=-.10),
    # tắt nắng
    "dusk": Look(photo="kloppenheim_06", gain=.115, saturation=.40, tint=(1.05, .97, .90), glow=(.60, 2.4, 15.0), glow_color=(1.0, .62, .32), ambient=.95, sun=2.4, sun_size=1.2, glint=.25, fog_distance=1400.0, horizon=6.0, exposure=.10),
    # đêm: lửa, trăng thượng tuần thật, sao
    "fire": Look(gain=.0075, saturation=.25, tint=(.74, .90, 1.18), glow=(1.7, 1.2, 0), glow_color=(.72, .86, 1.0), ambient=.8, sun=0.0, glint=.15, fog_start=8.0, fog_distance=170.0, fog_height=9.0, horizon=13.0, exposure=.55, fill=.22, night=True, stars=.30, moon=.16, embers=True),
    # trong nhà ban đêm: một ngọn đèn
    "candle": Look(gain=.0060, saturation=.25, tint=(.74, .90, 1.18), glow=(0, 0, 0), ambient=.8, sun=0.0, glint=.15, fog_distance=1600.0, exposure=.65, fill=.12, night=True, stars=.20, moon=.22),
    # sáng sớm yên, cửa mở ra sương trắng
    "window": Look(gain=.62, saturation=.35, ambient=.55, sun=1.2, sun_size=8.0, glow=(1.1, 1.2, .8), glint=.03, fog_distance=260.0, fog_height=0.0, horizon=14.0, exposure=-.10, fill=.18),
}


def compass(azimuth, elevation):
    """Hướng (đông, bắc, cao) từ phương vị la bàn và độ cao, tính bằng độ."""
    a, e = math.radians(azimuth), math.radians(elevation)
    return Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))


# ---------------------------------------------------------------- ghép ảnh trời
def _photo(name, clip=30.0):
    im = cv2.imread(os.path.join(HDRI, name + "_puresky.hdr"), cv2.IMREAD_UNCHANGED)[..., ::-1].astype("f4")
    return np.minimum(im, clip)


def _photo_sun_column(im):
    """Cột chứa mặt trời (hoặc chỗ mây sáng nhất) trong ảnh trời."""
    half = im[: im.shape[0] // 2].max(2)
    blurred = cv2.GaussianBlur(half, (0, 0), 6)
    return int(np.unravel_index(blurred.argmax(), blurred.shape)[1])


def _wrap_blur(im, sigma):
    """Làm mờ có nối vòng ở hai mép trái phải."""
    p = min(im.shape[1] // 2, int(sigma * 4) + 2)
    wide = np.concatenate([im[:, -p:], im, im[:, :p]], 1)
    return cv2.GaussianBlur(wide, (0, 0), sigma)[:, p:-p]


def _directions(h, w):
    """Hướng của từng điểm ảnh theo cách Blender đọc ảnh toàn cảnh."""
    u, v = (np.arange(w) + .5) / w, (np.arange(h) + .5) / h
    angle, el = -(u - .5) * 2 * math.pi, (.5 - v) * math.pi
    c = np.cos(el)[:, None]
    return np.stack([c * np.cos(angle)[None], c * np.sin(angle)[None], np.repeat(np.sin(el)[:, None], w, 1)], -1), np.degrees(el)


def compose_sky(look, sun):
    """Trả về (đường dẫn ảnh trời, đường dẫn ảnh màu sương) cho một kiểu ánh sáng và một hướng mặt trời."""
    key = hashlib.md5(repr((sorted(asdict(look).items()), [round(v, 3) for v in sun], 3)).encode()).hexdigest()[:12]
    os.makedirs(CACHE, exist_ok=True)
    sky_file, haze_file = (os.path.join(CACHE, f"{kind}_{key}.hdr") for kind in ("sky", "haze"))
    if os.path.exists(sky_file) and os.path.exists(haze_file):
        return sky_file, haze_file
    im = _photo(look.photo)
    h, w = im.shape[:2]
    azimuth = math.degrees(math.atan2(sun[0], sun[1]))
    target = ((azimuth - 90) / 360 + .5) % 1 * w
    im = np.roll(im, int(round(target - _photo_sun_column(im))), 1)
    grey = im @ np.array([.2126, .7152, .0722], "f4")
    im = (grey[..., None] + (im - grey[..., None]) * look.saturation) * np.array(look.tint, "f4")
    im *= look.gain / float(np.median(grey[: h // 2]))
    d, el = _directions(h, w)
    if any(look.glow):
        away = np.degrees(np.arccos(np.clip(d @ np.array(sun, "f4"), -1, 1)))
        # mây mỏng sáng hơn mây dày khi có nắng phía sau
        thin = np.clip(grey / np.maximum(_wrap_blur(grey, 60), 1e-4), .35, 2.2)
        wide, near, core = look.glow
        glow = (wide * np.exp(-(away / 26) ** 2) + near * np.exp(-(away / 9) ** 2)) * thin + core * np.exp(-(away / 2.2) ** 2)
        im = im + glow[..., None] * np.array(look.glow_color, "f4") * look.gain * 1.6
    # chân trời: hòa dần vào màu trung bình của trời thấp quanh đó
    rows = (el > 1.5) & (el < 14)
    low = _wrap_blur(np.repeat(im[rows].mean(0, keepdims=True), 8, 0), w * .035)[:1]
    k = np.exp(-(np.maximum(el, 0) / look.horizon) ** 2)[:, None, None]
    im = im * (1 - k) + low * k
    haze = cv2.resize(_wrap_blur(im, w * .012), (512, 256), interpolation=cv2.INTER_AREA)
    for path, x in ((sky_file, im), (haze_file, haze)):
        cv2.imwrite(path, np.ascontiguousarray(x[..., ::-1]).astype("f4"))
    return sky_file, haze_file


def sun_tint(elevation):
    """Màu nắng theo độ cao mặt trời."""
    k = float(np.clip(elevation / 40, 0, 1)) ** .55
    return 1.0, .52 + .42 * k, .22 + .62 * k


class NaturalLook:
    """Dựng trời, sương và đèn cho một cảnh. sun, moon: (phương vị, độ cao) thật; water: cao độ mặt nước."""

    def __init__(self, name, sun_place, moon_place, water, underwater=False, red=0.0, star_angle=0.0, latitude=20.94, **changes):
        self.look = replace(LOOKS[name], **changes)
        self.name, self.sun, self.moon, self.water, self.underwater, self.red = name, sun_place, moon_place, water, underwater, red
        self.star_angle, self.latitude = star_angle, latitude
        self.sun_direction = compass(*sun_place)
        light = compass(*moon_place) if self.look.night and moon_place[1] > 2 else self.sun_direction
        self.sky_file, self.haze_file = compose_sky(self.look, light)
        self.fog, self.veil = self._fog_group(), []

    # ------------------------------------------------ sương
    def _fog_group(self):
        """Nhóm nút: vào hướng nhìn D và quãng đường t, ra màu sương L và độ che f."""
        g = bpy.data.node_groups.new("FOG", "ShaderNodeTree")
        for name, way, kind in (("D", "INPUT", "NodeSocketVector"), ("t", "INPUT", "NodeSocketFloat"), ("L", "OUTPUT", "NodeSocketColor"), ("f", "OUTPUT", "NodeSocketFloat")):
            g.interface.new_socket(name, in_out=way, socket_type=kind)
        z = NB(g)
        inside, out = g.nodes.new("NodeGroupInput"), g.nodes.new("NodeGroupOutput")
        d, t = z.v("NORMALIZE", inside.outputs[0]), inside.outputs[1]
        up = z.xyz(d)[2]
        if self.underwater:  # nước phù sa: sáng vàng nâu ở trên, tối dần xuống đáy
            level = z.m("MULTIPLY_ADD", up, .5, .5)
            z.set(out.inputs[0], z.ramp(level, [(0, (.0035, .0035, .0025)), (.42, (.014, .014, .0085)), (.56, (.052, .050, .027)), (.74, (.19, .18, .092)), (1, (.62, .58, .34))]))
            z.set(out.inputs[1], z.m("SUBTRACT", 1.0, z.m("EXPONENT", z.m("DIVIDE", t, -5.5))))
            return g
        flat = z.xyz(d)
        side = z.com(flat[0], flat[1], z.m("MAXIMUM", flat[2], .02))
        z.set(out.inputs[0], z.img(self.haze_file, side, "Linear Rec.709", env=True))
        # quãng trong quanh máy chỉ trừ một lần: bóng in dưới nước đi tiếp từ mặt nước, trừ lần nữa thì bóng tàu rõ hơn cả con tàu
        start = z.m("MULTIPLY", z.m("SUBTRACT", 1.0, z.n("ShaderNodeLightPath").outputs["Is Glossy Ray"]), self.look.fog_start)
        depth = z.m("DIVIDE", z.m("MAXIMUM", z.m("SUBTRACT", t, start), 0.0), self.look.fog_distance)
        self.fog_reach = depth.node.inputs[1]
        if self.look.fog_height:  # trung bình độ dày sương dọc tia nhìn, sương mỏng dần theo độ cao
            h = self.look.fog_height
            far = z.m("DIVIDE", z.m("SUBTRACT", z.xyz(z.n("ShaderNodeNewGeometry").outputs["Position"])[2], self.water), h)
            near = z.m("SUBTRACT", far, z.m("DIVIDE", z.m("MULTIPLY", up, t), h))
            span = z.m("MAXIMUM", z.m("ABSOLUTE", z.m("SUBTRACT", far, near)), .002)
            bottom = z.m("MAXIMUM", z.m("MINIMUM", far, near), 0.0)
            mean = z.m("DIVIDE", z.m("SUBTRACT", 1.0, z.m("EXPONENT", z.m("MULTIPLY", span, -1.0))), span)
            depth = z.m("MULTIPLY", depth, z.m("MULTIPLY", z.m("EXPONENT", z.m("MULTIPLY", bottom, -1.0)), mean))
        z.set(out.inputs[1], z.m("SUBTRACT", 1.0, z.m("EXPONENT", z.m("MULTIPLY", depth, -1.0))))
        return g

    def lift_fog(self, keys, steps=8):
        """Sương tan dần hoặc kéo tới trong cảnh: keys = [(khung, fog_distance)], nội suy theo tỉ lệ nên mắt thấy sương đổi đều tay.
        Sương dày thì che cả mây trên đầu (veil), nên phải gọi trước build_world."""
        self.veil = []
        for (start, near), (end, far) in zip(keys, keys[1:]):
            for i in range(steps + 1):
                frame, reach = start + (end - start) * i / steps, near * (far / near) ** (i / steps)
                self.fog_reach.default_value = reach
                self.fog_reach.keyframe_insert("default_value", frame=frame)
                self.veil.append((frame, math.exp(-reach / 42)))

    def silt(self, z):
        """Màu nước phù sa sông Bạch Đằng; red > 0: chuyện nước sông đỏ cuối trận (Toàn thư q.5)."""
        base = np.array((.0042, .0040, .0036) if self.look.night else (.078, .064, .044))
        return tuple(float(v) for v in base * (1 - self.red) + np.array((.052, .0065, .0050)) * self.red)

    # ------------------------------------------------ trời và đèn
    def build_world(self, scene):
        w = scene.world
        w.use_nodes = True
        t = w.node_tree
        t.nodes.clear()
        z = NB(t)
        out = t.nodes.new("ShaderNodeOutputWorld")
        d = z.n("ShaderNodeTexCoord").outputs["Generated"]
        path = z.n("ShaderNodeLightPath").outputs
        if self.underwater:
            seen = z.mix(z.ss(z.xyz(d)[2], .45, .85), z.grp(self.fog, d, 1e3)[0], (1.15, 1.08, .66))
            light = z.v("SCALE", z.mix(z.ss(z.xyz(d)[2], -.3, .8), (.012, .012, .008), (.60, .56, .34)), k=.75)
        else:
            seen = z.img(self.sky_file, d, "Linear Rec.709", it="Cubic", env=True)
            light = z.v("SCALE", z.img(self.haze_file, d, "Linear Rec.709", env=True), k=self.look.ambient)
            if self.look.stars:
                axis = Vector((0, math.cos(math.radians(self.latitude)), math.sin(math.radians(self.latitude))))
                turned = z.n("ShaderNodeVectorRotate", {"Vector": d, "Axis": tuple(axis), "Angle": self.star_angle}).outputs[0]
                high = z.ss(z.xyz(d)[2], .08, .40)
                seen = z.v("ADD", seen, z.v("SCALE", z.img(STARS, turned, "Linear Rec.709", it="Cubic", env=True), k=z.m("MULTIPLY", high, self.look.stars)))
        if self.veil:
            cover = z.n("ShaderNodeValue").outputs[0]
            for frame, cover.default_value in self.veil:
                cover.keyframe_insert("default_value", frame=frame)
            seen = z.mix(cover, seen, z.img(self.haze_file, d, "Linear Rec.709", env=True))
        eye = z.m("MAXIMUM", path["Is Camera Ray"], path["Is Glossy Ray"])
        t.links.new(z.n("ShaderNodeBackground", {0: z.mix(eye, light, seen), 1: 1.0}).outputs[0], out.inputs[0])
        w.cycles.sampling_method = "NONE"

    def add_sun(self, collection, strength=1.0):
        """Một nguồn sáng xa: mặt trời ban ngày, trăng thật ban đêm."""
        look = self.look
        azimuth, elevation = self.moon if look.night else self.sun
        if elevation < -1:
            print("không có", "trăng" if look.night else "mặt trời", "ở giờ này", flush=True)
            return None
        lamp = bpy.data.lights.new("sun", "SUN")
        lamp.energy = (look.moon if look.night else look.sun) * strength
        lamp.angle = math.radians(.6 if look.night else look.sun_size)
        lamp.color = (.66, .78, 1.0) if look.night else (look.sun_color or sun_tint(elevation))
        o = bpy.data.objects.new("sun", lamp)
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = compass(azimuth, elevation).to_track_quat("Z", "Y")
        collection.objects.link(o)
        water = [x for x in bpy.data.objects if x.type == "MESH" and x.name.startswith("nuoc")]
        if look.glint < 1 and water:
            self._dim_on_water(o, water, collection)
        return o

    def _dim_on_water(self, sun, water, collection):
        """Mặt trời khuất sau sương không thể soi thành mảng trắng trên nước: nước nhận riêng một bản nắng yếu hơn."""
        weak = sun.copy()
        weak.data = sun.data.copy()
        weak.data.energy *= self.look.glint
        collection.objects.link(weak)
        for lamp, state in ((sun, "EXCLUDE"), (weak, "INCLUDE")):
            receivers = bpy.data.collections.new(lamp.name + "_receivers")
            lamp.light_linking.receiver_collection = receivers
            for x in water:
                receivers.objects.link(x)
            for member in receivers.collection_objects:
                member.light_linking.link_state = state

    def tame(self, light_function):
        """Bọc hàm đặt đèn cũ: đèn vùng phụ bị giảm sáng và trả về màu gần trung tính, đèn lửa giữ nguyên."""
        def light(kind, loc, energy, col=(1, 1, 1), *rest, **options):
            if kind == "AREA":
                grey = sum(col) / 3
                col = tuple(grey + (c - grey) * .45 for c in col)
                energy = energy * self.look.fill
            return light_function(kind, loc, energy, col, *rest, **options)
        return light


def flame_material(material, height=.48, core=16.0, frames=240):
    """Ngọn lửa: lõi cháy trắng vàng, rìa cam rách thành lưỡi và trong dần, cuộn lên theo thời gian. Cảnh đêm cần một chỗ
    cháy sáng để vùng đen đứng vững."""
    t = material.node_tree
    t.nodes.clear()
    z = NB(t)
    out = t.nodes.new("ShaderNodeOutputMaterial")
    facing = z.m("SUBTRACT", 1.0, z.n("ShaderNodeLayerWeight", {"Blend": .5}).outputs["Facing"])
    here = z.n("ShaderNodeTexCoord").outputs["Object"]
    up = z.xyz(here)[2]
    clock = t.nodes.new("ShaderNodeValue")
    for frame in (1, frames):
        clock.outputs[0].default_value = frame / 24
        clock.outputs[0].keyframe_insert("default_value", frame=frame)
    from core import fcurves
    for curve in fcurves(t):
        for key in curve.keyframe_points:
            key.interpolation = "LINEAR"
    seed = z.n("ShaderNodeObjectInfo").outputs["Random"]
    rise = z.com(z.m("MULTIPLY", seed, 40.0), 0.0, z.m("MULTIPLY", clock.outputs[0], -2.6 * height))
    tongue = z.noi(z.v("DIVIDE", z.v("ADD", z.v("MULTIPLY", here, (1.0, 1.0, .45)), rise), (height * .22,) * 3), 1.0, 2.0).outputs[0]
    torn = z.m("MULTIPLY", z.m("SUBTRACT", tongue, .5), z.ss(up, height * .10, height * .75, .5, 2.3))
    facing = z.m("ADD", facing, torn)
    heat = z.m("MULTIPLY", z.ss(facing, .05, .95), z.ss(up, height, height * .04))
    color = z.ramp(heat, [(0, (1, .13, .012)), (.35, (1, .30, .045)), (.7, (1, .55, .17)), (1, (1, .80, .46))])
    power = z.m("MULTIPLY_ADD", z.m("POWER", heat, 1.6), core, .8)
    glow = z.n("ShaderNodeEmission", {0: color, 1: power}).outputs[0]
    t.links.new(z.mxs(z.ss(facing, .02, .55), z.n("ShaderNodeBsdfTransparent").outputs[0], glow), out.inputs[0])


CANDLE_FLAME = .084  # chiều cao ngọn lửa nến (m)


def candle_flame_profile(rows=22):
    """Giọt lửa nến: phình ở một phần tư dưới, thuôn dài lên ngọn. Trả về [(bán kính, cao)]."""
    return [(.0112 * math.sin(math.pi * (i / rows) ** .55) ** 1.2, CANDLE_FLAME * i / rows) for i in range(rows + 1)]


def candle_flame_material(material, core=9.0):
    """Chân lửa xanh và trong, bụng vàng sáng, ngọn cam. Nhìn gần vẫn ra lửa, không thành cục trắng."""
    t = material.node_tree
    t.nodes.clear()
    z = NB(t)
    out = t.nodes.new("ShaderNodeOutputMaterial")
    body = z.ss(z.m("SUBTRACT", 1.0, z.n("ShaderNodeLayerWeight", {"Blend": .5}).outputs["Facing"]), .0, .70)
    up = z.m("DIVIDE", z.xyz(z.n("ShaderNodeTexCoord").outputs["Object"])[2], CANDLE_FLAME)
    grey = lambda *points: z.ramp(up, [(p, (v, v, v)) for p, v in points])
    color = z.ramp(up, [(0, (.08, .17, 1)), (.10, (.30, .24, .62)), (.22, (1, .33, .07)), (.45, (1, .60, .22)), (.80, (1, .56, .17)), (1, (1, .32, .05))])
    power = z.m("MULTIPLY", z.m("MULTIPLY", grey((0, .03), (.14, .06), (.32, .55), (.52, 1), (.85, .85), (1, .30)), body), core)
    cover = z.m("MULTIPLY", body, grey((0, .18), (.16, .40), (.36, 1), (1, 1)))
    glow = z.n("ShaderNodeEmission", {0: color, 1: power}).outputs[0]
    t.links.new(z.mxs(cover, z.n("ShaderNodeBsdfTransparent").outputs[0], glow), out.inputs[0])


def candle_wax_material(height):
    """Sáp nến: phần sát lửa trong và rực, xuống thấp đục dần."""
    name = f"candle_wax_{height:.2f}"
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    z = NB(t)
    out = t.nodes.new("ShaderNodeOutputMaterial")
    below = z.m("SUBTRACT", height, z.xyz(z.n("ShaderNodeTexCoord").outputs["Object"])[2])
    lit = z.m("EXPONENT", z.m("DIVIDE", below, -.030))
    grain = z.noi(z.n("ShaderNodeTexCoord").outputs["Object"], 60.0, 3.0).outputs[0]
    wax = z.n("ShaderNodeBsdfPrincipled", {"Base Color": z.mix(grain, (.50, .36, .20), (.62, .47, .28)), "Roughness": .42}).outputs[0]
    glow = z.n("ShaderNodeEmission", {0: z.mix(lit, (.80, .17, .03), (1, .55, .22)), 1: z.m("MULTIPLY_ADD", lit, .95, .012)}).outputs[0]
    both = t.nodes.new("ShaderNodeAddShader")
    t.links.new(wax, both.inputs[0])
    t.links.new(glow, both.inputs[1])
    t.links.new(both.outputs[0], out.inputs[0])
    return m


def sun_track(scene, camera, direction, frames):
    """Vị trí mặt trời trong khung theo từng khung (tỉ lệ 0..1, gốc trên trái), None khi ở sau máy. Dùng cho tia nắng ở hậu kỳ."""
    aspect = scene.render.resolution_x / scene.render.resolution_y
    track = []
    for f in frames:
        scene.frame_set(f)
        m = camera.matrix_world.to_3x3()
        v = m.inverted() @ direction
        if v.z > -.3:
            track.append(None)
            continue
        k = camera.data.lens / camera.data.sensor_width
        track.append([round(.5 + k * v.x / -v.z, 4), round(.5 - k * v.y / -v.z * aspect, 4)])
    return track
