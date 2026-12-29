"""Hien vat tai bai coc (exec trong earth_descent.py). So do: docs/04_bach_dang_artifacts.md. Met -> don vi canh: chia UM."""
R1=np.random.default_rng(118)
def texture(z,f,uv,cs='sRGB'): return z.img(EP+'/../assets/tex/'+f,uv,cs)
# ---- 1. coc Yen Giang: bai 118 x 20 m, coc 20-30 cm con vo, cach ~1 m, cam xuong bun
def stakes():
    a=land.STK['az']; al=np.array([math.sin(a),math.cos(a)]); ac=np.array([al[1],-al[0]]); L,W=land.STK['L'],land.STK['W']; st=1.05; P=[]
    for i,uu in enumerate(np.arange(-14,L-14,st)):
        for vv in np.arange(-W/2+(i%2)*st/2,W/2,st): P.append(al*(uu+R1.normal()*.22)+ac*(vv+R1.normal()*.22))
    P=np.array(P); P=P[R1.random(len(P))>.17]      # vai coc da gay mat
    c1=CAMERA_PATH[-1][:2]*METRES_PER_UNIT; f=np.array([math.sin(math.radians(float(azimuth_at(HEIGHT_KEYS[0])))),math.cos(math.radians(float(azimuth_at(HEIGHT_KEYS[0]))))]); q=P-c1; lo=q@f; la=q@np.array([f[1],-f[0]]); P=P[~((lo<3.2)&(abs(la)<2.6))&(np.hypot(*q.T)>2.8)]      # chua loi may ha xuong
    g,_=ground_fields(P[:,0],P[:,1]); V,F,U,CV=[],[],[],[]; ns=11; prof=[-.45,-.05,.12,.4,.8,1.2]
    for k,(p,gz) in enumerate(zip(P,g)):
        r=R1.uniform(.10,.15); h=R1.uniform(1.3,2.1) if R1.random()>.12 else R1.uniform(.35,1.0); an=R1.uniform(0,6.28); tl=math.radians(abs(R1.normal())*5+(R1.uniform(12,24) if R1.random()<.12 else 0)); t=np.array([math.cos(an),math.sin(an)])*math.tan(tl); bd=R1.normal(size=2)*.03; zs=[z for z in prof if z<h-.12]+[h-.05,h]; ph=R1.uniform(0,6.28,3); cut=R1.uniform(.05,.22); ca=R1.uniform(0,6.28); b=len(V); near=np.hypot(*(p-c1))<40
        for j,z_ in enumerate(zs):
            rr=r*(1.06-.10*z_/2)*(1 if j<len(zs)-1 else .93)
            for m_ in range(ns):
                th=m_/ns*math.tau; k_=rr*(1+.055*math.sin(2*th+ph[0]+z_*1.3)+.045*math.sin(3*th+ph[1]-z_*2)+(.05*math.sin(5*th+ph[2]+z_*5) if near else 0)); zz=z_+(cut*math.cos(th-ca) if j>=len(zs)-2 else 0); V.append((p[0]+k_*math.cos(th)+t[0]*z_+bd[0]*math.sin(z_*2),p[1]+k_*math.sin(th)+t[1]*z_+bd[1]*math.sin(z_*2+1),gz+zz)); CV.append(z_)
        n=len(zs)
        for j in range(n-1):
            for m_ in range(ns): m2=(m_+1)%ns; F.append((b+j*ns+m_,b+j*ns+m2,b+(j+1)*ns+m2,b+(j+1)*ns+m_)); U+=[(m_/ns,zs[j]*.7+k*.37),((m_+1)/ns,zs[j]*.7+k*.37),((m_+1)/ns,zs[j+1]*.7+k*.37),(m_/ns,zs[j+1]*.7+k*.37)]
        c=len(V); V.append(tuple(np.mean(V[c-ns:c],0)+[0,0,.004])); CV.append(99)
        for m_ in range(ns): m2=(m_+1)%ns; F.append((c-ns+m_,c-ns+m2,c,c)); U+=[(0,0)]*4
    V=np.array(V); S_=on_sphere(V[:,0],V[:,1],V[:,2]); me=bpy.data.meshes.new('coc'); me.from_pydata(S_.tolist(),[],[f if f[2]!=f[3] else f[:3] for f in F]); ul=me.uv_layers.new(name='UVMap'); uu=[]; it=iter(range(0,len(U),4))
    for f,i in zip(F,it): uu+=U[i:i+(4 if f[2]!=f[3] else 3)]
    ul.data.foreach_set('uv',np.array(uu,'f4').ravel()); at=me.attributes.new('zz','FLOAT','POINT'); at.data.foreach_set('value',np.array(CV,'f4')); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    m,z,out=new_material('go_coc'); uv=z.n('ShaderNodeUVMap').outputs[0]; zz=z.n('ShaderNodeAttribute',attribute_name='zz').outputs['Fac']; uv2=z.v('MULTIPLY',uv,(1.,.55,1.)); c=texture(z,'bark_brown_02_diff.jpg',uv2); top=z.m('GREATER_THAN',zz,50.); wet=z.m('MULTIPLY',z.ss(zz,.25,1.25,1.,0.),z.m('SUBTRACT',1.,top)); c=z.mix(1.,c,(1.25,1.02,.84),'MULTIPLY'); c=z.mix(z.m('MULTIPLY',wet,.55),c,(.060,.048,.036)); c=z.mix(top,c,(.23,.15,.09)); bp=z.n('ShaderNodeBump',{'Strength':1.,'Distance':1.,'Height':z.m('MULTIPLY',z.n('ShaderNodeRGBToBW',{0:texture(z,'bark_brown_02_diff.jpg',uv2)}).outputs[0],.045/METRES_PER_UNIT)}); b=z.n('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':z.ss(wet,0.,1.,.88,.34),'Normal':bp.outputs[0]}); add_air(z,out,b.outputs[0],z.v('SCALE',c,k=1.7)); me.materials.append(m); o=bpy.data.objects.new('coc',me); collection.objects.link(o); print('coc',len(P),flush=True)
