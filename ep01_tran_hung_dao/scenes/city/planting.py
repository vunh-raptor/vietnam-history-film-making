"""Trong cay theo loai, hang rao, co, den, anh sang Cycles. exec() trong me_linh_square.py sau city_blocks.py. Luoi cay: models/trees.blend (scenes/city/trees.py)."""
with bpy.data.libraries.load(EP+'/models/trees.blend') as (a,b): b.meshes=[n for n in a.meshes]
TREE_MESHES={m.name.split('.')[0]:m for m in b.meshes if m}; tree_random=random.Random(12)
def place(me,loc,rz=0,k=1,lean=0): o=bpy.data.objects.new('x',me); o.location=loc; o.rotation_euler=(tree_random.uniform(-lean,lean),tree_random.uniform(-lean,lean),rz); o.scale=(k,)*3 if not isinstance(k,tuple) else k; bpy_scene.collection.objects.link(o); return o
def plant(kind,x,y,z=.12,k=None): v=[n for n in TREE_MESHES if n.startswith(kind+'_')]; k=k or tree_random.uniform(.82,1.15); return place(TREE_MESHES[tree_random.choice(v)],(x,y,z),tree_random.uniform(0,math.tau),k,.02)
def segment_distance(p,q): 
    b=9e9
    for a,c in zip(q,q[1:]): a,c=np.array(a),np.array(c); d=c-a; t=np.clip(((p-a)@d)/max(1e-6,d@d),0,1); b=min(b,np.linalg.norm(p-a-d*t))
    return b
def under_bridge(x,y): 
    if not(-215<x<720 and 280<y<920): return False
    p=np.array([x,y]); return segment_distance(p,DECKL[0])<16.5 or segment_distance(p,DECKL[1])<6.5 or segment_distance(p,DECKL[2])<6.5
BIG=[(77.5,407,'si',1.75),(60,203,'si',.95),(66,226,'si',1.0),(62,436,'si',1.55),(126,455,'me',.8)]+[(44+tree_random.uniform(-6,10),y,'cau',tree_random.uniform(1.25,1.5)) for y in np.arange(338,412,7)]+[(30+tree_random.uniform(-6,6),y,'cau',tree_random.uniform(1.3,1.55)) for y in np.arange(342,408,11)]+[(x,y,'palm',tree_random.uniform(.95,1.2)) for x,y in((34,4),(39,9),(44,5),(37,15),(47,12),(41,-14),(47,-18),(52,-13),(56,-20),(45,-26),(28,62),(33,68))]
def near_big_tree(x,y): return any(math.hypot(x-a,y-b)<(9 if k=='si' else 4) for a,b,k,_ in BIG)
[plant(k,x,y,.12,z) for x,y,k,z in BIG]; cnt={}
for x,y,k in CITY_DATA['trees']:
    if under_bridge(x,y) or near_big_tree(x,y): continue
    z=.15
    if -85<x<6 and -72<y<48: kind=tree_random.choice(('viet','viet','viet','bang','me')); sc=tree_random.uniform(.72,1.0)*(1 if kind!='me' else .72)
    elif 6<=x<75 and -112<y<118: kind=tree_random.choice(('viet','bang','me','bang')); sc=tree_random.uniform(.8,1.05)
    elif y>112 and segment_distance(np.array([x,y]),[(33,112),(58,214),(82,303),(118,430),(160,575)])<9: kind=tree_random.choice(('young','young','young','me','viet')); sc=tree_random.uniform(.8,1.15) if kind=='young' else tree_random.uniform(.55,.8)
    elif 112<y<620 and segment_distance(np.array([x,y]),[(8,87),(38,217),(62,308),(99,440),(122,524)])<14: kind=tree_random.choice(('me','viet','me','bang')); sc=tree_random.uniform(.62,.9)
    elif k=='young': kind=tree_random.choice(('young','young','me','bang')); sc=tree_random.uniform(.8,1.2) if kind=='young' else tree_random.uniform(.5,.75)
    elif k=='park': kind=tree_random.choice(('me','viet','bang','si','me','dau')); sc=tree_random.uniform(.8,1.1)
    else:
        h=(int(x//170)*7+int(y//170)*13)%5; kind=(('dau','dau','dau','me'),('me','me','me','viet'),('viet','viet','me','bang'),('dau','me','dau','viet'),('me','bang','me','viet'))[h][tree_random.randrange(4)]; sc=tree_random.uniform(.78,1.08)
        if tree_random.random()<.12: continue
    plant(kind,x,y,z,sc); cnt[kind]=cnt.get(kind,0)+1
for x,y,k in CITY_DATA.get('ttrees',[]): under_bridge(x,y) or plant(tree_random.choice(('me','viet','dau','bang','viet','me')),x,y,.15,k)      # dai cay ram bo bac Thu Thiem
for q in CITY_DATA['shore']:      # bo Thu Thiem: cay bui ven song
    q=np.array(q)
    for a,b_ in zip(q,q[1:]):
        L=np.linalg.norm(b_-a); t=(b_-a)/max(L,1e-6); m=(a+b_)/2
        if m[0]<330 or abs(m).max()>1700: continue
        for u in np.arange(tree_random.uniform(0,3),L,3.4):
            for sg in(1,-1):
                p=a+t*u+np.array([-t[1],t[0]])*sg*tree_random.uniform(1.5,9)
                if any(inside(p,w[0]) for w in CITY_DATA['water']) or under_bridge(*p): continue
                r=tree_random.random(); plant('viet' if r<.35 else 'me' if r<.5 else 'ball',*p,.0,tree_random.uniform(.45,.95) if r<.5 else tree_random.uniform(1.6,3.6)); break
print('cay',cnt,flush=True)
# ----------------- hang rao, bon hoa
LV_=np.array([(0,0,0),(.5,0,-.03),(1,0,-.16),(.24,.42,.07),(.66,.40,.03),(.24,-.42,.07),(.66,-.40,.03)]); LF_=np.array([(0,1,3),(1,4,3),(1,2,4),(0,5,1),(1,5,6),(1,6,2)]); LMT={k:bpy.data.materials[n] for k,n in((0,'l_hedge'),(1,'l_hedgey'),(2,'l_hedger'),(3,'l_hedgeg'))}
normalized=lambda v:v/np.maximum(1e-9,np.linalg.norm(v,axis=-1,keepdims=True))
def leafmesh(p,n,L,W_,rng,m):
    k=len(p); d=normalized(rng.normal(size=(k,3))+n*.7); n=n+rng.normal(size=(k,3))*.6; n=normalized(n-d*(n*d).sum(1)[:,None]); b=np.cross(n,d); sc=rng.uniform(.65,1.2,(k,1,1))*L; V=(p[:,None]+(LV_[None,:,0:1]*d[:,None]+LV_[None,:,1:2]*b[:,None]*(W_/L)+LV_[None,:,2:3]*n[:,None])*sc).reshape(-1,3); F=(LF_[None]+7*np.arange(k)[:,None,None]).reshape(-1,3)
    me=bpy.data.meshes.new('hl'); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype('f').ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.astype('i').ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3,dtype='i')); me.materials.append(m); me.update(calc_edges=True); return me
