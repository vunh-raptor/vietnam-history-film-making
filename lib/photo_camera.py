"""Blender camera placed exactly where a Mapillary photo was taken (metres, x east, y north, origin 10.77546,106.70665)."""
import bpy,json,math,os,numpy as np
from mathutils import Matrix
D=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'ep01_tran_hung_dao','data','melinh')
LA,LO=10.77546,106.70665; _M=None
def meta(k):
    global _M
    if _M is None: _M={i['id']:i for i in json.load(open(D+'/mly_meta.json'))}
    return _M[k] if k in _M else next(v for i,v in _M.items() if i.endswith(k) and os.path.exists(f'{D}/img/{i}.jpg'))
def R(i):
    r=np.array(i['computed_rotation']); a=np.linalg.norm(r); k=r/a; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def C(i): g=i['computed_geometry']['coordinates']; return np.array([(g[0]-LO)*111320*math.cos(math.radians(LA)),(g[1]-LA)*110574,i.get('computed_altitude',0)])
def _mk(name,rot,loc,lens):
    c=bpy.data.cameras.new(name); o=bpy.data.objects.new(name,c); bpy.context.scene.collection.objects.link(o); c.sensor_width=36; c.sensor_fit='HORIZONTAL'; c.lens=lens; c.clip_end=5000; c.clip_start=.1
    m=Matrix.Identity(4)
    for r in range(3):
        for k in range(3): m[r][k]=rot[r][k]
        m[r][3]=loc[r]
    o.matrix_world=m; bpy.context.scene.camera=o; return o
def flat(k,width=900):
    i=meta(k); s=bpy.context.scene; w,h=i['width'],i['height']; f=(i.get('camera_parameters') or [.8])[0]
    o=_mk('photo',R(i).T@np.diag([1,-1,-1]),C(i),f*max(w,h)/w*36); s.render.resolution_x=width; s.render.resolution_y=int(width*h/w); return i['id']
def persp(k,yaw,pitch,fov,w=1600,h=1000):
    y,p=math.radians(yaw),math.radians(pitch); F=np.array([math.sin(y)*math.cos(p),math.cos(y)*math.cos(p),math.sin(p)]); Rr=np.array([math.cos(y),-math.sin(y),0]); U=np.cross(Rr,F)
    o=_mk('pano',np.stack([Rr,U,-F],1),C(meta(k)),18/math.tan(math.radians(fov/2))); s=bpy.context.scene; s.render.resolution_x=w; s.render.resolution_y=h; return o
