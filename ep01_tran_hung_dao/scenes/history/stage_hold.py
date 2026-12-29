"""Trong khoang tàu giặc: cọc đội bật ván đáy, nước phụt lên. Nạp cùng stage_battle.py, chung không gian tên.

Tọa độ theo con tàu: x sang mạn phải, y về mũi, z lên; giữa đáy khoang là gốc. Tàu lao tới còn cọc đứng yên,
nên nhìn từ trong khoang thì cọc trồi lên rồi bị kéo về phía máy (về lái).
Tưởng tượng: hình khoang, chỗ thủng và người trong khoang không có trong sử; sử chỉ ghi thuyền giặc vướng cọc, nghiêng đắm (docs/04)."""

HIT = 14  # khung cọc chạm đáy
STAKE_X = -.10
SECTION = np.array([(0, 0), (.62, .03), (1.22, .15), (1.76, .41), (2.18, .82), (2.46, 1.34), (2.60, 1.90), (2.64, 2.50)])  # nửa mặt cắt đáy khoang: (ngang, cao)
STRAKE = .27  # bề rộng một tấm ván
HATCH = (1.30, 2.66)  # miệng hầm trên sàn boong, ngay sau chỗ cọc đâm: cọc và nước đều ngược sáng
BULKHEAD = 2.95  # vách ngăn kín nước phía mũi: xác tàu Takashima chia khoang bằng vách như thế (docs/04, mục 23)


def _on_hull(s):
    """Điểm (x, z) trên mặt trong của vỏ tàu, cách sống đáy một quãng s đo dọc theo ván; s âm là mạn trái."""
    length = np.r_[0, np.cumsum(np.hypot(*np.diff(SECTION, axis=0).T))]
    return math.copysign(float(np.interp(abs(s), length, SECTION[:, 0])), s), float(np.interp(abs(s), length, SECTION[:, 1]))


def _plank(name, strake, y0, y1, material, broken_at=0, thick=.055, seed=0):
    """Một tấm ván theo bậc cong của vỏ. broken_at = 1: đầu y1 gãy tua tủa; -1: đầu y0 gãy. Gốc vật nằm ở đầu lành để xoay bật lên."""
    rg = np.random.default_rng(seed + 100)
    (xa, za), (xb, zb) = _on_hull(strake * STRAKE + .006), _on_hull((strake + 1) * STRAKE - .006)
    across = np.array([xb - xa, zb - za])
    down = np.array([across[1], -across[0]]) / np.hypot(*across) * thick
    columns = 13
    pivot = np.array([(xa + xb) / 2, y1 if broken_at < 0 else y0, (za + zb) / 2])
    rows = np.linspace(y0, y1, 9)
    ragged = np.convolve(rg.uniform(-.10, .24, columns + 2), [.25, .5, .25], "valid") + rg.uniform(-.05, .07, columns) if broken_at else np.zeros(columns)
    V = []
    for i, y in enumerate(rows):
        at_break = (i == len(rows) - 1 and broken_at > 0) or (i == 0 and broken_at < 0)
        for j in range(columns):
            u = j / (columns - 1)
            top = np.array([xa, za]) + across * u
            yy = y + (ragged[j] * broken_at if at_break else 0)
            thin = down * (.35 + .5 * rg.random()) if at_break else down
            V += [(top[0], yy, top[1]), (top[0] + thin[0], yy, top[1] + thin[1])]
    V = np.array(V) - pivot
    index = lambda i, j, k: (i * columns + j) * 2 + k
    F = []
    for i in range(len(rows) - 1):
        for j in range(columns - 1):
            F += [(index(i, j, 0), index(i, j + 1, 0), index(i + 1, j + 1, 0), index(i + 1, j, 0)), (index(i, j, 1), index(i + 1, j, 1), index(i + 1, j + 1, 1), index(i, j + 1, 1))]
        F += [(index(i, 0, 0), index(i + 1, 0, 0), index(i + 1, 0, 1), index(i, 0, 1)), (index(i, columns - 1, 0), index(i, columns - 1, 1), index(i + 1, columns - 1, 1), index(i + 1, columns - 1, 0))]
    for i in (0, len(rows) - 1):
        F += [(index(i, j, 0), index(i, j, 1), index(i, j + 1, 1), index(i, j + 1, 0)) for j in range(columns - 1)]
    o = mesh(name, V, F, material, smooth=False)
    o.location = pivot
    return o


