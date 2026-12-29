"""Đồ trên giường gỗ: gối nhồi bông có chỗ lún, chiếu cói thấy từng sợi. Dùng cho các khung quay sát mặt người nằm."""
import math

import bpy
import numpy as np
from mathutils import Vector, noise

from shadernodes import Shader

STEM = .0036  # bề rộng một sợi cói (m)
WARP = .013   # khoảng cách hai sợi đay
CHECK = .062  # cạnh một ô đan, nhìn xa vẫn ra chiếu chứ không ra ván
BINDING = .034  # bề rộng nẹp vải quanh chiếu


def _grid_object(name, points, material, collection):
    """points: mảng (hàng, cột, 3) -> lưới mặt tứ giác, tô bóng mượt."""
    rows, columns = points.shape[:2]
    i = np.arange((rows - 1) * columns).reshape(rows - 1, columns)[:, :-1].ravel()
    me = bpy.data.meshes.new(name)
    me.from_pydata(points.reshape(-1, 3).tolist(), [], np.stack([i, i + 1, i + columns + 1, i + columns], 1).tolist())
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    me.materials.append(material)
    me.update()
    o = bpy.data.objects.new(name, me)
    (collection or bpy.context.scene.collection).objects.link(o)
    return o


def bolster(name, center, half_length, radius, material, trim=None, dents=(), seed=1, collection=None):
    """Gối dài nằm dọc trục x, hai đầu là nắp tròn phẳng viền dây. dents: [(x, bề rộng, độ lún)] là chỗ đầu hay lưng tựa vào."""
    rim = .955  # từ đây ra ngoài là nắp gối

    def surface(s, t):
        x, y, z = s * half_length, math.cos(t), math.sin(t)
        lump = noise.noise(Vector((x * 7, y * .9, z * .9 + seed * 7.3))) * .035 + noise.noise(Vector((x * 21, y * 2.4, z * 2.4 + seed * 3.1))) * .014
        pull = .016 * math.exp(-(rim - abs(s)) / .10) * math.cos(23 * t + 3 * noise.noise(Vector((t, s, seed)))) if abs(s) < rim else 0  # vải bị dây viền kéo căng
        r = radius * (1 - abs(s) ** 40) ** .5 * (1 + lump + pull)
        top = min(1., max(0., (z + .25) / .8))
        lift = 0.
        for at, width, depth in dents:
            d = abs(x - at) / width
            lift += depth * top * (.45 * math.exp(-((d - 1.75) / .55) ** 2) - math.exp(-d * d))
            spread = math.hypot(x - at, y * radius)
            fold = math.sin(8 * math.atan2(y * radius, x - at) + 5 * noise.noise(Vector((x * 9, y, seed * 1.7))))
            lift += fold * top * .16 * depth * math.exp(-((spread / width - 1.35) / .6) ** 2)
        low = -.80 * radius  # bụng gối bẹt xuống theo sức nặng
        height = r * z + lift
        height = low + radius * .10 * math.log1p(math.exp((height - low) / (radius * .10)))
        return Vector((center[0] + x, center[1] + r * y * 1.07, center[2] + height))

    ends = np.unique(np.r_[np.sin(np.linspace(-1, 1, 201) * math.pi / 2), -rim, rim])  # dày điểm ở hai đầu
    around = np.linspace(-1.5 * math.pi, .5 * math.pi, 121) + math.pi  # đường nối nằm dưới bụng gối
    pillow = _grid_object(name, np.array([[surface(s, t) for t in around] for s in ends]), material, collection)
    if trim:
        pillow.data.materials.append(trim)
        cap = np.repeat(np.abs(ends[:-1] + ends[1:]) / 2 > rim, len(around) - 1)
        pillow.data.polygons.foreach_set("material_index", cap.astype("i4"))
        for side in (-rim, rim):
            _cord(f"{name}_cord", [surface(side, t) for t in around[:-1]], .0055, trim, collection)
    return pillow


