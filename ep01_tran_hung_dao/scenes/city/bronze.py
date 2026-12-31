"""Chất liệu đồng của tượng Trần Hưng Đạo.

Lớp nền: đồng nâu đen, cạnh lồi ngả vàng đất (thuộc tính điểm "loi" do statue_parts.to_mesh ghi).
Lớp vân nhỏ: cỡ hạt và sắc màu theo ảnh chụp gần c17515645 (1 điểm ảnh = 0,7 mm): lớp đất miết tay chồng nhau, cạnh sắc, chân cạnh tối;
vết rỗ; gỉ cam ở mặt dưới nơi mưa không tới, mặt trên bạc màu. Vị trí từng vết là ngẫu nhiên, không chép từ ảnh.
"""
import bpy

from shadernodes import Shader

NAME = "bronze_ml"
SHADOW, BODY, LIGHT, EDGE = (.040, .036, .029, 1), (.075, .065, .047, 1), (.125, .105, .070, 1), (.30, .180, .060, 1)
RUST, DUST, CREVICE = (.31, .122, .030, 1), (.20, .165, .110, 1), (.010, .009, .007, 1)


def _base(z, at):
    """Màu nền theo độ lồi lõm và hai cỡ loang."""
    noise = lambda scale: z.noise(scale, 6, at)
    raised = z.node("Attribute", attribute_name="loi").outputs["Fac"]
    tone = z.math("ADD", z.math("MULTIPLY", raised, .62), z.math("ADD", z.math("MULTIPLY", noise(1.6), .22), z.math("ADD", z.math("MULTIPLY", noise(9), .45), .46)))
    ramp = z.node("ValToRGB", {0: tone})
    e = ramp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = .55, SHADOW, 1.0, LIGHT
    e.new(.80).color = BODY
    return z.mix(z.remap(tone, .86, 1.38), ramp.outputs[0], EDGE), raised


def _smears(z, at, scale, layers):
    """Các lớp đất miết chồng nhau: thoải dần rồi hẫng xuống một cạnh sắc. Trả về chiều cao 0..1 trong mỗi lớp."""
    level = z.node("TexNoise", {"Vector": at, "Scale": scale, "Detail": 3.5, "Roughness": .55, "Distortion": .35}).outputs[0]
    return z.math("FRACT", z.math("MULTIPLY", level, layers))


def _clay(z, at):
    """Vân nhỏ: chiều cao lớp đất miết (0..1), chân cạnh sắc (tối), vết rỗ, hạt mịn."""
    wide, thin = _smears(z, at, 7.5, 6), _smears(z, z.node("VectorMath", {0: at, 1: (3.1, 1.7, .4)}, operation="ADD").outputs[0], 19, 4)
    patchy = z.remap(z.noise(6, 4, at), .42, .58)      # chỗ nhám chỗ nhẵn
    foot = z.math("MAXIMUM", z.math("MULTIPLY", z.remap(wide, .14, .01), z.remap(patchy, 0, 1, .25, 1)), z.math("MULTIPLY", z.remap(thin, .20, .02), patchy))
    blob = z.node("TexNoise", {"Vector": at, "Scale": 74, "Detail": 2.5, "Roughness": .5}).outputs[0]
    pit = z.math("MULTIPLY", z.remap(blob, .655, .71), z.remap(patchy, 0, 1, .45, 1))
    grain = z.node("TexNoise", {"Vector": at, "Scale": 130, "Detail": 4, "Roughness": .62}).outputs[0]
    height = z.math("ADD", z.math("MULTIPLY", wide, .60), z.math("MULTIPLY", z.math("MULTIPLY", thin, patchy), .40))
    return height, foot, pit, grain


def make():
    """Dựng chất liệu; nếu tệp đang mở đã có chất liệu cùng tên thì thay ở mọi chỗ đang dùng."""
    old = bpy.data.materials.get(NAME)
    z = Shader.new(NAME + "_new")
    at = z.node("TexCoord").outputs["Object"]
    color, raised = _base(z, at)
    smear, foot, pit, grain = _clay(z, at)
    up = z.node("SeparateXYZ", {0: z.node("NewGeometry").outputs["Normal"]}).outputs[2]

    patch = z.node("TexNoise", {"Vector": at, "Scale": 9, "Detail": 9, "Roughness": .74}).outputs[0]
    rust = z.math("MULTIPLY", z.remap(patch, .53, .61), z.math("MULTIPLY", z.remap(up, .45, -.35, .12, 1), z.remap(grain, .36, .52, .25, 1)))
    dust = z.math("MULTIPLY", z.remap(up, -.20, .70), z.math("MULTIPLY", z.remap(smear, .25, .80), z.remap(grain, .38, .60, .15, 1)))
    deep = z.node("Math", {0: z.math("MAXIMUM", z.math("MULTIPLY", foot, .55), pit), 1: z.remap(raised, -.15, -.75)}, operation="MAXIMUM", use_clamp=True).outputs[0]
    color = z.mix(z.math("MULTIPLY", rust, .78), color, RUST)
    color = z.mix(z.math("MULTIPLY", dust, .60), color, DUST)
    color = z.mix(z.math("MULTIPLY", deep, .85), color, CREVICE)
    z.put("Base Color", color)
    z.put("Metallic", .35)
    z.put("Roughness", z.math("ADD", z.remap(smear, .2, .9, .74, .48), z.math("MULTIPLY", deep, .25)))

    broad = z.node("Bump", {"Strength": .85, "Distance": .02, "Height": z.noise(22, 8, at)}).outputs[0]
    height = z.math("SUBTRACT", z.math("ADD", smear, z.math("MULTIPLY", grain, .35)), z.math("MULTIPLY", pit, .8))
    z.put("Normal", z.node("Bump", {"Strength": .85, "Distance": .006, "Height": height, "Normal": broad}).outputs[0])

    material = z.material
    if old:
        old.user_remap(material)
        bpy.data.materials.remove(old)
    material.name = NAME
    return material