def _shown(o, first, last):
    """Chỉ hiện từ khung first tới khung last."""
    for f, hidden in ((1, first > 1), (first, False), (last + 1, True)):
        o.hide_render = hidden
        o.keyframe_insert("hide_render", frame=f)


def _hull_inside(wood, dark, broken=(-3, 2), break_y=-.10):
    """Ván đáy và ván mạn, sườn tàu, xà ngang, sàn boong có miệng hầm. Trả về các nửa ván sẽ bật lên: [(vật, phía, độ xa tâm)]."""
    halves = []
    for strake in range(-14, 14):
        if broken[0] <= strake <= broken[1]:
            away = abs(strake + .5) / 3
            at = break_y + .10 * math.sin(strake * 2.4)
            halves += [(_plank(f"hull_plank_aft_{strake}", strake, -1.5, at, wood, 1, seed=strake + 50), "aft", away), (_plank(f"hull_plank_fore_{strake}", strake, at + .02, 1.3, wood, -1, seed=strake + 90), "fore", away)]
            for o, _, _ in halves[-2:]:
                _shown(o, HIT, FRAME_COUNT + 9)
            _shown(_plank(f"hull_plank_whole_{strake}", strake, -1.5, 1.3, wood, seed=strake), 1, HIT - 1)  # trước cú va ván còn lành
            _plank(f"hull_plank_{strake}_stern", strake, -7.5, -1.505, wood, seed=strake)
            _plank(f"hull_plank_{strake}_bow", strake, 1.305, 9., wood, seed=strake)
        else:
            _plank(f"hull_plank_{strake}", strake, -7.5, 9., wood, seed=strake)
    reach = 13.6 * STRAKE
    for y in (-4.6, -3.2, -1.62, 1.42, 3.30, 4.7, 6.2, 7.6):  # sườn tàu
        points = [_on_hull(s) for s in np.linspace(-reach, reach, 25)]
        for (x0, z0), (x1, z1) in zip(points, points[1:]):
            boats.beam((x0 * .975, y, z0 + .07), (x1 * .975, y, z1 + .07), .085, dark, 8, name="rib")
        boats.box((0, y, 2.38), (5.3, .17, .18), dark, bev=.02)
    boats.box((0, -4.5, .10), (.24, 5.6, .16), dark, bev=.02)  # sống lòng, hụt ở chỗ thủng
    boats.box((0, 5.2, .10), (.24, 7.4, .16), dark, bev=.02)
    for i in range(20):  # sàn boong, chừa miệng hầm
        x = -2.7 + 5.4 * (i + .5) / 20
        for y0, y1 in ([(-7.5, HATCH[0]), (HATCH[1], 9.)] if abs(x) < .8 else [(-7.5, 9.)]):
            boats.box((x, (y0 + y1) / 2, 2.50), (5.4 / 20 - .010, y1 - y0, .05), wood)
    _bulkhead(BULKHEAD, wood, dark)
    boats.box((0, -4.5, 1.25), (5.4, .08, 2.7), dark)  # vách sau lưng máy
    return halves


def _bulkhead(y, wood, dark):
    """Vách ngăn khoang: ván ngang đóng đinh sắt vào hai trụ, ôm khít lòng tàu."""
    iron = people.flat_mat("bulkhead_nails", (.030, .024, .020), .55, .6)
    step = .31
    for i in range(9):
        wide = 2 * float(np.interp((i + 1) * step, SECTION[:, 1], SECTION[:, 0]))
        boats.box((0, y + .012 * math.sin(i * 2.1), (i + .5) * step), (wide, .06, step - .008), wood, bev=.006)
        for x in (-1.32, -.62, .62, 1.32):
            for dz in (-.09, .09):
                if abs(x) < wide / 2:
                    boats.beam((x + .03 * math.sin(i * 5 + x), y - .02, (i + .5) * step + dz), (x + .03 * math.sin(i * 5 + x), y - .042, (i + .5) * step + dz), .011, iron, 8, .008)
    for x in (-.98, .98):
        boats.box((x, y - .07, 1.25), (.13, .10, 2.4), dark, bev=.015)