stakes()
# ---- 2. rung ngap man: bui su, vet, trang 2,5-5 m (cay thay the: Searsia lucida, Poly Haven CC0, dang bui tron tuong tu)
def mangrove():
    with bpy.data.libraries.load(EP+'/../assets/plants/searsia_lucida/searsia_lucida.blend') as (a,b): b.objects=[n for n in a.objects if n in('searsia_lucida_a_LOD2','searsia_lucida_b_LOD2','searsia_lucida_c_LOD2')]
    ME=[o.data for o in b.objects if o]; 
    for me in ME:
        for m in me.materials:
            if m and m.node_tree:
                for n in m.node_tree.nodes:
                    if n.type in('BUMP','NORMAL_MAP'): n.inputs['Strength'].default_value=0
                    if n.type=='DISPLACEMENT': [m.node_tree.links.remove(l) for l in list(n.outputs[0].links)]
    n=int(option('ntree','9000')); az_=np.radians(R1.uniform(-108,-12,n*3)); d=np.exp(R1.uniform(math.log(125),math.log(1700),n*3)); x,y=d*np.sin(az_),d*np.cos(az_); E,sd=land.fields(x[None].astype('f4'),y[None].astype('f4')); g,s_=land.flat(x[None].astype('f4'),y[None].astype('f4'),sd,d[None].astype('f4')); fo=land.forest(x[None].astype('f4'),y[None].astype('f4'),g,s_,d[None].astype('f4'))[0]; ok=(fo>R1.uniform(.25,.8,n*3))&(E[0]<7); x,y,g=x[ok][:n],y[ok][:n],g[0][ok][:n]; k=R1.uniform(1.1,2.1,len(x))*(1+np.hypot(x,y)/1700*.5); S_=on_sphere(x,y,g-.15)
    for i in range(len(x)): o=bpy.data.objects.new('cay',ME[i%len(ME)]); o.location=S_[i]; o.rotation_euler=(R1.normal()*.05,R1.normal()*.05,R1.uniform(0,6.28)); o.scale=(k[i]*R1.uniform(.9,1.35)/METRES_PER_UNIT,k[i]*R1.uniform(.9,1.35)/METRES_PER_UNIT,k[i]/METRES_PER_UNIT); collection.objects.link(o)
    print('cay ngap man',len(x),flush=True)
