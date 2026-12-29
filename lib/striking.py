"""Động tác vung vồ đóng cọc: vồ đi theo quỹ đạo tính trước nên luôn nện đúng đầu cọc, hai bàn tay bám theo cán.

Làm ngược lại (đặt dáng tay rồi cho vồ chạy theo tay) thì hỏng: hai tay chỉ cách nhau 17 cm, lệch 2 cm ở tay đã thành
hơn 10 cm ở đầu vồ. Góc xoay ghi bằng quaternion ở mọi khung, vì góc Euler nhảy vòng giữa hai khóa làm cán vồ lật đi một khung."""
import math

import bpy
from mathutils import Matrix, Quaternion, Vector

import people

GRIP_TO_HEAD = .62  # từ giữa hai bàn tay tới tâm đầu vồ (mét)
HANDS_APART = .085  # nửa khoảng cách hai bàn tay trên cán
HEAD_HALF, HEAD_RADIUS = .19, .105  # khúc gỗ chừng 10 kg, nện bằng mặt đầu
RAISED, LEVEL = math.radians(128), math.radians(9)  # góc cán vồ so với phương ngang: vắt ra sau đầu, và lúc chạm cọc
REACH_UP, HANDS_UP = .43, math.radians(74)  # hai tay lúc giơ cao, tính từ giữa hai vai
WRIST_BEND = math.radians(32)  # cổ tay chỉ bẻ được chừng này; phần còn lại cán nằm chéo trong lòng bàn tay
FALL, REST, LIFT, WINDUP = 8, 7, 25, 9  # số khung: giáng xuống, nằm lại trên đầu cọc, nhấc lên, vươn thêm trước khi giáng


def build_mallet(beam, head_material, handle_material):
    """Vật rỗng gốc ở tâm đầu vồ. Trục +Y chạy dọc cán về phía tay, trục Z là trục khúc gỗ (hướng nện là −Z)."""
    pivot = bpy.data.objects.new("mallet", None)
    bpy.context.collection.objects.link(pivot)
    parts = [beam((0, 0, -HEAD_HALF), (0, 0, HEAD_HALF), HEAD_RADIUS, head_material, 18), beam((0, -.12, 0), (0, GRIP_TO_HEAD + HANDS_APART + .14, 0), .021, handle_material, 10)]
    for part in parts:
        part.parent = pivot
    pivot.rotation_mode = "QUATERNION"
    return pivot


def swing_progress(frame, hits):
    """0 = vồ giơ cao, 1 = vồ nằm trên đầu cọc. Giáng nhanh dần, nhấc chậm và nặng."""
    for hit in hits:
        if hit - FALL <= frame <= hit:
            return ((frame - hit + FALL) / FALL) ** 2.3
        if hit < frame <= hit + REST:
            return 1.
        if hit + REST < frame < hit + REST + LIFT:
            t = (frame - hit - REST) / LIFT
            return 1 - t * t * t * (t * (6 * t - 15) + 10)
    return 0.


def windup(frame, hits):
    """0..1..0 quanh lúc bắt đầu giáng: vồ ngả thêm ra sau, để chỗ dừng trên cao không đứng khựng."""
    return max((math.cos(math.pi / 2 * (frame - hit + FALL) / WINDUP) ** 2 for hit in hits if abs(frame - hit + FALL) < WINDUP), default=0.)


def _continuous(quaternion, previous):
    if previous is not None and quaternion.dot(previous) < 0:
        quaternion.negate()
    return quaternion


def _across(v, axis):
    return (v - axis * v.dot(axis)).normalized()


def _roll(rig, side, handle, axis, palm_to):
    """Góc cần xoay bàn tay quanh trục của nó để ngón khép quanh cán, lòng bàn tay quay về phía palm_to."""
    bones = rig.pose.bones
    knuckle = bones["middle_01_" + side]
    fold, bar = _across(knuckle.matrix.to_3x3().col[0], axis), _across(handle, axis)
    palm = _across((knuckle.head + bones["middle_02_" + side].tail) / 2 - bones["hand_" + side].head, axis)
    turns = [math.atan2(axis.dot(fold.cross(b)), fold.dot(b)) for b in (bar, -bar)]
    return max(turns, key=lambda t: (Quaternion(axis, t) @ palm).dot(palm_to))


def _wrap(rig, side, along, palm_to):
    """Xoay cẳng tay và cổ tay cho các ngón khép quanh cán, bàn tay ngả về hướng vuông góc với cán."""
    to_rig = rig.matrix_world.to_3x3().inverted()
    handle, palm_to = (to_rig @ along).normalized(), (to_rig @ palm_to).normalized()
    forearm, hand = rig.pose.bones["lowerarm_" + side], rig.pose.bones["hand_" + side]
    straight = (hand.head - forearm.head).normalized()
    square = _across(straight, handle)
    pointing = straight.slerp(square, min(1., WRIST_BEND / max(straight.angle(square), 1e-4)))
    people.aim(rig, "hand_" + side, pointing)
    bpy.context.view_layer.update()
    people.aim(rig, "lowerarm_" + side, hand.head - forearm.head, _roll(rig, side, handle, pointing, palm_to) * .5)
    people.aim(rig, "hand_" + side, pointing)
    bpy.context.view_layer.update()
    people.aim(rig, "hand_" + side, pointing, _roll(rig, side, handle, pointing, palm_to))


