"""Tien ich chung: scene, camera, vat lieu PBR, nuoc, suong, render."""
import bpy, os, math, random, sys
from mathutils import Vector, noise
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A=os.path.join(ROOT,'assets')
def reset(fps=24):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.fps=fps
    w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; return s
def quality(s,w=960,h=402,samples=16,rt=False,exposure=0,look='AgX - Medium High Contrast'):
    s.render.engine='BLENDER_EEVEE'; s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100
    s.eevee.taa_render_samples=samples; s.eevee.use_raytracing=rt; s.eevee.use_shadows=True
    s.eevee.volumetric_tile_size='8'; s.eevee.volumetric_samples=48
    s.render.use_motion_blur=False
    s.view_settings.view_transform='AgX'; s.view_settings.look=look; s.view_settings.exposure=exposure
def sun_az(name):
    import numpy as np
    im=bpy.data.images.load(os.path.join(A,'hdri',name+'.hdr'),check_existing=True); w,h=im.size; a=np.empty(w*h*4,'f'); im.pixels.foreach_get(a); a=a.reshape(h,w,4)[:,:,:3].sum(2)[int(h*.48):]
    b=a.max(0); k=np.convolve(np.r_[b,b],np.ones(9)/9,'same')[:w]; return (int(k.argmax())/w-.5)*-360   # goc (do) tu +X nguoc chieu kim dong ho
def hdri(s,name,strength=1,rot=0,tint=None,sun=None):
    if sun is not None: rot=sun_az(name)-sun   # dat mat troi o phuong vi 'sun' do

    t=s.world.node_tree; N,L=t.nodes,t.links; bg=N['Background'] if 'Background' in N else N.new('ShaderNodeBackground')
    out=next((n for n in N if n.type=='OUTPUT_WORLD'),None) or N.new('ShaderNodeOutputWorld'); L.new(bg.outputs[0],out.inputs[0])
    e=N.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(os.path.join(A,'hdri',name+'.hdr'))
    m=N.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value[2]=math.radians(rot); c=N.new('ShaderNodeTexCoord')
    L.new(c.outputs['Generated'],m.inputs[0]); L.new(m.outputs[0],e.inputs[0])
    if tint:
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; L.new(e.outputs[0],x.inputs[6]); x.inputs[7].default_value=(*tint,1); L.new(x.outputs[2],bg.inputs[0])
    else: L.new(e.outputs[0],bg.inputs[0])
    bg.inputs[1].default_value=strength; return bg
def flatworld(s,col,strength=1):
    bg=s.world.node_tree.nodes.get('Background') or s.world.node_tree.nodes.new('ShaderNodeBackground')
    out=next((n for n in s.world.node_tree.nodes if n.type=='OUTPUT_WORLD'),None) or s.world.node_tree.nodes.new('ShaderNodeOutputWorld')
    s.world.node_tree.links.new(bg.outputs[0],out.inputs[0]); bg.inputs[0].default_value=(*col,1); bg.inputs[1].default_value=strength
def fog(size,loc,density,col=(.8,.85,.9),aniso=.4,falloff=None):
    """Hop suong the tich; falloff = do cao tan dan (m)."""
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.scale=size; o.name='fog'
    m=bpy.data.materials.new('fog'); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; N.clear()
    out=N.new('ShaderNodeOutputMaterial'); v=N.new('ShaderNodeVolumePrincipled'); v.inputs['Color'].default_value=(*col,1); v.inputs['Density'].default_value=density; v.inputs['Anisotropy'].default_value=aniso; L.new(v.outputs[0],out.inputs['Volume'])
    if falloff:
        g=N.new('ShaderNodeNewGeometry'); s=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],s.inputs[0])
        r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value=0; r.inputs[2].default_value=falloff; r.inputs[3].default_value=density; r.inputs[4].default_value=0; L.new(s.outputs[2],r.inputs[0]); L.new(r.outputs[0],v.inputs['Density'])
    o.data.materials.append(m); return o
