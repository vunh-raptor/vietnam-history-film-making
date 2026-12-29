"""Nhan vat: MPFB (CC0) + trang phuc dung tu helper mesh, tao dang bang huong xuong."""
import bpy, os, math, random, bmesh
from mathutils import Vector, Matrix, Quaternion
import addon_utils
addon_utils.enable('bl_ext.blender_org.mpfb')
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
MH=os.path.join(os.environ['APPDATA'],r'Blender Foundation\Blender\5.3\extensions\.user\blender_org\mpfb\data')

def _n(mat): return mat.node_tree.nodes, mat.node_tree.links
def _principled(name):
    m=bpy.data.materials.new(name); m.use_nodes=True
    return m, m.node_tree.nodes['Principled BSDF']

def cloth_mat(name,col,trim=None,belt=None,armor=False,rough=.85,collar=True):
    """Vai theo toa do rest: co cheo giao linh + dai lung + (tuy chon) giap phien."""
    m,b=_principled(name); N,L=_n(m)
    at=N.new('ShaderNodeAttribute'); at.attribute_name='rest'
    sep=N.new('ShaderNodeSeparateXYZ'); L.new(at.outputs['Vector'],sep.inputs[0])
    def math_(op,a,c=None,clamp=False):
        n=N.new('ShaderNodeMath'); n.operation=op; n.use_clamp=clamp
        for i,v in enumerate((a,c)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: L.new(v,n.inputs[i])
        return n.outputs[0]
    x,y,z=sep.outputs
    noise=N.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=7; L.new(at.outputs['Vector'],noise.inputs['Vector'])
    weave=N.new('ShaderNodeTexNoise'); weave.inputs['Scale'].default_value=260; L.new(at.outputs['Vector'],weave.inputs['Vector'])
    mix=N.new('ShaderNodeMix'); mix.data_type='RGBA'; mix.inputs[6].default_value=(*[c*.55 for c in col],1); mix.inputs[7].default_value=(*[min(1,c*1.25) for c in col],1)
    L.new(noise.outputs[0],mix.inputs[0]); cur=mix.outputs[2]; h=weave.outputs[0]
    fm=N.new('ShaderNodeVectorMath'); fm.operation='MULTIPLY'; fm.inputs[1].default_value=(1.25,1.25,.45); L.new(at.outputs['Vector'],fm.inputs[0]); fo=N.new('ShaderNodeTexNoise'); fo.inputs['Scale'].default_value=11; fo.inputs['Detail'].default_value=2.5; fo.inputs['Distortion'].default_value=1.1; L.new(fm.outputs[0],fo.inputs['Vector']); h=math_('ADD',h,math_('MULTIPLY',fo.outputs[0],0. if armor else 14.))      # nep vai mem
    def layer(mask,c):
        nonlocal cur
        k=N.new('ShaderNodeMix'); k.data_type='RGBA'; L.new(mask,k.inputs[0]); L.new(cur,k.inputs[6]); k.inputs[7].default_value=(*c,1); cur=k.outputs[2]
    front=math_('LESS_THAN',y,0.0)
    if armor:
        br=N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=1
        br.inputs['Brick Width'].default_value=.021; br.inputs['Row Height'].default_value=.034; br.inputs['Mortar Size'].default_value=.0016; br.inputs['Mortar Smooth'].default_value=.6; br.inputs['Bias'].default_value=0; br.inputs['Color1'].default_value=(*[c*.62 for c in armor],1); br.inputs['Color2'].default_value=(*[min(1,c*1.12) for c in armor],1)
        cmb=N.new('ShaderNodeCombineXYZ'); L.new(math_('ADD',x,y),cmb.inputs[0]); L.new(z,cmb.inputs[1]); L.new(cmb.outputs[0],br.inputs['Vector'])
        ax=math_('ABSOLUTE',x)
        torso=math_('MULTIPLY',math_('LESS_THAN',ax,.24),math_('GREATER_THAN',z,.62))
        c1=N.new('ShaderNodeMix'); c1.data_type='RGBA'; L.new(br.outputs['Fac'],c1.inputs[0]); L.new(br.outputs['Color'],c1.inputs[6]); c1.inputs[7].default_value=(*[c*.16 for c in armor],1)
        k=N.new('ShaderNodeMix'); k.data_type='RGBA'; L.new(torso,k.inputs[0]); L.new(cur,k.inputs[6]); L.new(c1.outputs[2],k.inputs[7]); cur=k.outputs[2]
        L.new(math_('MULTIPLY',torso,.55),b.inputs['Metallic'])
        h=math_('SUBTRACT',h,math_('MULTIPLY',math_('MULTIPLY',br.outputs['Fac'],torso),4))
    if trim and collar:
        # duong cheo: tu vai (x=.07,z=1.44) xuong hong doi dien (x=-.13,z=1.05)
        for sx,zlo in((1,1.03),(-1,1.24)):
            t=math_('SUBTRACT',1.45,z); cx=math_('SUBTRACT',.075*sx,math_('MULTIPLY',t,.52*sx))
            band=math_('LESS_THAN',math_('ABSOLUTE',math_('SUBTRACT',x,cx)),.022)
            layer(math_('MULTIPLY',math_('MULTIPLY',band,front),math_('GREATER_THAN',z,zlo)),trim)
        layer(math_('MULTIPLY',math_('GREATER_THAN',z,1.425),math_('LESS_THAN',math_('ABSOLUTE',x),.12)),trim)
    if belt:
        layer(math_('MULTIPLY',math_('MULTIPLY',math_('GREATER_THAN',z,.985),math_('LESS_THAN',z,1.045)),math_('LESS_THAN',math_('ABSOLUTE',x),.24)),belt)
    L.new(cur,b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough
    b.inputs['Sheen Weight'].default_value=.0 if armor else .25
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.004; L.new(h,bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    return m

def flat_mat(name,col,rough=.7,metal=0,emit=0):
    m=bpy.data.materials.get(name)
    if m: return m
    m,b=_principled(name); m.use_fake_user=True; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=emit
    return m

def aim(rig,bone,d,twist=0):
    """Xoay xuong de huong theo d (khong gian armature; mat nhan vat huong -Y)."""
    bpy.context.view_layer.update()
    pb=rig.pose.bones[bone]; cur=(pb.tail-pb.head).normalized(); d=Vector(d).normalized()
    q=cur.rotation_difference(d); M=pb.matrix.copy(); loc=M.to_translation()
    R=(Quaternion(d,twist)@q).to_matrix().to_4x4()
    pb.matrix=Matrix.Translation(loc)@R@Matrix.Translation(-loc)@M
def turn(rig,bone,axis,deg):
    bpy.context.view_layer.update()
    pb=rig.pose.bones[bone]; M=pb.matrix.copy(); loc=M.to_translation()
    pb.matrix=Matrix.Translation(loc)@Matrix.Rotation(math.radians(deg),4,axis)@Matrix.Translation(-loc)@M
def grip(rig,side,amt=65):
    for f in('index','middle','ring','pinky'):
        for i in(1,2,3):
            pb=rig.pose.bones[f'{f}_0{i}_{side}']; pb.rotation_mode='XYZ'
            pb.rotation_euler=(math.radians(amt),0,0)
    k=min(1.,amt/75)      # ngon cai khep vao long ban tay
    for i,(x,z) in enumerate(((22,20),(42,0),(48,0))): pb=rig.pose.bones[f'thumb_0{i+1}_{side}']; pb.rotation_mode='XYZ'; pb.rotation_euler=(math.radians(x*k),0,math.radians(z*k)*(1 if side=='r' else -1))
def pose(rig,spec):
    """spec: {'upperarm_l':(x,y,z),...,'grip_l':60,'turn':[('head','Z',20)]}"""
    order=['pelvis','spine_01','spine_02','spine_03','thigh_l','calf_l','thigh_r','calf_r','foot_l','foot_r','upperarm_l','lowerarm_l','hand_l','upperarm_r','lowerarm_r','hand_r']
    for t in spec.get('pre',[]): turn(rig,*t)
    for b in order:
        if b in spec: aim(rig,b,spec[b])
    for t in spec.get('turn',[]): turn(rig,*t)
    for s in 'lr':
        if 'grip_'+s in spec: grip(rig,s,spec['grip_'+s])

POSES={
 'stand':{'upperarm_l':(.22,.02,-1),'lowerarm_l':(.08,-.18,-1),'hand_l':(0,-.15,-1),'upperarm_r':(-.22,.02,-1),'lowerarm_r':(-.08,-.18,-1),'hand_r':(0,-.15,-1),'grip_l':20,'grip_r':20},
 'behind':{'upperarm_l':(.35,.35,-1),'lowerarm_l':(-.75,.55,-.6),'hand_l':(-1,.15,-.2),'upperarm_r':(-.35,.35,-1),'lowerarm_r':(.75,.55,-.6),'hand_r':(1,.15,-.2),'grip_l':35,'grip_r':35},
 'staff':{'upperarm_l':(.22,.02,-1),'lowerarm_l':(.08,-.18,-1),'hand_l':(0,-.15,-1),'grip_l':25,'upperarm_r':(-.35,-.35,-1),'lowerarm_r':(-.15,-1,.15),'hand_r':(0,-1,.1),'grip_r':75},
 'point':{'upperarm_l':(.22,.1,-1),'lowerarm_l':(.05,-.3,-1),'hand_l':(0,-.3,-1),'grip_l':60,'upperarm_r':(-.25,-1,.12),'lowerarm_r':(-.1,-1,.12),'hand_r':(0,-1,.05),'grip_r':12},
 'row':{'pre':[('spine_01','X',22)],'upperarm_l':(.25,-.9,-.5),'lowerarm_l':(-.1,-1,-.1),'hand_l':(0,-1,0),'upperarm_r':(-.25,-.9,-.5),'lowerarm_r':(.1,-1,-.1),'hand_r':(0,-1,0),'grip_l':75,'grip_r':75,'thigh_l':(.15,-.5,-1),'calf_l':(.05,.25,-1),'thigh_r':(-.15,.25,-1),'calf_r':(-.05,.35,-1)},
 'bow':{'pre':[('spine_02','Z',-35)],'upperarm_l':(.75,-.8,.08),'lowerarm_l':(.7,-.8,.08),'hand_l':(.7,-.8,.05),'grip_l':75,'upperarm_r':(-.8,-.25,.1),'lowerarm_r':(.85,-.75,.1),'hand_r':(.8,-.7,.05),'grip_r':70,'thigh_l':(.25,-.25,-1),'thigh_r':(-.25,.2,-1)},
 'spear':{'pre':[('spine_01','X',12)],'upperarm_l':(.2,-.8,-.5),'lowerarm_l':(-.2,-1,.1),'hand_l':(-.2,-1,0),'grip_l':75,'upperarm_r':(-.35,.3,-1),'lowerarm_r':(-.05,-1,-.1),'hand_r':(0,-1,0),'grip_r':75,'thigh_l':(.12,-.55,-1),'calf_l':(.05,.25,-1),'thigh_r':(-.12,.45,-1),'calf_r':(-.05,.5,-1)},
 'raise':{'upperarm_l':(.35,-.3,.9),'lowerarm_l':(.1,-.2,1),'hand_l':(0,-.1,1),'upperarm_r':(-.3,.1,-1),'lowerarm_r':(-.1,-.4,-1),'grip_l':80,'grip_r':50},
 'hammer':{'pre':[('spine_02','X',-10)],'upperarm_l':(.15,-.55,.9),'lowerarm_l':(-.25,-.3,1),'hand_l':(0,0,1),'upperarm_r':(-.15,-.55,.9),'lowerarm_r':(.25,-.3,1),'hand_r':(0,0,1),'grip_l':80,'grip_r':80,'thigh_l':(.2,-.2,-1),'thigh_r':(-.2,.2,-1)},
 'kneel':{'pre':[('spine_01','X',12)],'thigh_l':(.12,-.35,-1),'calf_l':(.05,1,-.08),'foot_l':(0,1,-.25),'thigh_r':(-.12,-.35,-1),'calf_r':(-.05,1,-.08),'foot_r':(0,1,-.25),'upperarm_l':(.12,-.7,-.7),'lowerarm_l':(-.25,-1,.05),'hand_l':(-.2,-1,0),'upperarm_r':(-.12,-.7,-.7),'lowerarm_r':(.25,-1,.05),'hand_r':(.2,-1,0),'grip_l':30,'grip_r':30,'turn':[('neck_01','X',14)]},
 'fall':{'pre':[('spine_01','X',-28)],'upperarm_l':(1,-.4,.5),'lowerarm_l':(.6,-.7,.7),'upperarm_r':(-1,-.2,.6),'lowerarm_r':(-.7,-.3,.9),'thigh_l':(.3,-.8,-.7),'calf_l':(.1,.2,-1),'thigh_r':(-.2,.1,-1),'calf_r':(-.1,.8,-.7)},
 'lie':{'upperarm_l':(.4,-.1,-1),'lowerarm_l':(-.1,-.35,-1),'upperarm_r':(-.3,-.35,-1),'lowerarm_r':(.1,-.6,-1),'grip_l':20,'grip_r':20},
}

def garment(base,rig,name,mat,tights=True,skirt=True,sleeve=.05,puff=.016,zmin=0,zmax=9,arms=True,belt=True,armlen=.46,skirt_z=0.,mut=1.):
    """Cat helper-tights/skirt thanh ao; giu weight de di theo rig."""
    o=base.copy(); o.data=base.data.copy(); o.name=name; bpy.context.collection.objects.link(o)
    for m in list(o.modifiers):
        if m.type!='ARMATURE': o.modifiers.remove(m)
    if o.data.shape_keys: o.shape_key_clear()
    me=o.data; gi={g.name:g.index for g in o.vertex_groups}
    keep=[gi[n] for n,f in(('helper-tights',tights),('helper-skirt',skirt)) if f]; sk=gi['helper-skirt']
    armg=[gi[n] for n in('upperarm_l','lowerarm_l','hand_l','upperarm_r','lowerarm_r','hand_r') if n in gi]
    bm=bmesh.new(); bm.from_mesh(me); dl=bm.verts.layers.deform.verify(); rl=bm.verts.layers.float_vector.get('rest') or bm.verts.layers.float_vector.new('rest')
    kill=[]
    for v in bm.verts:
        d=v[dl]; isS=sk in d; ok=any(k in d for k in keep)
        aw=sum(d[a] for a in armg if a in d); isarm=aw>.5 and abs(v.co.x)>.17
        if ok and not isS and (v.co.z<zmin or v.co.z>zmax) and not isarm: ok=False
        if ok and isarm and (not arms or abs(v.co.x)>armlen): ok=False
        if ok and isS and v.co.z<skirt_z: ok=False
        # quan duoi vay: bo phan tights nam trong skirt
        if ok and skirt and not isS and v.co.z<.90 and not isarm: ok=False
        if not ok: kill.append(v)
    bmesh.ops.delete(bm,geom=kill,context='VERTS')
    bm.normal_update()
    for v in bm.verts:
        d=v[dl]; v[rl]=v.co.copy(); aw=sum(d[a] for a in armg if a in d); off=puff
        if sk in d: off=puff*.8+.05*max(0,(.85-v.co.z))+.012*math.sin(math.atan2(v.co.y,v.co.x)*14)*max(0,(.95-v.co.z))*1.6
        elif aw>.5 and abs(v.co.x)>.2:
            t=min(1,max(0,(abs(v.co.x)-.2)/.27)); off=puff+sleeve*t**mut
            v.co.z-=sleeve*1.1*t**(mut+1)
        v.co+=v.normal*off
        if belt and .985<v[rl].z<1.045 and sk not in d and aw<.4: v.co-=v.normal*puff*.45
    bm.to_mesh(me); bm.free()
    me.materials.clear(); me.materials.append(mat)
    for p in me.polygons: p.use_smooth=True; p.material_index=0
    s=o.modifiers.new('sub','SUBSURF'); s.levels=s.render_levels=1
    t=o.modifiers.new('thick','SOLIDIFY'); t.thickness=.006; t.offset=1
    o.parent=rig; return o

def bone_attach(o,rig,bone):
    bpy.context.view_layer.update(); mw=o.matrix_world.copy()
    o.parent=rig; o.parent_type='BONE'; o.parent_bone=bone; bpy.context.view_layer.update(); o.matrix_world=mw
def bone_attach_rest(o,rig,bone):
    """Gan vat duoc dung theo tu the goc (cung toa do voi giap, mu): khop du nhan vat dang o dang nao."""
    b=rig.data.bones[bone]; o.parent=rig; o.parent_type='BONE'; o.parent_bone=bone
    o.matrix_parent_inverse=(b.matrix_local@Matrix.Translation((0,b.length,0))).inverted()
def mesh_obj(name,verts,faces,mat,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    if mat: me.materials.append(mat)
    if smooth:
        for p in me.polygons: p.use_smooth=True
    return o
def lathe(name,prof,mat,seg=28,center=(0,0,0),squash=(1,1)):
    V=[];F=[];n=len(prof)
    for r,z in prof:
        for i in range(seg):
            a=2*math.pi*i/seg; V.append((center[0]+r*squash[0]*math.cos(a),center[1]+r*squash[1]*math.sin(a),center[2]+z))
    for j in range(n-1):
        for i in range(seg): k=(i+1)%seg; F.append((j*seg+i,j*seg+k,(j+1)*seg+k,(j+1)*seg+i))
    return mesh_obj(name,V,F,mat)

def strands(name,pts,mat,r=.0012):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=0
    for P in pts:
        s=c.splines.new('POLY'); s.points.add(len(P)-1)
        for i,p in enumerate(P): s.points[i].co=(*p,1); s.points[i].radius=1-.75*i/(len(P)-1)
    c.materials.append(mat); o=bpy.data.objects.new(name,c); bpy.context.collection.objects.link(o); return o

def headtop(base):
    """bbox dau (rest) tu vertex 'body' tren co."""
    gi=base.vertex_groups['body'].index
    vs=[v.co for v in base.data.vertices if any(g.group==gi for g in v.groups)]
    zt=max(v.z for v in vs); h=[v for v in vs if v.z>zt-.20]; 
    ys=[v.y for v in h if v.z>zt-.12]; xs=[v.x for v in h if v.z>zt-.12]
    chin=min((v for v in vs if v.z>zt-.26 and abs(v.x)<.012),key=lambda v:(v.y+v.z*.9))
    return dict(z=zt,cy=(min(ys)+max(ys))/2,rx=(max(xs)-min(xs))/2,ry=(max(ys)-min(ys))/2,chin=chin.copy())

def combed_hair(name,b,H,rig,rnd,detail):
    """Toc chai nguoc, bui tren dinh dau: om sat da dau (chieu tia vao luoi than), chan toc theo duong tran - thai duong - tai - gay."""
    from mathutils.bvhtree import BVHTree
    gi=b.vertex_groups['body'].index; body={v.index for v in b.data.vertices if any(g.group==gi for g in v.groups)}; bvh=BVHTree.FromPolygons([v.co for v in b.data.vertices],[tuple(p.vertices) for p in b.data.polygons if all(i in body for i in p.vertices)])
    zt,cy=H['z'],H['cy']; cc=Vector((0,cy,zt-.095)); hm=flat_mat('hair',(.012,.01,.009),.5); bun_at=Vector((0,cy+.045,zt+.004)); LN=[(0,-.034),(24,-.032),(42,-.046),(58,-.104),(74,-.106),(92,-.110),(108,-.150),(135,-.190),(180,-.205)]
    def ln(a):      # a: goc tinh tu tran (do), 0..180
        for (x0,y0),(x1,y1) in zip(LN,LN[1:]):
            if a<=x1: return y0+(y1-y0)*(a-x0)/(x1-x0)
        return LN[-1][1]
    db=(bun_at-cc).normalized(); K={}
    def hit(d_):
        r=bvh.ray_cast(cc+d_*.32,-d_)[0]; return (r-cc).length if r else .1
    def duong(an,n,o0=.0035,o1=.008,jz=0.):      # an: goc quanh dau, 0 = truoc tran
        a=abs((math.degrees(an)+180)%360-180); z=zt+ln(a)+jz-cc.z; d0=Vector((math.sin(an)*H['rx'],-math.cos(an)*H['ry'],z)).normalized(); th=d0.angle(db); Q=[]
        for i in range(n):
            t=i/(n-1); d_=(d0*math.sin((1-t)*th)+db*math.sin(t*th))/math.sin(th) if th>1e-3 else db; d_.normalize(); Q.append(cc+d_*(hit(d_)+o0+(o1-o0)*math.sin(math.pi*min(1,t*1.2+.1))))
        return Q
    na,nt=56,9; V=[];F=[]
    for i in range(na): V+=[tuple(q) for q in (duong(i*math.tau/na,nt) if detail else duong(i*math.tau/na,nt,.011,.018))]
    for i in range(na):
        for j in range(nt-1): k=(i+1)%na; F.append((i*nt+j,k*nt+j,k*nt+j+1,i*nt+j+1))
    hb=mesh_obj(name+'_hair',V,F,hm); bone_attach(hb,rig,'head'); bun=lathe(name+'_bun',[(.0,-.006),(.020,.0),(.029,.014),(.027,.030),(.014,.042),(0,.045)],hm,seg=20,center=tuple(bun_at)); bone_attach(bun,rig,'head')
    if not detail: return
    S_=[]
    for _ in range(2600):
        an=rnd.random()*math.tau; Q=duong(an,7,rnd.uniform(.003,.006),rnd.uniform(.008,.0115),rnd.uniform(-.008,.004)); w_=rnd.gauss(0,.0012); S_.append([q+Vector((w_*math.cos(an),w_*math.sin(an),0)) for q in Q])
    for _ in range(420):
        a=rnd.random()*6.2832; b_=rnd.uniform(.4,1.1); r0=rnd.uniform(.0275,.0305); S_.append([bun_at+Vector((math.cos(a+k*.6*b_)*(r0-.0045*max(0,k-2)**1.4),math.sin(a+k*.6*b_)*(r0-.0045*max(0,k-2)**1.4),.002+.0098*k)) for k in range(5)])
    m=flat_mat('toc',(.020,.014,.011),.36); hs=strands(name+'_toc',S_,m,.0009); bone_attach(hs,rig,'head')

def person(name='P',age=.5,skin='middleage_asian_male',muscle=.6,weight=.5,height=.5,outfit='lord',col=(.12,.02,.02),trim=(.5,.33,.1),beltc=(.02,.02,.02),
           headgear='wrap',beard=0,beardcol=(.02,.018,.016),pose_name='stand',pose_spec=None,armor=None,detail=True,seed=0,tan=(.84,.72,.62)):
    d={"gender":1.0,"age":age,"muscle":muscle,"weight":weight,"proportions":.6,"height":height,"cupsize":.5,"firmness":.5,"race":{"asian":1.0,"caucasian":0.0,"african":0.0}}
    b=HumanService.create_human(macro_detail_dict=d); b.name=name+'_body'
    # nuong shape key
    if b.data.shape_keys:
        b.shape_key_add(name='mix',from_mix=True); co=[k.co.copy() for k in b.data.shape_keys.key_blocks['mix'].data]
        b.shape_key_clear()
        for v,c in zip(b.data.vertices,co): v.co=c
    rig=HumanService.add_builtin_rig(b,'game_engine'); rig.name=name
    HumanService.set_character_skin(os.path.join(MH,'skins',skin,skin+'.mhmat'),b,skin_type='MAKESKIN')
    for m_ in b.data.materials:   # da ram nang
        if not m_ or not m_.use_nodes: continue
        for nd in [n for n in m_.node_tree.nodes if n.type=='BSDF_PRINCIPLED']:
            i=nd.inputs['Base Color']
            if i.is_linked:
                x=m_.node_tree.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; m_.node_tree.links.new(i.links[0].from_socket,x.inputs[6]); x.inputs[7].default_value=(*tan,1); m_.node_tree.links.new(x.outputs[2],i)
            nd.inputs['Roughness'].default_value=.5 if not nd.inputs['Roughness'].is_linked else nd.inputs['Roughness'].default_value
    if detail:
        for t,p in(('Eyes','eyes/high-poly/high-poly.mhclo'),('Eyebrows','eyebrows/eyebrow001/eyebrow001.mhclo'),('Eyelashes','eyelashes/eyelashes01/eyelashes01.mhclo')):
            HumanService.add_mhclo_asset(os.path.join(MH,p),b,asset_type=t,subdiv_levels=0)
        s=b.modifiers.new('sub','SUBSURF'); s.levels=s.render_levels=1
    H=headtop(b); rnd=random.Random(seed)
    if outfit=='lord':
        garment(b,rig,name+'_robe',cloth_mat(name+'_robe',col,trim,beltc,armor=armor or False),sleeve=.075,puff=.02)
    elif outfit=='soldier':   # ao ngan + quan
        garment(b,rig,name+'_shirt',cloth_mat(name+'_shirt',col,trim,beltc,armor=armor or False),skirt=False,zmin=.78,sleeve=.022,puff=.014,armlen=.40)
        garment(b,rig,name+'_pants',cloth_mat(name+'_pants',(.06,.045,.03),collar=False),skirt=False,zmin=.16,zmax=.95,arms=False,puff=.022,belt=False)
    elif outfit=='khoto':     # minh tran, kho/quan ngan
        garment(b,rig,name+'_pants',cloth_mat(name+'_pants',col,belt=beltc,collar=False),skirt=False,zmin=.48,zmax=1.05,arms=False,puff=.018,belt=False)
    elif outfit=='yuan':      # ao dai giap phien + tay hep
        garment(b,rig,name+'_coat',cloth_mat(name+'_coat',col,trim,beltc,armor=armor or (.10,.095,.09)),sleeve=.02,puff=.024)
    hc=(0,H['cy'],H['z'])
    if headgear=='wrap':      # khan vanh / dau can
        m=cloth_mat(name+'_wrap',(.02,.02,.03),collar=False)
        a=[(1.04,-.108),(1.10,-.100),(1.10,-.086),(1.06,-.082),(1.11,-.074),(1.10,-.058),(1.05,-.054),(1.08,-.046),(1.04,-.028),(.86,-.004),(.6,.009),(.25,.014),(.0,.015)]
        o=lathe(name+'_wrap',[(r,z) for r,z in a],m,center=hc,squash=(H['rx']*1.0,H['ry']*1.02))
        for v in o.data.vertices: v.co.z+=(v.co.y-H['cy'])*-.28
        bone_attach(o,rig,'head')
        bun=lathe(name+'_bun',[(.0,.0),(.026,.006),(.03,.022),(.022,.038),(0,.043)],m,seg=20,center=(0,H['cy']+.035,H['z']+.0)); bone_attach(bun,rig,'head')
    elif headgear=='non':     # non la / ma loi
        m=cloth_mat(name+'_non',(.42,.31,.15),collar=False)
        o=lathe(name+'_non',[(.27,-.075),(.268,-.07),(.18,-.005),(.09,.065),(.0,.125)],m,seg=32,center=hc); bone_attach(o,rig,'head')
        hb=lathe(name+'_hair',[(1.06,-.10),(1.08,-.05),(.85,-.0),(.5,.012),(0,.016)],flat_mat('hair',(.012,.01,.009),.6),center=hc,squash=(H['rx'],H['ry'])); 
        for v in hb.data.vertices: v.co.z+=(v.co.y-H['cy'])*-.45
        bone_attach(hb,rig,'head')
    elif headgear in('hair','band'):
        combed_hair(name,b,H,rig,rnd,detail)
        if headgear=='band':
            o=lathe(name+'_band',[(1.09,-.085),(1.12,-.075),(1.12,-.055),(1.08,-.045)],flat_mat('redband',(.35,.02,.015),.8),center=hc,squash=(H['rx'],H['ry']))
            for v in o.data.vertices: v.co.z+=(v.co.y-H['cy'])*-.28
            bone_attach(o,rig,'head')
    elif headgear=='yuan':
        st=flat_mat('steel',(.22,.21,.2),.38,.9); lt=flat_mat('leather',(.07,.035,.02),.75)
        o=lathe(name+'_helm',[(1.16,-.095),(1.17,-.05),(1.0,.0),(.7,.045),(.3,.085),(.1,.10),(.06,.17),(0,.18)],st,center=hc,squash=(H['rx'],H['ry'])); 
        for v in o.data.vertices: v.co.z+=(v.co.y-H['cy'])*-.2
        bone_attach(o,rig,'head')
        V=[];F=[];n=13
        for j,(r,z) in enumerate(((1.17,-.09),(1.35,-.17),(1.6,-.245))):
            for i in range(n):
                a=math.radians(-28+i*236/(n-1)); V.append((H['rx']*r*math.cos(a),H['cy']+H['ry']*r*math.sin(a),H['z']+z))
        for j in range(2):
            for i in range(n-1): F.append((j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i))
        f=mesh_obj(name+'_flap',V,F,lt); bone_attach(f,rig,'head')
        pl=strands(name+'_plume',[[(0,H['cy'],H['z']+.17),(rnd.gauss(0,.012),H['cy']+.03+rnd.gauss(0,.01),H['z']+.21),(rnd.gauss(0,.03),H['cy']+.08+rnd.gauss(0,.02),H['z']+.15)] for _ in range(40)],flat_mat('plume',(.35,.02,.015)),.002); bone_attach(pl,rig,'head')
    if beard:
        from mathutils.bvhtree import BVHTree
        gi=b.vertex_groups['body'].index; body={v.index for v in b.data.vertices if any(g.group==gi for g in v.groups)}
        co=[v.co for v in b.data.vertices]; bvh=BVHTree.FromPolygons(co,[tuple(p.vertices) for p in b.data.polygons if all(i in body for i in p.vertices)])
        jm=b.vertex_groups['joint-mouth'].index; J=[v.co.z for v in b.data.vertices if any(g.group==jm for g in v.groups)]; mz=sum(J)/len(J)-.031
        def hit(x,z):
            r=bvh.ray_cast(Vector((x,-1,z)),Vector((0,1,0))); return r[0]
        P=[]
        for _ in range(int(520*beard)):
            u=max(-1.6,min(1.6,rnd.gauss(0,.55))); x=u*.02; h=hit(x,mz-.036-rnd.random()*.014+abs(x)*.25)
            if not h: continue
            L_=(.03+.085*beard)*(1-min(.75,abs(u)*.55))*rnd.uniform(.65,1.1)
            P.append([h+Vector((0,.002,0)),h+Vector((x*.05,-.008,-L_*.3)),h+Vector((-x*.2+rnd.gauss(0,.002),-.006,-L_*.7)),h+Vector((-x*.55+rnd.gauss(0,.003),.004,-L_))])
        for _ in range(int(260*beard)):
            sg=rnd.choice((-1,1)); t=rnd.random(); h=hit(sg*(.003+.024*t),mz+.0135-.006*t)
            if not h: continue
            q=rnd.uniform(.6,1.3); P.append([h+Vector((0,.001,0)),h+Vector((sg*.006,-.0035,-.003)),h+Vector((sg*.012,-.001,-.011*q)),h+Vector((sg*.013,.002,-.028*q*(.4+t)))])
        o=strands(name+'_beard',P,flat_mat(name+'_beardm',beardcol,.55),.0006); bone_attach(o,rig,'head')
    pose(rig,pose_spec or POSES[pose_name]); ground(rig)
    return rig

def ground(rig):
    """Ha/nang nhan vat cho cham dat: dich xuong pelvis."""
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); lo=9
    for o in rig.children:
        if o.type=='MESH' and o.parent_type!='BONE' and not o.hide_render and not any(m.type=='CLOTH' for m in o.modifiers):      # bo ao choang, vat va cham
            e=o.evaluated_get(dg); me=e.to_mesh(); lo=min([lo]+[(o.matrix_world@v.co).z for v in me.vertices]); e.to_mesh_clear()
    pb=rig.pose.bones['Root']; M=pb.matrix.copy(); M.translation.z-=lo-rig.matrix_world.translation.z; pb.matrix=M; bpy.context.view_layer.update()

def hand_pos(rig,side='r'):
    bpy.context.view_layer.update(); return rig.matrix_world@((rig.pose.bones['middle_01_'+side].head+rig.pose.bones['middle_02_'+side].tail)/2)

def bake(rig,name=None,decimate=None):
    """Gop nhan vat da tao dang thanh 1 mesh tinh de nhan ban dam dong."""
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
    kids=[o for o in rig.children_recursive if o.type in('MESH','CURVE')]; inv=rig.matrix_world.inverted(); new=[]
    for o in kids:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
        n=bpy.data.objects.new('b',me); n.matrix_world=inv@o.matrix_world; bpy.context.collection.objects.link(n); new.append(n)
        if decimate and len(me.polygons)>300: 
            m=n.modifiers.new('d','DECIMATE'); m.ratio=decimate
    bpy.ops.object.select_all(action='DESELECT')
    for n in new: n.select_set(True)
    bpy.context.view_layer.objects.active=new[0]
    bpy.ops.object.convert(target='MESH'); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); bpy.ops.object.join()
    r=bpy.context.view_layer.objects.active; r.name=name or rig.name+'_baked'
    for o in kids+[rig]: bpy.data.objects.remove(o,do_unlink=True)
    return r

def animate(rig,keys):
    """keys: [(frame, spec|ten POSES)] - noi suy giua cac dang."""
    for f,sp in keys:
        for pb in rig.pose.bones: pb.matrix_basis=Matrix()
        pose(rig,POSES[sp] if isinstance(sp,str) else sp); ground(rig)
        if isinstance(sp,dict) and 'clasp' in sp:      # hai tay chum tren mot can (bua, cheo): doc theo huong ban tay phai
            R=rig.matrix_world.to_3x3(); d=Vector(sp['axis']).normalized() if 'axis' in sp else ((R@rig.pose.bones['hand_r'].vector).normalized()*.75+Vector((0,0,1))*.25).normalized(); m=Vector(sp['center']) if 'center' in sp else (hand_pos(rig,'l')+hand_pos(rig,'r'))/2; k=sp['clasp']; [reach(rig,q,m+d*(k if q=='l' else -k),R@Vector((1 if q=='l' else -1,.2,-.4))) for q in 'lr']; [grip(rig,q,80) for q in 'lr']
        for pb in rig.pose.bones:
            pb.keyframe_insert('rotation_euler' if pb.rotation_mode!='QUATERNION' else 'rotation_quaternion',frame=f)
            if pb.name=='Root': pb.keyframe_insert('location',frame=f)
def idle(rig,amp=.02,seed=0,bones=('spine_02','neck_01','head')):
    """Hoi tho / cu dong dau nhe."""
    from core import fcurves
    for b in bones:
        pb=rig.pose.bones[b]; pb.keyframe_insert('rotation_euler' if pb.rotation_mode!='QUATERNION' else 'rotation_quaternion',frame=1)
    k=0
    for fc in fcurves(rig):
        if 'rotation' in fc.data_path and any('"%s"'%b in fc.data_path for b in bones) and not(fc.data_path.endswith('quaternion') and fc.array_index==0):
            n=fc.modifiers.new('NOISE'); n.strength=amp; n.scale=45; n.phase=seed*17+k*7; k+=1

def reach(rig,side,target,pole=(0,0,-1)):
    """IK 2 xuong: dua ban tay toi target (world)."""
    bpy.context.view_layer.update(); T=rig.matrix_world.inverted()@Vector(target); u=rig.pose.bones['upperarm_'+side]; l=rig.pose.bones['lowerarm_'+side]; h=rig.pose.bones['hand_'+side]
    S=u.head.copy(); a=(l.head-u.head).length; b=(h.head-l.head).length+.05; d=T-S; D=min(d.length,a+b-.004); n=d.normalized(); p=rig.matrix_world.to_3x3().inverted()@Vector(pole); p=(p-n*p.dot(n)).normalized()
    c=max(-1,min(1,(a*a+D*D-b*b)/(2*a*D))); E=S+n*(a*c)+p*(a*math.sqrt(1-c*c)); aim(rig,'upperarm_'+side,E-S); bpy.context.view_layer.update(); aim(rig,'lowerarm_'+side,T-rig.pose.bones['lowerarm_'+side].head); aim(rig,'hand_'+side,n)