if option('tree','1')=='1': mangrove()
# ---- 3. tau Nguyen 27 m (theo uoc luong xac tau so 1 Takashima) mac can tren coc va o cua song
def ships():
    import boats; keep=set(bpy.data.objects); proto=[]
    for sd_ in range(2):
        boats.yuan_ship(None,seed=sd_,sails=True,torn=.03+.10*sd_); new=[o for o in bpy.data.objects if o not in keep]; keep=set(bpy.data.objects); c=bpy.data.collections.new(f'tau{sd_}')
        for o in new:
            for q in list(o.users_collection): q.objects.unlink(o)
            c.objects.link(o)
        proto.append(c)
    for m in bpy.data.materials:      # noi/bump tinh theo met: thu lai cho dung ti le khi vat bi thu 1/10.000
        if m.node_tree and m.name[0] in'yb':
            for n in m.node_tree.nodes:
                if n.type=='BUMP': n.inputs['Distance'].default_value/=METRES_PER_UNIT
    #   phuong vi, cach (m), huong mui, nghieng ngang, nghieng doc, mac can
    T=[(-73,78,20,11,2,1),(-49,150,-150,-7,-2,1),(-88,205,65,5,1,1),(-60,330,-120,-4,1,1),(-79,470,40,2,0,0),(-93,640,150,0,0,0),(-67,820,-160,0,0,0),(-84,980,170,0,0,0),(-72,1240,-170,0,0,0),(-57,1050,185,0,0,0),(-76,1500,175,0,0,0)]
    for i,(a,d,hd,rl,pi_,ag) in enumerate(T):
        x,y=d*math.sin(math.radians(a)),d*math.cos(math.radians(a)); g=float(ground_fields(x,y)[0][0]); zz=max(g+1.72,land.TIDE) if g>land.TIDE-1.9 else land.TIDE
        if g>.4: print('tau',i,'nam tren bai cao',round(g,1)); continue
        o=bpy.data.objects.new('tau_i',None); o.instance_type='COLLECTION'; o.instance_collection=proto[i%2]; o.location=on_sphere(x,y,zz); o.rotation_euler=(math.radians(pi_),math.radians(rl),math.radians(180-hd)); o.scale=(1/METRES_PER_UNIT,)*3; collection.objects.link(o)
if option('ship','1')=='1': ships()
# ---- 4. soi sang: duong hanh quan, be day khong doi tren man hinh
def waterways(*names):
    O=[]
    for w in land.json.load(open(land.H+'/data/osm_river.json',encoding='utf8'))['elements']:
        if w.get('tags',{}).get('name') in names: x,y=land.enu(np.array([p['lat'] for p in w['geometry']]),np.array([p['lon'] for p in w['geometry']])); O.append(np.c_[x,y])
    return O
def river_route(p0,p1,*names):      # duong ngan nhat doc theo tim song
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra; from scipy.spatial import cKDTree
    Q=waterways(*names); P=np.vstack(Q); I,J,D_=[],[],[]; b=0
    for q in Q: n=len(q); I+=list(range(b,b+n-1)); J+=list(range(b+1,b+n)); D_+=list(np.linalg.norm(np.diff(q,axis=0),axis=1)); b+=n
    T=cKDTree(P)
    for i,js in enumerate(T.query_ball_point(P,900)):
        for j in js:
            if j>i+1: I.append(i); J.append(j); D_.append(3*np.linalg.norm(P[i]-P[j])+1)
    n=len(P); W_=coo_matrix((D_,(I,J)),(n,n)).tocsr(); a,b_=T.query(p0)[1],T.query(p1)[1]; _,pr=dijkstra(W_,directed=False,indices=a,return_predecessors=True); r=[b_]
    while r[-1]!=a and pr[r[-1]]>=0: r.append(pr[r[-1]])
    return P[r[::-1]]
