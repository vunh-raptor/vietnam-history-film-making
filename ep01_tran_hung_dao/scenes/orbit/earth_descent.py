"""Tu tron dang nuoc Viet Nam nhin tu quy dao, ha lien mach xuong bai coc Yen Giang, 9-4-1288. Cycles. 1 don vi = 10 km, goc = bai coc, x dong, y bac, z len; tam Trai Dat (0,0,-637.1).
blender -b --python earth_descent.py -- fr=1,200 | (khong fr: ca canh, last=276 out=motion/earth step=2) spp=24 pct=75 ; ban do: ../earth/bake_maps.py, dang nuoc: ../earth/country_map.py ; mau vat: ../docs/04_bach_dang_artifacts.md
THAT: dat, bo bien, do cao, bien, may ve tinh. MO: anh sang, khong khi, ti le (sao ban ngay, vien khi nhieu mau, bong hong tim, may bong khong lo, bien nong phat sang, duong hanh quan la soi sang; khi con o quy dao thi may re ra va dang nuoc sang len cho de nhan).
Gio troi trong luc ha: 15 h (quy dao) -> 17 h 30 (bai coc). Cach dung may, vien khi, bien theo mau cua nguoi dung (du an spaceX, plates/world.py)."""
import sys,os,math; HERE=os.path.dirname(os.path.abspath(__file__)); EP=os.path.abspath(os.path.join(HERE,'..','..')); sys.path[:0]=[os.path.join(EP,'..','lib'),EP+'/earth']
def load_part(name): exec(compile(open(f'{HERE}/{name}.py',encoding='utf8').read(),name+'.py','exec'),globals())      # nap vao chung mot khong gian ten
import site; sys.path.append(os.environ.get('SITEPKG',site.getusersitepackages())); import bpy,numpy as np,core; from mathutils import Vector,Quaternion,Matrix
import land; import sky1288; import country_map; from scipy.interpolate import PchipInterpolator as pchip
MAPS=EP+'/earth/maps/'; option=core.argv; bpy_scene=core.reset(); collection=bpy_scene.collection; METRES_PER_UNIT=1e4; EARTH_RADIUS=637.1; FRAME_COUNT=int(option('nf','542')); QUALITY=float(option('q','1')); rng=np.random.default_rng(1288)
H0_,H1_=float(option('h0','15')),float(option('h1','17.5'))
def sun_at(hr): j=sky1288.jd_jul(1288,4,9)+(hr-land.LO/15)/24; q=sky1288.sunmoon(j); return sky1288.hor(*sky1288.equ(q[0],0,q[4]),j)+sky1288.hor(*sky1288.equ(q[1],q[2],q[4]),j)
SAZ,SEL,MAZ,MEL=sun_at(H1_); print('mat troi luc cham dat',round(SAZ,1),round(SEL,1),flush=True)
def direction(az,el): a,e=math.radians(az),math.radians(el); return Vector((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)))
SUN=direction(SAZ,SEL)
def on_sphere(x,y,h):      # met tai cho (khoang cach mat dat that) + do cao -> toa do canh
    x,y,h=np.broadcast_arrays(np.asarray(x,'f8'),np.asarray(y,'f8'),np.asarray(h,'f8')); d=np.hypot(x,y); q=d/land.R; r=(land.R+h); k=np.where(d>1e-9,np.sin(q)/np.maximum(d,1e-9),1/land.R); return np.stack([r*k*x,r*k*y,h*np.cos(q)-2*land.R*np.sin(q/2)**2],-1)/METRES_PER_UNIT
def ground_fields(x,y): x=np.atleast_1d(np.asarray(x,'f4')); y=np.atleast_1d(np.asarray(y,'f4')); d=np.hypot(x,y); E,sd=land.fields(x[None],y[None]); g,s_=land.flat(x[None],y[None],sd,d[None]); return g[0],s_[0]
# ================= duong may: do cao giam deu theo log, khoang cach va goc nhin theo do cao
_lh=lambda t: np.log(np.array(t,'f8'))
# khung 1-72: gan nhu dung yen, thay tron nuoc Viet Nam (bac o tren); sau do roi ve phia bac, tim khung chuyen tu giua nuoc sang bai coc
HT_=float(option('htop','3e6')); HEIGHT_KEYS=_lh([2.0,10,100,1e3,1e4,1e5,2.5e5,6e5,1e6,1.8e6,3e6]); Dk=pchip(HEIGHT_KEYS,_lh([17,70,514,3270,17300,1e5,2.4e5,5.75e5,9.5e5,1.55e6,2.18e6])); azimuth_at=pchip(HEIGHT_KEYS,[-67,-67,-65,-56,-42,-25,-17,-11.5,-9,-5,-2]); LOOK=[float(v[0]) for v in land.enu(np.array([15.9]),np.array([108.4]))]; PTk=pchip(_lh([2.0,10,100,300,1e3,3e3,1e4,3e4]),[2.2,2.4,4.0,6,10.5,17,26,31])
sp=np.interp(np.arange(FRAME_COUNT)*542/FRAME_COUNT,[0,72,104,160,206,407,484,542],[.0012,.0028,.0125,.0290,.0396,.0411,.0149,.0011]); w=np.r_[0,np.cumsum((sp[1:]+sp[:-1])/2)]; w/=w[-1]; H1=float(option('hend','2.9')); LOG_HEIGHTS=np.log(HT_)+(np.log(H1)-np.log(HT_))*w; CAMERA_HEIGHTS=np.exp(LOG_HEIGHTS); g0=float(ground_fields(0,0)[0][0])
CAMERA_PATH=np.zeros((FRAME_COUNT,3)); CQ=[]; pq=None
for i in range(FRAME_COUNT):
    h=CAMERA_HEIGHTS[i]; D=math.exp(Dk(LOG_HEIGHTS[i])); av=math.radians(float(azimuth_at(LOG_HEIGHTS[i]))); x,y=-D*math.sin(av),-D*math.cos(av); gz=float(ground_fields(x,y)[0][0]) if D<4e4 else 0; gz=max(gz,land.TIDE)*math.exp(-h/4000); p=on_sphere(x,y,h+gz); CAMERA_PATH[i]=p; P=Vector(p); up=(P-Vector((0,0,-EARTH_RADIUS))).normalized()
    kq=float(land.sst(LOG_HEIGHTS[i],math.log(5.5e5),math.log(3e6))); to=(Vector(on_sphere(LOOK[0]*kq,LOOK[1]*kq,g0))-P).normalized();  fw=Vector((math.sin(av),math.cos(av),0)); fw=(fw-up*fw.dot(up)).normalized(); pt=math.radians(float(PTk(min(LOG_HEIGHTS[i],math.log(3e4))))); d2=fw*math.cos(pt)-up*math.sin(pt); k=float(land.sst(LOG_HEIGHTS[i],math.log(9e3),math.log(6e4))); d=(d2*(1-k)+to*k).normalized()
    z=-d; xx=up.cross(z) if abs(up.dot(z))<.9999 else Vector((1,0,0)); xx.normalize(); yy=z.cross(xx); q=Matrix((xx,yy,z)).transposed().to_quaternion()
    if pq and pq.dot(q)<0: q.negate()
    pq=q; CQ.append(q)
