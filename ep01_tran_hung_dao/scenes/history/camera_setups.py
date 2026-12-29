"""Góc máy của các cảnh lịch sử. Nạp trong history_shot.py; hàm `path` chỉ được gọi khi cảnh đã dựng xong nhân vật.

Mỗi góc trả lời ba câu: nhìn theo ai, cách họ bao xa, máy đang nằm trên cái gì. Người, thuyền, nước của cảnh giữ nguyên.
Hai ống kính cho cả phần lịch sử: 26 mm (người trong bối cảnh) và 41 mm (mặt, tay, vật)."""
from dataclasses import dataclass, field

WIDE, CLOSE = 26, 41


@dataclass
class Setup:
    path: object  # () -> [(khung, vị trí, điểm nhìn, ống kính, khoảng nét)] hoặc () -> hàm theo khung
    handheld: float = .7
    fstop: float = 5.6
    shake: tuple = ()
    clear: float = .9  # không có cọc nào gần đường máy hơn mức này (m)
    after: object = None  # chạy khi cảnh đã dựng xong: thêm lửa, người
    meta: dict = field(default_factory=dict)  # đổi giờ, mực nước, kiểu ánh sáng của cảnh cho riêng góc này

    def camera(self):
        return self.path()

    def options(self):
        return dict(hh=self.handheld, fst=self.fstop, shake=list(self.shake))

    def span(self, last):
        return range(1, last + 1, 8)


ROUTES = []  # đường đi của các thuyền trong cảnh, do hàm dàn cảnh ghi lại trước khi đặt máy


# ---------------------------------------------------------------- điểm đặt máy
def field_at(u, v, up):
    """Điểm trong bãi cọc: u dọc bãi, v ngang bãi, up mét trên mặt bùn."""
    x, y = field_point(u, v)
    return x, y, float(bed(x, y)[0]) + up


def over_water(u, v, z):
    x, y = field_point(u, v)
    return x, y, z


def beside(origin, facing_az):
    """Hệ tọa độ quanh một người: (trước, phải, cao) tính từ chỗ đứng."""
    f, r = heading_vector(facing_az), heading_vector(facing_az + 90)
    return lambda ahead, right, up: (*(np.array(origin[:2]) + f * ahead + r * right), origin[2] + up)


def aboard(route, eye, target, lens, focus=None):
    """Máy đặt trên thuyền đang đi. eye, target: ((đầu cú), (cuối cú)), trục thuyền: x sang trái, y về lái, z từ mặt nước."""
    keys, points = [k[0] for k in route], np.array([k[1:3] for k in route], float)
    where = pchip(keys, points, axis=0) if len(route) > 2 else (lambda f: points[0] + (points[1] - points[0]) * (f - keys[0]) / (keys[1] - keys[0]))
    eye, target = (v if isinstance(v[0], tuple) else (v, v) for v in (eye, target))

    def at_frame(f):
        t = np.clip((f - 1) / (FRAME_COUNT - 1), 0, 1)
        p, z = where(float(f)), WATER[f - 1] + .03 * math.sin(f / 13)
        ahead = where(min(f + 6., keys[-1])) - where(max(f - 6., keys[0]))
        ahead = ahead / np.hypot(*ahead)
        left = np.array([-ahead[1], ahead[0]])
        mix = [np.array(v[0]) + (np.array(v[1]) - np.array(v[0])) * t for v in (eye, target)]
        q = [(*(p + left * m[0] - ahead * m[1]), z + m[2]) for m in mix]
        return q[0], q[1], lens, focus

    return at_frame


def riding(boat, eye, target, lens, focus=None):
    """Máy buộc vào thân thuyền, nhấp nhô cùng người trên thuyền: cho cận cảnh. Tọa độ theo trục thuyền như aboard."""
    curves = {(c.data_path, c.array_index): c for c in core.fcurves(who(boat))}

    def at_frame(f):
        place, turn = ([curves[path, i].evaluate(f) for i in range(3)] for path in ("location", "rotation_euler"))
        hull = Matrix.LocRotScale(place, Euler(turn), None)
        t = np.clip((f - 1) / (FRAME_COUNT - 1), 0, 1)
        points = [hull @ Vector(v[0]).lerp(Vector(v[1]), t) for v in (eye, target)]
        return tuple(points[0]), tuple(points[1]), lens, focus

    return at_frame


def who(name):
    return bpy.data.objects[name]


def head(name, up=.09, frame=None):
    """Giữa hai mắt của nhân vật, tọa độ thế giới; frame: ở khung nào (người ta cúi, ngẩng)."""
    if frame:
        bpy_scene.frame_set(frame)
    bpy.context.view_layer.update()
    r = who(name)
    return r.matrix_world @ r.pose.bones["head"].head + Vector((0, 0, up))


def hand(name, side):
    return people.hand_pos(who(name), side)


def local(x, y, z):
    """Điểm theo trục căn nhà hay bãi đất của cảnh."""
    return Vector(to_world((x, y, z)))


def near(point, dx, dy, dz):
    """Lệch khỏi một điểm theo trục của cảnh trong nhà."""
    return Vector(point) + FRAME.matrix_world.to_3x3() @ Vector((dx, dy, dz))


def push(eye0, eye1, target0, target1, lens, focus=None):
    """Máy đi chậm giữa hai chỗ đứng trong cả cảnh."""
    return [(1, eye0, target0, lens, focus), (FRAME_COUNT, eye1, target1, lens, focus)]


# ---------------------------------------------------------------- lửa và người thêm cho riêng một góc
def torches(points, energy=520, seed=50):
    for i, (u, v) in enumerate(points):
        x, y, z = field_at(u, v, 2.15)
        torch((x, y, z), energy, seed + i, FRAME_COUNT)


def workers(points, count, seed=9):
    crowd(stake_workers(), [field_point(*p) for p in points], count, seed)


# ---------------------------------------------------------------- ánh lửa trên mặt
def without_torches(center, radius):
    """Giấu cán và ngọn đuốc đứng quá gần máy; ánh lửa của chúng vẫn còn."""
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.name.startswith(("torch_pole", "torch_flame")):
            middle = o.matrix_world @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8)
            if (middle.xy - Vector(center[:2])).length < radius:
                o.hide_render = True


def no_flame_on_heads(frames=(1, 60, 120)):
    """Ẩn người trong đám đông đứng thẳng hàng dưới một ngọn đuốc: nhìn từ máy trông như đội nến trên đầu."""
    from bpy_extras.object_utils import world_to_camera_view

    flames = [o for o in bpy.data.objects if o.name.startswith("torch_flame") and not o.hide_render]
    crowd = [o for o in bpy.data.objects if o.name.startswith("dan") and o.type == "MESH"]
    for f in frames:
        bpy_scene.frame_set(f)
        bpy.context.view_layer.update()
        lights = [world_to_camera_view(bpy_scene, camera, o.matrix_world @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8)) for o in flames]
        for man in crowd:
            top = world_to_camera_view(bpy_scene, camera, man.matrix_world.translation + Vector((0, 0, 1.68)))
            if top.z > 0 and any(abs(q.x - top.x) < .30 * camera_data.lens / 36 / top.z and -.02 < q.y - top.y < .16 for q in lights):
                man.hide_render = True
    bpy_scene.frame_set(1)


def duller_mud(level):
    """Bùn ướt ngược lửa nhiều đốm lóa quá thì tranh mất người đứng trước: hạ độ bóng."""
    for node in bpy.data.materials["bun"].node_tree.nodes:
        if node.type == "BSDF_PRINCIPLED":
            shine = node.inputs["Specular IOR Level"]
            for link in list(shine.links):
                node.id_data.links.remove(link)
            shine.default_value = level


def dim(center, radius, keep):
    """Hạ mọi đèn quanh một chỗ, để một nguồn lửa duy nhất vẽ khuôn mặt."""
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type != "SUN" and (o.matrix_world.translation - Vector(center)).length < radius:
            o.data.energy *= keep
            for curve in core.fcurves(o.data):
                if curve.data_path == "energy":
                    for key in curve.keyframe_points:  # cả tay nắm, kẻo giữa hai khung khóa đèn bật sáng lại
                        key.co.y *= keep
                        key.handle_left.y *= keep
                        key.handle_right.y *= keep


def firelight(source, target, energy, size=.40, color=(1.0, .50, .20), seed=1, flicker=.16):
    """Lửa ngoài khung, ngang tầm mắt, ở phía xa máy: nửa mặt sáng, nửa kia chìm, mắt có một điểm sáng."""
    lamp = bpy.data.lights.new("firelight", "AREA")
    lamp.energy, lamp.color, lamp.size = energy, color, size
    o = bpy.data.objects.new("firelight", lamp)
    o.location = source
    o.rotation_euler = (Vector(target) - Vector(source)).to_track_quat("-Z", "Y").to_euler()
    collection.objects.link(o)
    if flicker:
        core.flicker(o, energy, flicker, 1, FRAME_COUNT, 3, seed)
    return o


