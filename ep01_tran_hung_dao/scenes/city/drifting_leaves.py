"""Lop "lang man" (lm=1) cho canh bay: nhieu la hon han. exec() trong autumn.py truoc khi render. HU CAU toan bo: la, chim, hat sang, may.
Bon lop la: (1) truong la gan quanh may, (2) dam la tam trung, (3) dai lua la dan duong bay roi cuon quanh tuong, (4) la rai mat duong (nleaf trong autumn.py).
La tinh bang Geometry Nodes theo thoi gian nen nhoe chuyen dong dung va khong can keyframe tung la."""
drift_random=np.random.default_rng(1288); FPS=24.
class GeometryNodes:      # viet cay nut gon hon
    def __init__(z,name):
        z.t=bpy.data.node_groups.new(name,'GeometryNodeTree'); z.t.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); z.t.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); z.i=z.t.nodes.new('NodeGroupInput'); z.o=z.t.nodes.new('NodeGroupOutput')
    def n(z,ty,**k):
        q=z.t.nodes.new(ty); ins=k.pop('ins',{})
        for a,b in k.items(): setattr(q,a,b)
        for a,b in ins.items(): z.set(q.inputs[a],b)
        return q
    def set(z,sk,v):
        if hasattr(v,'is_output'): z.t.links.new(v,sk)
        else: sk.default_value=v
    def m(z,op,a,b=0.,c=0.): q=z.t.nodes.new('ShaderNodeMath'); q.operation=op; [z.set(q.inputs[i],v) for i,v in enumerate((a,b,c))]; return q.outputs[0]
    def v(z,op,a,b=None,c=None,s_=None):
        q=z.t.nodes.new('ShaderNodeVectorMath'); q.operation=op
        for i,x in enumerate((a,b,c)):
            if x is not None: z.set(q.inputs[i],x)
        if s_ is not None: z.set(q.inputs['Scale'],s_)
        return q.outputs['Value'] if op in('LENGTH','DOT_PRODUCT','DISTANCE') else q.outputs[0]
    def at(z,name,ty='FLOAT'): q=z.t.nodes.new('GeometryNodeInputNamedAttribute'); q.data_type=ty; q.inputs['Name'].default_value=name; return next(o for o in q.outputs if o.enabled and o.name=='Attribute')
    def xyz(z,a): q=z.t.nodes.new('ShaderNodeSeparateXYZ'); z.set(q.inputs[0],a); return q.outputs
    def com(z,a,b,c): q=z.t.nodes.new('ShaderNodeCombineXYZ'); [z.set(q.inputs[i],x) for i,x in enumerate((a,b,c))]; return q.outputs[0]
    def sst(z,x,a,b): q=z.t.nodes.new('ShaderNodeMapRange'); q.interpolation_type='SMOOTHSTEP'; z.set(q.inputs[0],x); q.inputs[1].default_value=a; q.inputs[2].default_value=b; return q.outputs[0]
    def loc(z,ob): q=z.t.nodes.new('GeometryNodeObjectInfo'); q.transform_space='ORIGINAL'; q.inputs[0].default_value=ob; return q.outputs['Location']
def point_cloud(name,n,**A):
    me=bpy.data.meshes.new(name); me.vertices.add(n)
    for k,v in A.items():
        v=np.asarray(v,'f'); vec=v.ndim==2; a=me.attributes.new(k,'FLOAT_VECTOR' if vec else 'FLOAT','POINT'); a.data.foreach_set('vector' if vec else 'value',v.ravel())
    o=bpy.data.objects.new(name,me); bpy_scene.collection.objects.link(o); return o