camera_data=bpy.data.cameras.new('cam'); camera=bpy.data.objects.new('cam',camera_data); collection.objects.link(camera); bpy_scene.camera=camera; camera_data.lens=float(option('lens','26')); camera_data.clip_start=1e-6; camera_data.clip_end=1e5; camera.rotation_mode='QUATERNION'
def animate(ob,path,vals,idx=-1,step=1):      # ghi keyframe hang loat, noi suy thang
    for j in range(vals.shape[1]) if vals.ndim>1 else [idx]:
        v=vals[:,j] if vals.ndim>1 else vals
        for f in range(0,FRAME_COUNT,step): pass
for i in range(FRAME_COUNT): camera.location=CAMERA_PATH[i]; camera.rotation_quaternion=CQ[i]; camera.keyframe_insert('location',frame=i+1); camera.keyframe_insert('rotation_quaternion',frame=i+1)
import json      # vi tri cac dia danh tren khung (0-1, goc tren trai) cho chu bam theo: edit.py doc tep nay
def on_screen(p,i): v=CQ[i].inverted()@(Vector(p)-Vector(CAMERA_PATH[i])); n=Vector(CAMERA_PATH[i])-Vector((0,0,-EARTH_RADIUS)); near_side=(Vector(p)-Vector((0,0,-EARTH_RADIUS))).dot(n.normalized())>EARTH_RADIUS**2/n.length; k=camera_data.lens/camera_data.sensor_width; return [round(.5+k*v.x/-v.z,4),round(.5-k*v.y/-v.z*1280/536,4)] if v.z<0 and near_side else None
json.dump({k:[on_screen(on_sphere(*[float(q[0]) for q in land.enu(np.array([v[0]]),np.array([v[1]]))],0.),i) for i in range(min(300,FRAME_COUNT))] for k,v in country_map.PLACES.items()},open(EP+'/earth/labels.json','w'))
print('may: cao',[f'{CAMERA_HEIGHTS[int(k)]:.0f}' for k in np.linspace(0,FRAME_COUNT-1,9)],'g0',round(g0,2),flush=True)
SF=[]      # huong mat troi tung khung
for i in range(FRAME_COUNT): q=sun_at(H0_+(H1_-H0_)*float(1-land.sst(LOG_HEIGHTS[i],math.log(300),math.log(2.2e6)))); SF.append(direction(q[0],q[1]))
print('mat troi o quy dao',[round(v,1) for v in sun_at(H0_)[:2]],flush=True)
# ================= viet nut shader gon
class NB:
    def __init__(z,t): z.t=t
    def n(z,ty,ins=None,**k):
        q=z.t.nodes.new(ty); [setattr(q,a,b) for a,b in k.items()]
        for a,b in (ins or {}).items(): z.set(q.inputs[a],b)
        return q
    def set(z,sk,v):
        if hasattr(v,'is_output'): z.t.links.new(v,sk)
        elif isinstance(v,(tuple,list)) and len(v)==3 and sk.type=='RGBA': sk.default_value=(*v,1)
        else: sk.default_value=v
    def m(z,op,a,b=0.,c=0.,cl=False): q=z.t.nodes.new('ShaderNodeMath'); q.operation=op; q.use_clamp=cl; [z.set(q.inputs[i],v) for i,v in enumerate((a,b,c))]; return q.outputs[0]
    def v(z,op,a,b=None,c=None,k=None):
        q=z.t.nodes.new('ShaderNodeVectorMath'); q.operation=op
        for i,x in enumerate((a,b,c)):
            if x is not None: z.set(q.inputs[i],x)
        if k is not None: z.set(q.inputs['Scale'],k)
        return q.outputs['Value'] if op in('LENGTH','DOT_PRODUCT','DISTANCE') else q.outputs[0]
    def ss(z,x,a,b,lo=0.,hi=1.): q=z.t.nodes.new('ShaderNodeMapRange'); q.interpolation_type='SMOOTHSTEP'; [z.set(q.inputs[i],v) for i,v in enumerate((x,a,b,lo,hi))]; return q.outputs[0]
    def mix(z,f,a,b,bt='MIX'): q=z.t.nodes.new('ShaderNodeMix'); q.data_type='RGBA'; q.blend_type=bt; z.set(q.inputs[0],f); z.set(q.inputs[6],a if hasattr(a,'is_output') or len(a)==4 else (*a,1)); z.set(q.inputs[7],b if hasattr(b,'is_output') or len(b)==4 else (*b,1)); return q.outputs[2]
    def ramp(z,x,pts): q=z.t.nodes.new('ShaderNodeValToRGB'); e=q.color_ramp.elements; e[0].position,e[0].color=pts[0][0],(*pts[0][1],1); e[1].position,e[1].color=pts[-1][0],(*pts[-1][1],1); [setattr(e.new(p),'color',(*c,1)) for p,c in pts[1:-1]]; z.set(q.inputs[0],x); return q.outputs[0]
    def sun(z):
        if not hasattr(z,'_s'): q=z.t.nodes.new('ShaderNodeGroup'); q.node_tree=SUNG; z._s=q.outputs[0]
        return z._s
    def xyz(z,a): q=z.t.nodes.new('ShaderNodeSeparateXYZ'); z.set(q.inputs[0],a); return q.outputs
    def com(z,a,b,c): q=z.t.nodes.new('ShaderNodeCombineXYZ'); [z.set(q.inputs[i],x) for i,x in enumerate((a,b,c))]; return q.outputs[0]
    def img(z,f,uv,cs='sRGB',it='Linear',ext='REPEAT',env=False):
        q=z.t.nodes.new('ShaderNodeTexEnvironment' if env else 'ShaderNodeTexImage'); q.image=bpy.data.images.load(f if os.path.isabs(f) else MAPS+f,check_existing=True); q.image.colorspace_settings.name=cs; q.image.alpha_mode='CHANNEL_PACKED'; q.interpolation=it
        if not env: q.extension=ext
        z.set(q.inputs[0],uv); return q.outputs[0]
