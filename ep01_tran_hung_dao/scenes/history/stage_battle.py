"""Tung canh: META (so khung, gio, ...) va ham dan canh. Toa do met quanh bai coc Yen Giang; at(u,v): doc / ngang bai coc."""
def crews(): r,v=viet_crew(); return yuan_crew(),r,v
def ships(crew,Y): return ship_protos(crew,Y)
META={}; STAGING={}; MARKS={}      # MARK: diem moc (ban tay, dau gay ...) de goc may tim toi
def scene(k,**m):
    def d(f): META[k]=m; STAGING[k]=f; return f
    return d
# ---------------- 06a cuoi 1287: ham doi vao tu bien, giua cac dao da Ha Long
@scene('fleet_at_sea',look='overcast',frames=216,hour=16.2,date=(1288,1,8),water=.4,place=(34600,-7800))
def _():
    global CAMERA_PATH; c=np.array([0.,0.]); f_=heading_vector(238); r_=heading_vector(328); set_camera([(1,(*(c),7),(*(c+f_*300),20),30),(FRAME_COUNT,(*(c+f_*26+r_*10),44),(*(c+f_*420),12),30)],hh=.6); ground(238,60); Y,_,_=crews(); PR=ships((1,1,1),Y); rg=np.random.default_rng(6); T=[]
    for j in range(15):
        for i in range(-5,6):
            if abs(i)<1.6+j*.42 and rg.random()<.86: p=c+f_*(70+j*62+rg.uniform(-16,16))+r_*(i*46+(j%2)*23+rg.uniform(-10,10)); T.append((*p,238+rg.uniform(-5,5),int(rg.integers(3)),2.6))
    F=fleet(T,PR); [flutter(q) for q in PR]; river_surface(238,wind=5.5,wave=.26,hulls=[(F[0],'tau',[.6]*FRAME_COUNT,None),(F[1],'tau',[.6]*FRAME_COUNT,None)],stk=False)
# ---------------- 06b O Ma Nhi truoc mui tau
@scene('yuan_admiral',look='overcast',frames=168,hour=16.6,date=(1288,1,8),water=.4,place=(34650,-7830))
def _():
    c=np.array([0.,0.]); hd=238.; h=heading_vector(hd); sp=1.9; SP=[(np.array([*(c+h*sp*(f-1)/24),.4+.07*math.sin(f/17)]),(.010*math.sin(f/19),.014*math.sin(f/23+1),radians(180-hd))) for f in FRAMES]; M=lambda f,v: Matrix.Translation(Vector(SP[f-1][0]))@Euler(SP[f-1][1]).to_matrix().to_4x4()@Vector(v); k=lambda f: (f-1)/(FRAME_COUNT-1)
    set_camera(lambda f: (M(f,(-1.5+.7*k(f),-15.5+.8*k(f),3.72)),M(f,(1.35-.35*k(f),-10.1,3.95)),38,5.0-.9*k(f)),hh=.7,fst=2.8); ground(60,62); Y,_,_=crews(); PR=ships((1,1,1),Y); ME=main_ship(PR[0],SP); [flutter(q) for q in PR[1:]]
    O=people.person('OMN',age=.6,skin='middleage_caucasian_male',outfit='yuan',col=(.22,.03,.03),trim=(.5,.34,.1),armor=(.32,.22,.07),headgear='yuan',beard=.6,pose_name='behind',height=.65,tan=(.8,.62,.5)); O.location=(0,-10.2,2.35); O.parent=ME; people.idle(O,.03,3)
    r_=heading_vector(hd+90); F=fleet([(*(c-h*d+r_*l),hd,p,sp) for d,l,p in((44,-32,1),(70,38,2),(95,-70,2),(130,14,1),(165,-40,1),(190,75,2),(230,-105,1),(260,40,2),(310,-20,1))],PR); river_surface(60,wind=5.5,wave=.24,hulls=[(ME,'tau',[.45]*FRAME_COUNT,None)],stk=False)
# ---------------- 07: dong coc trong dem nuoc can
def stake_workers():
    with core.into('w') as _: import soldiers; return soldiers.load_soldiers('stake_worker')
def night_torches(P_,n,k=420,seed=5):      # duoc sang
    rg=random.Random(seed); O=[]
    for i in range(n): q=rg.choice(P_); a=rg.uniform(0,6.28); x,y=q[0]+.9*math.cos(a),q[1]+.9*math.sin(a); g=float(bed(x,y)[0]); torch((x,y,g+2.15),k,seed+i,FRAME_COUNT); O.append((x,y,g))
    return O
def crowd(hh,P_,n,seed=2,amp=.10):
    rg=random.Random(seed)
    for i in range(n):
        q=rg.choice(P_); a=rg.random()*6.28; x,y=q[0]+.85*math.cos(a),q[1]+.85*math.sin(a); o=bpy.data.objects.new('dan',rg.choice(hh).data); collection.objects.link(o); o.location=(x,y,float(bed(x,y)[0])-.06); ph=rg.uniform(0,6); w_=rg.uniform(6,9); yaw=a-math.pi/2
        for f in range(1,FRAME_COUNT+5,4): o.rotation_euler=(amp*math.sin(f/w_+ph),0,yaw); keyframe(o,'rotation_euler',f)
