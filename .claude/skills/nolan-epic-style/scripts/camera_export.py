"""Xuất đường máy quay từ Blender để check_camera.py đo. Hai cách dùng:

1. File .blend:   blender -b canh.blend --python camera_export.py -- ra.json [bước]
2. Cảnh dựng bằng script (như dự án này): cuối script, sau khi máy quay đã có keyframe:
       exec(compile(open('<đường dẫn>/camera_export.py', encoding='utf8').read(), 'camera_export.py', 'exec'))
       export_camera(bpy.context.scene, 'ra.json', step=4)

Mỗi khung mẫu ghi vị trí, hướng, tiêu cự, độ nghiêng và khoảng cách tới vật ở lưới 5x3 điểm ảnh (bắn tia thật vào cảnh)."""
import bpy, json, sys, math
from mathutils import Vector


def export_camera(s, out, step=4, f0=None, f1=None, grid=(5, 3), far=5000., skip=()):
    f0, f1 = f0 or s.frame_start, f1 or s.frame_end; r = s.render; W, H = r.resolution_x, r.resolution_y; F = []
    for f in range(f0, f1 + 1, step):
        for g in ((f, f + 1) if f < f1 else (f - 1, f)):      # hai khung liền nhau để đo chuyển động thật từng khung
            s.frame_set(g); o = s.camera; M = o.matrix_world; c = o.data; q = M.to_quaternion(); k = c.sensor_width / c.lens
            rec = dict(f=g, p=[round(v, 4) for v in M.translation], q=[round(v, 7) for v in q], lens=round(c.lens, 3), sensor=c.sensor_width,
                       fstop=round(c.dof.aperture_fstop, 2) if c.dof.use_dof else 0, focus=round(c.dof.focus_distance, 3), shutter=round(r.motion_blur_shutter, 3) if r.use_motion_blur else 0)
            if g in (f, f1 - 1):
                dg = bpy.context.evaluated_depsgraph_get(); D = []
                for j in range(grid[1]):
                    for i in range(grid[0]):
                        x, y = ((i + .5) / grid[0] - .5), ((j + .5) / grid[1] - .5) * H / W; v = (M.to_3x3() @ Vector((x * k, y * k, -1))).normalized(); a = M.translation.copy(); t = 0.
                        for _ in range(6):      # bỏ qua sương, hạt, vật được khai trong skip
                            h = s.ray_cast(dg, a, v, distance=far)
                            if not h[0]: t = far; break
                            t = (h[1] - M.translation).length
                            if not any(h[4].name.startswith(n) for n in skip): break
                            a = h[1] + v * .02
                        D.append(round(t, 2))
                rec['d'] = D
            F.append(rec)
    json.dump(dict(fps=r.fps, w=W, h=H, grid=list(grid), step=step, frames=F), open(out, 'w')); print('CAMERA', out, len(F), 'khung mau', flush=True)


if __name__ == '__main__' and '--' in sys.argv and not globals().get('KHONG_CHAY'):
    a = sys.argv[sys.argv.index('--') + 1:]
    if a and a[0].endswith('.json'): export_camera(bpy.context.scene, a[0], int(a[1]) if len(a) > 1 else 4)