SUNG=bpy.data.node_groups.new('SUNG','ShaderNodeTree'); SUNG.interface.new_socket('S',in_out='OUTPUT',socket_type='NodeSocketVector'); _q=SUNG.nodes.new('ShaderNodeCombineXYZ'); SUNG.links.new(_q.outputs[0],SUNG.nodes.new('NodeGroupOutput').inputs[0])
for i in range(FRAME_COUNT):
    for j in range(3): _q.inputs[j].default_value=SF[i][j]; _q.inputs[j].keyframe_insert('default_value',frame=i+1)
# ================= khong khi: tich phan tan xa 1 lan doc tia (12 buoc), day hon that, mau mo. Ra: L (anh sang them vao), T (con lai)
SA,SB=float(option('sa','.085')),float(option('sb','.0062'))
def air_group():
    t=bpy.data.node_groups.new('AIR','ShaderNodeTree'); [t.interface.new_socket(n,in_out='INPUT',socket_type=ty) for n,ty in(('D','NodeSocketVector'),('t','NodeSocketFloat'))]; [t.interface.new_socket(n,in_out='OUTPUT',socket_type=ty) for n,ty in(('L','NodeSocketColor'),('T','NodeSocketFloat'),('Tc','NodeSocketColor'))]
    z=NB(t); gi=t.nodes.new('NodeGroupInput'); go=t.nodes.new('NodeGroupOutput'); D=z.v('NORMALIZE',gi.outputs[0]); cc=t.nodes.new('ShaderNodeCombineXYZ'); cc.name='CAM'; kb=t.nodes.new('ShaderNodeValue'); kb.name='KB'; ka=t.nodes.new('ShaderNodeValue'); ka.name='KA'
    for i in range(FRAME_COUNT):
        for j in range(3): cc.inputs[j].default_value=CAMERA_PATH[i][j]; cc.inputs[j].keyframe_insert('default_value',frame=i+1)
        kb.outputs[0].default_value=float(.12+.16*land.sst(LOG_HEIGHTS[i],math.log(6e4),math.log(1.2e6))); kb.outputs[0].keyframe_insert('default_value',frame=i+1); ka.outputs[0].default_value=float(.80-.58*land.sst(LOG_HEIGHTS[i],math.log(1.2e3),math.log(9e3))); ka.outputs[0].keyframe_insert('default_value',frame=i+1)
    O=z.v('ADD',cc.outputs[0],(0,0,EARTH_RADIUS)); b=z.v('DOT_PRODUCT',O,D); r0=z.v('LENGTH',O); hc=z.m('SUBTRACT',r0,EARTH_RADIUS); RT=EARTH_RADIUS+16; disc=z.m('SUBTRACT',z.m('MULTIPLY',b,b),z.m('MULTIPLY',z.m('SUBTRACT',r0,RT),z.m('ADD',r0,RT))); sq=z.m('SQRT',z.m('MAXIMUM',disc,0.)); tA=z.m('MAXIMUM',z.m('SUBTRACT',z.m('MULTIPLY',b,-1.),sq),0.); tE=z.m('MAXIMUM',z.m('SUBTRACT',sq,b),0.); surf=z.m('LESS_THAN',gi.outputs[1],z.m('MULTIPLY',tE,.9999)); tB=z.m('MINIMUM',tE,gi.outputs[1]); ln=z.m('MULTIPLY',z.m('MAXIMUM',z.m('SUBTRACT',tB,tA),0.),z.m('GREATER_THAN',disc,0.))
    low=z.ss(hc,.25,2.5,1.,0.); hi=z.m('SUBTRACT',1.,low); kS=z.m('MULTIPLY',hi,surf); kL=z.m('MULTIPLY',hi,z.m('SUBTRACT',1.,surf)); N=12; tau=0.; Ls=(0,0,0); Gs=0.; Tprev=1.
    def tri(a,b_,c): return z.m('ADD',z.m('ADD',z.m('MULTIPLY',low,a),z.m('MULTIPLY',kS,b_)),z.m('MULTIPLY',kL,c))
    f0=lambda q:q**2.3; f1=lambda q:1-(1-q)**2.6; f2=lambda q:.5+.5*math.copysign(abs(2*q-1)**1.9,2*q-1)
    for i in range(N):
        a,b_=i/N,(i+1)/N; m_=(i+.5)/N; si=tri(f0(m_),f1(m_),f2(m_)); ds=tri(f0(b_)-f0(a),f1(b_)-f1(a),f2(b_)-f2(a)); X=z.v('ADD',O,z.v('SCALE',D,k=z.m('MULTIPLY_ADD',ln,si,tA))); r=z.v('LENGTH',X); h=z.m('MAXIMUM',z.m('SUBTRACT',r,EARTH_RADIUS),0.)
        rho=z.m('ADD',z.m('MULTIPLY',z.m('EXPONENT',z.m('MULTIPLY',h,-1/.8)),z.m('MULTIPLY',ka.outputs[0],SA)),z.m('MULTIPLY',z.m('EXPONENT',z.m('MULTIPLY',h,-1/5.)),z.m('MULTIPLY',kb.outputs[0],SB))); tau=z.m('ADD',tau,z.m('MULTIPLY',rho,z.m('MULTIPLY',ln,ds))); T=z.m('EXPONENT',z.m('MULTIPLY',tau,-1.)); dT=z.m('SUBTRACT',Tprev,T); Tprev=T
        mu=z.m('ADD',z.m('DIVIDE',z.v('DOT_PRODUCT',X,z.sun()),r),z.m('MULTIPLY',z.m('SQRT',z.m('MULTIPLY',h,2/EARTH_RADIUS)),.75)); c=z.ramp(z.m('MULTIPLY_ADD',mu,1/1.1,.25/1.1),[(0,(.004,.004,.012)),(.10,(.020,.012,.045)),(.18,(.20,.07,.16)),(.245,(.72,.27,.27)),(.33,(1.0,.50,.38)),(.45,(.86,.50,.55)),(.56,(.60,.50,.80)),(.70,(.36,.52,.95)),(1,(.26,.50,1.0))])
        Ls=z.v('ADD',Ls,z.v('SCALE',c,k=dT)); Gs=z.m('ADD',Gs,z.m('MULTIPLY',dT,z.ss(mu,-.12,.12)))
    cs=z.m('MAXIMUM',z.v('DOT_PRODUCT',D,z.sun()),0.); ph=z.m('ADD',z.m('MULTIPLY',z.m('POWER',cs,5.),.55),z.m('ADD',z.m('MULTIPLY',z.m('POWER',cs,40.),.9),z.m('MULTIPLY',z.m('POWER',cs,400.),1.6))); L=z.v('ADD',z.v('SCALE',Ls,k=float(option('airk','.95'))),z.v('SCALE',(1.0,.56,.24),k=z.m('MULTIPLY',ph,Gs)))
    z.set(go.inputs[0],L); z.set(go.inputs[1],T); z.set(go.inputs[2],z.com(z.m('POWER',T,.6),z.m('POWER',T,.9),z.m('POWER',T,1.35))); return t