@scene('stake_field',look='fire',frames=240,hour=-3.5,water=-1.42)
def _():
    p=lambda u,v,z: (*field_point(u,v),z); set_camera([(1,p(24,-17,3.6),p(52,-3,-.9),26),(FRAME_COUNT,p(33,-14,1.5),p(66,1,-.6),26)],hh=.7); ground(290); stake_field(umin=-14,umax=78,rmin=2.2); P_,gz,H_=STAKE_LAYOUT; hh=stake_workers(); rg=np.random.default_rng(3); near=[q for q in P_ if 6<math.hypot(*(q-cam0))<46]; crowd(hh,near,74); night_torches(near,13,700); river_surface(290,wave=.03,calm=.4); mangroves(290,60,5000); motes(290,260,cols=((1.,.42,.10),),fade=False,k_=1.6,d0=5,d1=50)
def plank_stage(x, y, z, top=.28):
    """Sàn kê chân cho người vung vồ: hai khúc gỗ nằm trên bùn, năm tấm ván lát về phía cọc. Đứng cao thế này đầu cọc mới ngang bụng, vồ giáng xuống chứ không đập ngang mặt."""
    rg = np.random.default_rng(21)
    planks = core.pbr("van_ke", "weathered_brown_planks", .6, (.30, .235, .18), rough=.5)
    logs = core.pbr("go_ke", "bark_brown_02", 1.5, (.30, .24, .19))
    for dx in (-.50, .42):
        boats.beam((x + dx, y - .62, z + top - .155), (x + dx, y + .62, z + top - .165), .11, logs, 14)
    for i in range(5):
        boats.box((x - .04 + rg.uniform(-.05, .05), y + (i - 2) * .235, z + top - .0225), (1.36 + rg.uniform(-.12, .12), .215, .045), planks, (0, rg.uniform(-.008, .008), rg.uniform(-.02, .02)), bev=.008)


@scene('stake_driving',look='fire',frames=144,hour=-3.4,water=-1.42)
def _():
    x,y=field_point(60,2.5); z=float(bed(x,y)[0]); set_camera([(1,(x+1.5,y-3.5,z+1.0),(x-.25,y,z+1.40),33,3.6),(FRAME_COUNT,(x+.6,y-3.7,z+1.25),(x-.25,y,z+1.35),33,3.75)],hh=1.2,fst=3.2); ground(350); stake_field(umin=20,umax=104,skip=lambda P_,g: np.hypot(P_[:,0]-x,P_[:,1]-y)<2.3)
    V,F,U=stake_mesh(.135,1.75,np.random.default_rng(8),True); V[-45:-1,2]=(lambda flat: flat+(V[-45:-1,2]-flat)*.15)(np.repeat([1.70,1.75],22)); V[-1,2]=1.754      # coc dang dong: mat dau bang
    me=bpy.data.meshes.new('coc_dong'); me.from_pydata(V.tolist(),[],[f if f[2]!=f[3] else f[:3] for f in F.tolist()]); q=np.zeros((len(me.loops),2),'f4'); ul=me.uv_layers.new(name='UVMap'); q[:len(U)]=U; ul.data.foreach_set('uv',q.ravel()); me.attributes.new('top','FLOAT','POINT').data.foreach_set('value',np.r_[np.zeros(len(V)-1),1].astype('f4')); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.materials.append(STAKE_MAT); st=bpy.data.objects.new('coc_dong',me); collection.objects.link(st); st.location=(x,y,z); st.rotation_euler=(.06,0,0)
    for f,v in((1,-.50),(30,-.50),(33,-.58),(78,-.58),(81,-.66),(126,-.66),(129,-.74)): st.location.z=z+v; keyframe(st,'location',f)      # da ngap san nua met cho vua tam vo, moi nhat lun them 8 cm
    A_=acting.bare_soldier('YK','yk',pose='hammer',mud=.62,sweat=.75); A_.location=(x-1.14,y+.1,z+.28); A_.rotation_euler.z=radians(79); plank_stage(x-1.14,y+.1,z)
    up=people.POSES['hammer']; dn=dict(up,pre=[('spine_01','X',22),('spine_02','X',12)],turn=[('head','X',-20)],thigh_l=(.2,-.45,-1),calf_l=(0,.3,-1),thigh_r=(-.2,.3,-1),calf_r=(0,.3,-1))
    people.animate(A_,[(-18,dn),(-11,dn),(14,up),(22,up),(30,dn),(37,dn),(62,up),(70,up),(78,dn),(85,dn),(110,up),(118,up),(126,dn),(133,dn),(158,up)])      # than va chan; tay va vo do striking lo
    striking.strike(A_,striking.build_mallet(boats.beam,core.pbr('mw','bark_brown_02',2,(.8,.65,.5)),people.flat_mat('wood',(.16,.09,.04),.6)),(-18,30,78,126),lambda f: st.matrix_world@Vector(V[-1]),FRAME_COUNT)
    core.linear(st); acting.express(A_,[(f,b) for h_ in(30,78,126) for f,b in((h_-22,dict(resolve=.9)),(h_-6,dict(anger=1.,resolve=.2)),(h_,dict(anger=.9,shout=.75)),(h_+9,dict(anger=.6,shout=.2)))],[(1,(0,-.1)),(FRAME_COUNT,(0,-.1))]); hh=stake_workers(); core.inst(hh[1],(x+.62,y+.70,z-.05),(0,0,radians(-38))); near=[q for q in STAKE_LAYOUT[0] if 4<math.hypot(*(q-np.array([x,y])))<30 and q[1]>y]; crowd(hh,near,26); torch((x+1.6,y+1.2,z+2.0),170,1,FRAME_COUNT); torch((x-2.6,y+3,z+2.1),220,2,FRAME_COUNT); night_torches(near,7,420); core.light('AREA',(x-1.5,y-3.4,z+3),30,(.45,.6,1),2,target=(x,y,z+1.2)); river_surface(350,wave=.02,calm=.4); mangroves(350,60,5000); motes(350,220,cols=((1.,.42,.10),),fade=False,k_=1.6,d0=2.5,d1=30)