def to_local(*q): x,y=land.enu(np.array([a for a,_ in q]),np.array([b for _,b in q])); return np.c_[x,y]
def smooth_path(P,n=26,step=None):
    P=np.asarray(P,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; keep=np.r_[True,np.diff(L)>1]; P,L=P[keep],L[keep]; f=pchip(L,P,axis=0); d_end=np.hypot(*P[-1]); u_=np.linspace(0,1,900)**.55 if d_end<3000 else np.linspace(0,1,700); Q=f(u_*L[-1]); k=np.exp(-.5*(np.arange(-9,10)/3.5)**2); k/=k.sum(); E_=np.pad(Q,((9,9),(0,0)),'edge'); return np.stack([np.convolve(E_[:,j],k,'valid') for j in(0,1)],1)
def height_along(P): d=np.hypot(*P.T); j=np.clip(land.row(np.maximum(d,21)),0,land.NH-1).astype(int); i=((np.degrees(np.arctan2(P[:,0],P[:,1]))%360)/360*land.NW).astype(int)%land.NW; e=np.maximum([float(HEIGHT_MAP[a,b]) for a,b in zip(j,i)],-1.4); e=np.convolve(np.pad(e,12,'edge'),np.ones(25)/25,'valid'); return np.maximum(e,0)+np.interp(d,[0,300,3000,3e4,3e5],[1.1,2.2,25,260,2600])-1.0
prog=[]
def light_thread(name,P,colr,w_,f0,f1,gain=1.):
    P=smooth_path(P); V=on_sphere(P[:,0],P[:,1],height_along(P)); cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; sp_=cu.splines.new('POLY'); sp_.points.add(len(V)-1); sp_.points.foreach_set('co',np.c_[V,np.ones(len(V))].astype('f4').ravel()); o=bpy.data.objects.new(name,cu); collection.objects.link(o); e=bpy.data.objects.new(name+'_p',None); collection.objects.link(e)
    for f,v in((1,0.),(f0,0.),(f1,1.)): e.location.x=v; e.keyframe_insert('location',index=0,frame=f)
    t=bpy.data.node_groups.new(name,'GeometryNodeTree'); [t.interface.new_socket('Geometry',in_out=q,socket_type='NodeSocketGeometry') for q in('INPUT','OUTPUT')]; z=NB(t); i=t.nodes.new('NodeGroupInput'); u_=t.nodes.new('NodeGroupOutput')
    def loc(ob): q=t.nodes.new('GeometryNodeObjectInfo'); q.transform_space='ORIGINAL'; q.inputs[0].default_value=ob; return q.outputs['Location']
    tr=t.nodes.new('GeometryNodeTrimCurve'); t.links.new(i.outputs[0],tr.inputs[0]); fe=next(q for q in tr.inputs if q.name=='End' and q.enabled); t.links.new(z.xyz(loc(e))[0],fe); t.links.new(z.xyz(loc(e))[1],next(q for q in tr.inputs if q.name=='Start' and q.enabled)); ds=z.v('DISTANCE',t.nodes.new('GeometryNodeInputPosition').outputs[0],loc(camera)); rad=z.m('MULTIPLY',ds,w_*.00044); sr=t.nodes.new('GeometryNodeSetCurveRadius'); t.links.new(tr.outputs[0],sr.inputs[0]); t.links.new(rad,sr.inputs['Radius']); pc=t.nodes.new('GeometryNodeCurvePrimitiveCircle'); pc.inputs['Resolution'].default_value=6; pc.inputs['Radius'].default_value=1.; cm=t.nodes.new('GeometryNodeCurveToMesh'); t.links.new(sr.outputs[0],cm.inputs[0]); t.links.new(pc.outputs[0],cm.inputs[1])
    if 'Scale' in cm.inputs: t.links.new(rad,cm.inputs['Scale'])
    sm=t.nodes.new('GeometryNodeSetMaterial'); t.links.new(cm.outputs[0],sm.inputs[0]); m,q,out=new_material(name); em=q.n('ShaderNodeEmission',{0:(*colr,1),1:q.m('MULTIPLY',q.n('ShaderNodeLightPath').outputs['Is Camera Ray'],float(option('thr','1.7'))*gain)}); t2=m.node_tree; t2.links.new(em.outputs[0],out); sm.inputs['Material'].default_value=m; t.links.new(sm.outputs[0],u_.inputs[0]); md=o.modifiers.new('g','NODES'); md.node_group=t; o.visible_shadow=False; return e
def beacon(name,at,colr,keys,px=30.,lift=.05):      # diem sang, co khong doi tren man hinh: tam tron huong ve may, sang o tam, mo dan ra ria. at: diem hoac ham khung -> diem; keys: (khung, do sang)
    m,q,out=new_material(name); uv=q.n('ShaderNodeTexCoord').outputs['Object']; r=q.v('LENGTH',uv); ob=q.n('ShaderNodeObjectInfo').outputs['Color']; core=q.ss(r,.13,.06); halo=q.m('MULTIPLY',q.m('POWER',q.m('MAXIMUM',q.m('SUBTRACT',1.,r),0.),2.6),.95); s=q.m('MULTIPLY',q.m('ADD',q.m('MULTIPLY',core,5.),halo),q.xyz(ob)[0]); em=q.n('ShaderNodeEmission',{0:q.mix(core,colr,(1.,.93,.78)),1:q.m('MULTIPLY',s,q.n('ShaderNodeLightPath').outputs['Is Camera Ray'])}); tp=q.n('ShaderNodeBsdfTransparent'); ad=q.n('ShaderNodeAddShader'); t=m.node_tree; t.links.new(em.outputs[0],ad.inputs[0]); t.links.new(tp.outputs[0],ad.inputs[1]); t.links.new(ad.outputs[0],out)
    me=bpy.data.meshes.new(name); me.from_pydata([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[],[(0,1,2,3)]); me.materials.append(m); o=bpy.data.objects.new(name,me); collection.objects.link(o); o.visible_shadow=o.visible_diffuse=o.visible_glossy=False; o.rotation_mode='QUATERNION'; fs=[k for k,_ in keys]
    for f in range(max(1,fs[0]),min(FRAME_COUNT,fs[-1])+1):
        p=Vector(at(f) if callable(at) else at); c_=Vector(CAMERA_PATH[f-1]); o.location=p+(c_-p)*lift; o.rotation_quaternion=CQ[f-1]; o.scale=((c_-p).length*(1-lift)*px/(1280*camera_data.lens/camera_data.sensor_width),)*3; o.color=(float(np.interp(f,fs,[v for _,v in keys])),0,0,1)
        for w_ in('location','rotation_quaternion','scale','color'): o.keyframe_insert(w_,frame=f)
    for v,f in((True,1),(False,max(1,fs[0])),(True,min(FRAME_COUNT,fs[-1])+1)): o.hide_render=v; o.keyframe_insert('hide_render',frame=f)
def country_thread(f0,f1,f2,f3):      # soi sang men theo dang nuoc, tu cho dat tuong o Sai Gon ra song Bach Dang; toi noi thi thu ca duoi vao mot diem
    P=smooth_path(to_local(*country_map.ROAD)); V=on_sphere(P[:,0],P[:,1],height_along(P)); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(V,axis=0),axis=1))]; L/=L[-1]; e=light_thread('theo_nuoc',to_local(*country_map.ROAD),(1.,.40,.05),3.1,f0,f1,.8); e.animation_data_clear(); head=lambda f: float(land.sst(f,f0,f1)); tail=lambda f: float(land.sst(f,f2,f3))
    for f in range(1,f3+2): e.location=(head(f),tail(f),0); e.keyframe_insert('location',frame=f)
    q=bpy.data.objects['theo_nuoc']; q.hide_render=False; q.keyframe_insert('hide_render',frame=1); q.hide_render=True; q.keyframe_insert('hide_render',frame=f3)
    at=lambda f: [float(np.interp(head(f),L,V[:,j])) for j in range(3)]
    beacon('dau_soi',at,(1.,.62,.20),[(f0,0.),(f0+6,.8),(f1-4,.8),(f1,1.6),(f1+14,1.),(f3+30,1.),(f3+60,0.)]); beacon('sai_gon',tuple(V[0]),(1.,.62,.20),[(1,.7),(f0,1.2),(f0+16,.8),(f2,.8),(f2+30,0.)])