def _hold(rig, side, wanted, along, palm_to, pole):
    """Đưa giữa lòng bàn tay tới đúng điểm trên cán; reach() nhắm cổ tay nên phải bù vài lần. Trả về quãng còn lệch."""
    target = wanted.copy()
    for _ in range(8):
        people.reach(rig, side, target, pole)
        _wrap(rig, side, along, palm_to)
        off = wanted - people.hand_pos(rig, side)
        if off.length < .004:
            break
        target = target + off
    return off.length


def strike(rig, mallet, hits, stake_top, frames):
    """Cho rig vung vồ. hits: các khung vồ chạm cọc; stake_top(khung) -> đỉnh cọc lúc ấy; frames: số khung của cảnh.

    Thân người (gập lưng, dồn chân) phải được khóa sẵn bằng people.animate; ở đây chỉ khóa hai cánh tay và vồ."""
    scene = bpy.context.scene
    hidden = [o for o in rig.children_recursive if o.type != "EMPTY" and not o.hide_viewport]
    for o in hidden:  # chỉ cần xương; tắt lưới da, tóc cho mỗi khung khỏi tính lại
        o.hide_viewport = True
    arms = [f"{bone}_{side}" for bone in ("upperarm", "lowerarm", "hand") for side in "lr"]
    before, turn, worst = {}, None, (0., 0)
    try:
        for frame in range(1, frames + 2):
            scene.frame_set(frame)
            top = Vector(stake_top(frame))
            to_stake = Vector((top.x - rig.matrix_world.translation.x, top.y - rig.matrix_world.translation.y, 0)).normalized()
            world = rig.matrix_world
            shoulders = world @ ((rig.pose.bones["upperarm_l"].head + rig.pose.bones["upperarm_r"].head) / 2)
            s = swing_progress(frame, hits)
            # lúc chạm: tâm đầu vồ ngay trên đỉnh cọc, cán gần nằm ngang
            down_along = to_stake * math.cos(LEVEL) + Vector((0, 0, math.sin(LEVEL)))
            grip_down = top + Vector((0, 0, HEAD_HALF + .004)) - down_along * GRIP_TO_HEAD
            arm = grip_down - shoulders
            radius_down, angle_down = math.hypot(arm.z, arm.dot(to_stake)), math.atan2(arm.z, arm.dot(to_stake))
            # lúc giơ: tay trên trán, đầu vồ vắt ra sau; tay đi trước, đầu vồ theo sau
            radius, angle = REACH_UP + (radius_down - REACH_UP) * s, HANDS_UP + (angle_down - HANDS_UP) * s ** .85
            handle = RAISED + (LEVEL - RAISED) * s ** 1.25 + math.radians(11) * windup(frame, hits) * (1 - s)
            across = arm - to_stake * arm.dot(to_stake) - Vector((0, 0, arm.z))
            grip = shoulders + across * s + (to_stake * math.cos(angle) + Vector((0, 0, math.sin(angle)))) * radius if s < 1 else grip_down
            along = to_stake * math.cos(handle) + Vector((0, 0, math.sin(handle)))
            face = to_stake * -math.sin(handle) + Vector((0, 0, math.cos(handle)))  # trục khúc gỗ, vuông góc với cán
            side = along.cross(face)
            for hand, sign in (("l", 1), ("r", -1)):
                people.grip(rig, hand, 80)
                body = world.to_3x3()
                inward = body @ Vector((-sign, 0, 0))  # hai lòng bàn tay quay vào nhau và đẩy theo hướng nện
                elbow = body @ Vector((sign, -.7, 0)).lerp(Vector((sign * .6, 0, -1)), s)  # giơ cao: khuỷu mở ra trước; chạm cọc: khuỷu hạ xuống
                off = _hold(rig, hand, grip + along * HANDS_APART * sign, along, inward - face * .5, elbow)
                worst = max(worst, (off, frame))
            basis = Matrix((-side, -along, face)).transposed()  # cột: X, Y (về phía tay), Z
            turn = _continuous(basis.to_quaternion(), turn)
            mallet.location, mallet.rotation_quaternion = grip + along * GRIP_TO_HEAD, turn
            mallet.keyframe_insert("location", frame=frame)
            mallet.keyframe_insert("rotation_quaternion", frame=frame)
            for name in arms:
                bone = rig.pose.bones[name]
                if bone.rotation_mode == "QUATERNION":
                    before[name] = _continuous(bone.rotation_quaternion.copy(), before.get(name))
                    bone.rotation_quaternion = before[name]
                    bone.keyframe_insert("rotation_quaternion", frame=frame)
                else:
                    bone.keyframe_insert("rotation_euler", frame=frame)
    finally:
        for o in hidden:
            o.hide_viewport = False
        scene.frame_set(1)
    print(f"VO tay lech can nhieu nhat {worst[0] * 100:.1f} cm (khung {worst[1]})")  # trên 3 cm là cọc nằm ngoài tầm tay: đưa người lại gần