@scene('general_waiting',look='fire',frames=192,hour=-3.3,water=-1.42)
def _():
    x,y=field_point(45,16.5); z=float(bed(x,y)[0]); fa=heading_vector(195); rt=heading_vector(285); L=lambda a,b,c: (*(np.array([x,y])+fa*a+rt*b),z+c); set_camera([(1,L(2.5,1.7,1.5),L(0,-.1,1.52),42,3.0),(FRAME_COUNT,L(2.0,1.15,1.58),L(0,0,1.6),42,2.35)],hh=.9,fst=2.2); ground(15,64); stake_field(umin=10,umax=104); T=acting.armored_lord(pose=acting.HANDS_ON_SWORD,nf=FRAME_COUNT); T.location=(x,y,z); T.rotation_euler.z=radians(180-205); acting.rest_on_sword(T); people.idle(T,.014,1,('neck_01','head')); acting.express(T,[(1,dict(resolve=.45)),(80,dict(resolve=.7)),(130,dict(resolve=1.,anger=.25)),(FRAME_COUNT,dict(resolve=1.,anger=.3))],[(1,(.5,-.1)),(84,(.45,-.1)),(100,(-.05,.05)),(FRAME_COUNT,(-.05,.05))]); armor.wind((*(-rt*.9-fa*.35),.14),52,1.1,FRAME_COUNT,3); acting.face_light(T,(.55,-1.3,.10),1.3,(1.,.62,.32))
    g=acting.bare_soldier('YK','yk',pose=soldiers.SOLDIER_POSES['stand'],mud=.60,sweat=.7); soldiers.spear(g,toward=(0,0,1.)); acting.express(g,[(1,dict(resolve=.9)),(FRAME_COUNT,dict(resolve=1.,anger=.3))],[(1,(-.3,0)),(FRAME_COUNT,(-.2,0))]); q=np.array([x,y])-fa*.95+rt*-1.85; g.location=(*q,float(bed(*q)[0])); g.rotation_euler.z=radians(180-215); people.idle(g,.025,6); hh=stake_workers(); ba=[field_point(45+a,34+b) for a in range(-22,23,3) for b in range(-6,16,3)]; crowd(hh,ba,24); night_torches(ba,8,420); torch(L(.35,-1.35,2.15),95,9,FRAME_COUNT); torch(L(.9,1.9,2.6),60,4,FRAME_COUNT); core.light('AREA',L(1.0,3.2,3.),26,(.4,.55,1),1.5,target=L(0,0,1.5)); river_surface(15,wave=.02,calm=.4); mangroves(15,62,6000); motes(15,200,cols=((1.,.42,.10),),fade=False,k_=1.6,d0=2.,d1=30)
@scene('tide_rising',look='mist',frames=240,hour=[(1,-3.),(16,-3.),(214,6.15),(240,6.17)])
def _():      # nuoc len phu kin coc, dem sang ngay
    p=lambda u,v,z: (*field_point(u,v),z); set_camera([(1,p(101,-6,1.86),p(60,-3,.15),24,15),(FRAME_COUNT,p(96,-5.6,1.90),p(50,-3.5,1.15),24,20)],hh=.4); ground(103); stake_field(umin=-14,umax=97); river_surface(103,wave=.07,calm=.6); mangroves(103,62,7000,dmin=90)
# ---------------- 08a binh minh: song Chanh, thuyen giau ben rung duoc
@scene('dawn_ambush',look='mist',frames=192,hour=6.35)
def _():      # sat bo bac song Chanh (rung ngap luc trieu cao), nhin doc song ve phia mat troi moc
    p=lambda x,y,z: (x,y,WATER[0]+z); ROUTES[:]=[[(1,1085.8,147.2),(FRAME_COUNT,1116.1,116.9)],[(1,1118,84),(FRAME_COUNT,1136,86.7)],[(1,1174,148),(FRAME_COUNT,1201,116)]];      # 2-5,4 m/s: suc cheo that
    set_camera([(1,p(1040,112,1.5),p(1140,122,6.6),27,30),(FRAME_COUNT,p(1054,114,2.2),p(1154,122,9.0),27,42)],hh=.5); ground(84); Y,r,v=crews(); VB=viet_protos(r,quiet_fighters()); O=crewed_boats(ROUTES,VB); crewed_boats([[(1,1128+i*25,140-(i%2)*7),(FRAME_COUNT,1129+i*25,139.5-(i%2)*7)] for i in range(1,10)]+[[(1,1210+i*46,20-i*9),(FRAME_COUNT,1212+i*46,20-i*9)] for i in range(5)],VB,wakes=False,seed=4); river_surface(84,wave=.05,calm=.5,hulls=[(o,'thuyen',[.35]*FRAME_COUNT,None) for o in O],stk=False); mangroves(84,62,9000,dmin=22,big=1.2,rmin=600.,sel=lambda x,y: ((y>157)&~((np.abs(x-1080)<9)&(y<180)))|(y<-300))