def leafmesh(name,mat_,curl=.22,wid=.46,oak=0):      # phien la cong, co gan giua, 2 nua gap nhe chu V, co cuong
    V=[];F=[]; nn=7
    for i in range(nn+1):
        t=i/nn; x=-1+2*t; w=wid*math.sin(math.pi*min(1,t*1.02+.02)**.82)**.9*(1+oak*(.28*math.cos(i*math.pi))); zc=curl*(x*x)-.05; V+=[(x,-w,zc+w*.34),(x,0,zc),(x,w,zc+w*.34)]
        if i: k=3*i; F+=[(k-3,k-2,k+1,k),(k-2,k-1,k+2,k+1)]
    b=len(V); V+=[(-1,-.018,curl-.05),(-1.55,-.012,curl+.10),(-1.55,.012,curl+.10),(-1,.018,curl-.05)]; F.append((b,b+1,b+2,b+3))
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.materials.append(mat_); [setattr(p,'use_smooth',True) for p in me.polygons]; o=bpy.data.objects.new(name,me); bpy_scene.collection.objects.link(o); o.location=(0,0,-500); o.hide_render=True; return o
def drifting_leaf_material(name,em=.5):      # moi la mot sac: do tham -> cam -> vang; nang xuyen qua la
    m=bpy.data.materials.new(name); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; out=next(x for x in N if x.type=='OUTPUT_MATERIAL'); N.remove(N['Principled BSDF']); oi=N.new('ShaderNodeObjectInfo'); r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=0; e[0].color=(.34,.030,.014,1); e[1].position=1; e[1].color=(.92,.50,.07,1)
    for p_,c_ in((.25,(.58,.075,.016)),(.5,(.78,.17,.022)),(.75,(.86,.31,.035))): q=e.new(p_); q.color=(*c_,1)
    L.new(oi.outputs['Random'],r.inputs[0]); d=N.new('ShaderNodeBsdfDiffuse'); t=N.new('ShaderNodeBsdfTranslucent'); L.new(r.outputs[0],d.inputs[0]); L.new(r.outputs[0],t.inputs[0]); a=N.new('ShaderNodeMixShader'); a.inputs[0].default_value=.62; L.new(d.outputs[0],a.inputs[1]); L.new(t.outputs[0],a.inputs[2]); g=N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.38; g.inputs[0].default_value=(1,.85,.6,1); a2=N.new('ShaderNodeMixShader'); a2.inputs[0].default_value=.06; L.new(a.outputs[0],a2.inputs[1]); L.new(g.outputs[0],a2.inputs[2])
    em_=N.new('ShaderNodeEmission'); L.new(r.outputs[0],em_.inputs[0]); em_.inputs[1].default_value=em; b=N.new('ShaderNodeAddShader'); L.new(a2.outputs[0],b.inputs[0]); L.new(em_.outputs[0],b.inputs[1]); L.new(b.outputs[0],out.inputs[0]); return m
