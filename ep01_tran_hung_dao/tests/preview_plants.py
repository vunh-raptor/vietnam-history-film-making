import bpy,sys,os,math; R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); sys.path.insert(0,os.path.join(R,'lib')); import core
s=core.reset(); PLANTS=R+'/assets/plants'; x=0
bpy.ops.mesh.primitive_plane_add(size=600); 
for a in sorted(os.listdir(PLANTS)):
    with bpy.data.libraries.load(f'{PLANTS}/{a}/{a}.blend') as (f,t): t.objects=f.objects
    for o in t.objects:
        if o is None or o.type!='MESH': continue
        me=o.data; b=[tuple(v) for v in o.bound_box]; print('OBJ',a,o.name,len(me.polygons),[round(v,2) for v in o.dimensions],'loc',[round(v,2) for v in o.location],[m.name for m in me.materials],[m.type for m in o.modifiers],'par',o.parent and o.parent.name)
        s.collection.objects.link(o); mn=min(p[0] for p in b)*o.scale.x; o.parent=None; o.location=(x-mn,0,0); x+=o.dimensions.x+1.2
    print('X',a,round(x,1))
core.hdri(s,'kloofendal_48d_partly_cloudy_puresky',1.1,sun=60); core.sun((36,0,125),2,(1,.95,.87),1.2); core.quality(s,2400,700,24,True)
W=x
for i in range(3): 
    w=W/3; core.camera(s,[(1,(w*(i+.5),-w*1.1,8),(w*(i+.5),0,7))],lens=36*1.08); s.render.filepath=f'{R}/ep01_tran_hung_dao/render/stills/plants_{i}.jpg'; s.render.image_settings.file_format='JPEG'; bpy.ops.render.render(write_still=True)