# ---------------- 08b nhu dich
def arrow_flight(a,b,n,f0,f1,sp0,sp1,seed): volley(n,random_in_box((*a,WATER[0]+2.4),(*sp0,1.)),random_in_box((*b,WATER[0]+.3),(*sp1,.6)),f0,f1,v=30,stick=0.,seed=seed,big=1.7)
@scene('decoy',look='mist',frames=192,hour=7.5)
def _():
    c=np.array([-150.,-34.]); f_=heading_vector(287); r_=heading_vector(17); P2=lambda a,b: tuple(c+f_*a+r_*b); ROUTES[:]=[[(1,*P2(44,-7)),(FRAME_COUNT,*P2(2,-9))],[(1,*P2(36,7)),(FRAME_COUNT,*P2(-9,5.5))],[(1,*P2(58,20)),(FRAME_COUNT,*P2(14,16))],[(1,*P2(66,-24)),(FRAME_COUNT,*P2(22,-20))],[(1,*P2(80,3)),(FRAME_COUNT,*P2(36,1))]]; set_camera([(1,(*P2(0,0),WATER[0]+1.25),(*P2(60,4),WATER[0]+5.),27,24),(FRAME_COUNT,(*P2(-16,-2),WATER[0]+1.7),(*P2(60,2),WATER[0]+6.5),27,16)],hh=1.6); ground(287); Y,r,v=crews(); PR=ships((1,1,1),Y); VB=viet_protos(r,v); [flutter(q) for q in PR]
    O=crewed_boats(ROUTES,VB); F=fleet([(*P2(a,b),107+h,p,4.0) for a,b,h,p in((104,-9,2,0),(126,34,-3,1),(142,-50,4,2),(178,12,0,1),(196,66,-4,2),(214,-88,5,0),(246,-22,2,2),(262,38,0,0),(300,96,-3,1),(318,-60,3,1),(360,6,0,2),(410,-110,4,0),(430,60,0,1))],PR)
    river_surface(287,hulls=[(o,'thuyen',[.75]*FRAME_COUNT,None) for o in O[:4]]+[(F[0],'tau',[.9]*FRAME_COUNT,None)],stk=False); mangroves(287,55,6000); hold_=SCENE.get('hold_fire')      # chua ai ban: goc may tu them ten
    if not hold_: arrow_flight(P2(96,-6),P2(26,2),170,-20,FRAME_COUNT,(10,10),(26,18),3); arrow_flight(P2(40,0),P2(104,0),90,-20,FRAME_COUNT,(18,14),(9,14),4)
# ---------------- 08c ca ham doi duoi theo, nhin tu tren cao
@scene('pursuit',look='overcast',frames=192,hour=7.9)
def _():
    c=np.array([-560.,70.]); f_=heading_vector(107); r_=heading_vector(197); P2=lambda a,b: tuple(c+f_*a+r_*b); set_camera([(1,(*P2(352,-22),19),(*P2(232,2),5.),25),(FRAME_COUNT,(*P2(398,14),31),(*P2(262,-2),7.),25)],hh=.8); ground(287); Y,r,v=crews(); PR=ships((1,1,1),Y); VB=viet_protos(r,v); [flutter(q) for q in PR]; rg=np.random.default_rng(2); T=[(*P2(a,b),107+h,p,5.4) for a,b,h,p in((-30,-20,2,0),(8,30,-2,1),(26,-58,3,2),(60,2,0,0),(84,64,-4,2),(104,-34,2,1),(140,22,0,1),(160,-86,4,0),(176,72,-3,2),(214,-10,1,0),(-64,38,-1,2),(-76,-50,3,1),(-110,4,0,1),(236,44,-2,2),*SCENE.get('more_ships',()))]
    F=fleet(T,PR); O=crewed_boats([[(1,*P2(a,b)),(FRAME_COUNT,*P2(a+48,b*.8))] for a,b in((236,-10),(250,16),(262,-28),(276,2),(296,28),(306,-14),(286,-44),(312,12),(322,-34))],VB); river_surface(287,ctr=P2(410,0),wave=.2,hulls=[(F[0],'tau',[1.]*FRAME_COUNT,None),(F[1],'tau',[1.]*FRAME_COUNT,None),(F[3],'tau',[1.]*FRAME_COUNT,None)],stk=False,fd=(420.,120.)); mangroves(287,62,9000,dmin=260)
# ---------------- 08d duoi nuoc: than tau lao vao dau coc
def ramming_pose(FI):
    def g(f): t=(f-FI)/24; s_=4.6*t if t<0 else 1.15*(1-math.exp(-4.*t)); e=max(t,0); hit=1-math.exp(-e/.10); osc=math.exp(-e/.55)*math.cos(e*7.5)*hit; c=HULL_BOW+HULL_AHEAD*s_-HULL_AHEAD*13.5; return np.array([c[0],c[1],WATER[f-1]+.04*math.sin(f/13.)+.22*hit*math.exp(-e/.5)]),(-.030*hit-.022*osc+.01*math.sin(f/17.)*(1-hit),.014*math.sin(f/19.)+.045*hit*math.exp(-e/.8)*math.sin(e*5.)+radians(-2.2)*hit,radians(180-HULL_HEADING-5.5*(1-math.exp(-e/.6))))
    return g