def sun(rot,strength,col=(1,.9,.75),angle=1):
    l=bpy.data.lights.new('sun','SUN'); l.energy=strength; l.color=col; l.angle=math.radians(angle); o=bpy.data.objects.new('sun',l); o.rotation_euler=[math.radians(r) for r in rot]; bpy.context.collection.objects.link(o); return o
def light(kind,loc,energy,col=(1,1,1),size=1,target=None,blend=.5,spot=60):
    l=bpy.data.lights.new(kind,kind); l.energy=energy; l.color=col
    if kind=='AREA': l.size=size
    if kind in('POINT','SPOT'): l.shadow_soft_size=size
    if kind=='SPOT': l.spot_size=math.radians(spot); l.spot_blend=blend
    o=bpy.data.objects.new(kind,l); o.location=loc; bpy.context.collection.objects.link(o)
    if target is not None: o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
def flicker(l,base,amt=.25,f0=1,f1=300,step=2,seed=0):
    r=random.Random(seed)
    for f in range(f0,f1,step): l.data.energy=base*(1+r.uniform(-amt,amt)); l.data.keyframe_insert('energy',frame=f)
def camera(s,keys,lens=35,fstop=None,shake=0,ease='BEZIER'):
    """keys: [(frame,pos,target[,lens,focusdist])]. Rack focus theo target neu co fstop."""
    c=bpy.data.cameras.new('cam'); o=bpy.data.objects.new('cam',c); s.collection.objects.link(o); s.camera=o; c.lens=lens; c.sensor_width=36; c.clip_end=20000; c.clip_start=.03
    t=bpy.data.objects.new('camT',None); s.collection.objects.link(t); k=o.constraints.new('TRACK_TO'); k.target=t; k.track_axis='TRACK_NEGATIVE_Z'; k.up_axis='UP_Y'
    for key in keys:
        f,p,q=key[:3]; o.location=p; t.location=q; o.keyframe_insert('location',frame=f); t.keyframe_insert('location',frame=f)
        if len(key)>3 and key[3]: c.lens=key[3]; c.keyframe_insert('lens',frame=f)
        if fstop:
            c.dof.focus_distance=key[4] if len(key)>4 else (Vector(p)-Vector(q)).length; c.dof.keyframe_insert('focus_distance',frame=f)
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop
    if shake:
        for idx in range(3):
            fc=fcurve(t,'location',idx)
            if fc: n=fc.modifiers.new('NOISE'); n.strength=shake; n.scale=22; n.phase=idx*37
    return o
def fcurves(idb):
    a=idb.animation_data and idb.animation_data.action
    if not a: return []
    r=[]
    for ly in a.layers:
        for st in ly.strips:
            for cb in st.channelbags: r+=list(cb.fcurves)
    return r
def fcurve(o,path,i): return next((f for f in fcurves(o) if f.data_path==path and f.array_index==i),None)
def linear(o):
    for f in fcurves(o):
        for k in f.keyframe_points: k.interpolation='LINEAR'