def _burst_open(halves):
    """Ván gãy bật lên quanh cọc. Nửa phía mũi dựng cao, thành hàng răng đen ngược sáng; nửa gần máy thấp cho khỏi che nước."""
    rg = np.random.default_rng(3)
    for o, side, away in halves:
        full = math.radians((6 if side == "aft" else 30) * (1 - .62 * away) + rg.uniform(-2, 4))
        sign, twist, lag = 1 if side == "aft" else -1, rg.uniform(-.12, .12), 1.6 * away
        for f, k in ((1, 0), (HIT - 1, 0), (HIT + lag, .20), (HIT + 2 + lag, .92), (HIT + 4 + lag, 1.12), (HIT + 8 + lag, .97), (HIT + 26, 1.08), (FRAME_COUNT + 4, 1.12)):
            o.rotation_euler = (sign * full * k, 0, sign * full * k * twist)
            o.keyframe_insert("rotation_euler", frame=f)


def _single_stake(name, V, F, U, cut):
    """Một cây cọc rời, vật liệu chung của bãi cọc. cut (0..1 theo đỉnh): mặt gỗ vót, lộ vân vòng năm."""
    three = F[:, 2] == F[:, 3]
    me = bpy.data.meshes.new(name)
    me.from_pydata(V.tolist(), [], [f[:3] if t else f for f, t in zip(F.tolist(), three)])
    uv = np.zeros((len(me.loops), 2), "f4")
    uv[:len(U)] = U
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.ravel())
    me.attributes.new("top", "FLOAT", "POINT").data.foreach_set("value", np.asarray(cut, "f4"))
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    me.materials.append(STAKE_MAT)
    o = bpy.data.objects.new(name, me)
    collection.objects.link(o)
    return o


def _piercing_stake():
    """Cọc gỗ vót nhọn, đi ngược từ dưới lên, nghiêng dần về phía lái."""
    V, F, U = stake_mesh(.145, 3.2, np.random.default_rng(21), True)
    t = np.clip((V[:, 2] - 2.72) / .48, 0, 1)
    V[:, :2] *= (1 - .84 * t ** .9)[:, None]
    V[:, 2] += .05 * t * np.sign(V[:, 0])
    o = _single_stake("piercing_stake", V, F, U, t)
    o.rotation_mode = "XYZ"
    for f, y, top, lean in ((1, .42, -.62, 7), (HIT - 1, .20, -.10, 8), (HIT + 1, .14, .46, 10), (HIT + 3, .08, 1.08, 13), (HIT + 6, .0, 1.32, 15), (HIT + 26, -.18, 1.50, 19), (FRAME_COUNT + 4, -.24, 1.54, 20)):
        a = math.radians(lean)  # chân cọc ở phía mũi, đầu ngả về lái
        o.rotation_euler = (a, 0, .04)
        o.location = (STAKE_X, y + 3.2 * math.sin(a), top - 3.2 * math.cos(a))
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_euler", frame=f)
    return o