def gliding_pose(f):      # trieu con cao: than tau luot qua ngay tren dau coc, 4,6 m/s
    c=HULL_BOW+HULL_AHEAD*(-12.5+4.6*(f-1)/24-13.5); return np.array([c[0],c[1],WATER[f-1]+.03*math.sin(f/13.)]),(.006*math.sin(f/17.),.010*math.sin(f/19.),radians(180-HULL_HEADING))
@scene('under_hull',look='overcast',frames=216,hour=9.5,underwater=True,light=dict(exposure=.24))
def _():
    FI=128; SP=[(gliding_pose if SCENE.get('glide') else ramming_pose(FI))(int(f)) for f in FRAMES]; b=HULL_BOW-HULL_AHEAD*6.; r_=np.array([HULL_AHEAD[1],-HULL_AHEAD[0]]); q=lambda a,l: tuple(b+HULL_AHEAD*a+r_*l); set_camera([(1,(*q(1.6,1.75),-1.10),(*q(-20,-.6),1.9),19,9),(FRAME_COUNT,(*q(.2,1.55),-1.16),(*q(-20,-.4),3.2),19,5)],hh=.8,shake=[(FI,1.3)],fst=8); ground(250,70,dmax=60); (stake_field(SP,umin=60,umax=104,rmin=1.0),main_ship(ships((0,0,0),None)[0],SP)) if not SCENE.get('bare') else None; river_surface(250,75,stk=False,dmax=70,wave=.17); light_shafts(250,b,SP if SCENE.get('glide') else None)
    [setattr(o,'hide_render',True) for o in collection.objects if o.type=='MESH' and o.data in CLUMPS and math.dist((o.parent or o).location[:2],CAMERA_PATH[0][:2])<8.]      # co phu tren mat cat sat may trong nhu mat nguoi co toc
    bubbles(SP,FI) if FRAME_COUNT>FI+30 else None; [setattr(core.light('AREA',(*q(a_,l_),z_),e_,(1.,.93,.68),r1_,target=(*q(*t_),h_)),'visible_glossy',False) for a_,l_,z_,e_,r1_,t_,h_ in((2.6,3.4,-.9,80,2.2,(-5,0),.6),(-9,6.,-.6,420,3.,(-8,0),1.),(.6,-2.3,-1.5,170,1.8,(-4.5,-.4),.25),(-.6,1.2,-1.9,170,1.6,(-2.2,0.),-.1))]      # den khong soi bong trong mat nuoc
def under_the_ship(p,pose):      # 0..1: diem p tren mat nuoc bi than tau che den dau
    d=np.asarray(p,float)-pose[0][:2]; ahead=float(d@HULL_AHEAD); side=abs(float(d@np.array([HULL_AHEAD[1],-HULL_AHEAD[0]]))); return float(land.sst(15.1-ahead,0.,2.2))*float(land.sst(4.6-side,0.,1.2))
def light_shafts(az,b,ship=None):      # tia nang xuyen nuoc; ship: tu the tau tung khung, than tau trum toi dau thi tia tat dan toi do
    rg=np.random.default_rng(4); S_=np.array(SUN_DIRS[0]); f_=heading_vector(az); r_=heading_vector(az+90); m,z,out=new_material('tia'); WRAPPED.add('tia'); u=z.xyz(z.n('ShaderNodeUVMap').outputs[0]); k=z.m('MULTIPLY',z.ss(z.m('ABSOLUTE',z.m('MULTIPLY_ADD',u[0],2.,-1.)),1.,0.),z.m('MULTIPLY',z.m('MULTIPLY',z.ss(u[1],0.,1.),z.ss(u[1],1.,.9)),z.n('ShaderNodeObjectInfo').outputs['Alpha'])); e=z.n('ShaderNodeEmission',{0:(1.,.90,.58),1:k}); ad=z.n('ShaderNodeAddShader'); z.t.links.new(z.n('ShaderNodeBsdfTransparent').outputs[0],ad.inputs[0]); z.t.links.new(e.outputs[0],ad.inputs[1]); z.t.links.new(ad.outputs[0],out)
    for i in range(46):
        d=rg.uniform(1.,17); p=b+f_*d+r_*rg.uniform(-.8,.8)*(d+2); w_=rg.uniform(.10,.55); top=np.array([*p,WATER[0]]); bot=top-S_/S_[2]*4.6; a=np.array([*r_,0])*w_; o=mesh('tia',[bot-a,bot+a,top+a,top-a],[(0,1,2,3)],m,np.array([(0,0),(1,0),(1,1),(0,1)])); o.visible_shadow=False; ph=rg.uniform(0,6)
        for f in range(1,FRAME_COUNT+8,2 if ship else 8): o.color=(1,1,1,.085*(1+.8*math.sin(f/11+ph))*(1-under_the_ship(p,ship[min(f,FRAME_COUNT)-1]) if ship else 1)); keyframe(o,'color',f)