if option('thread','1')=='1':
    ROS,GLD=(1.,.24,.26),(1.,.66,.20); vk=(21.148,106.330); tl=(21.035,105.855)
    rt=river_route(to_local((21.10,106.33))[0],to_local((20.9430,106.7702))[0],'Sông Kinh Thầy','Sông Đá Vách','Sông Đá Bạc','Sông Bạch Đằng','Sông Thái Bình','Sông Thương'); print('tuyen rut',len(rt),'diem',round(np.linalg.norm(np.diff(rt,axis=0),axis=1).sum()/1000),'km',flush=True)
    light_thread('rut_quan',np.vstack([to_local(vk),rt,to_local((20.9385,106.7725),(20.9372,106.7768),(20.9366,106.7792))]),ROS,1.25,frame_at_height(6e5),frame_at_height(4e3))
    gi=river_route(to_local((21.0122,106.6235))[0],to_local((20.948,106.742))[0],'Sông Giá'); light_thread('song_gia',np.vstack([gi,to_local((20.9445,106.7600),(20.9405,106.7680),(20.9375,106.7745),(20.93655,106.7787))]),GLD,1.0,frame_at_height(1.2e5),frame_at_height(2.5e3))
    ch=river_route(to_local((20.8701,106.8529))[0],to_local((20.9340,106.7860))[0],'Sông Chanh'); light_thread('song_chanh',np.vstack([ch,to_local((20.9349,106.7835),(20.93585,106.7812))]),GLD,1.0,frame_at_height(1.2e5),frame_at_height(2.5e3))
    country_thread(14,88,112,176)
    if option('routes','0')=='1': light_thread('thuy_1287',to_local((21.72,108.62),(21.38,108.20),(21.12,107.75),(21.00,107.42),(20.86,107.12),(20.74,106.92),(20.80,106.80),(20.90,106.772)),ROS,.9,frame_at_height(9e6),frame_at_height(7e5)); light_thread('bo_1287',to_local((22.82,108.32),(22.10,107.05),(21.85,106.76),(21.45,106.50),(21.17,106.34),(21.10,106.10),tl),ROS,.9,frame_at_height(9e6),frame_at_height(7e5)); light_thread('van_nam',to_local((25.04,102.70),(23.80,103.20),(22.49,103.97),(21.72,104.87),(21.32,105.40),tl),ROS,.9,frame_at_height(9e6),frame_at_height(7e5))