def _thrown(name, start, velocity, birth, size, instance, material, stretch=.0, floor=-.05, spin=None):
    """Nhiều mảnh nhỏ bay theo quỹ đạo rơi tự do, tính bằng nút hình học: mỗi đỉnh lưới là một mảnh.

    stretch: kéo dài theo hướng bay (giọt nước); spin: xoay tròn khi bay (dăm gỗ)."""
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(start))
    me.vertices.foreach_set("co", np.asarray(start, "f4").ravel())
    for key, kind, values in (("v0", "FLOAT_VECTOR", velocity), ("t0", "FLOAT", np.asarray(birth) / 24), ("size", "FLOAT", size), ("spin", "FLOAT_VECTOR", spin if spin is not None else np.zeros((len(start), 3)))):
        me.attributes.new(key, kind, "POINT").data.foreach_set("vector" if kind == "FLOAT_VECTOR" else "value", np.asarray(values, "f4").ravel())
    o = bpy.data.objects.new(name, me)
    collection.objects.link(o)
    g = bpy.data.node_groups.new(name, "GeometryNodeTree")
    for way in ("INPUT", "OUTPUT"):
        g.interface.new_socket("Geometry", in_out=way, socket_type="NodeSocketGeometry")
    z, link = NB(g), g.links.new

    def attribute(key, kind):
        q = z.n("GeometryNodeInputNamedAttribute", data_type=kind)
        q.inputs["Name"].default_value = key
        return q.outputs[0]

    clock = z.n("ShaderNodeValue").outputs[0]
    for f in (1, FRAME_COUNT + 4):
        clock.default_value = f / 24
        clock.keyframe_insert("default_value", frame=f)
    core.linear(g)
    age = z.m("MAXIMUM", z.m("SUBTRACT", clock, attribute("t0", "FLOAT")), 0.)
    v0 = attribute("v0", "FLOAT_VECTOR")
    place = z.v("ADD", z.v("ADD", z.n("GeometryNodeInputPosition").outputs[0], z.v("SCALE", v0, k=age)), z.com(0., 0., z.m("MULTIPLY", z.m("MULTIPLY", age, age), -4.9)))
    speed = z.v("ADD", v0, z.com(0., 0., z.m("MULTIPLY", age, -9.8)))
    alive = z.m("MULTIPLY", z.m("GREATER_THAN", age, .0), z.m("GREATER_THAN", z.xyz(place)[2], floor))
    scale = z.m("MULTIPLY", attribute("size", "FLOAT"), alive)
    moved = z.n("GeometryNodeSetPosition")
    link(z.n("NodeGroupInput").outputs[0], moved.inputs[0])
    link(place, moved.inputs["Position"])
    put = z.n("GeometryNodeInstanceOnPoints")
    link(moved.outputs[0], put.inputs["Points"])
    source = z.n("GeometryNodeObjectInfo")
    source.inputs[0].default_value = instance
    link(source.outputs["Geometry"], put.inputs["Instance"])
    if spin is not None:
        turned = z.n("FunctionNodeEulerToRotation")
        link(z.v("SCALE", attribute("spin", "FLOAT_VECTOR"), k=z.m("ADD", age, .3)), turned.inputs[0])
        link(turned.outputs[0], put.inputs["Rotation"])
        link(z.com(scale, scale, scale), put.inputs["Scale"])
    else:
        aligned = z.n("FunctionNodeAlignRotationToVector", axis="Z")
        link(speed, aligned.inputs["Vector"])
        link(aligned.outputs[0], put.inputs["Rotation"])
        link(z.com(scale, scale, z.m("MULTIPLY", scale, z.m("MULTIPLY_ADD", z.v("LENGTH", speed), stretch, 1.))), put.inputs["Scale"])
    dressed = z.n("GeometryNodeSetMaterial")
    link(put.outputs[0], dressed.inputs[0])
    dressed.inputs["Material"].default_value = material
    link(dressed.outputs[0], z.n("NodeGroupOutput").inputs[0])
    q = o.modifiers.new("thrown", "NODES")
    q.node_group = g
    return o


def _unit(name, kind):
    """Vật mẫu cỡ 1 để nhân bản, giấu khỏi hình."""
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    if kind == "drop":
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
    else:  # dăm gỗ: que dẹt nhọn hai đầu
        for v in ((-.12, -1, -.04), (.10, -.9, .05), (.16, .1, .06), (.02, 1.1, 0), (-.15, .2, -.05)):
            bm.verts.new(v)
        bmesh.ops.convex_hull(bm, input=bm.verts)
    bm.to_mesh(me)
    bm.free()
    if kind == "drop":
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    o = bpy.data.objects.new(name, me)
    collection.objects.link(o)
    o.hide_render = o.hide_viewport = True
    return o