def _cord(name, loop, thickness, material, collection):
    """Dây viền tròn chạy theo một vòng kín."""
    loop = np.array(loop)
    along = np.roll(loop, -1, 0) - np.roll(loop, 1, 0)
    along /= np.linalg.norm(along, axis=1)[:, None]
    out = loop - loop.mean(0)
    out -= (out * along).sum(1)[:, None] * along
    out /= np.linalg.norm(out, axis=1)[:, None]
    side = np.cross(along, out)
    turn = np.linspace(0, 2 * math.pi, 9)[None, :, None]
    tube = loop[:, None] + thickness * (np.cos(turn) * out[:, None] + np.sin(turn) * side[:, None])
    return _grid_object(name, np.concatenate([tube, tube[:1]]), material, collection)


def sedge_material(width, length):
    """Sợi cói nằm ngang giường, sợi đay chạy dọc giữ chúng lại; đan thành ô, nẹp vải sẫm quanh mép, chỗ nằm lâu thì sẫm."""
    done = bpy.data.materials.get("sedge_mat")
    if done:
        return done
    z = Shader.new("sedge_mat")
    place = z.node("TexCoord").outputs["Object"]
    x, y, _ = z.node("SeparateXYZ", {0: place}).outputs
    stem = z.math("DIVIDE", y, STEM)
    number = z.math("FLOOR", stem)
    roundness = z.math("ABSOLUTE", z.math("SINE", z.math("MULTIPLY", stem, math.pi)))
    over_under = z.math("COSINE", z.math("ADD", z.math("MULTIPLY", x, math.pi / WARP), z.math("MULTIPLY", number, math.pi)))
    height = z.math("MULTIPLY", roundness, z.remap(over_under, -1, 1, .45, 1))
    own_shade = z.node("TexWhiteNoise", {"W": number}, noise_dimensions="1D").outputs[0]
    color = z.mix(own_shade, (.37, .275, .135, 1), (.45, .345, .180, 1))
    check = z.math("MULTIPLY", *(z.math("SINE", z.math("MULTIPLY", axis, math.pi / CHECK)) for axis in (x, y)))
    color = z.mix(z.remap(check, -.10, .10, 0, .42), color, (.235, .165, .075, 1))
    color = z.mix(z.remap(z.noise(2.6, 4, place), .42, .68, 0, .45), color, (.30, .20, .09, 1))
    color = z.mix(z.remap(height, 0, .4, .65, 0), color, (.07, .045, .02, 1))
    from_edge = z.math("MINIMUM", *(z.math("SUBTRACT", side / 2, z.math("ABSOLUTE", axis)) for side, axis in ((width, x), (length, y))))
    color = z.mix(z.math("LESS_THAN", from_edge, BINDING), color, (.075, .022, .018, 1))
    z.wire(z.bsdf.inputs["Base Color"], color)
    z.wire(z.bsdf.inputs["Roughness"], .55)
    bump = z.node("Bump", {"Strength": .7, "Distance": .0014, "Height": height})
    z.wire(z.bsdf.inputs["Normal"], bump.outputs[0])
    return z.material


def sedge_mat(width, length, height, seed=1, collection=None):
    """Chiếu trải trên nệm: hơi gợn, bốn mép cong nhẹ lên."""
    xs, ys = np.linspace(-width / 2, width / 2, 61), np.linspace(-length / 2, length / 2, 101)
    points = np.empty((len(ys), len(xs), 3))
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            to_edge = min(width / 2 - abs(x), length / 2 - abs(y))
            wave = .0022 * (1 + noise.noise(Vector((x * 2.6, y * 2.1, seed))))
            points[j, i] = x, y, height + wave + .006 * math.exp(-to_edge / .035)
    return _grid_object("sedge_mat", points, sedge_material(width, length), collection)


FLOWER = .105  # cạnh một ô hoa trên chăn gấm (m)