AIR=air_group(); FADE=bpy.data.node_groups.new('CAMV','ShaderNodeTree')      # cac gia tri chay theo khung: anh sang moi truong tai mat dat, do mo sao
FADE.interface.new_socket('amb',in_out='OUTPUT',socket_type='NodeSocketFloat'); FADE.interface.new_socket('low',in_out='OUTPUT',socket_type='NodeSocketFloat'); FADE.interface.new_socket('gd',in_out='OUTPUT',socket_type='NodeSocketFloat'); FADE.interface.new_socket('nuoc',in_out='OUTPUT',socket_type='NodeSocketFloat'); _o=FADE.nodes.new('NodeGroupOutput')
for j,fn in enumerate((lambda l:land.sst(l,math.log(1.5e5),math.log(1.5e4)) if 0 else 1-land.sst(l,math.log(1.5e4),math.log(1.5e5)),lambda l:1-land.sst(l,math.log(6e2),math.log(2e4)),lambda l:math.exp(-(math.exp(l)/1.6e4)**1.2),lambda l:land.sst(l,math.log(4.5e5),math.log(1.6e6)))):
    q=FADE.nodes.new('ShaderNodeValue'); FADE.links.new(q.outputs[0],_o.inputs[j])
    for i in range(0,FRAME_COUNT,2): q.outputs[0].default_value=float(fn(LOG_HEIGHTS[i])); q.outputs[0].keyframe_insert('default_value',frame=i+1)
ROSE=(.44,.30,.56)      # anh sang trong bong: hong tim
def air_along(z,D,t): q=z.n('ShaderNodeGroup'); q.node_tree=AIR; z.set(q.inputs[0],D); z.set(q.inputs[1],t); return q.outputs
def camera_fade(z): q=z.n('ShaderNodeGroup'); q.node_tree=FADE; return q.outputs
def add_air(z,out,shader,base,glow=None):      # them khong khi + hat hong vao mot vat lieu; chi tia may anh moi tinh
    lp=z.n('ShaderNodeLightPath').outputs; g=z.n('ShaderNodeNewGeometry').outputs; a=air_along(z,z.v('SCALE',g['Incoming'],k=-1.),lp['Ray Length']); mu=z.m('DIVIDE',z.v('DOT_PRODUCT',z.v('ADD',g['Position'],(0,0,EARTH_RADIUS)),z.sun()),EARTH_RADIUS); am=z.m('MULTIPLY',z.ss(mu,-.10,.35),z.m('SUBTRACT',1.,camera_fade(z)[0])); em=z.v('ADD',z.v('SCALE',a[0],k=1.),z.v('MULTIPLY',z.v('SCALE',z.v('MULTIPLY',base,ROSE),k=z.m('MULTIPLY',am,.55)),a[2])); em=z.v('ADD',em,z.v('MULTIPLY',glow,a[2])) if glow is not None else em; e=z.n('ShaderNodeEmission',{0:em,1:z.m('MULTIPLY',lp['Is Camera Ray'],1.)}); f=z.m('MULTIPLY',z.m('SUBTRACT',1.,a[1]),lp['Is Camera Ray']); bl=z.n('ShaderNodeEmission',{0:(0,0,0,1),1:0.}); mx=z.n('ShaderNodeMixShader',{0:f}); z.t.links.new(shader,mx.inputs[1]); z.t.links.new(bl.outputs[0],mx.inputs[2]); ad=z.n('ShaderNodeAddShader'); z.t.links.new(mx.outputs[0],ad.inputs[0]); z.t.links.new(e.outputs[0],ad.inputs[1]); z.t.links.new(ad.outputs[0],out)