def _water_in():
    """Nước phụt quanh thân cọc: tia mạnh lúc vỡ, rồi trào đều; bụi nước mịn bay lơ lửng."""
    rg = np.random.default_rng(12)
    m, z, out = new_material("hold_spray")  # giọt nước ngược sáng thì trắng lên
    through = z.n("ShaderNodeBsdfTranslucent", {0: (.90, .95, .95)}).outputs[0]
    skin = z.n("ShaderNodeBsdfPrincipled", {"Base Color": (.72, .78, .77), "Roughness": .12, "IOR": 1.33}).outputs[0]
    z.t.links.new(z.mxs(.45, through, skin), out)
    WRAPPED.add("hold_spray")
    drop = _unit("unit_drop", "drop")

    def ring(n, spread):
        a = rg.uniform(0, math.tau, n)
        r = rg.uniform(.13, spread, n)
        return np.stack([STAKE_X + r * np.cos(a), .04 + r * np.sin(a) * .8, np.full(n, .02)], 1), a

    def jet(name, n, spread, birth, height, wide, size, material, stretch):
        p, a = ring(n, spread)
        up, out_ = rg.gamma(5., height / 5, n).clip(.5, 2.1 * height), rg.gamma(2., wide / 2, n)
        _thrown(name, p, np.stack([out_ * np.cos(a), out_ * np.sin(a) - .6, up], 1), birth, size, drop, material, stretch=stretch)

    jet("spray_burst", n := 14000, .34, HIT + rg.gamma(1.6, 1.7, n), 4.1, 1.1, .0016 + .0080 * rg.random(n) ** 5, m, .20)
    jet("spray_stream", n := 70000, .40, HIT + 2 + rg.uniform(0, FRAME_COUNT - HIT, n), 3.5, .85, .0015 + .0065 * rg.random(n) ** 5, m, .20)
    mist, z, out = new_material("hold_mist")
    fine = z.mxs(.5, z.n("ShaderNodeBsdfTranslucent", {0: (.92, .96, .96)}).outputs[0], z.n("ShaderNodeBsdfDiffuse", {0: (.86, .90, .90)}).outputs[0])
    z.t.links.new(z.mxs(.62, z.n("ShaderNodeBsdfTransparent").outputs[0], fine), out)
    WRAPPED.add("hold_mist")
    jet("spray_mist", n := 90000, .46, HIT + rg.gamma(1.4, 11., n), 3.9, 1.5, rg.uniform(.0007, .0019, n), mist, .35)
    # mặt nước lan trên đáy khoang
    m, z, out = new_material("hold_water")
    where = z.n("ShaderNodeNewGeometry").outputs["Position"]
    near = z.ss(z.v("LENGTH", z.v("MULTIPLY", z.v("SUBTRACT", where, (STAKE_X, 0., 0.)), (1., 1., 0.))), 1.7, .30)
    web = z.m("ABSOLUTE", z.m("SUBTRACT", z.noi(where, 6.5, 6., .62, 1.1).outputs[0], .5))  # vệt bọt mảnh như tơ, dày quanh lỗ thủng, thưa dần ra xa
    foam = z.m("MULTIPLY", z.ss(web, z.m("MULTIPLY_ADD", near, .050, .006), .0), z.m("MULTIPLY_ADD", near, .60, .15))
    ripple = z.n("ShaderNodeBump", {"Strength": .8, "Distance": .02, "Height": z.noi(where, 26., 4., .6, .3).outputs[0]}).outputs[0]
    water_skin = z.n("ShaderNodeBsdfPrincipled", {"Base Color": (.016, .017, .014), "Roughness": .07, "IOR": 1.33, "Normal": ripple}).outputs[0]
    white = z.mxs(.4, z.n("ShaderNodeBsdfTranslucent", {0: (.55, .58, .57)}).outputs[0], z.n("ShaderNodeBsdfDiffuse", {0: (.50, .53, .52)}).outputs[0])
    z.t.links.new(z.mxs(foam, water_skin, white), out)
    WRAPPED.add("hold_water")
    xs, ys = np.linspace(-2.2, 2.2, 221), np.linspace(-4.4, 3.0, 371)
    X, Y = np.meshgrid(xs, ys)
    pool = mesh("hold_pool", np.stack([X, Y, np.zeros_like(X)], -1).reshape(-1, 3), grid_faces(len(ys), len(xs)), m)
    g = bpy.data.node_groups.new("hold_pool", "GeometryNodeTree")
    for way in ("INPUT", "OUTPUT"):
        g.interface.new_socket("Geometry", in_out=way, socket_type="NodeSocketGeometry")
    z, link = NB(g), g.links.new

    def track(keys):
        q = z.n("ShaderNodeValue").outputs[0]
        for f, value in keys:
            q.default_value = value
            q.keyframe_insert("default_value", frame=f)
        return q

    clock = track(((1, 0.), (FRAME_COUNT + 4, FRAME_COUNT / 24)))
    front = track(((1, 0.), (HIT, .0), (HIT + 6, .75), (HIT + 20, 2.4), (FRAME_COUNT + 4, 4.4)))
    level = track(((1, -.10), (HIT, -.10), (HIT + 5, .015), (FRAME_COUNT + 4, .13)))
    swell = track(((1, 0.), (HIT, 0.), (HIT + 3, .50), (HIT + 8, .27), (HIT + 22, .20), (FRAME_COUNT + 4, .18)))
    position = z.n("GeometryNodeInputPosition").outputs[0]
    flat = z.v("LENGTH", z.v("MULTIPLY", position, (1., .85, 0.)))
    moving = z.v("ADD", position, z.com(0., 0., z.m("MULTIPLY", clock, 2.4)))
    rough_water = z.noi(moving, 4.2, 2.5, .48, .25).outputs[0]
    fine = z.noi(moving, 17., 3., .55).outputs[0]
    hump = z.m("MULTIPLY", swell, z.m("MULTIPLY", z.m("EXPONENT", z.m("MULTIPLY", z.m("MULTIPLY", flat, flat), -7.5)), z.m("MULTIPLY_ADD", rough_water, 2.4, -.35)))
    chop = z.m("MULTIPLY", z.m("ADD", z.m("SUBTRACT", rough_water, .5), z.m("MULTIPLY", z.m("SUBTRACT", fine, .5), .35)), z.ss(flat, 3.4, .3, .030, .15))
    hidden = z.ss(flat, z.m("SUBTRACT", front, .25), front, 0., -.30)
    raised = z.n("GeometryNodeSetPosition")
    link(z.n("NodeGroupInput").outputs[0], raised.inputs[0])
    link(z.com(0., 0., z.m("ADD", z.m("ADD", level, hump), z.m("ADD", chop, hidden))), raised.inputs["Offset"])
    smooth = z.n("GeometryNodeSetShadeSmooth")
    link(raised.outputs[0], smooth.inputs[0])
    link(smooth.outputs[0], z.n("NodeGroupOutput").inputs[0])
    pool.modifiers.new("pool", "NODES").node_group = g