def skylight(source, target, energy, size=.7):
    """Một mảng trời sáng ngoài khung: vẽ sống mũi và để lại điểm sáng trong mắt."""
    return firelight(source, target, energy, size, (.86, .93, 1.0), flicker=0)


def lift_torches(by):
    """Nhấc đuốc cao thêm cho lộ cán: ngọn lửa nằm sát ngay đầu cọc trông như cây nến khổng lồ."""
    for o in bpy.data.objects:
        if o.name.startswith(("torch_pole", "torch_flame")):
            o.location.z += by


def no_scraps_of_men(within=14, seen_at_least=3):
    """Ẩn người trong đám đông đứng gần mà bị cọc che gần hết: chỉ còn một mảng lưng trần lơ lửng giữa hai thân gỗ."""
    bpy.context.view_layer.update()
    depsgraph, eye = bpy.context.evaluated_depsgraph_get(), camera.matrix_world.translation
    for man in [o for o in bpy.data.objects if o.name.startswith("dan") and o.type == "MESH" and not o.hide_render]:
        if (man.matrix_world.translation - eye).length > within:
            continue
        seen = 0
        for height in (.35, .75, 1.05, 1.30, 1.52):
            line = man.matrix_world.translation + Vector((0, 0, height)) - eye
            hit, _, _, _, what, _ = bpy_scene.ray_cast(depsgraph, eye, line.normalized(), distance=line.length + .3)
            seen += not hit or what.original == man
        man.hide_render = seen < seen_at_least


def field_crowd(u0, u1, v0, v1, fires, men, seed=9):
    """Rải lửa và người đóng cọc trong một khoảng của bãi."""
    rg = np.random.default_rng(seed)
    torches([(rg.uniform(u0, u1), rg.uniform(v0, v1)) for _ in range(fires)], seed=seed * 7)
    workers([(rg.uniform(u0, u1), rg.uniform(v0, v1)) for _ in range(men)], men, seed)


# ---------------------------------------------------------------- nhân vật ở đâu
def striker():
    """Người vung vồ: quanh cây cọc đang đóng."""
    x, y = field_point(60, 2.5)
    return beside((x - 1.14, y + .1, float(bed(x, y)[0])), 105)


def stake():
    x, y = field_point(60, 2.5)
    z = float(bed(x, y)[0])
    return lambda dx, dy, dz: (x + dx, y + dy, z + dz)


def general():
    x, y = field_point(45, 16.5)
    return beside((x, y, float(bed(x, y)[0])), 195)


def _stake_foot():
    s = stake()
    return push(s(.95, -1.30, .20), s(.80, -1.15, .24), s(-.30, .05, 1.00), s(-.30, .05, 1.03), WIDE, 1.45)


def _steady_man():
    """Người giữ cọc ôm thân cọc bằng hai lòng bàn tay, quay mặt tránh nhát vồ; thay cho người dựng sẵn nắm tay vào khoảng không."""
    foot, out, distance = Vector(stake()(0, 0, 0)), Vector((.498, .867, 0)), .56
    ready_made = Vector(stake()(.62, .70, -.05))
    for o in bpy.data.objects:
        if o.type == "MESH" and (o.location - ready_made).length < .05:
            o.hide_render = True
    lean = dict(pre=[("spine_01", "X", 14), ("spine_02", "X", 8)], thigh_l=(.20, -.42, -1), calf_l=(.02, .22, -1), thigh_r=(-.20, .34, -1), calf_r=(-.02, .30, -1),
                turn=[("neck_01", "Z", 14), ("head", "Z", 18), ("head", "X", 10)])
    man = acting.bare_soldier("GIU", "dt", pose=lean, headband=True, mud=.62, sweat=.75)
    man.location = foot + out * distance + Vector((0, 0, -.08))
    man.rotation_euler.z = turned = math.atan2(-out.x, out.y)
    left = Vector((math.cos(turned), math.sin(turned), 0))
    for hand_side, sign, height in (("l", 1, .92), ("r", -1, .82)):
        axis = foot + Vector((0, -.06 * (height + .55), height))  # cây cọc nghiêng .06 rad và đã ngập chừng nửa mét
        wanted = target = axis + left * sign * .16 + out * .03
        people.grip(man, hand_side, 24)
        for _ in range(5):
            people.reach(man, hand_side, target, tuple(left * sign * .6 + Vector((0, 0, -1))))
            target = target + wanted - people.hand_pos(man, hand_side)
        print(f"GIU COC tay {hand_side} lech {(wanted - people.hand_pos(man, hand_side)).length * 100:.1f} cm")
    people.idle(man, .012, 5)
    wince = [(1, dict(resolve=.7))]
    for hit in (30, 78, 126):  # nhắm mắt đúng lúc vồ chạm cọc
        wince += [(hit - 6, dict(resolve=.8)), (hit, dict(resolve=1.0, eyes_shut=.9)), (hit + 5, dict(resolve=1.0, eyes_shut=.9)), (hit + 12, dict(resolve=.7))]
    acting.express(man, wince)
    acting.face_light(man, (-.95, -.95, .12), 1.9, (1., .62, .32))


def _mallet():
    s = stake()
    return push(s(.92, -1.84, 1.20), s(.80, -1.66, 1.22), s(-.24, 0, 1.50), s(-.24, 0, 1.46), CLOSE, 1.88)


def _striker_back():
    p = striker()
    return push(p(-1.75, .62, 1.94), p(-1.35, .55, 1.90), p(4, -.55, 1.38), p(4, -.45, 1.32), WIDE, 3.2)


def _among():
    return [(1, field_at(13, -1.6, 1.62), field_at(34, 1.0, 1.25), WIDE, 6), (FRAME_COUNT, field_at(25, -.6, 1.58), field_at(48, 1.4, 1.25), WIDE, 6)]


def _general_back():
    """Sau vai phải ông: cả bãi cọc và những đốm lửa ở trước mặt, không ai khác trong khung."""
    p = general()
    return push(p(-2.15, .66, 1.74), p(-1.60, .56, 1.72), p(9, -1.7, .82), p(9, -1.6, .86), WIDE, 7)


def _general_back_field():
    without_torches(general()(0, 0, 0), 3.2)
    field_crowd(14, 82, -9, 9, 15, 46, 4)
    lift_torches(.35)
    no_flame_on_heads()
    no_scraps_of_men()
    duller_mud(.16)


def _general_face():
    p = general()
    return push(p(1.40, .84, 1.50), p(1.16, .68, 1.53), p(0, -.03, 1.59), p(0, -.02, 1.61), CLOSE)


def _general_face_light():
    p = general()
    dim(p(0, 0, 1.6), 3.4, .10)
    firelight(p(.92, -1.20, 1.46), p(0, 0, 1.60), 24, seed=9)
    skylight(p(-1.5, .8, 2.5), p(0, 0, 1.66), 16, .6)  # viền xanh nhạt tách tóc và vai khỏi trời đêm
    for o in [who("YK"), *who("YK").children_recursive]:
        o.hide_render = True


def _general_hands():
    p = general()
    return push(p(1.42, .24, 1.10), p(1.28, .16, 1.13), p(.30, 0, 1.06), p(.30, 0, 1.08), CLOSE)


def _water_mark():
    """Một chỗ đứng duy nhất cho mọi mực nước: người xem đọc giờ trên thân cọc."""
    return push(over_water(99, -5.2, 1.86), over_water(97.6, -5.0, 1.84), over_water(58, -1.5, -.10), over_water(56, -1.5, -.10), WIDE, 12)


NEAR_TORCH = (88.4, -7.0)  # ngọn đuốc gần máy nhất: cán của nó là cây thước đo mực nước qua cả đêm


def _drowning_torches():
    """Đuốc cắm lại trong bãi: người đã rút, nước dâng tới gần lửa, mỗi ngọn có bóng mình trên mặt nước."""
    torches([(88, 3.6), (79, -1.2), (71, 6.0), (63, .6), (54, -4.6), (46, 4.2), (37, -1.0), (28, 6.0), (18, 1.0), NEAR_TORCH], 620)


def _bare_field():
    """Cũng những ngọn đuốc ấy khi nước còn cạn: thấy gót cọc, bùn, và người đang làm ở phía xa."""
    _drowning_torches()
    field_crowd(20, 66, -9, 9, 5, 36, 6)


def _last_torch():
    """Sáng ra, nước phủ hết: chỉ còn đầu một cán đuốc cháy đen nhô lên."""
    x, y, z = over_water(*NEAR_TORCH, WATER[0] + .46)
    torch_body((x, y, z), 1.6, embers=0)


def _tips():
    """Sát mặt nước, ngay trên bãi cọc: đầu cọc và cỏ phủ vừa nhú."""
    return push(over_water(86, -3.2, WATER[0] + .42), over_water(84.8, -3.0, WATER[0] + .38), over_water(60, .2, WATER[0] - .15), over_water(60, .2, WATER[0] - .15), WIDE, 4)


