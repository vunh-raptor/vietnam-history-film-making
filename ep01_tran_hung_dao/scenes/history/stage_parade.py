"""Duyet binh o Dong Bo Dau, thang 8 am lich 1284. Toan thu, Ban ky q.5: 'Thu bat nguyet, Hung Dao Vuong dieu vuong hau chu quan, dai duyet vu Dong Bo Dau';
thang gieng 1285 giac bat duoc quan ta, tren tay deu thich hai chu Sat That. Vi tri: bo song Hong gan cau Long Bien. San dai, co, trong, hang ngu: gia dinh.
Co sau chu 'Pha cuong dich, bao hoang an' la co cua Tran Quoc Toan (Toan thu q.5)."""
DONG_BO_DAU=(-96195,11823)
def flag_material(name,color,image=None,text_color=(.02,.012,.010)):      # vai co, co the co chu theu
    m=bpy.data.materials.get(name)
    if m: return m
    m,z,o=new_material(name); uv=z.n('ShaderNodeUVMap').outputs[0]; p=z.xyz(uv); n=z.noi(uv,7.,5.).outputs[0]; c=z.mix(z.ss(n,.3,.7),tuple(q*.75 for q in color),color); e=z.m('MINIMUM',z.m('MINIMUM',p[0],z.m('SUBTRACT',1.,p[0])),z.m('MULTIPLY',z.m('MINIMUM',p[1],z.m('SUBTRACT',1.,p[1])),3.)); c=z.mix(z.ss(e,.075,.06),c,(.62,.42,.12) if color[0]<.5 or color[1]<.1 else (.42,.02,.015))
    if image: k=z.img(armor.PATTERN_DIR+image,uv,'Non-Color','Cubic','CLIP'); c=z.mix(z.ss(k,.55,.35),c,text_color)
    z.t.links.new(z.mxs(.45,z.n('ShaderNodeBsdfDiffuse',{0:c}).outputs[0],z.n('ShaderNodeBsdfTranslucent',{0:c}).outputs[0]),o); return m
def banner(name,color,width=.95,length=2.9,height=6.2,image=None):      # co phuon dung: can tre, thanh ngang, vai dai lay gio
    with core.into(name) as c:
        nx,ny=14,44; u=np.linspace(0,1,nx+1); v=np.linspace(0,1,ny+1); U,Vv=np.meshgrid(u,v); X_=np.stack([.05+U*width,.05*np.sin(Vv*7+U*2),height-.12-Vv*length],-1).reshape(-1,3); uv=np.stack([U,1-Vv],-1).reshape(-1,2); F=grid_faces(ny+1,nx+1); o=mesh('vfl_'+name,X_,F,flag_material(name,color,image),uv[F.ravel()]); boats.beam((0,0,-.3),(0,0,height+.12),.028,people.flat_mat('can_co',(.24,.10,.035),.5),8); boats.beam((-.05,0,height-.10),(width+.10,0,height-.10),.014,people.flat_mat('can_co',(.24,.10,.035),.5),6); people.lathe('dinh_co',[(0,0),(.04,0),(.05,.05),(.02,.10),(.035,.13),(0,.22)],armor.gold_material(),12,(0,0,height+.10))
        for q in list(c.objects)+[o]:
            if q.name not in c.objects: c.objects.link(q)
        if o.name in collection.objects: collection.objects.unlink(o)
    flutter(c,('vfl',)); return c
def war_drum(x,y,z,k=1.,rz=0.):      # trong tran: tang go son do, mat da, dinh dong
    r=.52*k; h=.62*k; V=np.linspace(-1,1,11); e=bpy.data.objects.new('trong',None); collection.objects.link(e); a=people.lathe('tang',[(r*(1+.13*(1-q*q)),q*h) for q in V],plain_material('son_do',(.36,.020,.014),.28),48,(0,0,0)); O=[a]
    for q in(-1,1): O.append(people.lathe('da',[(0,q*(h+.012)),(r*.90,q*(h+.010)),(r*1.0,q*(h-.012))],plain_material('da_trong',(.62,.50,.33),.55,noise=(3.,(.46,.33,.19))),48,(0,0,0)))
    for q in O: q.parent=e
    for i in range(28):
        t=i*math.tau/28
        for q in(-1,1): n=people.lathe('dinh',[(0,.02),(.012,.012),(.016,0)],armor.gold_material(),8,(math.cos(t)*r*1.02,math.sin(t)*r*1.02,q*(h-.05))); n.rotation_euler=(0,math.pi/2,t); n.parent=e
    e.rotation_euler=(math.pi/2,0,rz); e.location=(x,y,z+1.25*k); g=plain_material('go_gia',(.10,.040,.018),.5)
    for sx in(-1,1):
        for sy in(-1,1): boats.beam((x+sx*.62*k,y+sy*.42*k,z),(x+sx*.30*k,y+sy*.30*k,z+1.30*k),.045*k,g,8)
    return e