def brocade_material(ground, figured=1.):
    """Gấm chìm: hoa sáu cánh nhỏ, cùng tông với nền, chỉ lộ ra khi sợi bắt sáng. figured: hoa nổi đến đâu; vải mộc thì gần 0."""
    done = bpy.data.materials.get("brocade")
    if done:
        return done
    z = Shader.new("brocade")
    x, y, _ = z.node("SeparateXYZ", {0: z.node("TexCoord").outputs["UV"]}).outputs
    row = z.math("DIVIDE", y, FLOWER)
    shift = z.math("MULTIPLY", z.math("FLOORED_MODULO", z.math("FLOOR", row), 2), .5)  # hàng so le
    u = z.math("SUBTRACT", z.math("FRACT", z.math("ADD", z.math("DIVIDE", x, FLOWER), shift)), .5)
    v = z.math("SUBTRACT", z.math("FRACT", row), .5)

    def distance(a, b):
        return z.math("SQRT", z.math("ADD", z.math("MULTIPLY", a, a), z.math("MULTIPLY", b, b)))

    out = distance(u, v)
    petals = z.math("MULTIPLY", z.math("COSINE", z.math("MULTIPLY", z.math("ARCTAN2", v, u), 6)), .065)
    flower = z.remap(z.math("SUBTRACT", out, petals), .27, .24)
    heart = z.remap(z.math("ABSOLUTE", z.math("SUBTRACT", out, .10)), .012, .028)
    bud = z.remap(distance(z.math("SUBTRACT", z.math("ABSOLUTE", u), .5), v), .085, .060)
    pattern = z.math("MULTIPLY", z.math("MAXIMUM", z.math("MULTIPLY", flower, heart), bud), figured)
    thread = z.remap(z.noise(300, 3, z.node("TexCoord").outputs["UV"]), .35, .65, .82, 1.12)
    warm = min(1., sum(ground) / .37)  # nền tối thì hoa cũng phải chìm theo
    figure = tuple(min(1, 1.5 * c + warm * g) for c, g in zip(ground, (.030, .018, .006)))
    color = z.node("Mix", {0: 1.0, 6: z.mix(pattern, (*ground, 1), (*figure, 1)), 7: z.node("CombineColor", {0: thread, 1: thread, 2: thread}).outputs[0]},
                   data_type="RGBA", blend_type="MULTIPLY").outputs[2]
    z.put("Base Color", color)
    z.put("Roughness", z.remap(pattern, 0, 1, .82, .56))
    z.put("Sheen Weight", .18)
    creases = z.math("ADD", z.math("MULTIPLY", z.noise(9, 5, z.node("TexCoord").outputs["UV"]), .010), z.math("MULTIPLY", pattern, .0006))
    z.put("Normal", z.node("Bump", {"Strength": .8, "Distance": 1.0, "Height": creases}).outputs[0])
    return z.material


def quilt(y0, y1, raised, ground=(.270, .056, .046), figured=1., collection=None, bed=.74, half=.98, top=.525):
    """Chăn phủ lên người, rủ xuống hai bên giường. raised(x, y): thân người đội chăn lên bao nhiêu (m)."""
    across, along = np.linspace(-half, half, 141), np.linspace(y0, y1, 151)
    points = np.empty((len(along), len(across), 3))
    for j, y in enumerate(along):
        for i, x in enumerate(across):
            a, over = x / half, max(0., abs(x) - bed)
            lift = raised(max(-bed, min(bed, x)), y)
            billow = .022 * noise.noise(Vector((a * 6, y * 3.4, 1))) + .007 * noise.noise(Vector((a * 15, y * 7, 4)))
            pleat = .008 * math.sin(a * 26 + 3 * math.sin(y * 3)) * (.4 + lift * 2)
            bend = noise.noise(Vector((a * 2.2, y * 2.2, 9)))
            ridge = 1 - min(1., 2.6 * abs(noise.noise(Vector((a * 4.2 + 1.6 * bend, y * 3.1 - bend, 7)))))
            crease = .015 * ridge ** 4 * (.5 + 1.4 * min(1., lift / .3))
            hem = min(1., over / .05) * .085 + .02 * math.sin(y * 22) * min(1., over / .12)
            points[j, i] = math.copysign(min(abs(x), bed) + hem, x), y, top + lift + billow + pleat + crease - over
    o = _grid_object("quilt", points, brocade_material(ground, figured), collection)
    flat = np.stack(np.meshgrid(across, along), -1).reshape(-1, 2)
    corners = np.empty(len(o.data.loops), "i4")
    o.data.loops.foreach_get("vertex_index", corners)
    o.data.uv_layers.new(name="UVMap").data.foreach_set("uv", flat[corners].astype("f4").ravel())
    thick = o.modifiers.new("thickness", "SOLIDIFY")
    thick.thickness = .02
    return o