def _bare_tips():
    """Gần máy chỉ để đầu cọc trần: chùm cỏ phủ ngập một nửa trông như chân nhện."""
    eye = Vector(CAMERA_PATH[0])
    for o in bpy.data.objects:
        if o.type == "MESH" and o.data in CLUMPS and (o.location - eye).length < 14:
            o.hide_render = True


# ---------------------------------------------------------------- trong nhà: 1251 và 1300
def _son_back():
    k = head("TUAN")
    return push(near(k, 1.02, -1.18, .16), near(k, .86, -.98, .12), local(-.32, .85, .84), local(-.32, .85, .86), WIDE, 1.6)


def _father_face():
    """Ngang mặt gối, sát bên người con: nét nghiêng của cha in trên quầng nến, chòm râu rung theo lời."""
    f = head("LIEU", 0)
    return push(near(f, 1.06, -.20, .12), near(f, .92, -.17, .09), near(f, 0, -.09, .04), near(f, 0, -.07, .03), CLOSE)


def _father_face_light():
    """Ngọn nến thấp phía sau vẽ trán, mũi, râu; phía máy chỉ một chút lửa, đủ thấy mắt cha còn mở và đang tìm mắt con."""
    f = head("LIEU", 0)
    firelight(near(f, .95, -.55, .30), f, 1.1, .12, (1, .60, .30), flicker=.05)
    acting.express(who("LIEU"), [(at, dict(grief=.70, resolve=.15, talk=.30 if i % 2 else .03)) for i, at in enumerate(range(1, FRAME_COUNT, 11))], [(1, (.45, 0)), (FRAME_COUNT, (.45, 0))])


def _son_face():
    """Máy thấp hơn mắt anh một chút: mặt cúi vẫn đọc được. Ngọn nến sau lưng cha soi má bên kia."""
    k = near(head("TUAN", .05, FRAME_COUNT), -.05, .03, -.04)
    look = near(k, .03, -.05, .02)
    return push(near(k, -.96, -.46, -.12), near(k, -.82, -.40, -.10), look, look, CLOSE)


def _son_face_light():
    k = head("TUAN", .05, FRAME_COUNT)
    dim(local(-.5, -1.2, 1.7), .5, .15)
    dim(local(4.0, .6, 1.45), .6, 0)  # cây nến xa sau vai sượt qua cổ thành vệt cháy dưới tai, trông như khuyên tai; ngọn lửa vẫn thấy
    firelight(near(k, -1.05, 1.15, -.02), k, 7, .22, seed=4)
    acting.express(who("TUAN"), [(1, dict(torn=.5, grief=.2)), (100, dict(torn=.8, grief=.2)), (150, dict(torn=1., resolve=.2)), (FRAME_COUNT, dict(torn=.85, resolve=.45))], [(1, (0, -.3)), (128, (0, -.25)), (150, (0, .45)), (FRAME_COUNT, (0, .5))])


def _father_hands():
    h = hand("LIEU", "l")
    return push(near(h, .30, -1.02, .30), near(h, .10, -.88, .20), h, near(h, 0, 0, .02), CLOSE)


def _father_lets_go():
    """Tay cha siết lấy tay con (khung 24–44), rồi tuột ra khi ông tắt thở (khung 112–146)."""
    rig = who("LIEU")
    fingers = [f"{f}_0{i}_l" for f in ("thumb", "index", "middle", "ring", "pinky") for i in (1, 2, 3)]

    def key(frame):
        for name in ["upperarm_l", "lowerarm_l", "hand_l", "head"] + fingers:
            b = rig.pose.bones[name]
            b.keyframe_insert("rotation_quaternion" if b.rotation_mode == "QUATERNION" else "rotation_euler", frame=frame)

    key(1)
    key(24)
    people.grip(rig, "l", 50)
    key(44)
    key(112)
    people.aim(rig, "lowerarm_l", (.80, -.16, -.42))
    people.aim(rig, "hand_l", (.62, .30, -.66))
    people.grip(rig, "l", 7)
    people.turn(rig, "head", "Z", -16)
    key(146)
    people.grip(who("TUAN"), "l", 16)  # bàn tay kia của con mở ra, đỡ bên dưới


def _candle_1251():
    c = local(-1.12, 1.45, 1.27)
    return push(near(c, -.62, .72, .06), near(c, -.55, .66, .05), near(c, .10, -.10, .0), near(c, .10, -.10, .0), CLOSE, .92)


def _king_back():
    k = head("ANH")
    return push(near(k, .95, -1.15, .12), near(k, .72, -.95, .08), near(head("THD"), .05, 0, -.10), near(head("THD"), .05, 0, -.10), WIDE, 2.4)


def _old_face():
    """Đúng khung của người cha năm 1251: cùng góc nghiêng, cùng cỡ, cùng cây nến sau đầu. Cha nói lên trần nhà; ông quay sang nhìn vua."""
    t = head("THD", frame=80)
    bpy_scene.frame_set(1)
    return push(near(t, 1.06, -.22, .08), near(t, .90, -.19, .05), near(t, 0, -.10, -.03), near(t, 0, -.08, -.04), CLOSE, 1.02)


def _old_light(level=17):
    """Phía hiên sau máy cũng mở ra sương: ánh sáng dịu chỉ chạm nửa mặt ông gần ngọn nến."""
    t = head("THD")
    skylight(near(t, -1.35, -1.05, .35), t, level, .9)


def _old_face_light():
    """Trời sớm trước mặt ông, chếch về bên khuất máy: viền trán, sống mũi, chòm râu bạc. Má gần máy chìm hơn nhưng vẫn đọc được
    nếp da: tối quá thì da ấm hóa màu đỏ gạch."""
    t = head("THD", frame=80)
    bpy_scene.frame_set(1)
    for source, level, size in ((near(t, -.85, -1.45, .45), 22, .8), (near(t, .42, -1.55, .30), 13, 1.1)):
        skylight(source, near(t, 0, -.05, -.03), level, size).visible_camera = False


def _old_hands():
    """Nhìn từ phía nhà vua, cùng bên với cú khuôn mặt: bàn tay trái thôi ra hiệu, hạ xuống chăn, ngửa và mở, không nắm lấy tay ai.
    Sau bàn tay chỉ còn tấm chăn; đặt máy phía chân giường thì cái bụng áo trắng chiếm hết khung."""
    def palm(frame):
        bpy_scene.frame_set(frame)
        return hand("THD", "l")

    begin = int(SCENE["lower"])
    a, b = palm(begin - 4), palm(begin + 38)
    bpy_scene.frame_set(1)
    start, end = (near(b, .72, -.36, .44), a.lerp(b, .5)), (near(b, .58, -.30, .36), near(b, 0, .03, .01))
    return [(1, *start, CLOSE, None), (begin + 2, *start, CLOSE, None), (begin + 36, *end, CLOSE, None), (FRAME_COUNT, *end, CLOSE, None)]


def _old_hands_light():
    """Bàn tay mở phải là chỗ sáng nhất khung: ánh trời từ phía chân giường, vào đúng lòng bàn tay."""
    _old_light(20)
    bpy_scene.frame_set(int(SCENE["lower"]) + 38)
    palm = hand("THD", "l")
    bpy_scene.frame_set(1)
    skylight(near(palm, .08, -1.05, .72), palm, 11, .40).data.spread = math.radians(70)


def _candle_1300():
    c = local(-1.25, 1.35, 1.085)
    return push(near(c, -.40, -.85, .06), near(c, -.36, -.78, .05), near(c, .12, .10, 0), near(c, .12, .10, 0), CLOSE, .92)


CANDLE_OUT = 92  # khung ngọn nến tắt hẳn: lời kể vừa dứt
GUTTER = [(1, 1), (66, 1), (71, .72), (76, .96), (81, .52), (85, .74), (89, .34), (CANDLE_OUT, 0)]  # lụi dần, có lúc bùng lại


def _keyed(socket, keys):
    for frame, value in keys:
        socket.default_value = value
        socket.keyframe_insert("default_value", frame=frame)
    return socket