def pbr(name,tex,scale=1,tint=None,rough=None,bump=1,box=True,coord='Object'):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; m.use_fake_user=True; N,L=m.node_tree.nodes,m.node_tree.links; b=N['Principled BSDF']
    c=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; L.new(c.outputs[coord],mp.inputs[0])
    def im(suf,cs):
        t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.join(A,'tex',f'{tex}_{suf}.jpg'),check_existing=True); t.image.colorspace_settings.name=cs
        if box: t.projection='BOX'; t.projection_blend=.25
        L.new(mp.outputs[0],t.inputs[0]); return t.outputs[0]
    d=im('diff','sRGB')
    if tint: x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; L.new(d,x.inputs[6]); x.inputs[7].default_value=(*tint,1); d=x.outputs[2]
    L.new(d,b.inputs['Base Color'])
    if rough is None: L.new(im('rough','Non-Color'),b.inputs['Roughness'])
    else: b.inputs['Roughness'].default_value=rough
    g=N.new('ShaderNodeRGBToBW'); L.new(d,g.inputs[0]); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5*bump; bp.inputs['Distance'].default_value=.03/scale if scale>1 else .03; L.new(g.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    return m
def water(size=600,res=200,col=(.05,.045,.03),wave=.12,scale=1,rough=.08,speed=1,frames=400,loc=(0,0,0),z=0):
    """Mat song phu sa: luoi + song dich chuyen trong shader (4D noise) + bump."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=res,y_subdivisions=res,size=size,location=(loc[0],loc[1],z)); o=bpy.context.object; o.name='water'
    for p in o.data.polygons: p.use_smooth=True
    m=bpy.data.materials.new('water'); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; b=N['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['IOR'].default_value=1.33
    g=N.new('ShaderNodeNewGeometry'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,.45,1); L.new(g.outputs['Position'],mp.inputs[0]); hs=[]
    for sc,w,det in((.35*scale,1,3),(2.2*scale,.35,4),(9*scale,.08,3)):
        n=N.new('ShaderNodeTexNoise'); n.noise_dimensions='4D'; n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=det; L.new(mp.outputs[0],n.inputs['Vector'])
        n.inputs['W'].default_value=0; n.inputs['W'].keyframe_insert('default_value',frame=1); n.inputs['W'].default_value=speed*frames/24*(.35+sc*.12); n.inputs['W'].keyframe_insert('default_value',frame=frames)
        x=N.new('ShaderNodeMath'); x.operation='MULTIPLY'; x.inputs[1].default_value=w; L.new(n.outputs[0],x.inputs[0]); hs.append(x.outputs[0])
    linear(m.node_tree)
    a1=N.new('ShaderNodeMath'); L.new(hs[0],a1.inputs[0]); L.new(hs[1],a1.inputs[1]); a2=N.new('ShaderNodeMath'); L.new(a1.outputs[0],a2.inputs[0]); L.new(hs[2],a2.inputs[1])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=1; bp.inputs['Distance'].default_value=wave; L.new(a2.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    o.data.materials.append(m); return o
def inst(src,loc,rot=(0,0,0),scale=1,name=None):
    o=bpy.data.objects.new(name or src.name+'_i',src.data); o.location=loc; o.rotation_euler=rot; o.scale=(scale,)*3 if isinstance(scale,(int,float)) else scale
    for m in src.modifiers: pass
    bpy.context.collection.objects.link(o); return o
def coll_inst(coll,loc,rot=(0,0,0),scale=1):
    o=bpy.data.objects.new(coll.name+'_i',None); o.instance_type='COLLECTION'; o.instance_collection=coll; o.location=loc; o.rotation_euler=rot; o.scale=(scale,)*3; bpy.context.scene.collection.objects.link(o); return o
class into:
    """with into('ten') as c: moi object tao ra nam trong collection an."""
    def __init__(s,name,hidden=True): s.c=bpy.data.collections.new(name); s.h=hidden
    def __enter__(s):
        sc=bpy.context.scene; sc.collection.children.link(s.c); s.prev=bpy.context.view_layer.active_layer_collection
        bpy.context.view_layer.active_layer_collection=next(l for l in bpy.context.view_layer.layer_collection.children if l.collection==s.c); return s.c
    def __exit__(s,*a):
        bpy.context.view_layer.active_layer_collection=s.prev
        if s.h: next(l for l in bpy.context.view_layer.layer_collection.children if l.collection==s.c).exclude=True
def argv(k,d=None):
    a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for x in a:
        if x.startswith(k+'='): return x.split('=',1)[1]
    return d
def render(s,shot,frames,outdir):
    """mode=still -> 3 khung kiem tra; mode=anim -> chuoi JPG."""
    still=argv('mode','still')=='still'; s.frame_start=1; s.frame_end=frames
    s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=93
    if still:
        for f in [int(x) for x in argv('frames',f'{max(1,frames//8)},{frames*7//8}').split(',')]:
            s.frame_set(f); s.render.filepath=os.path.join(outdir,'stills',f'{shot}_{f:04d}.jpg'); bpy.ops.render.render(write_still=True)
    else:
        s.render.filepath=os.path.join(outdir,'frames',shot,'f_'); s.render.use_overwrite=False; bpy.ops.render.render(animation=True)
    print('DONE',shot,flush=True)