def bubbles(SP,FI,n=900):      # bot khi khi than tau va coc
    import bmesh; rg=np.random.default_rng(9); (px,py,pz),(_,_,yw)=SP[FI+3]; bm=bmesh.new()
    for i in range(n): bmesh.ops.create_icosphere(bm,subdivisions=1,radius=.004+.022*rg.random()**3,matrix=Matrix.Translation(Vector((rg.normal()*1.1,-13.6+abs(rg.normal())*2.6,rg.uniform(-1.6,-.1)))))
    me=bpy.data.meshes.new('bot'); bm.to_mesh(me); bm.free(); m,z,out=new_material('botkhi'); z.t.links.new(z.n('ShaderNodeBsdfPrincipled',{'Base Color':(.8,1.,.9),'Roughness':.1,'Emission Color':(.86,.82,.62,1.),'Emission Strength':.18}).outputs[0],out); me.materials.append(m); o=bpy.data.objects.new('bot',me); collection.objects.link(o); o.rotation_euler=(0,0,yw)
    for f,sc,dz in((FI-1,.05,-.3),(FI+4,.55,-.2),(FI+30,1.,.1),(FRAME_COUNT,1.12,.35)): o.location=(px,py,pz+dz); o.scale=(sc,1,1); keyframe(o,'location',f); keyframe(o,'scale',f)
    for f,h in((1,True),(FI-1,False)): o.hide_render=h; keyframe(o,'hide_render',f)
# ---------------- 08g mac coc, nuoc rut (9 h 30 -> 17 h)
@scene('ship_strikes',look='overcast',frames=300,hour=[(112,9.5),(246,17.)],light_at=72)
def _():
    FI,F0,F1=72,112,246; g0=ramming_pose(FI)
    def pose(f): t=(f-FI)/24; p,(a,b,c)=g0(f); w=WATER[f-1]; kq=smoothstep(f,F0,F1); hit=1-math.exp(-max(t,0)/.10); p=np.array([p[0],p[1],p[2]-w+max(w,.60)]); return p,(a+.012*kq,b*(1-.7*kq)+radians(HEEL)*float(land.sst(-w,-.45,1.15)),c)
    SP=[pose(int(f)) for f in FRAMES]; az=lambda k: 281+1.2*k
    def cam_(f): k=smoothstep(f,F0-10,F1+20); p=field_point(64+4*(.35*f/FRAME_COUNT+.65*k),-5+1.6*k); d=heading_vector(az(k)); pt=radians(8+1.3*k); z_=1.52*(1-k)+1.02*k; return (*p,z_),(*(p+d*50*math.cos(pt)),z_+50*math.sin(pt)),23,17
    set_camera(cam_,shake=[(FI,1.)]); ground(281); stake_field(SP,umin=58); Y=yuan_crew(); PR=ships((0,1,1),Y); ME=main_ship(PR[0],SP); [flutter(q) for q in PR[1:]]; crew_in_collision(ME,SP,Y,F0,FI)
    for (x,y,hd,pr,_v),ph in zip(stranded_ships(12),np.linspace(0,6,12)):      # tau sau: dang di thi mac lai
        g=float(bed(x,y)[0]); 
        if g>-1.1: continue
        o=place_collection(PR[pr],name='tau'); h=heading_vector(hd); hs=(-1)**int(ph*2)*(8+ph); rest=g+1.55
        for f in range(1,FRAME_COUNT+1,3): w=WATER[f-1]; e=1-math.exp(-max(0,f-FI-10)/26); s_=(f-FI-10)*.085 if f<FI+10 else .085*26*e; k=1-smoothstep(f,F0,F0+20); o.location=(x+h[0]*s_,y+h[1]*s_,max(w,rest)+.06*math.sin(f/14+ph)*k); o.rotation_euler=(radians(.6)*math.sin(f/16+ph)*k,radians(1.3)*math.sin(f/20+ph)*k+radians(hs)*float(land.sst(max(0,rest-w),0,1.5)),radians(180-hd)); keyframe(o,'location',f); keyframe(o,'rotation_euler',f)
    v=[1. if f<FI else math.exp(-4.*(f-FI)/24) for f in FRAMES]; hit=([(math.exp(-(f-FI)/24/.38) if f>=FI else 0) for f in FRAMES],[max(0,(f-FI)/24)*2.6 for f in FRAMES]); river_surface(281,hulls=[(ME,'tau',v,hit)]); splash(SP,FI); mangroves(281,52,7000)
# ---------------- cac canh sau khi tau da mac: cung mot dan canh
def stranded_fleet(az,half=62.,crew=26,fine=1.7,umin=-14.,umax=999.,boat=None,VBn=3,trees=7000,hulls_b=0,wave=.10,sail_all=True,skip=None,stk=len(STRANDED) if 0 else 18):
    SP=[stuck_pose(int(f)) for f in FRAMES]; ground(az,half); stake_field([SP[0]]*FRAME_COUNT,umin=umin,umax=umax,rmin=fine,skip=skip); Y,r,v=crews(); PR=ships((0,1,1),Y); ME=main_ship(PR[0],SP); [flutter(q) for q in PR[1:]]; crew_fight(ME,Y,crew,roll=SP[0][1][1]) if crew else None; F=fleet(stranded_ships(stk),PR,stranded=True); VB=viet_protos(r,v,VBn); O=crewed_boats(boat,VB) if boat else []; river_surface(az,half+4,hulls=[(o,'thuyen',[.7]*FRAME_COUNT,None) for o in O[:hulls_b]],wave=wave); mangroves(az,half-4,trees); return SP,ME,Y,r,v,PR,VB,O,F