LM=drifting_leaf_material('lm_leaf',float(core.argv('lglow','.42'))); LF=[leafmesh('lm_l0',LM),leafmesh('lm_l1',LM,.34,.34),leafmesh('lm_l2',LM,.15,.58,.5)]
lc=bpy.data.collections.new('lm_leaves'); bpy_scene.collection.children.link(lc)
for o in LF: bpy_scene.collection.objects.unlink(o); lc.objects.link(o)
def spin_and_instance(g,geo,pos,sc,t,inst_col=None,inst_ob=None):
    sp=g.n('GeometryNodeSetPosition',ins={'Geometry':geo,'Position':pos}); ip=g.n('GeometryNodeInstanceOnPoints'); g.t.links.new(sp.outputs[0],ip.inputs['Points'])
    if inst_col: ci=g.n('GeometryNodeCollectionInfo'); ci.inputs[0].default_value=inst_col; ci.inputs['Separate Children'].default_value=True; ci.inputs['Reset Children'].default_value=True; g.t.links.new(ci.outputs[0],ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value=True
    else: oi=g.n('GeometryNodeObjectInfo'); oi.inputs[0].default_value=inst_ob; g.t.links.new(oi.outputs['Geometry'],ip.inputs['Instance'])
    ax=g.n('FunctionNodeAxisAngleToRotation'); g.set(ax.inputs['Axis'],g.at('ax','FLOAT_VECTOR')); g.set(ax.inputs['Angle'],g.m('MULTIPLY_ADD',g.at('sp'),t,g.at('ph'))); g.t.links.new(ax.outputs[0],ip.inputs['Rotation']); g.set(ip.inputs['Scale'],sc); g.t.links.new(ip.outputs[0],g.o.inputs[0])
CAMO=bpy_scene.camera
def unit_vectors(n): v=drift_random.normal(size=(n,3)); return v/np.linalg.norm(v,axis=1)[:,None]
def leaf_field(name,n,box,size,carry,wind,vspread,amp,nearcut,inst=None):
    """La trong hop bao quanh may, ra mep nay vao mep kia (co 0 o mep nen khong thay nhay). carry: phan van toc may ma gio cuon la di theo."""
    B_=np.array(box,'f'); P0=drift_random.uniform(0,1,(n,3))*B_; vel=np.array(wind)+drift_random.normal(size=(n,3))*np.array(vspread); o=point_cloud(name,n,p0=P0,vel=vel,ax=unit_vectors(n),ph=drift_random.uniform(0,6.283,n),sp=drift_random.uniform(.7,3.2,n)*drift_random.choice([-1,1],n),sz=size[0]*(size[1]/size[0])**drift_random.uniform(0,1,n)**1.3,am=drift_random.uniform(.3,1,n)*amp,om=drift_random.uniform(.7,1.9,n))
    g=GeometryNodes(name); T=g.n('GeometryNodeInputSceneTime').outputs['Seconds']; Cc=g.loc(CAMO); C0=tuple(RP[0]); u=g.v('ADD',g.v('ADD',g.at('p0','FLOAT_VECTOR'),g.v('SCALE',g.at('vel','FLOAT_VECTOR'),s_=T)),g.v('SCALE',g.v('SUBTRACT',Cc,C0),s_=-(1-carry)))
    w=g.t.nodes.new('ShaderNodeVectorMath'); w.operation='WRAP'; g.set(w.inputs[0],u); w.inputs[1].default_value=tuple(B_/2); w.inputs[2].default_value=tuple(-B_/2); off=w.outputs[0]
    k=g.m('MULTIPLY_ADD',g.at('om'),T,g.at('ph')); a=g.at('am'); sw=g.com(g.m('MULTIPLY',a,g.m('SINE',k)),g.m('MULTIPLY',a,g.m('COSINE',g.m('MULTIPLY',k,.83))),g.m('MULTIPLY',a,g.m('MULTIPLY',.35,g.m('SINE',g.m('MULTIPLY',k,2.0)))))
    pos=g.v('ADD',Cc,g.v('ADD',off,sw)); e=g.xyz(g.v('DIVIDE',g.v('ABSOLUTE',off),tuple(B_/2))); fd=g.m('MULTIPLY',g.m('MULTIPLY',g.sst(e[0],1,.84),g.sst(e[1],1,.84)),g.sst(e[2],1,.8)); nr=g.sst(g.v('LENGTH',g.v('ADD',off,sw)),nearcut,nearcut*1.8); sc=g.m('MULTIPLY',g.at('sz'),g.m('MULTIPLY',fd,nr))
    spin_and_instance(g,g.i.outputs[0],pos,sc,T,None if inst else lc,inst); md=o.modifiers.new('g','NODES'); md.node_group=g.t; return o
KL=float(core.argv('lk','1')); 
if core.argv('lf','1')=='1':
    leaf_field('lm_near',int(7500*KL),(70,70,36),(.055,.125),.84,(-1.6,-1.1,-.75),(.9,.9,.35),.9,1.5)
    leaf_field('lm_mid',int(15000*KL),(300,300,110),(.11,.24),.72,(-2.2,-1.4,-.8),(1.3,1.3,.4),2.2,10)
# ---- hat sang lo lung (phan hoa / bui nang)
dm=bpy.data.materials.new('lm_dust'); dm.use_nodes=True; _n,_l=dm.node_tree.nodes,dm.node_tree.links; _e=_n.new('ShaderNodeEmission'); _e.inputs[0].default_value=(1,.72,.36,1); _e.inputs[1].default_value=2.6; _l.new(_e.outputs[0],next(x for x in _n if x.type=='OUTPUT_MATERIAL').inputs[0]); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1,location=(0,0,-500)); DU=bpy.context.object; DU.data.materials.append(dm); DU.hide_render=True; DU.visible_shadow=False
if core.argv('ldust','1')=='1': leaf_field('lm_dust',int(1500*KL),(34,34,18),(.0018,.0042),.93,(-.3,-.2,.12),(.25,.25,.15),.5,1.1,DU)
# ---- dai lua la: chay truoc ong kinh theo duong bay, het duong thi cuon len quanh tuong
RQ=globals().get('RQ',RP); _ex=[];_c0=np.array([PLINTH_POINT.x+STATUE_OFFSET.x,PLINTH_POINT.y+STATUE_OFFSET.y]); _v0=RQ[-1][:2]-_c0; _a0=math.atan2(_v0[1],_v0[0]); _r0=np.linalg.norm(_v0)
for i in range(1,241): t=i/240; a=_a0+t*math.tau*3.2; r=_r0*(1-t)**1.0*.72+5.2+(_r0*.28-5.2)*(1-min(1,t*4)); _ex.append((_c0[0]+r*math.cos(a),_c0[1]+r*math.sin(a),2.2+t*19))
_pth=np.vstack([RQ[::3]+np.array([0,0,-1.2])*np.clip(RQ[::3,2:3]/8,.15,1),np.array(_ex)]); _pth=gsm(_pth,4); cu=bpy.data.curves.new('lm_path','CURVE'); cu.dimensions='3D'; sp_=cu.splines.new('POLY'); sp_.points.add(len(_pth)-1); sp_.points.foreach_set('co',np.c_[_pth,np.ones(len(_pth))].astype('f').ravel()); PO=bpy.data.objects.new('lm_path',cu); bpy_scene.collection.objects.link(PO); PO.hide_render=True
_seg=np.r_[0,np.cumsum(np.linalg.norm(np.diff(_pth,axis=0),axis=1))]; _ip=np.interp(np.arange(FRAME_COUNT),np.arange(0,FRAME_COUNT,3)[:len(RQ[::3])],_seg[:len(RQ[::3])])      # quang duong may da di
PRG=bpy.data.objects.new('lm_prog',None); bpy_scene.collection.objects.link(PRG); _lead=np.linspace(0,1,FRAME_COUNT)**1.6*34      # dai la troi nhanh hon may mot chut
for f in range(0,FRAME_COUNT,2): PRG.location.x=float(_ip[f]+_lead[f]); PRG.keyframe_insert('location',index=0,frame=f+1); _w=min(1,max(0,(f-float(core.argv('gom','440')))/120)); PRG.location.y=_w*_w*(3-2*_w); PRG.keyframe_insert('location',index=1,frame=f+1)      # y = do gom: luc dau duong bay vong lai, dai la nhin doc truc thanh vong lua -> tha loang ra, khung 440-560 (vao Ton Duc Thang) moi gom thanh dai
def ribbon(name,n,span,rad,size,turns,off):
    a=drift_random.uniform(0,1,n)**1.5; o=point_cloud(name,n,a0=a*span,rr=rad*np.sqrt(drift_random.uniform(.02,1,n))*(1+.9*(drift_random.random(n)<.12)),th=drift_random.uniform(0,6.283,n),dv=drift_random.uniform(-4.5,.5,n),ax=unit_vectors(n),ph=drift_random.uniform(0,6.283,n),sp=drift_random.uniform(1,4.5,n)*drift_random.choice([-1,1],n),sz=size[0]*(size[1]/size[0])**drift_random.uniform(0,1,n))
    g=GeometryNodes(name); T=g.n('GeometryNodeInputSceneTime').outputs['Seconds']; _pg=g.xyz(g.loc(PRG)); pr=_pg[0]; gom=_pg[1]; w=g.t.nodes.new('ShaderNodeMath'); w.operation='WRAP'; g.set(w.inputs[0],g.m('MULTIPLY_ADD',g.at('dv'),T,g.at('a0'))); w.inputs[1].default_value=span; w.inputs[2].default_value=0; al=w.outputs[0]; ln=g.m('ADD',g.m('ADD',pr,al),off)
    oi=g.n('GeometryNodeObjectInfo'); oi.inputs[0].default_value=PO; oi.transform_space='ORIGINAL'; sc_=g.n('GeometryNodeSampleCurve'); sc_.mode='LENGTH'; g.t.links.new(oi.outputs['Geometry'],sc_.inputs[0]); g.set(sc_.inputs['Length'],ln); Pq,Tq=sc_.outputs['Position'],sc_.outputs['Tangent']
    side=g.v('NORMALIZE',g.v('CROSS_PRODUCT',Tq,(0,0,1))); up=g.v('CROSS_PRODUCT',side,Tq); an=g.m('ADD',g.m('MULTIPLY_ADD',al,turns,g.at('th')),g.m('MULTIPLY',T,-.9)); ud=g.m('DIVIDE',al,span); rr=g.m('MULTIPLY',g.m('MULTIPLY',g.at('rr'),g.m('MULTIPLY_ADD',ud,1.3,.45)),g.m('MULTIPLY_ADD',gom,-12.,13.)); hien=g.sst(g.m('SUBTRACT',g.m('MULTIPLY_ADD',gom,.74,.36),g.m('DIVIDE',g.at('ph'),6.283)),0,.04)
    wob=g.m('MULTIPLY',g.m('SINE',g.m('MULTIPLY_ADD',al,.062,g.m('MULTIPLY',T,-.7))),g.m('MULTIPLY_ADD',g.sst(ud,0,.35),6.5,1.2)); pos=g.v('ADD',Pq,g.v('ADD',g.v('SCALE',side,s_=g.m('MULTIPLY_ADD',rr,g.m('COSINE',an),wob)),g.v('SCALE',up,s_=g.m('MULTIPLY_ADD',rr,g.m('MULTIPLY',.62,g.m('SINE',an)),g.m('MULTIPLY',g.m('MULTIPLY',g.m('COSINE',g.m('MULTIPLY_ADD',al,.061,g.m('MULTIPLY',T,-.5))),g.m('MULTIPLY_ADD',g.sst(ud,0,.35),2.6,.9)),1.0)))))
    zz=g.xyz(pos); pos=g.com(zz[0],zz[1],g.m('MAXIMUM',zz[2],g.m('MULTIPLY_ADD',g.at('sz'),1.0,.12))); fd=g.m('MULTIPLY',hien,g.m('MULTIPLY',g.sst(ud,0,.03),g.sst(ud,1,.7))); spin_and_instance(g,g.i.outputs[0],pos,g.m('MULTIPLY',g.at('sz'),fd),T,lc); md=o.modifiers.new('g','NODES'); md.node_group=g.t