def _splinters(wood):
    rg = np.random.default_rng(31)
    n = 150
    a = rg.uniform(0, math.tau, n)
    start = np.stack([.05 + .30 * rg.random(n) * np.cos(a), .02 + .30 * rg.random(n) * np.sin(a), np.full(n, .04)], 1)
    out_ = rg.gamma(2.2, .85, n)
    velocity = np.stack([out_ * np.cos(a), out_ * np.sin(a) - 1.1, rg.gamma(4., 1.05, n).clip(1., 8.)], 1)
    _thrown("splinters", start, velocity, HIT + rg.gamma(1.2, 1.0, n), .012 + .10 * rg.random(n) ** 2.6, _unit("unit_splinter", "splinter"), wood, spin=rg.normal(0, 9, (n, 3)))
    n = 900  # bụi khô rơi từ xà boong khi tàu khựng
    start = np.stack([rg.uniform(-2.2, 2.2, n), rg.choice([-1.75, 1.85, 3.25, 4.7], n) + rg.normal(0, .10, n), np.full(n, 2.24)], 1)
    _thrown("deck_dust", start, np.stack([rg.normal(0, .12, n), rg.normal(-.3, .15, n), rg.uniform(-.4, .1, n)], 1), HIT + rg.gamma(1.5, 2.6, n), rg.uniform(.0012, .0032, n), _unit("unit_dust", "drop"), people.flat_mat("deck_dust", (.42, .34, .24), .9))