def parade_ranks(spots,ground_at,facing=0.,beats=(),delays=(0,3,1,5,2),seed=4,jitter=.10):      # hang: [(x,y)], ra: mat dat f(x,y); nhip: khung ho
    with core.into('kho_duyet'): Z_=soldiers.load_soldiers('parade')
    rg=random.Random(seed); CC=[]
    for i,o in enumerate(Z_):      # moi mau mot collection: luoi co shape key chi duoc dung chung khi nhan ban qua collection
        with core.into('duyet_c%d'%i) as c: pass
        c.objects.link(o); CC.append(c)
        k=o.data.shape_keys.key_blocks['war_cry']; d=delays[i%5]; k.value=0; k.keyframe_insert('value',frame=1)
        for j,f in enumerate(beats):
            f+=d; k.value=0. if j==0 else .72; k.keyframe_insert('value',frame=f-7); k.value=1.; k.keyframe_insert('value',frame=f); k.keyframe_insert('value',frame=f+26); k.value=.80; k.keyframe_insert('value',frame=f+36)
    for x,y in spots: o=place_collection(rg.choice(CC),name='linh'); x+=rg.uniform(-jitter,jitter); y+=rg.uniform(-jitter,jitter); o.location=(x,y,ground_at(x,y)); o.rotation_euler=(0,0,facing+rg.uniform(-.09,.09)); q=rg.uniform(.96,1.05); o.scale=(q,q,q)
def parade_ground(az,rise=.10):      # bai bo song bang phang, co lua thua
    KH=scene_frame(az,0.); g=lambda x,y: .62+.05*noise.noise(Vector((x*.35,y*.35,0)))+.018*noise.noise(Vector((x*1.9,y*1.9,3)))-float(land.sst(y,24.,33.))*1.9; ground_patch(((-46,46),(-14,34)),.28,g,core.pbr('soil','brown_mud_leaves_01',.4,(.80,.60,.44))); return KH,g