if core.argv('lr','1')=='1': ribbon('lm_rib',int(7000*KL),190,1.5,(.07,.17),.16,2.5)
# ---- chim: hai dan luon qua khoang troi mo dau va tren song
bm_=bpy.data.materials.new('lm_bird'); bm_.use_nodes=True; bm_.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.045,.035,.035,1); bm_.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9
def wing(sg):
    me=bpy.data.meshes.new('w'); me.from_pydata([(0,.12,0),(0,-.10,0),(sg*.30,-.05,.03),(sg*.30,.13,.03),(sg*.72,-.16,.0),(sg*.05,-.34,0),(sg*0,.26,0)],[],[(0,1,2,3),(3,2,4),(1,0,5),(0,6,3)]); me.materials.append(bm_); return me
def flock(n,p0,p1,f0,f1,spread,k):
    p0,p1=np.array(p0,float),np.array(p1,float); d=p1-p0; yaw_=math.atan2(-d[0],d[1]); W=[wing(-1),wing(1)]
    for i in range(n):
        root=bpy.data.objects.new('bird',None); bpy_scene.collection.objects.link(root); q=drift_random.normal(size=3)*np.array(spread); ph=drift_random.uniform(0,6.28); fr=drift_random.uniform(2.6,3.6); root.scale=(k*drift_random.uniform(.85,1.15),)*3; root.rotation_euler=(0,0,yaw_)
        for f in range(f0,f1+1,12): t=(f-f0)/(f1-f0); w=np.array([1.6*math.sin(ph+f*.03),1.2*math.cos(ph*2+f*.04),1.0*math.sin(ph+f*.05)]); root.location=tuple(p0+d*t+q+w); root.keyframe_insert('location',frame=f)
        for me,sg in zip(W,(-1,1)):
            o=bpy.data.objects.new('bw',me); bpy_scene.collection.objects.link(o); o.parent=root
            for f in range(f0,f1+1,2):
                gl=.35 if math.sin(ph*3+f*.045)>.35 else 1.; o.rotation_euler=(0,-sg*(.18+gl*.62*math.sin(ph+f/FPS*math.tau*fr*.62)),0); o.keyframe_insert('rotation_euler',index=1,frame=f)