@scene('general_order',look='break',frames=168,hour=16.4)
def _():      # Hung Dao Vuong ra lenh
    b=np.array([-6.,-92.]); hd=282.; h=heading_vector(hd); r_=heading_vector(hd+90); w=WATER[0]; q=lambda f,a,l: (b+h*(3.*(f-1)/FRAME_COUNT+a)+r_*l); k=lambda f: smoothstep(f,60,FRAME_COUNT); set_camera(lambda f: ((*q(f,9.7+2.4*k(f),-1.5-.8*k(f)),w+1.50-.28*k(f)),(*q(f,6.85,-.1*k(f)),w+2.20-.02*k(f)),34,3.1+2.4*k(f)),hh=1.,fst=2.8); az=float(np.degrees(np.arctan2(*(-(h*9.7-r_*1.5)+h*6.85))))%360; ground(az,64); Y,r,v=crews()
    with core.into('tvua') as c: boats.viet_boat(r,None,3,frames=FRAME_COUNT)
    flutter(c,('vfl',)); o=place_collection(c,name='thuyen_vuong'); 
    for f in range(1,FRAME_COUNT+3,3): p=q(f,0,0); o.location=(*p,w+.03*math.sin(f/15)); o.rotation_euler=(.008*math.sin(f/18),.016*math.sin(f/21),radians(180-hd)); keyframe(o,'location',f); keyframe(o,'rotation_euler',f)
    [main_ship(PR_[0],[stuck_pose(int(f)) for f in FRAMES]) and fleet(stranded_ships(12),PR_,stranded=True) for PR_ in ([ships((0,1,1),Y)] if SCENE.get('stuck') else [])]; T=acting.armored_lord(pose=acting.SWORD_POINTING,helmet=True,nf=FRAME_COUNT); soldiers.sword(T,toward=(.02,-1.,.30),length=.80); T.parent=o; T.location=(0,-6.7,.85); people.animate(T,[(1,acting.PROUD),(56,acting.PROUD),(76,acting.SWORD_RAISED),(82,acting.SWORD_RAISED),(91,acting.SWORD_POINTING),(FRAME_COUNT,acting.SWORD_POINTING)]); people.idle(T,.012,2,('neck_01','head')); acting.express(T,[(1,dict(resolve=.8)),(56,dict(resolve=1.,anger=.2)),(74,dict(anger=.8,resolve=.3)),(84,dict(anger=.7,shout=.9)),(108,dict(anger=.7,shout=1.)),(122,dict(resolve=1.,anger=.5)),(FRAME_COUNT,dict(resolve=1.,anger=.4))],[(1,(0,.0)),(FRAME_COUNT,(0,0))]); armor.wind((*(-h*.45-r_*.85),.16),72,1.1,FRAME_COUNT,5); acting.face_light(T,(-.55,-1.5,.12),7.,(1.,.80,.62)); VB=viet_protos(r,v); crewed_boats([[(1,*(b-h*(14+i*7)+r_*l)),(FRAME_COUNT,*(b-h*(11+i*7)+r_*l))] for i,l in enumerate((-9,8,-16,15,-5,22,-24))],VB,wakes=False); river_surface(az,68,wave=.08,stk=False,hulls=[(o,'thuyen',[.15]*FRAME_COUNT,None)]); mangroves(az,60,8000,dmin=60,rmin=600.)
@scene('hull_on_stakes',look='break',frames=216,hour=16.9)
def _():      # sat than tau: coc chong than, nuoc can
    r_=np.array([HULL_AHEAD[1],-HULL_AHEAD[0]]); q=lambda a,l: tuple(HULL_BOW+HULL_AHEAD*a+r_*l); set_camera([(1,(*q(4.8,5.6),-.62),(*q(-6,.4),1.1),25,6.),(FRAME_COUNT,(*q(1.2,7.0),-.40),(*q(-9,-.2),2.4),25,6.5)],hh=.8,fst=4.5); p0,p1=CAMERA_PATH[0][:2],CAMERA_PATH[-1][:2]; seg=lambda P_,g: np.min([np.hypot(*(P_-(p0+(p1-p0)*t)).T) for t in np.linspace(0,1,9)],0)<.95; stranded_fleet(262,66,crew=18,umin=60,skip=seg,fine=.9,trees=3000); core.light('AREA',(*q(6.5,8.5),1.4),520,(1.,.58,.50),5,target=(*q(-4,0),.6))
@scene('ambush_closes',look='break',frames=216,hour=16.95)
def _():      # phuc binh do ra
    c=np.array([96.,-84.]); f_=heading_vector(285); r_=heading_vector(15); P2=lambda a,b: tuple(c+f_*a+r_*b); ROUTES[:]=[[(1,*P2(a,b)),(FRAME_COUNT,*P2(a+50+(i%3)*4,b*.82+(i%4-1.5)))] for i,(a,b) in enumerate(((12,-6),(4,9),(22,17),(-6,-14),(34,-20),(40,4),(52,26),(58,-9),(70,12),(76,-28),(88,-2),(96,24),(-16,20),(104,-15),(118,8)))]; set_camera([(1,(*P2(0,0),WATER[0]+1.35),(*P2(90,6),WATER[0]+7.),26,18),(FRAME_COUNT,(*P2(26,1.5),WATER[0]+2.1),(*P2(120,8),WATER[0]+9.),26,16)],hh=1.8); stranded_fleet(285,boat=ROUTES,hulls_b=5,wave=.14)