def river_backdrop(az,**k): ground(az,62,dmax=24000.); river_surface(az,66,wave=.05,calm=.25,stk=False,wind=2.5)
sun_azimuth=lambda: float(SUN_ANGLES[FRAME_COUNT//2][0])
@scene('parade',look='break',frames=216,hour=6.42,water=.0,date=(1284,9,20),place=DONG_BO_DAU,indoors=(3.0,330.,2600.))
def _():      # nhin tu giua hang quan len dai: vuong dung nguoc nang, mat troi sau lung
    az=sun_azimuth()-1.2; KH,g=parade_ground(az); w,fl,red,da=wood_materials(); zd=.62+1.15; boats.box((0,14.6,.62+.55),(6.4,4.6,1.16),w,bev=.03); boats.box((0,14.6,zd),(6.7,4.9,.10),fl,bev=.02)
    for i in range(4): boats.box((0,12.0-i*.36,.62+.98-i*.26),(1.9,.40,.16),fl,bev=.02)
    T=acting.armored_lord(pose=acting.PROUD,helmet=True,nf=FRAME_COUNT,cloak_color=(.42,.014,.010)); soldiers.sword(T,toward=(.0,-.55,-1.),length=.82); T.location=(0,13.1,zd+.05); T.rotation_euler.z=.10; people.animate(T,[(1,acting.PROUD),(118,acting.PROUD),(140,acting.SWORD_RAISED),(FRAME_COUNT,acting.SWORD_RAISED)]); people.idle(T,.010,2,('neck_01','head')); acting.express(T,[(1,dict(resolve=.9)),(118,dict(resolve=1.)),(136,dict(anger=.7,shout=.8)),(168,dict(anger=.6,shout=1.)),(184,dict(resolve=1.,anger=.4))],[(1,(0,-.15)),(FRAME_COUNT,(0,-.15))])
    A_=banner('co_do',(.46,.018,.012)); V_=banner('co_vang',(.70,.40,.05)); X6=banner('co_toan',(.74,.44,.07),1.05,3.9,7.2,'flag_toan.png')
    for i,x in enumerate((-13.,-10.4,-7.8,-5.2,5.2,7.8,10.4,13.)): place_collection((A_,V_)[i%2],(x,16.8+abs(x)*.12,.55),(0,0,-.25+.05*i),'co')
    place_collection(X6,(3.35,16.3,zd),(0,0,-.1),'co'); war_drum(-4.7,12.3,.62,1.25,.25); war_drum(4.9,12.3,.62,1.25,-.25)
    H=[(s_*(1.25+1.22*i),-6.4+1.55*j) for s_ in(-1,1) for i in range(11) for j in range(11)]; parade_ranks(H,g,math.pi,(150,196))
    with core.into('tneo') as c3: boats.viet_boat(None,None,2,frames=2,flag=True)
    for x,y,a in((-19,44,1.35),(-4,52,1.5),(15,47,1.7),(30,58,1.55)): b=core.coll_inst(c3,(x,y,0.),(0,0,a)); [(setattr(b,'location',(x,y,.03*math.sin(f/17+x))),keyframe(b,'location',f)) for f in range(1,FRAME_COUNT+8,8)]
    yellow_flags(); grass_field(9000,((-14,14),(-9,22)),(.05,.20),lambda x,y: abs(x)<1.0 or (abs(x)<3.6 and 11<y<17.2),g,((.16,.17,.05),(.30,.26,.09))); core.light('AREA',(1.6,8.2,2.4),150,(1.,.72,.50),2.2,target=(0,13.1,zd+1.2)); core.light('AREA',(-3.,-9.,3.4),260,(.62,.60,1.),4.,target=(0,0,1.2)); attach_all((T.name,)); T.parent=FRAME
    set_camera([(1,to_world((.35,-7.6,1.42)),to_world((.0,13.1,zd+1.30)),36,20.),(130,to_world((.10,1.2,1.10)),to_world((0,13.1,zd+1.42)),40,11.9),(FRAME_COUNT,to_world((-.05,4.6,1.02)),to_world((0,13.1,zd+1.62)),40,8.6)],hh=.6,fst=5.); river_backdrop(az); armor.wind((*(-heading_vector(az+90)*.85+heading_vector(az)*-.35),.16),78,1.1,FRAME_COUNT,5)
@scene('tattooed_ranks',look='break',frames=216,hour=6.55,water=.0,date=(1284,9,20),place=DONG_BO_DAU,indoors=(3.0,330.,2600.))
def _():      # mat quan trong nang som: gio tay xam Sat That, ho vang
    az=(sun_azimuth()+SCENE.get('turntable',204))%360; KH,g=parade_ground(az); NH=(40,92,150); HO=[]
    for i,(ai,x,y,rz,banded,d) in enumerate((('yk',-.62,3.05,.10,True,0),('dt',.72,3.35,-.12,False,3),('l1',-1.85,3.75,.18,True,2),('l4',1.98,4.05,-.20,True,4),('l2',-.02,4.75,.0,False,5))):
        r=acting.bare_soldier('S%d'%i,ai,pose=soldiers.SOLDIER_POSES['attention'],headband=banded,sweat=.35); soldiers.spear(r,'l',(0,0,1.)) if ai!='yk' else 0; r.location=(x,y,g(x,y)); r.rotation_euler.z=rz; N_,S1,S2=(soldiers.SOLDIER_POSES[q] for q in('attention','oath','oath_wide')); ks=[(1,N_)]; bs=[(1,dict(resolve=.9))]
        for j,f in enumerate(NH): f+=d; ks+=[(f-9,N_ if j==0 else S2),(f,S1),(f+30,S1)]+([(f+40,S2)] if j<2 else []); bs+=[(f-9,dict(resolve=1.,anger=.2)),(f-1,dict(shout=1.15,anger=.45)),(f+9,dict(shout=.35,anger=.6)),(f+13,dict(shout=.35,anger=.6)),(f+17,dict(shout=1.2,anger=.45)),(f+31,dict(shout=.9,anger=.5)),(f+38,dict(resolve=1.,anger=.35))]
        people.animate(r,ks); people.idle(r,.014,i+3); acting.express(r,bs,[(1,(0,.05)),(FRAME_COUNT,(0,.05))],seed=i+11); HO.append(r); report_memory(ai)
    H=[(-9.6+1.2*i+(.6 if j%2 else 0),5.9+1.35*j) for i in range(17) for j in range(12)]; parade_ranks(H,g,0.,NH); report_memory('hang quan')
    A_=banner('co_do',(.46,.018,.012)); V_=banner('co_vang',(.70,.40,.05)); X6=banner('co_toan',(.74,.44,.07),1.05,3.9,7.2,'flag_toan.png')
    for i in range(13): x=-13+2.2*i; y=8.4+3.6*(i%3)+.4*i%1.; place_collection((A_,V_)[i%2],(x,y,.55),(0,0,.2+.1*(i%3)),'co')
    place_collection(X6,(2.55,7.2,.55),(0,0,.15),'co'); grass_field(5000,((-12,12),(0,16)),(.05,.18),lambda x,y: False,g,((.16,.17,.05),(.30,.26,.09))); attach_all(tuple(r.name for r in HO)); [setattr(r,'parent',FRAME) for r in HO]
    set_camera([(1,to_world((-1.25,1.05,1.62)),to_world((-.62,3.05,2.12)),38,2.1),(58,to_world((-.85,.55,1.50)),to_world((-.35,3.1,2.26)),33,2.6),(FRAME_COUNT,to_world((.10,-3.3,2.85)),to_world((.10,5.4,2.45)),30,6.6)],hh=1.1,fst=2.8); report_memory('truoc nen'); river_backdrop(az); report_memory('nen'); tree_line(az,60,1600,90,1200,zmin=.5,big=.8); report_memory('cay')
# ---------------- 07e ba bai coc: ba kieu coc khac nhau theo mo ta khai quat (docs/04 muc 1-3). Ba goc may trong mot canh, cat o khung 58 va 114
def hard_cuts(cs):      # cat cung giua khung c va c+1 ma nhoe chuyen dong khong keo vet
    for o in(camera,camera_data):
        for fc in core.fcurves(o):
            for c in cs:
                a,b=fc.evaluate(c),fc.evaluate(c+1); k=fc.keyframe_points.insert(c+.50,a); k.interpolation='CONSTANT'; k=fc.keyframe_points.insert(c+.51,b); k.interpolation='LINEAR'
            fc.update()
def lone_stake(name,L):      # L: (x, y, r, dai, huong nghieng (vecto ngang), goc)
    rg=np.random.default_rng(17); VS,FS,US,TP=[],[],[],[]; nb=0
    for x,y,r,h,hx,hy,g in L:
        V,F,U=stake_mesh(r,h,rg,r>.05); V[:,2]*=math.cos(g); V[:,0]+=hx*V[:,2]*math.tan(g); V[:,1]+=hy*V[:,2]*math.tan(g); tp=np.zeros(len(V)); tp[-1]=1; V=V+[x,y,float(bed(x,y)[0])]; VS.append(V); FS.append(F+nb); nb+=len(V); US.append((U,F.shape[0]-U.shape[0]//4)); TP.append(tp)
    o=mesh(name,np.vstack(VS),np.vstack(FS),STAKE_MAT,uv=np.vstack([np.vstack([u,np.zeros((k*4,2))]) for u,k in US])); o.data.attributes.new('top','FLOAT','POINT').data.foreach_set('value',np.concatenate(TP).astype('f4')); return o
@scene('stake_types',look='fire',frames=168,hour=-3.35,water=-1.42)
def _():
    B0,C0=(58.,float(option('vb','-44'))),(58.,float(option('vc','44'))); print('day song',{v:round(float(bed(*field_point(58,v))[0]),2) for v in range(-80,81,10)},flush=True); p=lambda u,v,z: (*field_point(u,v),z); gB,gC=[float(bed(*field_point(*q))[0]) for q in(B0,C0)]
    S1=camera_keys([(1,p(47,-7.5,.35),p(64,2,-.55),27,9.5),(58,p(50.5,-6.3,.05),p(66,2,-.60),27,8.)]); S2=camera_keys([(59,p(B0[0]-5.4,B0[1]-3.4,gB+1.15),p(B0[0]+1.5,B0[1]+.6,gB+.75),30,5.2),(114,p(B0[0]-4.3,B0[1]-3.9,gB+.92),p(B0[0]+1.2,B0[1]+.4,gB+.72),30,4.6)]); S3=camera_keys([(115,p(C0[0]-9.6,C0[1]-1.6,gC+1.0),p(C0[0]+2,C0[1]+.1,gC+1.2),25,6.5),(FRAME_COUNT,p(C0[0]-6.6,C0[1]-.25,gC+1.12),p(C0[0]+4,C0[1]+.05,gC+1.2),25,5.)])
    set_camera(lambda f: S1(f) if f<=58 else S2(f) if f<=114 else S3(f),hh=.6,fst=4.); hard_cuts((58,114)); heading_=math.degrees(FIELD_AZIMUTH)
    for (f0_,f1_),(az_,hf_,ct_) in zip(((1,58),(59,114),(115,FRAME_COUNT)),((290,66,None),(heading_+22,62,field_point(B0[0]-10,B0[1]-6.)),(heading_+6,62,field_point(C0[0]-14,C0[1]-1.8)))):      # moi bai mot mang dat, chi hien trong doan cat cua no
        o_=ground(az_,hf_,ctr=ct_)
        for fr_,an_ in((0,f0_>1),(f0_,False),(f1_+1,True)): o_.hide_render=an_; o_.keyframe_insert('hide_render',frame=fr_)
    stake_field(umin=48,umax=104,rmin=4.2)
    rg=np.random.default_rng(23); LB=[]      # Van Muoi: coc manh 7-10 cm, cach 40-60 cm, dung lan xien
    for a in np.arange(-3.4,5.2,.50):
        for b in np.arange(-3.0,3.4,.50):
            if rg.random()<.10: continue
            u,v=B0[0]+a+rg.normal()*.13,B0[1]+b+rg.normal()*.13; t=rg.uniform(0,6.28); LB.append((*field_point(u,v),rg.uniform(.035,.052),rg.uniform(.75,1.55),math.cos(t),math.sin(t),rg.uniform(.28,.62) if rg.random()<.42 else abs(rg.normal())*.07))
    lone_stake('van_muoi',LB); LC=[]      # Ma Ngua: hai day xien chau dau, ba co duong kinh
    for sg in(-1,1):
        n_=FIELD_ACROSS*(-sg)
        for a in np.arange(-6.,13.,.27): r=(.032,.06,.10)[int(rg.integers(3))]; u,v=C0[0]+a+rg.normal()*.04,C0[1]+sg*(1.02+rg.normal()*.05); LC.append((*field_point(u,v),r,rg.uniform(1.75,2.25),float(n_[0]),float(n_[1]),rg.uniform(.50,.62)))
    lone_stake('ma_ngua',LC); hh=stake_workers(); near=[q for q in STAKE_LAYOUT[0] if 6<math.hypot(*(q-field_point(50,-6)))<34]; crowd(hh,near,26); night_torches(near,6,520)
    for c_,k in((B0,1),(C0,2)):
        for i,(a,b,e) in enumerate(((2.8,2.6,300),(6.,-2.2,360),(11.,1.9,420)) if k==1 else ((1.2,2.4,260),(5.2,-2.5,330),(11.5,2.3,420))): x,y=field_point(c_[0]+a,c_[1]+b); torch((x,y,float(bed(x,y)[0])+2.1),e,31*k+i,FRAME_COUNT)
        crowd(hh,[field_point(c_[0]+a,c_[1]+b) for a,b in(((4.6,2.6),(6.5,1.2),(7.4,-1.8)) if k==1 else ((3.2,2.5),(6.8,-2.4),(9.,2.4)))],5,seed=4+k)
    river_surface(heading_,half=80.,ctr=field_point(2.,0.),wave=.03,calm=.4); mangroves(290,60,5000); motes(290,220,cols=((1.,.42,.10),),fade=False,k_=1.4,d0=4,d1=45)