rng=np.random.default_rng(5); MATERIALS['dkleaf']=make_material('dkleaf',(.012,.022,.008),.9)
for q,h_,col,z in HEDGES:
    n=len(q); a=np.array(q); inn=scale(q,off=-.07); me=bpy.data.meshes.new('hb'); me.from_pydata([(x,y,z) for x,y in inn]+[(x,y,z+h_-.07) for x,y in inn],[],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n,2*n))]); me.materials.append(MATERIALS['dkleaf']); place(me,(0,0,0))
    A_=abs(signed_area(q)); mn,mx=a.min(0),a.max(0); N_=int(min(90000,A_*2300)); pts=rng.uniform(mn,mx,(int(N_*np.prod(mx-mn)/max(A_,1)*1.05)+10,2)); ins=np.zeros(len(pts),bool)
    for i in range(n):
        x1,y1=a[i];x2,y2=a[(i+1)%n]; c_=((y1>pts[:,1])!=(y2>pts[:,1]))
        with np.errstate(all='ignore'): ins^=c_&(pts[:,0]<(x2-x1)*(pts[:,1]-y1)/(y2-y1)+x1)
    pts=pts[ins][:N_]; und=.035*np.sin(pts[:,0]*2.1)*np.cos(pts[:,1]*1.7); P_=[np.c_[pts,z+h_+und+rng.normal(size=len(pts))*.028]]; Nn=[np.tile([0,0,1.],(len(pts),1))]
    for i in range(n):
        L_=math.dist(q[i],q[(i+1)%n]); m_=int(L_*2000*h_); t=rng.uniform(size=(m_,1)); e=(a[(i+1)%n]-a[i])/max(L_,1e-6); P_.append(np.c_[a[i]*(1-t)+a[(i+1)%n]*t+rng.normal(size=(m_,2))*.022,z+rng.uniform(0,h_,m_)]); Nn.append(np.tile([e[1],-e[0],.15],(m_,1)))
    place(leafmesh(np.vstack(P_),np.vstack(Nn),.052,.027,rng,LMT[col]),(0,0,0))