def new_material(n): m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); return m,NB(t),o.inputs[0]
def day_tint(z,pos): return z.ramp(z.m('MULTIPLY_ADD',z.m('DIVIDE',z.v('DOT_PRODUCT',z.v('ADD',pos,(0,0,EARTH_RADIUS)),z.sun()),EARTH_RADIUS),1/1.0,0.),[(0,(1.05,.50,.36)),(.12,(1.05,.70,.50)),(.32,(1,.86,.70)),(.6,(.92,1.0,1.08)),(1,(.90,1.02,1.18))])
# ================= mat dat xa: 2048 vong x 1024 huong
def mesh(name,V,F,uv,mat_,uvf=None):
    me=bpy.data.meshes.new(name); V=np.asarray(V,'f4'); F=np.asarray(F,'i4'); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,F.shape[1],'i4'))
    if uv is not None: l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',np.asarray(uv if uvf else uv[F.ravel()],'f4').ravel())
    me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me.materials.append(mat_); me.update(); me.validate(); o=bpy.data.objects.new(name,me); collection.objects.link(o); return o
def polar_grid(d,h,nw):      # luoi vong: d (vong), h (vong x huong) -> dinh, mat; huong nw+1 cot de UV lien mach
    a=2*math.pi*np.arange(nw+1)/nw; D_,A_=np.meshgrid(d,a,indexing='ij'); V=on_sphere(D_*np.sin(A_),D_*np.cos(A_),h).reshape(-1,3); n=len(d); i=np.arange((n-1)*(nw+1)).reshape(n-1,nw+1)[:,:-1].ravel(); return V,np.stack([i,i+nw+1,i+nw+2,i+1],1),A_,D_
def ground_material(near):
    m,z,out=new_material('dat_gan' if near else 'dat'); uv=z.n('ShaderNodeUVMap').outputs[0]; g=z.n('ShaderNodeNewGeometry').outputs; pos=g['Position']; dc=z.n('ShaderNodeLightPath').outputs['Ray Length']; d0=z.v('LENGTH',pos)
    if near: c=z.img('near_color.jpg',uv,it='Cubic',ext='EXTEND'); ax=z.img('near_aux.png',uv,'Non-Color',ext='EXTEND')
    else:
        c=z.img('color.jpg',uv,it='Linear'); ax=z.img('aux.png',uv,'Non-Color'); fp=z.m('MULTIPLY',dc,.0009)      # vet mot diem anh tren mat dat (don vi 10 km): lon thi dung ban mo
        c=z.mix(z.ss(z.m('SUBTRACT',fp,z.m('MULTIPLY',d0,.0012)),.05,.30),c,z.img('color_mid.png',uv)); c=z.mix(z.ss(z.m('SUBTRACT',fp,z.m('MULTIPLY',d0,.0012)),.7,2.4),c,z.img('color_far.png',uv))
    x=z.xyz(ax); wat,wet,veg=x[0],x[1],x[2];  br=z.v('DOT_PRODUCT',c,(.3,.6,.1)); li=z.v('SCALE',z.v('MULTIPLY',c,(1.06,1.02,.84)),k=z.m('DIVIDE',2.05,z.m('MULTIPLY_ADD',br,3.0,1.))); c=z.mix(z.m('MULTIPLY',z.ss(dc,.03,.6),1.),c,li); hs=z.n('ShaderNodeHueSaturation',{'Color':c,'Saturation':z.ss(dc,.02,1.2,1.12,float(option('sat','1.55'))),'Value':1.0}); c=z.mix(1.,hs.outputs[0],day_tint(z,pos),'MULTIPLY'); GL=None; bf=z.m('MULTIPLY',wat,z.ss(dc,.35,4.))
    if not near: sh=z.xyz(z.img('shore.png',uv,'Non-Color',it='Cubic'))[0]; sw_=z.n('ShaderNodeTexNoise',{'Vector':pos,'Scale':.11,'Detail':6.,'Roughness':.6,'Distortion':.8}).outputs[0]; dp_=z.mix(z.ss(sw_,.35,.70),(.0035,.030,.085),(.006,.075,.155)); se=z.mix(z.ss(sh,.02,.55),dp_,(.012,.30,.36)); se=z.mix(z.m('MULTIPLY',z.ss(sh,.45,.95),.8),se,(.10,.62,.56)); c=z.mix(bf,c,se); GL=z.v('SCALE',z.mix(z.ss(sh,.1,.8),(.0,.012,.030),(.02,.36,.40)),k=z.m('MULTIPLY',bf,z.m('MULTIPLY',z.ss(sh,.05,.9),float(option('glsea','.45')))))
    rel=z.img('near_relief.png' if near else 'relief.png',uv,'Non-Color',ext='EXTEND' if near else 'REPEAT'); rel=z.xyz(rel)[0]; ht=z.m('MULTIPLY',z.m('SUBTRACT',rel,.5),.16/METRES_PER_UNIT) if near else z.m('MULTIPLY',z.m('MULTIPLY',z.m('MULTIPLY',z.m('SUBTRACT',rel,.5),.06),d0),z.ss(dc,50.,200.,1.,.0)); bp=z.n('ShaderNodeBump',{'Strength':1.,'Distance':1.,'Height':ht}); nl=bp.outputs[0]
    if not near:
        tan=z.n('ShaderNodeTexNoise',{'Vector':z.v('SCALE',pos,k=METRES_PER_UNIT/1500.),'Scale':1.,'Detail':4.}).outputs[0]; c=z.mix(z.m('MULTIPLY',veg,z.ss(dc,.4,3.,0.,.68)),c,z.mix(z.ss(tan,.35,.65),(.036,.130,.046),(.078,.225,.078))); c=z.mix(z.m('MULTIPLY',veg,.85),c,z.mix(1.,c,(.40,1.02,2.0),'MULTIPLY')); kv=z.m('MULTIPLY',veg,z.ss(dc,.08,.7,1.,0.)); vt=z.n('ShaderNodeTexVoronoi',{'Vector':z.v('SCALE',pos,k=METRES_PER_UNIT/6.5),'Scale':1.}); vd=vt.outputs['Distance']; n2=z.n('ShaderNodeTexNoise',{'Vector':z.v('SCALE',pos,k=METRES_PER_UNIT/55.),'Scale':1.,'Detail':3.}).outputs[0]; c=z.mix(kv,c,z.mix(1.,c,z.ramp(z.m('ADD',z.m('MULTIPLY',vd,-.75),z.m('MULTIPLY_ADD',n2,.8,.55)),[(.12,(.30,.32,.30)),(.5,(.85,.90,.70)),(.9,(1.9,1.75,1.15))]),'MULTIPLY')); bv=z.n('ShaderNodeBump',{'Strength':1.,'Distance':1.,'Height':z.m('MULTIPLY',z.m('SUBTRACT',1.,vd),z.m('MULTIPLY',kv,2.2/METRES_PER_UNIT)),'Normal':nl}); nl=bv.outputs[0]
    if not near:      # dang nuoc: trong bien gioi sang va am hon, ngoai diu xuong; dai sang mem doc bien gioi, bo bien, cac dao. Tat dan khi ha
        cn=z.xyz(z.img('country.png',uv,'Non-Color')); kn=z.m('MULTIPLY',camera_fade(z)[3],float(option('nuoc','1'))); dry=z.m('SUBTRACT',1.,wat); gy=z.v('DOT_PRODUCT',c,(.3,.6,.1)); c=z.mix(z.m('MULTIPLY',kn,dry),c,z.mix(cn[0],z.v('MULTIPLY',z.mix(.35,c,z.com(gy,gy,gy)),(.70,.72,.84)),z.v('MULTIPLY',c,(1.34,1.20,.86))))
        nui=z.m('MULTIPLY_ADD',z.m('SUBTRACT',z.xyz(z.img('country_relief.png',uv,'Non-Color'))[0],.5),z.m('MULTIPLY',kn,z.m('MULTIPLY',dry,float(option('nui','2.4')))),1.); c=z.v('SCALE',c,k=z.m('MAXIMUM',nui,.12))      # bong nui that, doc phong to
        GL=z.v('ADD',GL,z.v('SCALE',(1.,.58,.18),k=z.m('MULTIPLY',kn,z.m('MULTIPLY',cn[1],float(option('vien','.5')))))); GL=z.v('ADD',GL,z.v('SCALE',(.055,.036,.010),k=z.m('MULTIPLY',kn,z.m('MULTIPLY',cn[0],dry)))); GL=z.v('ADD',GL,z.v('SCALE',(.05,.42,.42),k=z.m('MULTIPLY',kn,z.m('MULTIPLY',z.m('MULTIPLY',cn[0],wat),z.ss(sh,.12,.9)))))
    # song nuoc: phap tuyen lech theo nhieu, 3 co song; xa thi lang dan
    def wv(per,amp,far): q=z.n('ShaderNodeTexNoise',{'Vector':z.v('MULTIPLY',pos,(METRES_PER_UNIT/per,METRES_PER_UNIT/per*1.7,METRES_PER_UNIT/per)),'Scale':1.,'Detail':3.}); return z.v('SCALE',z.v('SUBTRACT',q.outputs['Color'],(.5,.5,.5)),k=z.m('MULTIPLY',z.ss(dc,far*.15/METRES_PER_UNIT,far/METRES_PER_UNIT,1.,0.),amp))
    wn=z.v('ADD',z.v('ADD',wv(.55,.10,60),wv(5,.075,900)),wv(60,.05,12000)); nw_=z.v('NORMALIZE',z.v('ADD',g['Normal'],z.v('MULTIPLY',wn,(1,1,0)))); nn=z.v('ADD',z.v('SCALE',nl,k=z.m('SUBTRACT',1.,wat)),z.v('SCALE',nw_,k=wat)); nn=z.v('NORMALIZE',nn)
    rw=z.ss(dc,.02,30.,.05,float(option('glint','.33'))); rl=z.m('SUBTRACT',.96,z.m('MULTIPLY',wet,z.ss(dc,20/METRES_PER_UNIT,260/METRES_PER_UNIT,.60,.26))); b=z.n('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':z.m('ADD',z.m('MULTIPLY',rw,wat),z.m('MULTIPLY',rl,z.m('SUBTRACT',1.,wat))),'IOR':1.36,'Specular IOR Level':z.m('MULTIPLY_ADD',wat,.30,z.ss(dc,30/METRES_PER_UNIT,400/METRES_PER_UNIT,.42,.16)),'Normal':nn})
    dl=z.n('ShaderNodeBsdfDiffuse',{0:c,'Normal':nn}); mx=z.n('ShaderNodeMixShader',{0:z.m('MULTIPLY',wat,z.ss(dc,.06,.9,0.,.80))}); z.t.links.new(b.outputs[0],mx.inputs[1]); z.t.links.new(dl.outputs[0],mx.inputs[2]); add_air(z,out,mx.outputs[0],c,GL); return m      # tu tren cao: loang nang diu lai