# ---- 5. may tich khong lo o chan troi (cloud_sprites.py), am ban anh dung
def route_cards():
    AZ=[-101,-79,-58,-37,-14]; EX=[(-90,82,1.25,2),(-47,95,1.35,0),(-24,88,1.2,1),(-68,104,1.5,4)]; L=[(a,62+6*(i%2),1.,i) for i,a in enumerate(AZ)]+EX
    for n,(a,dk,k,i) in enumerate(L):
        d=dk*1000.; wd=44000.*k; hh=wd*480/1408; m,z,out=new_material(f'may_tich_{n}'); uv=z.n('ShaderNodeUVMap').outputs[0]; q=z.n('ShaderNodeTexImage'); q.image=bpy.data.images.load(EP+f'/earth/clouds/c{i}.exr',check_existing=True); q.extension='CLIP'; m.node_tree.links.new(uv,q.inputs[0]); lp=z.n('ShaderNodeLightPath').outputs; g=z.n('ShaderNodeNewGeometry').outputs; ar=air_along(z,z.v('SCALE',g['Incoming'],k=-1.),z.m('MULTIPLY',lp['Ray Length'],float(option('cair','.22')))); c=z.v('ADD',z.v('SCALE',z.v('MULTIPLY',q.outputs[0],ar[2]),k=float(option('ck','.80'))),z.v('SCALE',ar[0],k=1.)); al=z.m('MULTIPLY',q.outputs[1],camera_fade(z)[1]); em=z.n('ShaderNodeEmission',{0:c,1:1.}); tp=z.n('ShaderNodeBsdfTransparent'); mx=z.n('ShaderNodeMixShader',{0:al}); t=m.node_tree; t.links.new(tp.outputs[0],mx.inputs[1]); t.links.new(em.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],out)
        A0=math.radians(a); cx,cy=d*math.sin(A0),d*math.cos(A0); r=np.array([math.cos(A0),-math.sin(A0)]); base=-450.+300*(n%3)
        V=[]
        for sx,zz in((-1,0),(1,0),(1,1),(-1,1)): p_=on_sphere(cx+r[0]*sx*wd/2,cy+r[1]*sx*wd/2,base+zz*hh); V.append(tuple(p_))
        me=bpy.data.meshes.new('mt'); me.from_pydata(V,[],[(0,1,2,3)]); ul=me.uv_layers.new(name='UVMap'); ul.data.foreach_set('uv',[0,0.08,1,.08,1,1,0,1]); me.materials.append(m); o=bpy.data.objects.new('may_tich',me); collection.objects.link(o); o.visible_shadow=o.visible_diffuse=False