for x,y,c_,k in(json.load(open(DATA+'/cones.json')) if os.path.exists(DATA+'/cones.json') else [(-12,-6,0,1),(-12.5,-1,0,.9),(-11.5,-29,1,1),(-12.5,-33,1,1),(-13.5,-37.5,0,1),(-9.5,-9,0,.8)]): place(TREE_MESHES['cone_%d'%min(1,c_)],(x,y,.3),tree_random.uniform(0,6),k*.95)
def stone_pot(x,y,k='tue_0',sc=1):      # chau da + van tue quanh tuong (anh A)
    V=[];
    for z,r in((0,.30),(.08,.34),(.14,.26),(.40,.52),(.52,.56),(.52,.48),(.44,.46)): V+=[(x+r*math.cos(i*math.tau/16),y+r*math.sin(i*math.tau/16),.16+z) for i in range(16)]
    lamp_bag.add('walk2',V,[(j*16+i,j*16+(i+1)%16,j*16+16+(i+1)%16,j*16+16+i) for j in range(6) for i in range(16)]+[tuple(range(96,112))]); place(TREE_MESHES[k],(x,y,.55),tree_random.uniform(0,6),sc)
lamp_bag=Bag(); cs=PLINTH_POINT+STATUE_OFFSET
for a in(35,85,150,205,265,325): stone_pot(cs.x+7.6*math.cos(math.radians(a)),cs.y+7.6*math.sin(math.radians(a)),tree_random.choice(('tue_0','tue_1')),tree_random.uniform(.75,.95))
for y in np.arange(-104,-58,1.0): place(TREE_MESHES['hedge_a45'],(float(east_kerb(y))+1.0,y,.17),0,(.9,1.02,1))      # hang rao doc cong vien Bach Dang (t02)
for y in np.arange(118,300,1.0):
    x=np.interp(y,[112,166,214,303],[33,47,58,82])+1.2
    if tree_random.random()<.16: plant('ball',x+tree_random.uniform(0,1.6),y,.2,tree_random.uniform(.5,.95))
# ----------------- den
def cylinder(m,x,y,z0,z1,r0,r1,n=12): V=[(x+r*math.cos(i*math.tau/n),y+r*math.sin(i*math.tau/n),z) for z,r in((z0,r0),(z1,r1)) for i in range(n)]; lamp_bag.add(m,V,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n,2*n))],[(0,0)]*(5*n))
B_keep=bag; bag=lamp_bag
for l in CITY_DATA['lamps']:
    x,y=l[:2]
    if -84<x<0 and -68<y<40: cylinder('pole',x,y,.1,.5,.13,.10); cylinder('pole',x,y,.5,4.0,.06,.045); cylinder('lamp',x,y,4.0,4.42,.10,.22); cylinder('pole',x,y,4.42,4.5,.40,.36)
    elif under_bridge(x,y): continue
    elif len(l)>2: a=math.radians(l[2]); street_lamp((x,y),(math.cos(a),math.sin(a)),.1,9,False)
    else: cylinder('steel',x,y,.1,.9,.16,.12); street_lamp((x,y),(-1 if x>-10 else 1,0),.1,9,False)