def _snuff_candle():
    """Lời kể vừa dứt thì ngọn nến lụi rồi tắt: tim nến còn đỏ một lúc, một sợi khói bốc lên."""
    bpy.context.view_layer.update()
    wick = local(-1.25, 1.35, 1.119)
    closest = lambda things: min(things, key=lambda o: (o.matrix_world.translation - wick).length)
    flame = closest(o for o in bpy.data.objects if o.name.split(".")[0] == "fl")
    lamp = closest(o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "POINT")
    # ngọn lửa đã có khóa chập chờn riêng, nên thu nhỏ bằng một vật cha đặt ngay chân lửa
    foot = bpy.data.objects.new("flame_foot", None)
    collection.objects.link(foot)
    foot.parent, foot.matrix_parent_inverse, foot.location = flame.parent, flame.matrix_parent_inverse.copy(), flame.location.copy()
    flame.parent, flame.location = foot, (0, 0, 0)
    flame.matrix_parent_inverse.identity()
    for frame, size in GUTTER:
        foot.scale = (max(size, .01) ** .6,) * 2 + (max(size, .01),)
        foot.keyframe_insert("scale", frame=frame)
    for frame, gone in ((1, False), (CANDLE_OUT, True)):
        flame.hide_render = gone
        flame.keyframe_insert("hide_render", frame=frame)
    full = lamp.data.energy
    lamp.data.animation_data_clear()
    for frame, size in GUTTER:
        lamp.data.energy = full * size
        lamp.data.keyframe_insert("energy", frame=frame)
    dull = [(frame, max(size, .05)) for frame, size in GUTTER]
    for wax in [m for m in bpy.data.materials if m.name.startswith("candle_wax")]:  # không còn lửa soi, sáp chỉ còn chút trong nhờ ánh trời
        z = NB(wax.node_tree)
        glow = next(n for n in wax.node_tree.nodes if n.type == "EMISSION").inputs[1]
        z.set(glow, z.m("MULTIPLY", glow.links[0].from_socket, _keyed(z.n("ShaderNodeValue").outputs[0], dull)))
    m, z, out = new_material("wick_ember")
    WRAPPED.add(m.name)
    heat = _keyed(z.n("ShaderNodeValue").outputs[0], [(CANDLE_OUT - 4, 0), (CANDLE_OUT, 9), (CANDLE_OUT + 10, 5), (CANDLE_OUT + 32, 0)])
    z.t.links.new(z.n("ShaderNodeAddShader", {0: z.n("ShaderNodeBsdfDiffuse", {0: (.012, .008, .006)}).outputs[0],
                                             1: z.n("ShaderNodeEmission", {0: (1, .16, .02), 1: heat}).outputs[0]}).outputs[0], out)
    ember = people.lathe("ember", [(0, -.0014), (.0011, -.0008), (.0014, 0), (.0010, .0010), (0, .0016)], m, 12)
    ember.parent, ember.location = foot.parent, foot.location + Vector((.0012, 0, .009))
    ember.matrix_parent_inverse = foot.matrix_parent_inverse.copy()
    _smoke_thread(wick + Vector((0, 0, .011)), CANDLE_OUT - 2)


def _smoke_thread(foot, begin, rise=.25, height=.44, width=.12):
    """Sợi khói nến: dưới thẳng và mảnh, lên cao thì uốn, tách đôi rồi loãng. Vẽ bằng vật liệu trên một tấm phẳng quay mặt về máy,
    nên trên nền sương sáng nó sẫm hơn nền, trước chỗ tối thì sáng hơn, như khói thật."""
    m, z, out = new_material("candle_smoke")
    WRAPPED.add(m.name)
    across, _, up = z.xyz(z.n("ShaderNodeTexCoord").outputs["Object"])
    clock = _keyed(z.n("ShaderNodeValue").outputs[0], [(begin, 0), (FRAME_COUNT, (FRAME_COUNT - begin) / 24)])
    core.linear(m.node_tree)
    wave = lambda turns, speed, phase: z.m("SINE", z.m("SUBTRACT", z.m("MULTIPLY_ADD", up, turns, phase), z.m("MULTIPLY", clock, speed)))
    sway = z.m("MULTIPLY", z.m("POWER", z.m("DIVIDE", up, .13), 1.6), .019)
    first = z.m("MULTIPLY", sway, z.m("ADD", z.m("MULTIPLY", wave(30, 8, 1), .7), z.m("MULTIPLY", wave(67, 15, 0), .3)))
    second = z.m("ADD", first, z.m("MULTIPLY", z.m("MULTIPLY", up, .055), wave(46, 11, 2)))
    thickness = z.m("MULTIPLY_ADD", up, .012, .0012)

    def strand(center, density):
        far = z.m("DIVIDE", z.m("SUBTRACT", across, center), thickness)
        return z.m("MULTIPLY", z.m("EXPONENT", z.m("MULTIPLY", z.m("MULTIPLY", far, far), -1.)), density)

    reached = z.m("MULTIPLY", z.ss(z.m("SUBTRACT", z.m("MULTIPLY", clock, rise), up), 0., .06), z.ss(up, height * .95, height * .30))
    cover = z.m("MULTIPLY", z.m("ADD", strand(first, .60), strand(second, .34)), reached)
    z.t.links.new(z.mxs(cover, z.n("ShaderNodeBsdfTransparent").outputs[0], z.n("ShaderNodeEmission", {0: (.33, .35, .39), 1: 1.}).outputs[0]), out)
    sheet = people.mesh_obj("candle_smoke", [(-width / 2, 0, 0), (width / 2, 0, 0), (width / 2, 0, height), (-width / 2, 0, height)], [(0, 1, 2, 3)], m, False)
    toward = Vector(CAMERA_PATH[-1]) - Vector(foot)
    sheet.location, sheet.rotation_euler = foot, (0, 0, math.atan2(toward.y, toward.x) + math.pi / 2)
    sheet.visible_shadow = False
    for frame, hidden in ((1, True), (begin, False)):
        sheet.hide_render = hidden
        sheet.keyframe_insert("hide_render", frame=frame)


# ---------------------------------------------------------------- lửa trại
def _fire_back():
    """Sau vai ông: hai người gia nô hai bên lửa, trăng rằm ở phía trước mặt viền lấy bóng ông."""
    t = head("THD")
    return push(near(t, .75, 1.70, .24), near(t, .66, 1.45, .18), local(.10, -.55, 1.18), local(.10, -.55, 1.22), WIDE, 2.2)


def _fire_back_light():
    """Lưng ông quay về máy, lửa ở phía trước: một chút trời lạnh cho thấy vai và nếp áo, khỏi thành một mảng đen."""
    t = head("THD")
    skylight(near(t, 1.9, 1.2, 1.2), near(t, 0, .1, -.35), 11, .9)


def _servant():
    """Từ phía ông nhìn sang, cùng một bên với cú sau vai: lửa vẽ nửa mặt bên kia, nửa gần máy chìm."""
    k = head("YK")
    return push(near(k, .86, .74, -.04), near(k, .76, .65, -.03), near(k, .07, -.08, -.03), near(k, .06, -.07, -.03), CLOSE)


def _fire_general():
    """Từ chỗ Yết Kiêu nhìn lên: ông nhìn thẳng người vừa nói, rồi cụp mắt xuống lửa."""
    t = head("THD")
    return push(near(t, -.95, -.53, -.10), near(t, -.82, -.46, -.08), near(t, .05, -.10, -.09), near(t, .04, -.09, -.08), CLOSE)


def _camp_fires(places, energy=260, seed=3):
    """Những bó đuốc khác của trại, xa và nhòe: bóng tối có chiều sâu. places: (x, y) theo trục bãi lửa."""
    for i, (x, y) in enumerate(places):
        torch(tuple(local(x, y, 2.25 - 1.7 * float(land.sst(y, 4.2, 9.5)))), energy, seed + i, FRAME_COUNT)


def _servant_light():
    _camp_fires([(-9.5, -3.2), (-5.7, -8.0), (-17, -9.0)])
    k = head("YK")
    skylight(near(k, -1.36, -.27, .80), k, 7, .5)  # viền lạnh tách tóc và vai khỏi trời đêm


def _tear(name, keys):
    """Sử chép ông "cảm động đến khóc" (Toàn thư q.6): giọt nước mắt lăn trên má phía máy, chỉ thấy nhờ bắt ánh lửa.

    Tính theo tọa độ da ở tư thế gốc nên bám đúng mặt dù ông cúi. keys: (khung, giọt đã xuống bao xa dưới bờ mi, mét)."""
    eye = acting.heroes.skin_of(who(name)).J["r-eye"]
    m = bpy.data.materials[f"{name}_da"]
    z, skin = NB(m.node_tree), next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    rest = z.n("ShaderNodeAttribute", attribute_name="rest").outputs["Vector"]
    x, _, up = z.xyz(rest)
    down = z.m("SUBTRACT", eye.z - .008, up)
    wobble = z.m("MULTIPLY", z.m("SUBTRACT", z.noi(rest, 70, 2).outputs[0], .5), .004)
    middle = z.m("ADD", z.m("MULTIPLY_ADD", down, -.235, eye.x * .70), wobble)
    aside = z.m("ABSOLUTE", z.m("SUBTRACT", x, middle))
    front = _keyed(z.n("ShaderNodeValue").outputs[0], keys)
    dome = lambda r, radius: z.m("SQRT", z.m("MAXIMUM", z.m("SUBTRACT", 1, z.m("POWER", z.m("DIVIDE", r, radius), 2)), 0))
    trail = z.m("MULTIPLY", dome(aside, .0021), z.m("MULTIPLY", z.ss(down, -.001, .002), z.ss(down, front, z.m("SUBTRACT", front, .004))))
    bead = z.m("MULTIPLY", dome(z.m("SQRT", z.m("ADD", z.m("POWER", aside, 2), z.m("POWER", z.m("SUBTRACT", down, front), 2))), .0030), z.ss(front, .0, .004))
    water = z.m("MAXIMUM", z.m("MULTIPLY", trail, .0007), z.m("MULTIPLY", bead, .0015))
    wet = z.ss(water, .0, .00012)
    bump = next(n for n in m.node_tree.nodes if n.type == "BUMP")
    z.set(bump.inputs["Height"], z.m("ADD", bump.inputs["Height"].links[0].from_socket, water))
    for socket, value in (("Roughness", .07), ("Coat Weight", 1.), ("Coat Roughness", .03)):
        dry = skin.inputs[socket].links[0].from_socket if skin.inputs[socket].is_linked else skin.inputs[socket].default_value
        z.set(skin.inputs[socket], z.m("MULTIPLY_ADD", wet, z.m("SUBTRACT", value, dry), dry))