def _daylight_and_lantern():
    """Ánh trời lạnh rọi thẳng xuống từ miệng hầm sau lưng cọc: cọc thành bóng đen có viền, bụi nước trắng lên. Bên trái một ngọn đèn ấm lắc mạnh khi tàu khựng."""
    middle = sum(HATCH) / 2
    sky = firelight((0, middle, 2.46), (-.05, .55, .3), 240, 1.35, (.84, .93, 1.), flicker=0)
    sky.visible_camera = False
    m, z, out = new_material("hatch_sky")
    z.t.links.new(z.n("ShaderNodeEmission", {0: (.84, .92, 1.), 1: 5.}).outputs[0], out)
    WRAPPED.add("hatch_sky")
    mesh("hatch_sky", [(-.8, HATCH[0], 2.62), (.8, HATCH[0], 2.62), (.8, HATCH[1], 2.62), (-.8, HATCH[1], 2.62)], [(0, 1, 2, 3)], m)
    m, z, out = new_material("hatch_beam")  # vệt sáng đứng từ miệng hầm xuống, đậm ở trên
    u = z.xyz(z.n("ShaderNodeUVMap").outputs[0])
    dust = z.ss(z.noi(z.v("MULTIPLY", z.n("ShaderNodeNewGeometry").outputs["Position"], (1., 1., .35)), 2.2, 4., .55).outputs[0], .30, .70, .55, 1.25)
    soft = z.m("MULTIPLY", z.m("MULTIPLY", z.ss(z.m("ABSOLUTE", z.m("MULTIPLY_ADD", u[0], 2., -1.)), 1., .1), z.m("MULTIPLY_ADD", z.m("POWER", u[1], 1.3), .85, .15)), dust)
    add = z.n("ShaderNodeAddShader")
    z.t.links.new(z.n("ShaderNodeBsdfTransparent").outputs[0], add.inputs[0])
    z.t.links.new(z.n("ShaderNodeEmission", {0: (.80, .90, 1.), 1: z.m("MULTIPLY", soft, .075)}).outputs[0], add.inputs[1])
    z.t.links.new(add.outputs[0], out)
    WRAPPED.add("hatch_beam")
    for i in range(7):
        y, w = HATCH[0] + .12 + .21 * i, .78 - .03 * abs(i - 3)
        mesh("hatch_beam", [(-w * 1.2, y - .9, .05), (w * 1.2, y - .9, .05), (w, y, 2.45), (-w, y, 2.45)], [(0, 1, 2, 3)], m, np.array([(0, 0), (1, 0), (1, 1), (0, 1)])).visible_shadow = False
    bounce = firelight((1.5, -4.1, 2.0), (.4, 1.2, .8), 13, 1.8, (.80, .88, 1.), flicker=0)  # ánh trời hắt lại từ vách: khoang tối mà vẫn thấy hình
    bounce.visible_camera = False
    under = firelight((STAKE_X, .15, -.75), (STAKE_X, 0, 1), 0, .9, (.80, .94, .88), flicker=0)  # nước ngoài vỏ hắt sáng lục qua lỗ thủng
    under.visible_camera = False
    for f, e in ((1, 0), (HIT, 0), (HIT + 3, 20), (HIT + 14, 12), (FRAME_COUNT + 4, 9)):
        under.data.energy = e
        under.data.keyframe_insert("energy", frame=f)
    hook = bpy.data.objects.new("lantern", None)
    collection.objects.link(hook)
    hook.location = (-1.16, .10, 2.29)
    iron = people.flat_mat("lantern_iron", (.05, .045, .04), .5, .8)
    parts = [boats.beam((0, 0, .1), (0, 0, -.42), .006, iron, 6), people.lathe("lantern_cap", [(0, -.40), (.05, -.43), (.115, -.50), (.11, -.51), (0, -.50)], iron, 16), people.lathe("lantern_base", [(0, -.74), (.10, -.74), (.105, -.70), (0, -.70)], iron, 16)]
    parts += [boats.beam((.095 * math.cos(a), .095 * math.sin(a), -.50), (.095 * math.cos(a), .095 * math.sin(a), -.71), .006, iron, 5) for a in np.linspace(0, math.tau, 6, endpoint=False)]
    flame = people.lathe("lantern_flame", natural_look.candle_flame_profile(), people.flat_mat("cflame", (1., .5, .13), emit=1), 24)
    flame.location, flame.scale, flame.visible_shadow = (0, 0, -.695), (1.5, 1.5, 1.5), False
    lamp = core.light("POINT", (0, 0, -.64), 85, (1., .56, .24), .03)
    core.flicker(lamp, 85, .10, 1, FRAME_COUNT + 4, 3, 5)
    for part in (*parts, flame, lamp):
        part.parent = hook
    for f in range(1, FRAME_COUNT + 5):
        t = (f - HIT) / 24
        swing = .05 * math.sin(f / 9) + (.95 * math.exp(-t / 1.5) * math.sin(t * 4.9) if t > 0 else 0)
        hook.rotation_euler = (swing, .35 * swing * math.cos(f / 7), 0)
        hook.keyframe_insert("rotation_euler", frame=f)


