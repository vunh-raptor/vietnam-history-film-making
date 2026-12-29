"""Duong don canh: la bay, la rung, co gan va suong cua thanh pho mua thu duoc rai doc theo duong nay (dressing_path.py). May quay cua phim o scenes/flight."""
from mathutils import Quaternion,Matrix
sys.path.insert(0,HERE)
import dressing_path as LD; LAC=LD.build(tuple(s['lac_c0']) if 'lac_c0' in s else (ST.x+SO.x,ST.y+SO.y)); gsm=LD.gaussian_smooth; RP,DR,NF=LAC['R'],LAC['D'],LAC['NF']; TG_=lambda t:int(t*24)+1
bf=lambda t: max(1,int(np.interp(t,[0,.02,.25,.42,.5,.82,.85,1],[1,50,TG_(12.5),TG_(25.2),TG_(26),TG_(33.4),TG_(34.2),NF])))
RQ=RP[:TG_(33.2)]      # dai lua la bam theo duong bay toi truoc tuong roi cuon len
_co=bpy.data.objects.get('bay')
if _co: _cd=_co.data; _co.animation_data_clear(); _cd.animation_data_clear()
else: _cd=bpy.data.cameras.new('bay'); _co=bpy.data.objects.new('bay',_cd); s.collection.objects.link(_co)
s.camera=_co; _cd.clip_end=20000; _cd.clip_start=.03; _co.rotation_mode='QUATERNION'; _pq=None; QC=[]
for i in range(NF):
    q=Vector(DR[i]).to_track_quat('-Z','Y')@Quaternion((0,0,1),float(LAC['roll'][i]))
    if _pq and _pq.dot(q)<0: q.negate()
    _pq=q; QC.append(q.copy()); _co.location=RP[i]; _co.rotation_quaternion=q; _cd.lens=float(LAC['lens'][i]); _co.keyframe_insert('location',frame=i+1); _co.keyframe_insert('rotation_quaternion',frame=i+1); _cd.keyframe_insert('lens',frame=i+1)
C.linear(_co); C.linear(_cd) if _cd.animation_data else 0
s.frame_set(1); bpy.context.view_layer.update()
if C.argv('chk','0')=='1':
    _dg=bpy.context.evaluated_depsgraph_get()
    for i in range(0,NF-2,2):
        d=Vector(RP[i+2]-RP[i]); h=s.ray_cast(_dg,Vector(RP[i]),d.normalized(),distance=d.length+.6) if d.length>.01 else (0,)
        if h[0]: print('XUYEN',i+1,h[4].name,[round(v,1) for v in h[1]],flush=True)
        for v in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,-1)):
            h=s.ray_cast(_dg,Vector(RP[i]),Vector(v),distance=.35 if v[2] else 1.)
            if h[0]: print('SAT',i+1,h[4].name,flush=True); break
print('LAC',NF,'khung',flush=True)