def _fire_general_light():
    _camp_fires([(6.9, 7.8), (16.5, 5.6), (10.0, 2.5)])
    t = head("THD")
    skylight(near(t, .70, 1.20, .80), t, 8, .5)
    _tear("THD", [(1, 0), (198, 0), (212, .010), (230, .028), (246, .045), (FRAME_COUNT, .052)])


# ---------------------------------------------------------------- trên sông
def _ambush_boat():
    return aboard(ROUTES[0], ((.30, 4.9, 1.95), (.30, 4.5, 1.92)), ((0, -14, 2.3), (0, -14, 2.4)), WIDE, 5)


def _decoy_stern():
    """Treo ngoài mạn, ngang vai người chèo: một hàng lưng xăm gập xuống bên trái, mái chèo đập nước bên phải, chạy về phía mặt trời."""
    return aboard(ROUTES[0], ((-1.18, 4.55, 1.50), (-1.10, 4.25, 1.46)), ((-.9, -20, .3), (-.9, -20, .3)), WIDE, 4)


def _decoy_look_back():
    """Sau lưng người đứng chót ở lái: một mình anh quay mặt về phía đoàn tàu đang đuổi tới."""
    return aboard(ROUTES[0], ((-.62, 2.35, 1.62), (-.52, 2.80, 1.66)), ((-1.2, 40, 5.2), (-1.2, 40, 6.6)), WIDE, 5)


FIRST_ARROW = 84  # khung người lính ở lái buông tên


def _stern_guard():
    """Sàn lái trống, chỉ một người giương cung vào sương chưa thấy gì. Sương tan, buồm giặc hiện dần từng chiếc, anh buông tên;
    lúc ấy tàu giặc mới bắn trả. Bỏ cột cờ và mấy người đứng sẵn ở lái cho khỏi chắn đoàn tàu."""
    for o in bpy.data.collections["thuyen0"].objects:
        y, corners = o.location.y, [Vector(c) for c in o.bound_box]
        tall = max(c.z for c in corners) - min(c.z for c in corners)
        if o.type == "MESH" and (y > 2.4 and tall > 1 or o.name.startswith("vfl") or tall > 3 and corners[0].y > 6):
            o.hide_render = True
        elif o.type == "EMPTY" and y > 2.2:  # mái chèo của những người vừa giấu
            for blade in o.children:
                blade.hide_render = True
    drawn = soldiers.SOLDIER_POSES["bow"]
    flung = dict(drawn, upperarm_r=(-.80, .62, .04), lowerarm_r=(-.72, .66, -.02), hand_r=(-.70, .60, -.12), grip_r=14)  # tay kéo dây vung thẳng ra sau
    lowered = dict(flung, upperarm_l=(.55, -.62, -.52), lowerarm_l=(.42, -.86, -.20), hand_l=(.40, -.88, -.12), upperarm_r=(-.46, .34, -.90), lowerarm_r=(-.22, -.18, -1), hand_r=(-.10, -.20, -1))
    archer, boat = acting.bare_soldier("CUNG", "l1", pose=drawn, sweat=.7), who("thuyen")
    soldiers.bow(archer)
    soldiers.release_bow(archer, FIRST_ARROW)
    people.animate(archer, [(1, drawn), (FIRST_ARROW - 1, drawn), (FIRST_ARROW + 4, flung), (FIRST_ARROW + 15, flung), (FIRST_ARROW + 40, lowered), (FRAME_COUNT, lowered)])
    people.idle(archer, .010, 3)
    archer.parent, archer.location, archer.rotation_euler = boat, (.05, 6.1, .46), (0, 0, math.pi + .35)
    bpy_scene.frame_set(FIRST_ARROW)
    grip = np.array(people.hand_pos(archer, "l"))
    deck, stern = np.array(who("tau").location) + (0, 0, 3.4), np.array(boat.location) + (0, 0, 1.5)
    volley(1, lambda rg, n: grip[None], lambda rg, n: deck[None], FIRST_ARROW, FIRST_ARROW, v=46, stick=0., seed=2, big=1.3)
    volley(26, random_in_box(deck, (9, 9, 1.2)), random_in_box(stern, (15, 15, .8)), FIRST_ARROW + 5, FIRST_ARROW + 26, v=50, stick=0., seed=3, big=1.5)
    LOOK.lift_fog([(1, 7.0), (12, 7.6), (FIRST_ARROW - 6, 165.), (FRAME_COUNT, 200.)])
    cloud_shadow(boat, (0, 4.6, 1.6), 7)