def _jar(place, size, rg, glaze):
    """Vò sành men nâu, miệng bịt: thứ tàu Nguyên chở rất nhiều (vò vớt được ở Takashima)."""
    k = 1 + rg.normal() * .05
    profile = [(0, .0), (.105, .0), (.125, .03), (.185, .20), (.215, .36), (.205, .47), (.150, .56), (.098, .600), (.094, .625), (.118, .640), (.112, .660), (.0, .668)]
    o = people.lathe("jar", [(r * size * k, z * size) for r, z in profile], glaze, 28)
    o.location, o.rotation_euler = place, (rg.normal() * .05, rg.normal() * .05, rg.uniform(0, 6))
    q = o.modifiers.new("round", "SUBSURF")
    q.levels = q.render_levels = 1
    return o


def _men_and_cargo(dark):
    """Một người đứng nép mạn phải, chỉ là bóng đen: trước cú va đứng yên, tàu khựng thì chúi về phía mũi. Vò sành xếp dọc mạn, một cái thang dưới miệng hầm."""
    for pose, first, last in (("stand", 1, HIT + 2), ("fall", HIT + 3, FRAME_COUNT + 9)):
        with core.into("hold_crew"):
            proto = people.bake(people.person(f"hold_{pose}", skin="middleage_asian_male", outfit="yuan", col=(.050, .036, .025), headgear="wrap", detail=False, pose_name=pose, seed=4), decimate=.4)
        o = bpy.data.objects.new("sailor", proto.data)
        collection.objects.link(o)
        o.rotation_mode = "XYZ"
        _shown(o, first, last)
        for f, tip in ((1, 0), (HIT, 0), (HIT + 4, 13), (HIT + 9, 22), (HIT + 15, 38), (HIT + 21, 60), (HIT + 27, 82), (HIT + 32, 85), (FRAME_COUNT + 4, 85)):  # mất đà là đổ luôn, nhanh dần: không lúc nào khựng
            k = min(tip / 19, 1)
            o.location = (1.36 - .10 * k, .30 + .30 * k, _on_hull(1.32)[1] + .02 + .10 * math.sin(math.radians(tip)))
            o.rotation_euler = (math.radians(tip), 0, math.pi - .50 + .25 * k)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
    glaze = people.flat_mat("hold_glaze", (.050, .028, .014), .28)
    rg = np.random.default_rng(8)
    for side in (-1, 1):
        for i, y in enumerate(np.arange(.72, 2.8, .47)):  # hàng vò dựa vào mạn, một thanh gỗ chặn ngang
            x = side * (1.86 + rg.normal() * .02)
            _jar((x, y + rg.normal() * .02, _on_hull(x)[1] - .02), 1.12 if (i + (side > 0)) % 3 else .92, rg, glaze)
        boats.beam((side * 1.60, .45, .66), (side * 1.60, 2.95, .66), .035, dark, 8)
        for x, size in ((side * 1.42, 1.05), (side * 1.02, .84)):  # dãy vò dựa vách ngăn
            _jar((x, 2.62, _on_hull(x)[1] - .01), size, rg, glaze)
    foot, top = HATCH[1] - .15, HATCH[1] - .75
    for x in (-.24, .24):
        boats.beam((x + .28, foot, .1), (x + .28, top, 2.6), .032, dark, 8)
    for i in range(7):
        k = (i + .6) / 7.4
        y, z = foot + (top - foot) * k, .1 + 2.5 * k
        boats.beam((.04, y, z), (.52, y, z), .020, dark, 6)


@scene("ship_hold", look="overcast", frames=64, hour=9.7, water=-.35, light=dict(gain=.0, sun=.0, ambient=.0, exposure=.55))  # khoang kín: không có trời, chỉ có miệng hầm và ngọn đèn
def _():
    set_camera([(1, (-.46, -3.55, .84), (.06, 1.4, .98), 26, 3.5), (FRAME_COUNT, (-.38, -3.10, .82), (.06, 1.4, 1.00), 26, 3.1)], hh=.9, shake=[(HIT, 1.9)], fst=5.6)
    wood = core.pbr("hold_planks", "weathered_brown_planks", .55, (.46, .34, .25), rough=.42)
    dark = core.pbr("hold_ribs", "dark_wooden_planks", .9, (.62, .46, .34), rough=.6)
    halves = _hull_inside(wood, dark)
    _burst_open(halves)
    _piercing_stake()
    _splinters(wood)
    _water_in()
    _men_and_cargo(dark)
    _daylight_and_lantern()