if option('card','1')=='1': route_cards()
# ---- 6. hat sang lo lung tren bai coc (MO): vang, hong, lam ngoc
def dust():
    import bmesh; f=np.array([math.sin(math.radians(float(azimuth_at(HEIGHT_KEYS[0])))),math.cos(math.radians(float(azimuth_at(HEIGHT_KEYS[0]))))]); rt=np.array([f[1],-f[0]]); c1=CAMERA_PATH[-1][:2]*METRES_PER_UNIT; n=int(option('nhat','520')); d=2.5*(70/2.5)**R1.random(n); la=R1.uniform(-.75,.75,n)*d; p=c1+f*d[:,None]+rt*la[:,None]; z0=R1.uniform(-1.2,1.,n)+R1.random(n)**1.6*np.minimum(1.2+d*.34,9)
    for k,cl in enumerate(((1.,.55,.16),(1.,.26,.40),(.20,.85,.95))):
        i=np.arange(n)%3==k; bm=bmesh.new(); C_=on_sphere(p[i,0],p[i,1],z0[i])
        for q,r_,dd in zip(C_,R1.uniform(.0014,.0042,i.sum()),d[i]): bmesh.ops.create_icosphere(bm,subdivisions=1,radius=r_*(1+dd*.035)/METRES_PER_UNIT,matrix=Matrix.Translation(Vector(q)))
        me=bpy.data.meshes.new('hat'); bm.to_mesh(me); bm.free(); m,z,out=new_material(f'hat{k}'); e=z.n('ShaderNodeEmission',{0:(*cl,1),1:float(option('hatk','3.2'))}); z.t.links.new(e.outputs[0],out); me.materials.append(m); o=bpy.data.objects.new('hat',me); collection.objects.link(o); o.visible_shadow=o.visible_diffuse=False
        for fr_,zz in((frame_at_height(60),-.8-.3*k),(FRAME_COUNT,.25*k)): o.location=(0,0,zz/METRES_PER_UNIT); o.keyframe_insert('location',frame=fr_)
        o.hide_render=True; o.keyframe_insert('hide_render',frame=1); o.hide_render=False; o.keyframe_insert('hide_render',frame=frame_at_height(60))
if option('hat','1')=='1': dust()