def cloud_shadow(boat, center, size, away=12):
    """Bóng mây đi theo thuyền: chỉ chắn nắng, máy không thấy."""
    toward_sun = Vector(LOOK.sun_direction)
    half = size / 2
    me = bpy.data.meshes.new("cloud_shadow")
    me.from_pydata([(-half, -half, 0), (half, -half, 0), (half, half, 0), (-half, half, 0)], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new("cloud_shadow", me)
    collection.objects.link(o)
    o.visible_camera = o.visible_glossy = o.visible_diffuse = o.visible_transmission = False
    o.rotation_euler = toward_sun.to_track_quat("Z", "Y").to_euler()
    for f in range(1, FRAME_COUNT + 8, 8):
        bpy_scene.frame_set(f)
        o.location = boat.matrix_world @ Vector(center) + toward_sun * away
        keyframe(o, "location", f)


def _chase():
    """Sát nước, đi cùng tốc độ ngay sau mạn lái một con tàu: vách gỗ cao quá khung bên trái, cả đoàn dàn ra phía trước, ngược sáng."""
    o = np.array([-560., 70.])
    ahead, right = heading_vector(107), heading_vector(197)

    def at_frame(f):
        k = (f - 1) / (FRAME_COUNT - 1)
        ship = 60 + 5.4 * (f - 1) / 24  # con tàu ở (60, 2) trong cảnh pursuit
        p = lambda a, b, z: (*(o + ahead * (ship + a) + right * (2 + b)), WATER[f - 1] + z)
        return p(-20.5 + 4.0 * k, 6.4 + .5 * k, 1.15 + .12 * math.sin(f / 11)), p(80, 9.5, 6.0), WIDE, 24

    return at_frame


def _fleet_low():
    ahead, right = heading_vector(238), heading_vector(328)
    p = lambda a, b, z: (*(ahead * a + right * b), WATER[0] + z)
    return [(1, p(16, 4, 1.6), p(160, 10, 11), WIDE, 60), (FRAME_COUNT, p(30, 4, 1.7), p(174, 10, 12), WIDE, 60)]


def _order_back():
    """Sau vai Hưng Đạo Vương, thấp hơn mắt ông: dáng ông vượt lên chân trời, tay chỉ tới đoàn tàu đang mắc cọc."""
    b, h, r_ = np.array([-6., -92.]), heading_vector(282.), heading_vector(12.)

    def f_(f):
        p = b + h * (3. * (f - 1) / FRAME_COUNT)
        k = smoothstep(f, 40, FRAME_COUNT)
        return (*(p + h * (4.80 + .15 * k) + r_ * .42), WATER[0] + 2.30), (*(p + h * 60 + r_ * 4.5), WATER[0] + 8.5), WIDE, 9
    return f_


def _order_arm():
    b, h, r_ = np.array([-6., -92.]), heading_vector(282.), heading_vector(12.)

    def f_(f):
        p = b + h * (3. * (f - 1) / FRAME_COUNT)
        return (*(p + h * 5.75 - r_ * 1.35), WATER[0] + 2.02), (*(p + h * 7.05 + r_ * .02), WATER[0] + 2.44), CLOSE, None
    return f_


def _order_still():
    """Cận nghiêng từ phía bóng tối của mặt: nắng chiều chỉ viền trán, mũi và cánh tay gươm vẫn duỗi thẳng."""
    b, h, r_ = np.array([-6., -92.]), heading_vector(282.), heading_vector(12.)

    def f_(f):
        p = b + h * (3. * (f - 1) / FRAME_COUNT)
        k = smoothstep(f, 96, FRAME_COUNT)
        return (*(p + h * (7.24 - .06 * k) + r_ * (1.40 - .14 * k)), WATER[0] + 2.36), (*(p + h * 6.82), WATER[0] + 2.45), CLOSE, None
    return f_


def _order_still_light():
    dim(head("THD", frame=130), 2.2, .22)


def _oars():
    return aboard(ROUTES[1], ((.10, 5.2, 1.80), (.10, 4.8, 1.78)), ((0, -16, 2.6), (0, -16, 3.0)), WIDE, 5)


def _no_man_beside_camera():
    """Bỏ hai người chèo ngồi ngang chỗ đặt máy: mỗi lần ngả ra sau, mái đầu lại trồi lên che ống kính."""
    for o in bpy.data.collections["thuyen1"].objects:
        if o.type == "MESH" and o.location.y > 4.9 and abs(o.location.x) > .25:
            o.hide_render = True
        elif o.type == "EMPTY" and o.location.y > 4.5:
            for blade in o.children:
                blade.hide_render = True


def _oar_blade():
    """Máy treo ngang mạn, sát nước: mái chèo bổ xuống, tàu giặc phía xa."""
    return aboard(ROUTES[1], ((-3.7, 4.2, .62), (-3.7, 3.8, .60)), ((-1.2, -12, 1.5), (-1.2, -12, 1.8)), WIDE, 4)


def _archers():
    """Sát nước, ngang mạn một thuyền đang lao tới: người thành dáng đen trước nắng, tên bay qua đầu."""
    return aboard(ROUTES[0], ((-4.3, 1.6, .85), (-4.1, 1.1, .85)), ((2.0, -1.4, 1.85), (2.0, -1.8, 2.05)), WIDE, 5)


def port_side(along, out, z):
    """Điểm bên mạn trái tàu mắc cạn: along từ mũi tàu về phía trước, out mét cách sống tàu."""
    return Vector((*(HULL_BOW + HULL_AHEAD * along - np.array([HULL_AHEAD[1], -HULL_AHEAD[0]]) * out), z))


def _gripped():
    """Sát mạn trái, nhìn dọc thân tàu về phía nắng: ván tàu nghiêng, cọc chống vào bụng tàu, nước rút bên dưới."""
    return push(port_side(.9, 4.5, -.60), port_side(.1, 4.2, -.55), port_side(-8, 1.7, .60), port_side(-9, 1.7, .75), WIDE, 4.5)


def _gripped_light():
    """Nắng dội từ mặt nước lên bụng tàu."""
    for along, out, energy in ((-1.0, 3.6, 34), (-5.5, 4.4, 46)):
        firelight(port_side(along, out, -1.25), port_side(along - 1.2, .9, .35), energy, 1.6, (1.0, .90, .76), flicker=0)


def _wide_quiet():
    """Đứng trên lái một tàu mắc cạn: cao hơn mặt nước chừng tám mét, không bay."""
    c, f_, r_ = np.array([-20., -60.]), heading_vector(283), heading_vector(13)
    p = lambda a, b, z: (*(c + f_ * a + r_ * b), z)
    return [(1, p(-66, -2, 7.6), p(150, 14, 7.0), WIDE, 60), (FRAME_COUNT, p(-58, -3, 7.6), p(158, 13, 7.0), WIDE, 60)]


def _red_river_back():
    """Trên thuyền Hưng Đạo Vương, ngay sau lưng ông; hai bên là vai người chèo."""
    c, f_, r_ = np.array([-22., -66.]), heading_vector(281), heading_vector(11)
    p = lambda f: c + f_ * (3 + 5 * (f - 1) / FRAME_COUNT) - r_ * .6
    h, left = heading_vector(276), -heading_vector(6)

    def at_frame(f):
        k = (f - 1) / FRAME_COUNT
        return (*(p(f) - h * (.2 - 1.1 * k) + left * .38), WATER[0] + 2.12), (*(p(f) + h * 30 + left * -.6), WATER[0] + 2.9), WIDE, 9
    return at_frame


# ---------------------------------------------------------------- 1284, 1285, ngựa đá
def _ranks():
    return push(local(.30, -8.4, 1.66), local(.22, -6.9, 1.66), local(0, 13.1, 3.05), local(0, 13.1, 3.05), WIDE, 9)


def _parade_general():
    return push(local(-.98, 8.75, 1.28), local(-.84, 9.25, 1.32), local(0, 13.1, 3.36), local(0, 13.1, 3.50), CLOSE)


def _tattoo():
    """Chỉ một bắp tay giơ lên và hai chữ Sát Thát; mặt người lính để ngoài khung, sau tay là rừng tay khác đang giơ.
    Chữ xăm quay về phía đầu anh ta nên máy đứng ở phía ấy; nắng tạt từ sau vai, viền cánh tay."""
    head("S0", frame=54)
    arm = who("S0").pose.bones["upperarm_r"]
    ink = who("S0").matrix_world @ arm.head.lerp(arm.tail, .60)
    look = near(ink, -.064, -.049, .01)
    return push(near(ink, .44, -.58, -.03), near(ink, .38, -.50, -.01), look, look, CLOSE, .67)


def _tattoo_voice():
    """Thét mà không há hoác: sức nằm ở cánh tay và đôi mày."""
    louder, held = dict(shout=.38, resolve=.60, anger=.20), dict(shout=.14, resolve=.80, anger=.20)
    acting.express(who("S0"), [(1, dict(resolve=.9)), (31, dict(resolve=1.0)), (39, louder), (49, held), (53, held), (57, louder), (71, held), (78, dict(resolve=1.0)), (FRAME_COUNT, dict(resolve=1.0))])
    ink = head("S0", frame=54)
    skylight(near(ink, -.35, -1.9, .35), near(ink, -.15, 0, 0), 20, .9)  # trời trước mặt, vừa đủ đọc chữ


def _shout_row():
    return push(local(-2.95, 2.15, 1.60), local(-2.55, 1.95, 1.58), local(1.2, 4.1, 1.86), local(1.3, 4.1, 1.90), WIDE, 2.6)


def _boat_walk(eye, target, lens, focus=None):
    """Máy trên thuyền của hai vua; trục thuyền như aboard, thuyền đi 2,3 m/giây theo hướng của cảnh."""
    hd = SCENE.get("heading", 318.)
    ahead = heading_vector(hd) * 2.3 * (FRAME_COUNT - 1) / 24
    return aboard([(1, 0., 0.), (FRAME_COUNT, *ahead)], eye, target, lens, focus)


def _king_watch():
    return _boat_walk(((.85, 5.9, 2.42), (.80, 5.6, 2.40)), ((.0, -6.0, 2.05), (.0, -6.0, 2.05)), CLOSE, 11.5)


def _general_alone():
    """Mũi thuyền chỉ còn Hưng Đạo Vương và cây gậy, đen trên mặt nước sáng; cán lọng sát máy cũng giấu đi."""
    parasol = [o for o in who("thuyen_vuong").children if o.type == "MESH"]
    for o in [who("G1"), *who("G1").children_recursive, *parasol]:
        o.hide_render = True


def _king_glance():
    """Sát mặt vua, phía khuất nắng: chỉ trán, mắt, râu; bên trái khung để trống cho ánh nhìn về mũi thuyền."""
    return riding("thuyen_vuong", ((.74, 3.42, 2.170), (.68, 3.42, 2.170)), ((.05, 3.595, 2.194), (.05, 3.595, 2.194)), CLOSE, .62)


def _black_card(boat, at, toward, size=2.2):
    """Tấm vải đen ngoài khung: chặn ánh trời phía máy cho má gần chìm xuống, mặt có khối. Mắt máy không thấy tấm này."""
    normal = (Vector(toward) - Vector(at)).normalized()
    side = normal.cross(Vector((0, 0, 1))).normalized() * size / 2
    up = side.cross(normal).normalized() * size / 2
    corners = [Vector(at) + a * side + b * up for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    card = people.mesh_obj("black_card", [tuple(c) for c in corners], [(0, 1, 2, 3)], people.flat_mat("card", (.002, .002, .002), 1.), False)
    card.visible_camera = card.visible_glossy = False
    card.parent = boat


def _king_glance_eyes():
    """Vua nhìn trời nước, rồi mắt đưa về mũi thuyền, dừng ở cây gậy."""
    acting.express(who("K1"), [(1, dict(resolve=.35)), (54, dict(resolve=.35)), (72, dict(resolve=.7, grief=.15)), (FRAME_COUNT, dict(resolve=.7, grief=.15))], [(1, (.25, .10)), (50, (.25, .10)), (58, (-.75, -.08)), (FRAME_COUNT, (-.75, -.08))])
    boat = bpy.data.objects["thuyen_vuong"]
    bpy.context.view_layer.update()
    crown = boat.matrix_world.inverted() @ Vector(head("K1"))
    behind = skylight(crown + Vector((.75, 1.05, .75)), crown + Vector((0, 0, .08)), 9, .6)  # trời phía sau viền mái tóc, tóc không thành một mảng đen
    ahead = skylight(crown + Vector((-.95, -.95, .16)), crown, 17, .45)  # nắng sớm phía mũi thuyền: sáng nửa mặt xa máy
    behind.parent = ahead.parent = boat
    _black_card(boat, crown + Vector((.92, .12, .0)), crown)


def _tip_hands():
    """Máy bám bàn tay trái: hai tay trên cây gậy, rồi chỉ còn mũi sắt nằm giữa khung, chờ rơi."""
    def tip(frame):
        bpy_scene.frame_set(frame)
        bpy.context.view_layer.update()
        return bpy.data.objects["tip"].matrix_world.translation.copy()

    a, b = tip(58), tip(110)
    bpy_scene.frame_set(1)
    start, end = (near(a, .46, -1.04, .17), near(a, -.12, 0, .01)), (near(b, .20, -1.02, .15), near(b, .06, 0, -.03))
    return [(1, *start, CLOSE, 1.08), (62, *start, CLOSE, 1.08), (100, *end, CLOSE, 1.02), (FRAME_COUNT, *end, CLOSE, 1.02)]


def _tip_face():
    t = head("THD")
    return push(near(t, .56, -1.14, -.07), near(t, .46, -.98, -.05), near(t, 0, 0, -.02), near(t, 0, 0, -.01), CLOSE)


def _tip_face_light():
    t = head("THD")
    skylight(near(t, -1.05, -.95, .30), t, 15)


def _hooves():
    return push(local(-1.15, -1.55, .70), local(-1.05, -1.20, .68), local(-2.55, .12, .74), local(-2.55, .20, .76), CLOSE)


def _horse_rows():
    return push(local(.12, -5.6, 1.62), local(.08, -4.2, 1.62), local(-.1, 14, 1.75), local(-.1, 15, 1.80), WIDE, 9)


# ---------------------------------------------------------------- dưới nước
def _tip_at(frame):
    """Chỗ mũi sắt ở một khung: chìm đều, hơi chao."""
    t = frame / 24
    right = np.array([HULL_AHEAD[1], -HULL_AHEAD[0]])
    x, y = HULL_BOW + HULL_AHEAD * (1.75 - .05 * t) + right * (1.42 + .03 * math.sin(t * 2.1))
    return Vector((x, y, .12 - .50 * t))


def _sinking_tip():
    """Máy chìm theo mũi sắt rồi dừng lại, để nó rơi khỏi khung vào chỗ tối."""
    away = Vector((*(HULL_AHEAD * 1.30 + np.array([HULL_AHEAD[1], -HULL_AHEAD[0]]) * .30), 0))

    def at_frame(f):
        followed = min(f, 44) + max(0, f - 44) * .30
        aim = _tip_at(followed) + Vector((0, 0, -.03))
        return (*(aim + away + Vector((0, 0, .06 - .16 * f / FRAME_COUNT))),), (*aim,), CLOSE, 1.33

    return at_frame


def _under_keel():
    """Nằm giữa bãi cọc, nhìn ngược lên: mũi tàu hiện ra trong nước đục, sống tàu hạ dần xuống sát đầu cọc mà không chạm,
    rồi cả thân tàu trùm kín ống kính. Cảnh sau là đêm, nên bóng tối của lòng tàu nối thẳng sang."""
    right = np.array([HULL_AHEAD[1], -HULL_AHEAD[0]])
    p = lambda ahead, side, z: (*(HULL_BOW + HULL_AHEAD * (ahead - 6) + right * side), z)
    return push(p(1.5, 1.60, -1.12), p(1.1, 1.50, -1.15), p(-12, -.35, .55), p(-12, -.25, 1.25), 19, 5)


def _no_lamp_in_mud():
    """Đèn đặt dưới mặt bùn ló ra ở góc này thành một đốm sáng nơi chân cọc."""
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.location.z < -1.85:
            o.hide_render = True


def _specks(count, place, size, color, glow):
    """Hạt nhỏ lơ lửng trong nước, gộp một lưới. place(rg) -> (x, y, z)."""
    import bmesh
    rg = np.random.default_rng(11)
    bm = bmesh.new()
    for _ in range(count):
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=size * rg.uniform(.4, 1.6), matrix=Matrix.Translation(Vector(place(rg))))
    me = bpy.data.meshes.new("specks")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(people.flat_mat("specks", color, .5, emit=glow))
    o = bpy.data.objects.new("specks", me)
    collection.objects.link(o)
    return o


def _forged_iron():
    """Sắt rèn đã cũ: sẫm, lỗ chỗ, có vệt gỉ; chỉ bắt sáng ở gờ."""
    m, z, out = new_material("forged_iron")
    p = z.n("ShaderNodeTexCoord").outputs["Object"]
    patches = z.noi(p, 30, 4, .6).outputs[0]
    pits = z.noi(p, 210, 3, .6).outputs[0]
    colour = z.mix(z.ss(patches, .42, .60), (.150, .142, .130), (.120, .066, .036))
    height = z.m("ADD", z.m("MULTIPLY", patches, .0016), z.m("MULTIPLY", pits, .0007))
    bump = z.n("ShaderNodeBump", {"Strength": 1.0, "Distance": 1.0, "Height": height})
    iron = z.n("ShaderNodeBsdfPrincipled", {
        "Base Color": colour, "Metallic": z.ss(patches, .60, .42, .25, .85),
        "Roughness": z.m("MULTIPLY_ADD", patches, .45, .24), "Normal": bump.outputs[0]})
    z.t.links.new(iron.outputs[0], out)
    return m


def _lathe(name, profile, material, segments=40):
    """Vật tròn xoay quanh trục z từ các điểm (bán kính, cao)."""
    turn = [(math.cos(a), math.sin(a)) for a in np.arange(segments) / segments * math.tau]
    points = [(r * c, r * s, h) for r, h in profile for c, s in turn]
    faces = [(k * segments + i, k * segments + (i + 1) % segments, (k + 1) * segments + (i + 1) % segments, (k + 1) * segments + i)
             for k in range(len(profile) - 1) for i in range(segments)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(points, [], faces)
    me.materials.append(material)
    o = bpy.data.objects.new(name, me)
    collection.objects.link(o)
    me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
    me.set_sharp_from_angle(angle=radians(32))
    return o


# đầu bịt gậy: mũi nhọn, một gờ, ống tra cán rỗng (cây gậy đã rút ra)
TIP_PROFILE = [(.0004, .245), (.0045, .228), (.0125, .150), (.0195, .062), (.0250, .056), (.0262, .048), (.0250, .040), (.0215, .034),
               (.0232, -.060), (.0238, -.096), (.0250, -.101), (.0246, -.106), (.0206, -.106), (.0198, -.098), (.0186, .000), (.0004, .012)]


def _staff_tip():
    """Mũi sắt trên gậy phải đúng là cái mũi rồi sẽ chìm: cùng hình tiện, cùng sắt rèn cũ."""
    holder, general = who("tip"), who("THD")
    bpy_scene.frame_set(1)
    bpy.context.view_layer.update()
    for plain in holder.children:
        plain.hide_render = True
    along = holder.matrix_world.to_3x3().inverted() @ (people.hand_pos(general, "l") - people.hand_pos(general, "r"))  # cả cảnh đã xoay theo hướng nắng
    iron = _lathe("staff_tip", TIP_PROFILE, _forged_iron())
    iron.parent = holder
    iron.rotation_mode = "QUATERNION"
    iron.rotation_quaternion = along.to_track_quat("Z", "Y")


def _drop_tip():
    """Biển sâu ngoài khơi 1285: không đáy, không cọc; một vật sắt, bọt khí theo sau, hạt phù sa đứng yên."""
    for o in bpy.data.objects:
        if o.name.startswith(("tia", "dat")):
            o.hide_render = True
    e = bpy.data.objects.new("mui_gay", None)
    collection.objects.link(e)
    _lathe("broken_tip", TIP_PROFILE, _forged_iron()).parent = e
    middle = _tip_at(36)
    firelight(middle + Vector((.25, .35, 1.35)), middle, 26, .9, (.90, 1.0, .74), flicker=0)
    side = Vector((*(HULL_AHEAD * .9 - np.array([HULL_AHEAD[1], -HULL_AHEAD[0]]) * .9), -.25))
    firelight(middle + side, middle, 5, 1.0, (.70, .92, .80), flicker=0)  # đủ thấy cả thân sắt, không bị đứt làm hai khúc
    for f in range(1, FRAME_COUNT + 6, 4):  # vừa rơi vừa lật, mũi nặng nên chúc xuống dần
        t = f / 24
        e.location = _tip_at(f)
        e.rotation_euler = (2.35 + .55 * min(1, t / 2.4) + .10 * math.sin(t * 2.2), .30 * math.cos(t * 1.7), t * .5)
        keyframe(e, "location", f)
        keyframe(e, "rotation_euler", f)
    _specks(420, lambda rg: middle + Vector((rg.uniform(-1.5, 1.5), rg.uniform(-1.5, 1.5), rg.uniform(-1.3, 1.3))), .0011, (.55, .50, .34), .10)
    rg = np.random.default_rng(5)
    for i in range(46):  # bọt khí thoát ra từ mũi sắt, nổi lên
        born = rg.uniform(-20, 60)
        start = _tip_at(max(1, born)) + Vector((rg.normal() * .02, rg.normal() * .02, .05))
        bubble = _specks(1, lambda _: (0, 0, 0), rg.uniform(.0018, .0050), (.80, .92, .78), .35)
        phase = rg.uniform(0, 6)
        for f in range(1, FRAME_COUNT + 6, 6):
            t = max(0, (f - born) / 24)
            bubble.location = start + Vector((.012 * math.sin(t * 9 + phase), .012 * math.cos(t * 8 + phase), .30 * t))
            bubble.scale = (1, 1, .8) if f >= born else (0, 0, 0)
            keyframe(bubble, "location", f)
            keyframe(bubble, "scale", f)


# ---------------------------------------------------------------- danh sách
NIGHT = dict(look="fire")
FLOODED = dict(water=-1.27)  # nước phủ gò bùn: bùn ướt dưới đuốc lấp lánh như thủy tinh vỡ, mặt nước thì soi được lửa
SETUPS = {
    # một đêm: nước cạn, đóng cọc
    ("stake_driving", "mallet"): Setup(_mallet, 1.0, 3.2, clear=.5, after=lambda: (_steady_man(), no_scraps_of_men())),
    ("stake_driving", "foot"): Setup(_stake_foot, .7, 4.0, clear=.5, after=lambda: (_steady_man(), no_scraps_of_men())),
    ("stake_driving", "back"): Setup(_striker_back, 1.0, 4.0, clear=.6, after=lambda: (_steady_man(), field_crowd(18, 54, -8, 9, 16, 26), lift_torches(.45), no_scraps_of_men())),
    ("stake_field", "among"): Setup(_among, 1.1, 4.0, clear=.8, after=lambda: field_crowd(29, 66, -8, 8, 10, 34, 12), meta=dict(water=-1.19)),  # cao hơn FLOODED 8 cm: chỗ này còn mấy gò bùn nhô lên
    ("general_waiting", "back"): Setup(_general_back, .7, 4.0, after=_general_back_field, meta=FLOODED),
    ("general_waiting", "face"): Setup(_general_face, .6, 2.8, after=_general_face_light, meta=FLOODED),
    ("general_waiting", "hands"): Setup(_general_hands, .5, 2.8, meta=FLOODED),
    # con nước: cùng một chỗ đứng, năm mực nước
    ("tide_rising", "bare"): Setup(_water_mark, .4, 5.6, clear=1.6, after=_bare_field, meta=dict(NIGHT, hour=-3.4, water=-1.42, frames=120)),
    ("tide_rising", "half"): Setup(_water_mark, .4, 5.6, clear=1.6, after=_drowning_torches, meta=dict(NIGHT, hour=-1.3, water=-.42, frames=120, light=dict(gain=.014, moon=.40))),
    ("tide_rising", "covered"): Setup(_water_mark, .4, 8, clear=1.6, after=_last_torch, meta=dict(look="mist", hour=6.15, frames=168, light=dict(gain=.30, glow=(1.0, 1.8, 7.0), fog_distance=420.0))),
    ("tide_rising", "emptied"): Setup(_water_mark, .4, 8, clear=1.6, meta=dict(look="overcast", hour=15.2, water=-1.05, frames=120)),
    ("tide_rising", "turning"): Setup(_tips, .5, 8, clear=1.1, after=_bare_tips, meta=dict(look="overcast", hour=9.5, water=.60, frames=144)),
    ("tide_rising", "breaking"): Setup(_tips, .5, 8, clear=1.1, after=_bare_tips, meta=dict(look="overcast", hour=9.6, water=.30, frames=144)),
    # một đời
    ("father_room", "son_back"): Setup(_son_back, .5, 4.0),
    ("father_room", "candle"): Setup(_candle_1251, .3, 2.0),
    ("father_son", "father"): Setup(_father_face, .5, 2.8, after=_father_face_light, meta=dict(candle_height=.60)),
    ("father_son", "son"): Setup(_son_face, .5, 2.8, after=_son_face_light),
    ("father_hands", "hands"): Setup(_father_hands, .5, 2.8, after=_father_lets_go, meta=dict(light=dict(exposure=.95))),
    ("parade", "ranks"): Setup(_ranks, .9, 5.6),
    ("parade", "general"): Setup(_parade_general, .6, 5.6),
    ("tattooed_ranks", "tattoo"): Setup(_tattoo, .8, 2.4, after=_tattoo_voice, meta=dict(turntable=325)),
    ("tattooed_ranks", "row"): Setup(_shout_row, 1.0, 4.0, meta=dict(turntable=40, light=dict(exposure=.30))),
    ("fleet_at_sea", "low"): Setup(_fleet_low, .7, 8, meta=dict(look="break")),
    ("royal_boat", "watch"): Setup(_king_watch, .6, 4.0, after=_general_alone, meta=dict(heading=78.)),
    ("royal_boat", "glance"): Setup(_king_glance, .5, 2.8, after=_king_glance_eyes, meta=dict(heading=78.)),
    ("iron_tip", "hands"): Setup(_tip_hands, .7, 2.8, after=_staff_tip),
    ("iron_tip", "face"): Setup(_tip_face, .5, 2.8, after=_tip_face_light),
    ("campfire", "back"): Setup(_fire_back, .5, 2.8, after=_fire_back_light),
    ("campfire", "servant"): Setup(_servant, .5, 2.8, after=_servant_light),
    ("campfire", "general"): Setup(_fire_general, .5, 2.8, after=_fire_general_light),
    # một ngày: chờ, nhử, mắc cọc
    ("dawn_ambush", "boat"): Setup(_ambush_boat, .8, 5.6),
    ("decoy", "stern"): Setup(_decoy_stern, 1.2, 5.6),
    ("decoy", "look_back"): Setup(_decoy_look_back, 1.2, 5.6, after=_stern_guard, meta=dict(hold_fire=True)),
    ("pursuit", "chase"): Setup(_chase, 1.1, 8, meta=dict(more_ships=[(112, 30, 3, 2), (122, 58, -2, 0), (150, 6, 1, 1), (186, 26, -1, 2), (205, 50, 2, 0), (262, 12, 0, 1), (285, 40, -1, 2), (300, -8, 1, 0)])),
    ("under_hull", "gliding"): Setup(_under_keel, .5, 8, after=_no_lamp_in_mud, meta=dict(frames=96, hour=8.0, glide=True)),
    ("under_hull", "sinking_tip"): Setup(_sinking_tip, .3, 4.0, after=_drop_tip, meta=dict(frames=96, bare=True)),
    ("general_order", "back"): Setup(_order_back, .8, 5.6, meta=dict(stuck=True)),
    ("general_order", "arm"): Setup(_order_arm, .7, 4.0, meta=dict(stuck=True)),
    ("general_order", "still"): Setup(_order_still, .6, 2.8, after=_order_still_light),
    ("ambush_closes", "oars"): Setup(_oars, 1.4, 5.6, after=_no_man_beside_camera),
    ("ambush_closes", "blade"): Setup(_oar_blade, 1.2, 5.6),
    ("arrow_storm", "archers"): Setup(_archers, 1.3, 5.6),
    ("hull_on_stakes", "gripped"): Setup(_gripped, .8, 5.6, clear=1.9, after=_gripped_light),
    ("battle_wide", "quiet"): Setup(_wide_quiet, .4, 8),
    ("red_river", "back"): Setup(_red_river_back, .5, 5.6),
    ("stone_horses", "hooves"): Setup(_hooves, .4, 4.0),
    ("stone_horses", "rows"): Setup(_horse_rows, .5, 5.6),
    ("last_counsel", "king_back"): Setup(_king_back, .5, 4.0, after=_old_light),
    ("last_counsel", "face"): Setup(_old_face, .4, 2.8, after=_old_face_light),
    ("last_counsel", "hands"): Setup(_old_hands, .4, 2.8, after=_old_hands_light, meta=dict(lower=178)),
    ("last_counsel", "candle"): Setup(_candle_1300, .3, 2.0, after=_snuff_candle),
}
