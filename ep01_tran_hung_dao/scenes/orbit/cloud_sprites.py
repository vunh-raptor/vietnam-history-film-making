"""May tich o chan troi: dung khoi the tich that trong Cycles, chup thanh anh co nen trong suot, anh nang dung huong cua canh. blender -b --python cloud_sprites.py -- i=0,1,2,3,4"""
import sys,os,math; EP=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); sys.path[:0]=[os.path.join(EP,'..','lib')]
import bpy,numpy as np,core; from mathutils import Vector
AZS=[-101,-79,-58,-37,-14]; SAZ,SEL=274.8,17.4
for i in [int(v) for v in core.argv('i','0,1,2,3,4').split(',')]:
    s=core.reset(); R=np.random.default_rng(70+i); az=AZS[i]; rel=math.radians(SAZ-az); S=Vector((math.sin(rel)*math.cos(math.radians(SEL)),math.cos(rel)*math.cos(math.radians(SEL)),math.sin(math.radians(SEL))))      # may nhin theo +y
    n=int(R.integers(9,13)); xs=np.sort(R.uniform(-1.55,1.55,n)); hs=(.25+.75*np.exp(-((xs-R.uniform(-.6,.6))/.75)**2))*R.uniform(.7,1.05,n); B=[(x,R.uniform(-.35,.35),h*.42,max(.17,h*.46)) for x,h in zip(xs,hs)]+[(x+R.uniform(-.12,.12),R.uniform(-.25,.25),h*.86,h*.27) for x,h in zip(xs,hs) if h>.55]
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,.55)); o=bpy.context.object; o.scale=(4.4,1.8,1.5); m=bpy.data.materials.new('v'); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; N.clear(); out=N.new('ShaderNodeOutputMaterial'); g=N.new('ShaderNodeNewGeometry'); P=g.outputs['Position']
    def M(op,a,b=0.,c=0.):
        q=N.new('ShaderNodeMath'); q.operation=op
        for k,v in enumerate((a,b,c)):
            if hasattr(v,'is_output'): L.new(v,q.inputs[k])
            else: q.inputs[k].default_value=v
        return q.outputs[0]
    f=None
    for x,y,z,r in B:      # hop cac khoi cau meo: 1 - |p-c|/r
        a=N.new('ShaderNodeVectorMath'); a.operation='SUBTRACT'; L.new(P,a.inputs[0]); a.inputs[1].default_value=(x,y,z); b=N.new('ShaderNodeVectorMath'); b.operation='MULTIPLY'; L.new(a.outputs[0],b.inputs[0]); b.inputs[1].default_value=(1/r,1/r,1/(r*.92)); l=N.new('ShaderNodeVectorMath'); l.operation='LENGTH'; L.new(b.outputs[0],l.inputs[0]); v=M('SUBTRACT',1.,l.outputs['Value']); v=M('MULTIPLY',v,r*2.2); f=v if f is None else M('SMOOTH_MAX',f,v,.10)
    def noi(sc,d,off): q=N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=sc; q.inputs['Detail'].default_value=d; q.inputs['Roughness'].default_value=.56; w=N.new('ShaderNodeVectorMath'); L.new(P,w.inputs[0]); w.inputs[1].default_value=(off,i*3.1,0); L.new(w.outputs[0],q.inputs['Vector']); return M('SUBTRACT',q.outputs[0],.5)
    f=M('ADD',f,M('ADD',M('MULTIPLY',noi(3.2,2,0),.75),M('MULTIPLY',noi(9.5,5,9),.62))); sz=N.new('ShaderNodeSeparateXYZ'); L.new(P,sz.inputs[0]); fl=N.new('ShaderNodeMapRange'); fl.interpolation_type='SMOOTHSTEP'; fl.inputs[1].default_value=.02; fl.inputs[2].default_value=.16; L.new(sz.outputs[2],fl.inputs[0]); dn=N.new('ShaderNodeMapRange'); dn.interpolation_type='SMOOTHSTEP'; dn.inputs[1].default_value=.02; dn.inputs[2].default_value=.22; L.new(f,dn.inputs[0])
    vp=N.new('ShaderNodeVolumeScatter'); vp.inputs['Color'].default_value=(.995,.99,.985,1); vp.inputs['Anisotropy'].default_value=.45; L.new(M('MULTIPLY',M('MULTIPLY',dn.outputs[0],fl.outputs[0]),42.),vp.inputs['Density']); L.new(vp.outputs[0],out.inputs['Volume']); o.data.materials.clear(); o.data.materials.append(m)
    l=bpy.data.lights.new('s','SUN'); l.energy=7.5; l.color=(1,.70,.44); l.angle=.02; lo=bpy.data.objects.new('s',l); s.collection.objects.link(lo); lo.rotation_euler=(-S).to_track_quat('-Z','Y').to_euler()
    w=s.world.node_tree; bg=next(n_ for n_ in w.nodes if n_.type=='BACKGROUND'); tc=w.nodes.new('ShaderNodeTexCoord'); sx=w.nodes.new('ShaderNodeSeparateXYZ'); rp=w.nodes.new('ShaderNodeValToRGB'); w.links.new(tc.outputs['Generated'],sx.inputs[0]); w.links.new(sx.outputs[2],rp.inputs[0]); rp.color_ramp.elements[0].color=(.80,.40,.42,1); rp.color_ramp.elements[1].color=(.34,.32,.62,1); w.links.new(rp.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.85
    cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); s.collection.objects.link(co); s.camera=co; cd.type='ORTHO'; cd.ortho_scale=4.4; co.location=(0,-6,.62); co.rotation_euler=(math.pi/2,0,0)
    s.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices(); [setattr(d,'use',d.type=='OPTIX') for d in p.devices]; c=s.cycles; c.device='GPU'; c.samples=int(core.argv('spp','96')); c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.volume_bounces=10; c.max_bounces=12; s.render.film_transparent=True; s.render.resolution_x,s.render.resolution_y=1408,480; s.view_settings.view_transform='Standard'
    try: s.render.image_settings.media_type='IMAGE'
    except Exception: pass
    s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_mode='RGBA'; s.render.image_settings.color_depth='16'; s.render.filepath=EP+f'/earth/clouds/c{i}.exr'; bpy.ops.render.render(write_still=True); s.render.image_settings.file_format='PNG'; s.render.image_settings.color_depth='8'; bpy.data.images['Render Result'].save_render(EP+f'/earth/clouds/c{i}.png'); print('MAY',i,flush=True)