if core.argv('lb','1')=='1': flock(17,(500,210,99),(560,420,84),1,250,(11,9,4),1.25); flock(11,(240,640,60),(330,470,52),150,430,(9,8,3.5),1.25)
# ---- cay gan duong bay dua nhe theo gio
_rt=np.array([p for p in RP if p[2]<30])[::10,:2]; _k=0; TN={m.name for n_,m in TREE_MESHES.items() if not any(w in n_ for w in('grass','tuft','hedge','cone'))}
if core.argv('lsway','1')=='1':
    for o in list(bpy_scene.objects):
        if o.type!='MESH' or o.animation_data or not o.data or o.data.name not in TN: continue
        if np.min(np.hypot(*(_rt-np.array(o.location[:2])).T))>42: continue
        r0=tuple(o.rotation_euler); ph=drift_random.uniform(0,6.28); a=drift_random.uniform(.010,.020); _k+=1
        for f in range(1,FRAME_COUNT+13,10): o.rotation_euler=(r0[0]+a*math.sin(ph+f/24*1.5),r0[1]+a*.8*math.sin(ph*2+f/24*2.1),r0[2]); o.keyframe_insert('rotation_euler',frame=f)
print('cay dua',_k,flush=True)
# ---- troi: may that (HDRI kloppenheim_06, CC0) doi sang bang mau dao - hong - tim khoi, mat troi trong anh xoay ve dung huong nang
wn=bpy_scene.world.node_tree; N,L=wn.nodes,wn.links; AZs=float(core.argv('az','274')) if core.argv('az')!='auto' else AZ; tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(math.radians(float(core.argv('stilt','0'))),0,math.radians(AZs-127.9+float(core.argv('skyr','0')))); en=N.new('ShaderNodeTexEnvironment'); en.image=bpy.data.images.load(EP+'/../assets/hdri/kloppenheim_06_puresky.hdr'); L.new(tc.outputs['Generated'],mp.inputs[0]); L.new(mp.outputs[0],en.inputs[0])
sx=N.new('ShaderNodeSeparateColor'); L.new(en.outputs[0],sx.inputs[0]); rb=N.new('ShaderNodeMath'); rb.operation='DIVIDE'; L.new(sx.outputs[0],rb.inputs[0]); ab=N.new('ShaderNodeMath'); ab.operation='ADD'; ab.inputs[1].default_value=.02; L.new(sx.outputs[2],ab.inputs[0]); L.new(ab.outputs[0],rb.inputs[1])      # ti le do/lam: troi xanh thap, may va vung nang cao
cl=N.new('ShaderNodeMapRange'); cl.interpolation_type='SMOOTHSTEP'; cl.inputs[1].default_value=.46; cl.inputs[2].default_value=.98; L.new(rb.outputs[0],cl.inputs[0]); lu=N.new('ShaderNodeRGBToBW'); L.new(en.outputs[0],lu.inputs[0]); lg=N.new('ShaderNodeMapRange'); lg.interpolation_type='SMOOTHSTEP'; lg.inputs[1].default_value=.10; lg.inputs[2].default_value=1.6; L.new(lu.outputs[0],lg.inputs[0])
sz_=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'],sz_.inputs[0]); gr=N.new('ShaderNodeValToRGB'); ge=gr.color_ramp.elements; ge[0].position=0; ge[0].color=(1.0,.56,.27,1); ge[1].position=.62; ge[1].color=(.20,.22,.40,1)
for p_,c_ in((.07,(.95,.50,.30)),(.17,(.74,.40,.36)),(.33,(.44,.31,.42))): q=ge.new(p_); q.color=(*c_,1)
L.new(sz_.outputs[2],gr.inputs[0]); cr=N.new('ShaderNodeValToRGB'); ce=cr.color_ramp.elements; ce[0].position=0; ce[0].color=(.34,.20,.26,1); ce[1].position=1; ce[1].color=(1.0,.80,.55,1); q=ce.new(.4); q.color=(.80,.45,.36,1); L.new(lg.outputs[0],cr.inputs[0])
mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(cl.outputs[0],mx.inputs[0]); L.new(gr.outputs[0],mx.inputs[6]); L.new(cr.outputs[0],mx.inputs[7])
dt=N.new('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; dt.inputs[1].default_value=tuple(sun_direction(AZs,float(core.argv('el','22')))); L.new(tc.outputs['Generated'],dt.inputs[0]); pw=N.new('ShaderNodeMath'); pw.operation='POWER'; mxx=N.new('ShaderNodeMath'); mxx.operation='MAXIMUM'; mxx.inputs[1].default_value=0; L.new(dt.outputs['Value'],mxx.inputs[0]); L.new(mxx.outputs[0],pw.inputs[0]); pw.inputs[1].default_value=9; sm=N.new('ShaderNodeVectorMath'); sm.operation='SCALE'; sm.inputs[0].default_value=(1.1,.62,.26); L.new(pw.outputs[0],sm.inputs['Scale']); ad_=N.new('ShaderNodeVectorMath'); L.new(mx.outputs[2],ad_.inputs[0]); L.new(sm.outputs[0],ad_.inputs[1])
sk=N.new('ShaderNodeVectorMath'); sk.operation='SCALE'; sk.inputs['Scale'].default_value=float(core.argv('sky','.62'))/max(1e-6,bgw.inputs[1].default_value); L.new(ad_.outputs[0],sk.inputs[0]); lp=N.new('ShaderNodeLightPath'); cg=N.new('ShaderNodeMath'); cg.operation='MAXIMUM'; L.new(lp.outputs['Is Camera Ray'],cg.inputs[0]); L.new(lp.outputs['Is Glossy Ray'],cg.inputs[1]); old=bgw.inputs[0].links[0].from_socket
am=N.new('ShaderNodeMix'); am.data_type='RGBA'; am.blend_type='MULTIPLY'; am.inputs[0].default_value=1; am.inputs[7].default_value=(1.05,.93,1.06,1); L.new(old,am.inputs[6]); fx=N.new('ShaderNodeMix'); fx.data_type='RGBA'; L.new(cg.outputs[0],fx.inputs[0]); L.new(am.outputs[2],fx.inputs[6]); L.new(sk.outputs[0],fx.inputs[7]); L.new(fx.outputs[2],bgw.inputs[0])
for n in bpy_scene.compositing_node_group.nodes:
    if n.type=='MIX': n.inputs[7].default_value=(.93,.55,.36,1)      # mu xa ngả hong
for m in bpy.data.materials:      # den duong len den: anh vang am
    if m.name=='lampg' and m.node_tree: b=m.node_tree.nodes.get('Principled BSDF'); b.inputs['Emission Color'].default_value=(1,.62,.25,1); b.inputs['Emission Strength'].default_value=9
for o in bpy_scene.objects:
    if o.type=='LIGHT' and o.data.type=='SUN': o.data.color=(1,.62,.32); o.data.angle=math.radians(1.4)
cam.data.dof.aperture_fstop=float(core.argv('dof','1.1'))

bpy_scene.cycles.volume_step_rate=float(core.argv('vstep','1'))
