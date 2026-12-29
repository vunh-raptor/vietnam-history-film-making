"""blender -b models/statue.blend --python tools/view_sides.py : render the statue from s1,s2,s3 cameras -> render/stills/sv_s*.png"""
import bpy,json,os,sys,math; EP=os.path.abspath(os.path.join(os.path.dirname(__file__),'..')); sys.path.insert(0,os.path.join(EP,'..','lib')); import core as C; from mathutils import Vector
s=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
with bpy.data.libraries.load(EP+'/models/statue.blend') as (a,b): b.objects=a.objects
[s.collection.objects.link(o) for o in b.objects if o.type=='MESH']
C.hdri(s,'kloofendal_48d_partly_cloudy_puresky',1.0); C.quality(s,1350,1350,16); s.view_settings.look='AgX - Medium High Contrast'; s.render.film_transparent=True; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'
sun=C.sun((48,0,-25),2.6); ref=json.load(open(EP+'/data/melinh/statue_ref.json'))['user']
for k in('s1','s2','s3'):
    v=ref[k]; c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); s.collection.objects.link(o); o.location=v['eye']; o.rotation_euler=(Vector(v['target'])-Vector(v['eye'])).to_track_quat('-Z','Y').to_euler(); c.angle=v['fov']; c.clip_end=500; s.camera=o
    d=(Vector(v['target'])-Vector(v['eye'])).normalized()+Vector((0,0,-.7))
    for l in bpy.data.objects:
        if l.type=='LIGHT' and l.data.type=='SUN': l.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    s.render.filepath=f'{EP}/render/stills/sv_{k}.png'; bpy.ops.render.render(write_still=True)
