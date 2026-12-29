"""blender -b --python tools/view_neck.py : neck/cap close-ups through the photo cameras -> render/stills/nk_*.png"""
import bpy,json,os,sys,math,numpy as np; EP=os.path.abspath(os.path.join(os.path.dirname(__file__),'..')); sys.path.insert(0,os.path.join(EP,'..','lib')); import core as C; from mathutils import Vector
s=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
with bpy.data.libraries.load(EP+'/models/statue.blend') as (a,b): b.objects=a.objects
[s.collection.objects.link(o) for o in b.objects if o.type=='MESH']
C.hdri(s,'kloofendal_48d_partly_cloudy_puresky',.9); C.quality(s,700,700,24); s.view_settings.look='AgX - Medium High Contrast'; s.render.film_transparent=True; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'
C.sun((48,0,-25),3.4); ref=json.load(open(EP+'/data/melinh/statue_ref.json'))['user']
for k,u,v,sz,off in(('n3',935,345,310,(.5,0,-1.1)),('n4',290,170,125,(.3,.3,-1.2)),('s2',520,170,215,(-.5,0,-1.0)),('s3',310,205,200,(.4,0,-1.1))):
    V=ref[k]; R=np.array(V['R']); c=np.array(V['c']); d=R.T@np.array([(u-V['w']/2)/V['f'],(v-V['h']/2)/V['f'],1.]); d/=np.linalg.norm(d); cam=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',cam); s.collection.objects.link(o); o.location=c.tolist(); o.rotation_euler=Vector(d.tolist()).to_track_quat('-Z','Y').to_euler(); cam.angle=2*math.atan(sz/2/V['f']); cam.clip_end=500; s.camera=o
    for l in bpy.data.objects:
        if l.type=='LIGHT' and l.data.type=='SUN': l.rotation_euler=(Vector(d.tolist())+Vector(off)).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=f'{EP}/render/stills/nk_{k}.png'; bpy.ops.render.render(write_still=True)