bag=B_keep; lamp_bag.make('lp_')
print('objects',len(bpy_scene.objects),flush=True)
def grass_near(ps,R=75,cap_=40000):      # bui co that quanh duong may quay
    g=[p for p in CITY_DATA['grass']]; n=0; PS=np.array([p[:2] for p in ps]); done_=set()
    for p in g:
        r=np.array(p[0]); lo,hi=r.min(0),r.max(0)
        if min(np.linalg.norm(np.maximum(0,np.maximum(lo-c,c-hi))) for c in PS)>R: continue
        for x in np.arange(lo[0]+.4,hi[0],.92):
            for y in np.arange(lo[1]+.4,hi[1],.92):
                if np.min(np.hypot(PS[:,0]-x,PS[:,1]-y))>R: continue
                st=[(x,y,1.)]      # o mep: chia nho dan cho khit duong bien
                while st:
                    u,v,k=st.pop(); h_=.46*k; I=[inside((u+i*h_,v+j*h_),p[0]) and not any(inside((u+i*h_,v+j*h_),h) for h in p[1:]) for i,j in((-1,-1),(1,-1),(1,1),(-1,1),(0,0))]
                    if any(inside((u,v),h) for h in CITY_DATA.get('nograss',[])): continue
                    if NATURAL and k>.6: st+=[(u+i*h_/2,v+j*h_/2,k/2) for i in(-1,1) for j in(-1,1)]; continue
                    if NATURAL and (I[4] and (all(I) or k<.3)):
                        if math.sin(u*1.3+2*math.sin(v*.7))*math.sin(v*1.1+u*.5)+.35*math.sin(u*4.1)*math.sin(v*3.7)>.52 and tree_random.random()<.85: continue      # cho dat trong
                        place(TREE_MESHES['tuft_%d'%tree_random.randrange(3)],(u+tree_random.uniform(-.12,.12),v+tree_random.uniform(-.12,.12),.200+tree_random.uniform(-.004,.006)),tree_random.uniform(0,6.28),(k*1.7,k*1.7,tree_random.uniform(.6,1.1))); n+=1      # xoay, chong len nhau: khong lo o vuong
                    elif all(I) or (k<.2 and I[4]): place(TREE_MESHES[('tuft_%d' if NATURAL else 'grass_%d')%tree_random.randrange(3)],(u,v,.20),tree_random.randrange(4)*math.pi/2,(k,k,tree_random.uniform(.6,1.0) if NATURAL else tree_random.uniform(.9,1.1)*max(.55,k))); n+=1
                    elif any(I) and k>.2: st+=[(u+i*h_/2,v+j*h_/2,k/2) for i in(-1,1) for j in(-1,1)]
                if n>cap_: return print('co',n)
    print('co',n,flush=True)
# ================= anh sang + Cycles
core.hdri(bpy_scene,'kloofendal_48d_partly_cloudy_puresky',float(core.argv('sky','1.0')),sun=float(core.argv('saz','35'))); wt=bpy_scene.world.node_tree; bg=next(n for n in wt.nodes if n.type=='BACKGROUND'); hs=wt.nodes.new('ShaderNodeHueSaturation'); lk=bg.inputs[0].links[0]; wt.links.new(lk.from_socket,hs.inputs['Color']); hs.inputs['Saturation'].default_value=.85; hs.inputs['Value'].default_value=1.22; wt.links.new(hs.outputs[0],bg.inputs[0])
core.sun((40,0,125),float(core.argv('sun','3.4')),(1,.945,.86),.6)
if core.argv('nat','0')=='1': load_part('daylight')
def setup_cycles(sp):
    bpy_scene.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices(); [setattr(d,'use',d.type=='OPTIX') for d in p.devices]; c=bpy_scene.cycles; c.device='GPU'; c.samples=sp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser='OPTIX'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transmission_bounces=3; c.transparent_max_bounces=12; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=6; bpy_scene.render.use_persistent_data=True
    bpy_scene.render.resolution_x,bpy_scene.render.resolution_y=1600,1000; bpy_scene.view_settings.view_transform='AgX'; bpy_scene.view_settings.look='AgX - Medium High Contrast'; bpy_scene.view_settings.exposure=float(core.argv('exp','1.2' if NATURAL else '0'))
    vl=bpy_scene.view_layers[0]; av=vl.aovs.add(); av.name='haze'; av.type='VALUE'      # mu khong khi theo khoang cach, tinh trong tung vat lieu nen vien vat the khong rang cua
    for m in bpy.data.materials:
        if not m.node_tree: continue
        N,L=m.node_tree.nodes,m.node_tree.links; o=N.new('ShaderNodeOutputAOV'); o.aov_name='haze'; c=N.new('ShaderNodeCameraData'); e=N.new('ShaderNodeMath'); e.operation='MULTIPLY_ADD'; e.inputs[1].default_value=-1/float(core.argv('haze','9000')); e.inputs[2].default_value=.03; x=N.new('ShaderNodeMath'); x.operation='EXPONENT'; y=N.new('ShaderNodeMath'); y.operation='SUBTRACT'; y.inputs[0].default_value=1; y.use_clamp=True; L.new(c.outputs['View Distance'],e.inputs[0]); L.new(e.outputs[0],x.inputs[0]); L.new(x.outputs[0],y.inputs[1]); L.new(y.outputs[0],o.inputs['Value'])
    t=bpy.data.node_groups.new('comp','CompositorNodeTree'); t.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); bpy_scene.compositing_node_group=t; N,L=t.nodes,t.links; r=N.new('CompositorNodeRLayers'); o=N.new('NodeGroupOutput'); x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(r.outputs['haze'],x.inputs[0]); L.new(r.outputs['Image'],x.inputs[6]); x.inputs[7].default_value=(.56,.65,.77,1); L.new(x.outputs[2],o.inputs[0])