@scene('arrow_storm',look='break',frames=192,hour=17.1)
def _():      # ten nhu mua
    c=field_point(71,-33); S0=np.array([-101.,21.]); cir=lambda a,d: tuple(S0+heading_vector(a)*d); ROUTES[:]=[[(1,*cir(a,d)),(FRAME_COUNT,*cir(a+e,d*.72))] for a,d,e in((214,27,6),(232,36,-5),(196,22,4),(250,44,-3),(240,58,5),(222,64,4),(262,60,-4),(268,80,3))]; set_camera([(1,(*c,WATER[0]+1.7),(-104,21,6.4),25,34),(FRAME_COUNT,(*(c+heading_vector(312)*7),WATER[0]+1.25),(-105,20,6.6),25,28)],hh=1.7); SP,*_=stranded_fleet(int(np.degrees(np.arctan2(-97-c[0],23-c[1]))%360),boat=ROUTES,hulls_b=4,umin=66)
    volley(300,random_in_box((*cir(170,46),WATER[0]+2.2),(16,10,.6)),on_ship(SP[0]),-60,FRAME_COUNT,v=27,seed=1,big=1.5); volley(160,random_in_box((*cir(222,44),WATER[0]+2.2),(10,12,.6)),on_ship(SP[0]),-60,FRAME_COUNT,v=27,seed=2,big=1.5); volley(140,random_in_box((-101,21,3.2),(5,3,1.)),random_in_box((*cir(185,44),WATER[0]+.2),(26,12,.4)),-20,FRAME_COUNT,v=27,stick=0.,seed=3,big=1.5)
@scene('battle_wide',look='break',frames=240,hour=17.3)
def _():      # toan canh hon chien
    c=np.array([-20.,-60.]); f_=heading_vector(283); r_=heading_vector(13); P2=lambda a,b: tuple(c+f_*a+r_*b); set_camera([(1,(*P2(-66,-2),34),(*P2(150,14),8),25),(FRAME_COUNT,(*P2(-34,-16),50),(*P2(220,24),10),25)],hh=.7); rg=np.random.default_rng(12); S_=stranded_ships(); Q=[np.array([-101.,21.])]+[np.array(t[:2]) for t in S_ if math.hypot(*(np.array(t[:2])-c))<620]; bt=[]
    for i in range(58): q=Q[int(rg.integers(len(Q)))]; a=rg.uniform(60,250); d=rg.uniform(34,74); bt.append([(1,*(q+heading_vector(a)*d)),(FRAME_COUNT,*(q+heading_vector(a+rg.uniform(-25,25))*d*.55))])
    bt=[b for b in bt if float(bed(b[-1][1],b[-1][2])[0])<WATER[0]-.45 and float(bed(b[0][1],b[0][2])[0])<WATER[0]-.45]; SP,*_=stranded_fleet(283,boat=bt,trees=9000,wave=.10); 
    for i,q in enumerate(Q[:8]): a=rg.uniform(120,220); volley(110,random_in_box((*(q+heading_vector(a)*46),WATER[0]+2.),(14,14,.6)),random_in_box((*q,3.5),(6,6,2.5)),-60,FRAME_COUNT,v=27,seed=20+i,big=1.8)
# ---------------- 09a nuoc song do het
@scene('red_river',look='dusk',frames=264,hour=17.82,redness=.85)
def _():
    c=np.array([-22.,-66.]); f_=heading_vector(281); r_=heading_vector(11); P2=lambda a,b: tuple(c+f_*a+r_*b); w=WATER[0]; set_camera([(1,(*P2(-9,2.6),w+2.3),(*P2(40,1),w+4.),30,14),(FRAME_COUNT,(*P2(-17,4.5),w+6.2),(*P2(60,0),w+5.),30,20)],hh=.5); SP,ME,Y,r,v,PR,VB,O,F=stranded_fleet(281,crew=0,wave=.05); rg=random.Random(4); wd=core.pbr('ywood2','weathered_brown_planks',.5,(.5,.4,.3))
    for _i in range(110): a,b=rg.uniform(-4,120),rg.uniform(-40,40); x,y=P2(a,b); boats.box((x,y,w+.015),(rg.uniform(.12,.35),rg.uniform(.6,2.8),.07),wd,(rg.uniform(-.06,.06),rg.uniform(-.1,.1),rg.random()*3))
    with core.into('tvua') as cc: boats.viet_boat(r,None,3,frames=1)
    flutter(cc,('vfl',)); o=place_collection(cc,name='thuyen_vuong'); hd=276.
    for f in range(1,FRAME_COUNT+3,3): p=np.array(P2(3+5*(f-1)/FRAME_COUNT,-.6)); o.location=(*p,w+.025*math.sin(f/19)); o.rotation_euler=(.006*math.sin(f/21),.012*math.sin(f/25),radians(180-hd)); keyframe(o,'location',f); keyframe(o,'rotation_euler',f)
    T=acting.armored_lord(pose=acting.PROUD,helmet=True,nf=FRAME_COUNT); soldiers.sword(T,toward=(.0,-.55,-1.),length=.80); T.parent=o; T.location=(0,-5.6,.62); people.idle(T,.012,2,('neck_01','head')); acting.express(T,[(1,dict(resolve=1.))]); armor.wind((*(r_*.9-f_*.30),.16),60,1.2,FRAME_COUNT,7)