print('luoi dat',flush=True); NR,NA=int(2048*QUALITY),int(1024*QUALITY); HEIGHT_MAP=np.load(MAPS+'height.npy',mmap_mode='r'); dr=20.*(1e7/20)**(np.arange(NR+1)/NR); jr=np.clip(land.row(dr),0,land.NH-1.001); import cv2
hh=np.empty((NR+1,NA+1),'f4'); ia=(np.arange(NA+1)/NA*land.NW-.5)
for k in range(NR+1):      # lay trung binh nho quanh nut de khong rang cua
    j=int(jr[k]); w2=max(1,land.NH//NR//2); r=np.asarray(HEIGHT_MAP[max(0,j-w2):j+w2+1]).mean(0); q=land.NW//NA; r=np.convolve(np.r_[r[-q:],r,r[:q]],np.ones(q)/q,'same')[q:-q]; hh[k]=np.interp(ia,np.arange(-1,land.NW+1),np.r_[r[-1],r,r[0]])
def exact_terrain(d,na):      # gan: tinh thang tu ham dia hinh, khong qua anh
    a=2*math.pi*np.arange(na+1)/na; D_,A_=np.meshgrid(d,a,indexing='ij'); x,y=(D_*np.sin(A_)).astype('f4'),(D_*np.cos(A_)).astype('f4'); E,sd=land.fields(x,y); g,_=land.flat(x,y,sd,D_.astype('f4')); return np.maximum(g,land.TIDE)
kn=int(np.searchsorted(dr,700)); hh[:kn]=exact_terrain(dr[:kn],NA)
de=np.r_[dr,np.linspace(1.02e7,math.pi*land.R*.99999,40)]; hh=np.vstack([hh,np.zeros((40,NA+1),'f4')]); V,F,A_,D_=polar_grid(de,hh,NA); vv=np.clip(1-np.r_[np.arange(NR+1)/NR,np.full(40,.99995)],5e-5,.99995); uv=np.stack([A_/(2*math.pi),np.broadcast_to(1-vv[:,None],A_.shape)],-1).reshape(-1,2)
MG=ground_material(False); mesh('dat',V,F[:,::-1],uv,MG); dn=np.r_[.03,.08,.15*(20/.15)**(np.arange(421)/420)]; hn=exact_terrain(dn,NA); V,F,A_,D_=polar_grid(dn,hn,NA); uv=np.stack([D_*np.sin(A_)/48+.5,D_*np.cos(A_)/48+.5],-1).reshape(-1,2); mesh('dat_gan',V,F[:,::-1],uv,ground_material(True)); print('dat xong',flush=True)
# ================= may that (VIIRS) noi khoi + may bong
if option('cl','1')=='1': load_part('earth_clouds')
# ================= troi: khong khi + sao giua ban ngay + mat trang; tia khac: anh hong tim
w=bpy_scene.world; t=w.node_tree; t.nodes.clear(); z=NB(t); o=t.nodes.new('ShaderNodeOutputWorld'); D=z.n('ShaderNodeTexCoord').outputs['Generated']; a=air_along(z,D,1e7); lp=z.n('ShaderNodeLightPath').outputs; cv=camera_fade(z); st=z.img('stars.hdr',D,'Linear Rec.709',it='Cubic',env=True); el=z.xyz(D)[2]; cs=z.v('DOT_PRODUCT',D,z.sun()); st=z.v('SCALE',st,k=float(option('star','2.2')))
zen=z.v('SCALE',z.mix(z.ss(el,0.,.75),(.16,.10,.16),(.030,.040,.115)),k=cv[1])      # nen troi phia tren: tim than
MD=direction(MAZ,MEL); md=z.m('MULTIPLY',z.ss(z.v('DOT_PRODUCT',D,tuple(MD)),math.cos(math.radians(.62)),math.cos(math.radians(.55))),1.); sd_=z.m('MULTIPLY',z.ss(cs,math.cos(math.radians(1.05)),math.cos(math.radians(.75))),26.)
gd=cv[2]; cam_=AIR.nodes['CAM']; kc=t.nodes.new('ShaderNodeCombineXYZ')
for i in range(FRAME_COUNT):
    for j in range(3): kc.inputs[j].default_value=CAMERA_PATH[i][j]; kc.inputs[j].keyframe_insert('default_value',frame=i+1)
hexl=lambda h: tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in (int(h[q:q+2],16)/255 for q in(1,3,5)))
Pc=z.v('ADD',kc.outputs[0],(0,0,EARTH_RADIUS)); ah=z.m('MULTIPLY',z.v('DOT_PRODUCT',Pc,D),-1.); Tq=z.v('ADD',Pc,z.v('SCALE',D,k=z.m('MAXIMUM',ah,0.))); hq=z.m('SUBTRACT',z.v('LENGTH',Tq),EARTH_RADIUS); mq=z.v('DOT_PRODUCT',z.v('NORMALIZE',Tq),z.sun()); lit=z.ss(mq,-.25,.30)
rim=z.ramp(z.m('DIVIDE',hq,float(option('rim','29'))),[(p_,hexl(c_)) for p_,c_ in((0.,'#FFFFFF'),(.045,'#C9F4FF'),(.11,'#4FC3FF'),(.20,'#1F7BFF'),(.31,'#2B3FE0'),(.43,'#5A2AC8'),(.56,'#8A2A9E'),(.70,'#5A1846'),(.85,'#1C0716'),(1.,'#000000'))]); rim=z.v('SCALE',rim,k=z.m('MULTIPLY',lit,float(option('rimk','2.0')))); warm=z.v('SCALE',(1.,.32,.30),k=z.m('MULTIPLY',z.m('MULTIPLY',z.ss(mq,-.22,.02),z.ss(mq,.30,.05)),z.ss(hq,16.,0.)))
bd=z.m('SUBTRACT',1.,z.m('ABSOLUTE',z.v('DOT_PRODUCT',D,tuple(Vector((.62,.30,-.72)).normalized())))); fbn=lambda sc_,dt,ro,di: z.n('ShaderNodeTexNoise',{'Vector':D,'Scale':sc_,'Detail':dt,'Roughness':ro,'Distortion':di}).outputs[0]
du=z.m('MULTIPLY',z.ss(bd,.55,1.),z.ss(fbn(2.6,9.,.62,.8),.38,.78)); neb=z.v('SCALE',z.ramp(fbn(1.7,5.,.55,.4),[(.30,(.05,.16,.42)),(.45,(.20,.09,.46)),(.58,(.52,.10,.36)),(.72,(.62,.26,.20))]),k=z.m('MULTIPLY',du,float(option('neb','.85')))); f2_=0.
for sc_,sz_,gn in((170.,.075,7.),(340.,.10,3.)): vo=z.n('ShaderNodeTexVoronoi',{'Vector':D,'Scale':sc_}); f2_=z.m('ADD',f2_,z.m('MULTIPLY',z.ss(vo.outputs['Distance'],sz_,0.),z.m('MULTIPLY',z.m('POWER',z.xyz(vo.outputs['Color'])[0],5.),gn)))      # bui sao nen (mo), cong them 9.096 sao that
space=z.v('ADD',z.v('ADD',z.v('ADD',st,z.v('SCALE',(.90,.92,1.),k=z.m('MULTIPLY',f2_,z.ss(bd,.2,1.,.25,1.)))),neb),(.0035,.0035,.008)); space=z.v('SCALE',space,k=z.ss(hq,0.,12.)); space=z.v('ADD',space,z.v('ADD',rim,warm))
day=z.ramp(z.m('MAXIMUM',el,0.),[(p_,hexl(c_)) for p_,c_ in((0.,'#FFD9A0'),(.02,'#FFAE86'),(.055,'#FF7F9E'),(.11,'#CC72DE'),(.19,'#7568EA'),(.32,'#3348C4'),(.55,'#1A2A86'),(1.,'#0F1A55'))]); cp_=z.m('MAXIMUM',cs,0.); day=z.v('ADD',z.v('SCALE',day,k=float(option('dayk','.80'))),z.v('ADD',z.v('SCALE',(1.,.52,.16),k=z.m('MULTIPLY',z.m('POWER',cp_,14.),.55)),z.v('SCALE',(1.,.80,.50),k=z.m('MULTIPLY',z.m('POWER',cp_,220.),1.6))))
upk=z.ss(el,.05,.24); day=z.v('ADD',day,z.v('ADD',z.v('SCALE',st,k=z.m('MULTIPLY',upk,float(option('dstar','7')))),z.v('ADD',z.v('SCALE',neb,k=z.m('MULTIPLY',upk,.55)),z.v('SCALE',(1.,.95,1.),k=z.m('MULTIPLY',f2_,z.m('MULTIPLY',upk,.7)))))); day=z.v('ADD',day,z.v('SCALE',(1.,.60,.26),k=z.m('MULTIPLY',z.ss(cs,math.cos(math.radians(2.2)),math.cos(math.radians(1.9))),4.)))      # mat troi to hon that ~7 lan
L=z.mix(gd,space,day); amb=z.v('SCALE',z.mix(z.ss(el,-.2,.7),(1.,.52,.50),(.40,.42,.92)),k=z.m('MULTIPLY',cv[0],float(option('amb','.90')))); amb=z.v('ADD',amb,z.v('SCALE',(1.,.50,.22),k=z.m('MULTIPLY',z.m('POWER',cp_,6.),z.m('MULTIPLY',cv[0],1.4)))); amb=z.v('ADD',amb,z.v('SCALE',(.30,.32,.46),k=z.m('MULTIPLY',z.m('SUBTRACT',1.,cv[0]),.55))); seer=z.m('MAXIMUM',lp['Is Camera Ray'],z.m('MULTIPLY',lp['Is Glossy Ray'],gd)); fin=z.mix(seer,amb,L); bg=z.n('ShaderNodeBackground',{0:fin,1:1.}); t.links.new(bg.outputs[0],o.inputs[0]); w.cycles.sampling_method='NONE'
sl=bpy.data.lights.new('nang','SUN'); sl.energy=float(option('sun','4.2')); sl.angle=math.radians(1.1); sl.color=(1,.86,.70); so=bpy.data.objects.new('nang',sl); collection.objects.link(so); so.rotation_mode='QUATERNION'
for i in range(FRAME_COUNT): so.rotation_quaternion=(-SF[i]).to_track_quat('-Z','Y'); so.keyframe_insert('rotation_quaternion',frame=i+1); sl.color=(1,.90-.22*(1-min(1,SF[i].z/.70)),.78-.38*(1-min(1,SF[i].z/.70))); sl.keyframe_insert('color',frame=i+1)
def frame_at_height(h): return int(np.argmin(abs(LOG_HEIGHTS-math.log(h))))+1      # khung ung voi do cao
# ================= vat the tai cho
if option('obj','1')=='1': load_part('earth_site')
for m in bpy.data.materials: m.cycles.emission_sampling='NONE'      # lop khong khi la 'phat sang': dung dua 5,7 trieu tam giac vao cay nguon sang (8 s/khung)
land.G.clear(); del HEIGHT_MAP; import gc; gc.collect()
# ================= render
bpy_scene.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices(); [setattr(d,'use',d.type=='OPTIX') for d in p.devices]; c=bpy_scene.cycles; c.device='GPU'; c.samples=int(option('spp','24')); c.use_adaptive_sampling=True; c.adaptive_threshold=.015; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_use_gpu=True; c.denoising_prefilter='ACCURATE'; c.max_bounces=4; c.diffuse_bounces=1; c.glossy_bounces=2; c.transparent_max_bounces=24; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=4; c.sample_clamp_direct=30; bpy_scene.render.use_persistent_data=True
bpy_scene.view_settings.view_transform='AgX'; bpy_scene.view_settings.look='AgX - '+option('look','Medium High Contrast')
for i in range(0,FRAME_COUNT,4): bpy_scene.view_settings.exposure=float(np.interp(LOG_HEIGHTS[i],_lh([2,100,1.2e3,8e3,1.2e5,8e5,3e6]),[.55,.50,.55,.60,.55,.45,.45]))+float(option('exp','0')); bpy_scene.view_settings.keyframe_insert('exposure',frame=i+1)
bpy_scene.render.use_motion_blur=option('mb','1')=='1'; bpy_scene.render.motion_blur_shutter=.35; bpy_scene.render.resolution_x,bpy_scene.render.resolution_y=1280,536; bpy_scene.render.resolution_percentage=int(option('pct','75')); bpy_scene.frame_start,bpy_scene.frame_end,bpy_scene.frame_step=1,int(option('last',FRAME_COUNT)),int(option('step','1')); bpy_scene.render.image_settings.file_format='JPEG'; bpy_scene.render.image_settings.quality=96; bpy_scene.render.use_overwrite=False; fd=EP+'/render/frames/'+option('out','earth')+'/f_'
import time
if option('save','0')=='1': bpy.ops.wm.save_as_mainfile(filepath=EP+'/models/earth_bach_dang.blend',compress=True); print('luu blend',flush=True)
fr=[int(v) for v in option('fr','').split(',') if v]
for f in (option('fh') and [frame_at_height(float(v)) for v in option('fh').split(',')]) or fr: bpy_scene.frame_set(f); bpy_scene.render.use_overwrite=True; bpy_scene.render.filepath=EP+f'/render/stills/earth_{f:04d}{option("tag","")}.jpg'; t0=time.time(); bpy.ops.render.render(write_still=True); print('FRAME',f,round(time.time()-t0,1),'s cao',round(CAMERA_HEIGHTS[f-1],1),flush=True)
if not fr and not option('fh') and option('norender','0')!='1': bpy_scene.render.filepath=fd; bpy.ops.render.render(animation=True)
print('DONE earth',flush=True)
