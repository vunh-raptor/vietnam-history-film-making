"""Canh ngoai tran danh, cung bo may voi stage_battle.py. place = vi tri that (m tu bai coc) dat vao goc canh; indoors = (cao do goc, r0, r1): ho/song quanh nha, dia hinh that tu r1 ra xa.
AN SINH (thai ap Tran Lieu, Dong Trieu) va VAN KIEP (Kiep Bac): nui song o xa la that; nha, ho sen la hu cau."""
AN_SINH=(-20326,20125); VAN_KIEP=(-49126,24332)
SEATED={'thigh_l':(.22,-1,-.06),'calf_l':(.04,.06,-1),'foot_l':(0,-1,-.25),'thigh_r':(-.22,-1,-.06),'calf_r':(-.04,.06,-1),'foot_r':(0,-1,-.25),'pre':[('spine_01','X',9)],'upperarm_l':(.16,-.55,-.9),'lowerarm_l':(-.3,-1,-.02),'hand_l':(-.3,-1,0),'grip_l':30,'upperarm_r':(-.16,-.55,-.9),'lowerarm_r':(.3,-1,-.02),'hand_r':(.3,-1,0),'grip_r':30,'turn':[('neck_01','X',4)]}      # ngoi ghe
SEATED_BY_FIRE=dict(SEATED,pre=[('spine_01','X',17)],upperarm_l=(.14,-.72,-.78),lowerarm_l=(-.26,-1,-.42),hand_l=(-.30,-.80,-.62),grip_l=34,upperarm_r=(-.22,-.60,-.84),lowerarm_r=(.34,-1,-.30),hand_r=(.30,-1,-.40),grip_r=42,turn=[('neck_01','X',-9),('head','X',-9)])      # ngoi tren khuc go ben lua, khuyu tay ti len dui
SEATED_IN_ROBE=dict(SEATED,upperarm_l=(.35,-.45,-1),lowerarm_l=(-.05,-1,-.32),hand_l=(0,-1,-.5),upperarm_r=(-.35,-.45,-1),lowerarm_r=(.05,-1,-.32),hand_r=(0,-1,-.5))      # mac ao dai: tay dat hai ben dui, dung khep truoc bung (tay vuong, keo ta ao len)
# ---------------- 03: 1251, Tran Lieu troi trang
def deathbed(az=345):
    KH=scene_frame(az,.62); pavilion(); bedstead(); F=acting.robed('LIEU','lieu',pose=dict(people.POSES['lie'],upperarm_l=(.75,-.35,-.75),lowerarm_l=(.62,-.62,-.25),hand_l=(.8,-.5,-.2),grip_l=25,turn=[('neck_01','X',14),('head','Z',26)]),color='white',nf=FRAME_COUNT,floor=None,plaque_belt=False); F.rotation_euler.x=-math.pi/2; F.location=(0,-.66,.64)
    blanket(height=lambda x,y: .30*math.exp(-(abs(x)/.36)**3)*(1 if y>-.9 else max(0,1+(y+.9)*2.4))+.12*math.exp(-((y+.64)/.17)**2-(abs(x)/.25)**4))      # nho len o ban chan
    Q=acting.robed('TUAN','tuan',pose='kneel',color='indigo',nf=FRAME_COUNT); Q.location=(1.0,.18,0); Q.rotation_euler.z=-math.pi/2-.12; bpy.context.view_layer.update()
    h=people.hand_pos(F,'l'); people.reach(Q,'l',h+Vector((.045,-.05,-.055)),(0,-.4,-1)); people.reach(Q,'r',h+Vector((.05,.06,.045)),(0,.4,-1)); [people.grip(Q,k,48) for k in 'lr']; people.idle(Q,.018,4); people.idle(F,.022,8); acting.express(Q,[(1,dict(grief=.55)),(60,dict(grief=.75,resolve=.2)),(120,dict(grief=.5,resolve=.6)),(FRAME_COUNT,dict(grief=.4,resolve=.9))],[(1,(0,-.35)),(110,(0,-.3)),(126,(0,.0)),(FRAME_COUNT,(0,0))]); acting.express(F,[(f_,dict(grief=.6,talk=.55 if n_%2 else .05)) for n_,f_ in enumerate(range(1,FRAME_COUNT,11))])
    g=acting.robed('HAU','l1',pose='kneel',color='ash',nf=FRAME_COUNT,hat=False,plaque_belt=False); acting.express(g,[(1,dict(grief=.6))]); g.location=(-1.9,1.7,0); g.rotation_euler.z=.5
    candle_stand(-1.12,1.45,float(SCENE.get('candle_height',1.05)),e=30,seed=1); candle_stand(1.62,1.95,1.2,e=26,seed=2); candle_stand(-1.35,-1.5,.9,e=20,seed=3); candle_stand(4.0,.6,1.15,e=16,seed=5)
    silk_curtain(-4.85,-3.5,3.3,3.3,seed=1,tie=(1.7,.45,-1)); silk_curtain(3.5,4.85,3.3,3.3,seed=2,tie=(1.7,.45,1)); silk_curtain(-2.0,-1.15,3.3,3.3,seed=3,tie=(1.8,.5,-1)); silk_curtain(1.15,2.0,3.3,3.3,seed=4,tie=(1.8,.5,1)); silk_curtain(-3.7,-.4,-6.2,3.3,seed=5,axis='y') if False else None
    return F,Q,g,h
def lake_backdrop(az,W0=-.0,**k):      # ho, nui that, may, sen
    ground(az,62,dmax=24000.); river_surface(az,66,wave=.03,calm=.30,stk=False,wind=2.5)
@scene('father_room',look='candle',frames=240,hour=20.6,water=.0,date=(1251,5,5),place=AN_SINH,indoors=(12.,420.,760.))
def _():
    deathbed(); core.light('AREA',(2.6,-3.0,3.0),34,(1,.60,.34),1.6,target=(.3,.2,.7)); lotus_pond(620,8.,60.,keep_clear=lambda x,y: abs(x+.5)<1.1+y*.05); attach_all(); set_camera([(1,to_world((3.5,-5.2,1.72)),to_world((-.05,.6,1.12)),25,5.),(FRAME_COUNT,to_world((2.35,-3.35,1.34)),to_world((.12,.6,1.02)),25,3.9)],hh=.55,fst=5.6); lake_backdrop(345)
@scene('father_hands',look='candle',frames=168,hour=20.7,water=.0,date=(1251,5,5),place=AN_SINH,indoors=(12.,420.,760.))
def _():
    F,Q,g,h=deathbed(); core.light('AREA',(1.3,-1.5,1.8),9,(1,.60,.32),.6,target=h); lotus_pond(420,8.,60.,keep_clear=lambda x,y: abs(x)<1.+y*.05); attach_all(); set_camera([(1,to_world((h.x+.22,h.y-1.10,h.z+.30)),to_world(h),44,1.13),(FRAME_COUNT,to_world((h.x-.02,h.y-.86,h.z+.17)),to_world(h+Vector((0,0,.02))),44,.87)],hh=.7,fst=2.4); lake_backdrop(345)
@scene('father_son',look='candle',frames=216,hour=20.8,water=.0,date=(1251,5,5),place=AN_SINH,indoors=(12.,420.,760.))
def _():
    F,Q,g,h=deathbed(); k=Q.matrix_world@Q.pose.bones['head'].head+Vector((0,0,.07)); core.light('AREA',(-.5,-1.2,1.7),10,(1,.62,.34),.8,target=k); lotus_pond(420,8.,60.); attach_all(); p0,p1=Vector((-.62,-1.15,1.34)),Vector((-.22,-.92,1.24)); set_camera([(1,to_world(p0),to_world(k+Vector((.10,0,-.03))),42,(k-p0).length-.05),(FRAME_COUNT,to_world(p1),to_world(k+Vector((.08,0,.0))),42,(k-p1).length-.05)],hh=.6,fst=2.2); lake_backdrop(20)
# ---------------- 04: thang ba am lich 1285, thuyen nho cua hai vua giua cac dao Bai Tu Long; Quoc Tuan rut mui sat dau gay nem di
BAI_TU_LONG=(55000,-600); SPRING_1285=(1285,4,6)
@scene('royal_boat',look='mist',frames=192,hour=6.45,water=.35,date=SPRING_1285,place=BAI_TU_LONG)
def _():
    hd=SCENE.get('heading',318.); h=heading_vector(hd); r_=heading_vector(hd+90); w=WATER[0]; f_=heading_vector(74); q=lambda f,a,l: h*(2.3*(f-1)/24+a)+r_*l; k=lambda f: (f-1)/(FRAME_COUNT-1); r,v=viet_crew()
    with core.into('tvua') as c: boats.viet_boat(r,None,3,frames=FRAME_COUNT,flag=False)
    o=place_collection(c,name='thuyen_vuong')
    for f in range(1,FRAME_COUNT+3,3): p=q(f,0,0); o.location=(*p,w+.05*math.sin(f/15)); o.rotation_euler=(.012*math.sin(f/18),.022*math.sin(f/21),radians(180-hd)); keyframe(o,'location',f); keyframe(o,'rotation_euler',f)
    set_camera(lambda f: ((*(q(f,4.5+1.2*k(f),0)-f_*(15.5-5.*k(f))),w+1.75-.15*k(f)),(*q(f,3.2+2.6*k(f),0),w+2.35-.2*k(f)),32,None),hh=1.,fst=4.); ground(74,64)      # sau khi thuyen da co chuyen dong: may co the buoc vao thuyen
    T=acting.robed('THD','thd',pose='staff',color='red',nf=FRAME_COUNT); acting.express(T,[(1,dict(resolve=.8)),(FRAME_COUNT,dict(resolve=.9))]); staff(T); iron_tip(T); k1=acting.robed('K1','k1',pose='stand',color='yellow',crown=True,nf=FRAME_COUNT); k2=acting.robed('K2','k2',pose='behind',color='gold',crown=True,nf=FRAME_COUNT); g1=acting.bare_soldier('G1','l4',pose=soldiers.SOLDIER_POSES['stand'],headband=True); soldiers.spear(g1,toward=(0,0,1.)); armor.wind((*(f_*.5+r_*.0),.05),9,.8,FRAME_COUNT,2)
    for p_,(x,y,z,rz) in zip((T,k1,k2,g1),((0,-5.9,.72,.5),(.05,3.75,.66,.62),(-.1,4.95,.74,.40),(0,-4.6,.45,.3))): p_.parent=o; p_.location=(x,y,z); p_.rotation_euler.z=rz; people.idle(p_,.02,int(y*3))
    [setattr(L_,'parent',o) for L_ in acting.parasol((.02,4.35,.30),2.75)]
    river_surface(74,wave=.12,stk=False,hulls=[(o,'thuyen',[.4]*FRAME_COUNT,None)])
def iron_tip(T):      # mui sat nhon o dau gay, tren tay cam (Toan thu: gay go bit sat nhon)
    p=people.hand_pos(T,'r'); z=p.z-T.location.z; m=people.flat_mat('iron',(.30,.29,.28),.32,.95); a=boats.beam(p+Vector((0,0,1.75-z-.16)),p+Vector((0,0,1.75-z)),.022,m,14); b=boats.beam(p+Vector((0,0,1.75-z)),p+Vector((0,0,1.75-z+.20)),.020,m,14,.002); [people.bone_attach(x,T,'hand_r') for x in(a,b)]
def pull_off(rig, start, along, clear=.19, first=60, loose=82, last=108):
    """Bàn tay trái tuốt mũi sắt ra đúng theo trục cây gậy, chặt lúc đầu rồi tuột; rời hẳn đầu gậy mới đưa ra ngoài mạn.

    Dáng đặt sẵn đưa tay theo đường cong nên mũi sắt lệch khỏi cán ngay khi vừa nhích. Ở đây chỉ khóa lại cánh tay trái."""
    bpy_scene.frame_set(last)
    end, bones = people.hand_pos(rig, "l").copy(), [rig.pose.bones[b + "_l"] for b in ("upperarm", "lowerarm", "hand")]
    free, speed = start + along * clear, along * clear * 1.7 / (loose - first)  # vận tốc lúc vừa tuột, mỗi khung
    for f in range(first, last + 1):
        bpy_scene.frame_set(f)
        bpy.context.view_layer.update()
        if f <= loose:
            wanted = start + along * clear * ((f - first) / (loose - first)) ** 1.7
        else:
            t, n = (f - loose) / (last - loose), last - loose
            wanted = free * (2 * t ** 3 - 3 * t ** 2 + 1) + speed * n * (t ** 3 - 2 * t ** 2 + t) + end * (3 * t ** 2 - 2 * t ** 3)
        shoulder, elbow, wrist = (rig.matrix_world @ b.head for b in bones)
        pole = elbow - (shoulder + wrist) / 2
        palm, target = (bones[2].tail - bones[2].head).normalized(), wanted.copy()
        for _ in range(8):
            people.reach(rig, "l", target, pole)
            people.aim(rig, "hand_l", palm)
            bpy.context.view_layer.update()
            off = wanted - people.hand_pos(rig, "l")
            if off.length < .001:
                break
            target = target + off
        for b in bones:
            b.keyframe_insert("rotation_quaternion" if b.rotation_mode == "QUATERNION" else "rotation_euler", frame=f)
    print(f"rut mui sat: lech {off.length * 1000:.1f} mm", flush=True)


@scene('iron_tip',look='mist',frames=192,hour=6.6,water=.0,date=SPRING_1285,place=BAI_TU_LONG)
def _():
    KH=scene_frame(66,.95); hold={'pre':[('spine_02','X',6)],'upperarm_l':(.30,-.55,-1),'lowerarm_l':(-.1,-1,.12),'hand_l':(-.15,-1,.05),'grip_l':78,'upperarm_r':(-.30,-.5,-1),'lowerarm_r':(.1,-1,.10),'hand_r':(.15,-1,.05),'grip_r':78,'turn':[('neck_01','X',12)]}
    rel=dict(hold); rel.update({'upperarm_l':(.75,-.55,-.7),'lowerarm_l':(.55,-1,.05),'hand_l':(.5,-1,-.1)}); op=dict(rel); op['grip_l']=8; ng=dict(op,turn=[('neck_01','X',-2),('head','Z',-16)])
    T=acting.robed('THD','thd',pose=hold,color='red',nf=FRAME_COUNT); acting.express(T,[(1,dict(resolve=.7)),(60,dict(resolve=1.)),(100,dict(resolve=1.,anger=.25)),(126,dict(resolve=.5)),(150,dict(smile=.35)),(FRAME_COUNT,dict(smile=.45))],[(1,(0,-.5)),(58,(.1,-.5)),(98,(.35,-.4)),(120,(.35,-.6)),(150,(-.35,.1)),(FRAME_COUNT,(-.35,.1))]); hl=people.hand_pos(T,'l'); hr=people.hand_pos(T,'r'); d=(hl-hr).normalized(); wd=people.flat_mat('wood',(.16,.09,.04),.5); st=people.flat_mat('iron',(.30,.29,.28),.32,.95); staff_wood=boats.beam(hr-d*.55,hl+d*.03,.017,wd,14); people.bone_attach(staff_wood,T,'hand_r'); tip=boats.beam(hl-d*.10,hl+d*.05,.023,st,18); t2=boats.beam(hl+d*.05,hl+d*.24,.021,st,18,.002); e=bpy.data.objects.new('tip',None); e.location=hl; collection.objects.link(e); bpy.context.view_layer.update()
    for q in(tip,t2): q.parent=e; q.matrix_parent_inverse=e.matrix_world.inverted()
    people.animate(T,[(1,hold),(60,hold),(96,rel),(112,rel),(120,op),(140,op),(176,ng)]); pull_off(T,hl,d)
    for f in (1,30,59,*range(60,113),120): bpy_scene.frame_set(f); e.location=people.hand_pos(T,'l') if f<=112 else e.location; keyframe(e,'location',f)
    p=e.location.copy()
    for k in range(0,18,2): e.location=p+Vector((.25*k/24,-.35*k/24,-4.9*(k/24)**2)); e.rotation_euler=(k*.12,k*.05,0); keyframe(e,'location',115+k); keyframe(e,'rotation_euler',115+k)
    bpy_scene.frame_set(1); w,fl,red,da=wood_materials(); boats.box((0,-.02,-.09),(2.2,1.3,.12),fl); boats.box((0,-.66,.10),(6,.08,.34),w,bev=.02); core.light('AREA',(-1.5,-2.2,2.4),30,(1,.76,.60),1.4,target=(0,0,1.3)); core.light('AREA',(1.8,-1.6,1.2),10,(.70,.60,1),1.2,target=(0,0,1.2)); attach_all(); f0=(Vector((.62,-1.75,1.32))-hl).length; MARKS['tip']=Vector(to_world(hl))
    set_camera([(1,to_world((.62,-1.75,1.32)),to_world((hl.x*.5,hl.y,hl.z+.02)),44,1.34),(100,to_world((.75,-1.85,1.38)),to_world((hl.x*.8,hl.y,hl.z+.08)),44,1.46),(130,to_world((.72,-1.85,1.42)),to_world((.05,-.1,1.44)),44,1.75),(FRAME_COUNT,to_world((.60,-1.62,1.47)),to_world((-.02,-.1,1.56)),44,1.62)],hh=.9,fst=2.6); ground(66,64); river_surface(66,wave=.12,stk=False)
# ---------------- 05a: dem ben bep lua, hoi Da Tuong, Yet Kieu (dat o bo song Van Kiep: gia dinh)
@scene('campfire',look='fire',frames=288,hour=20.4,water=.0,date=(1287,3,2),place=VAN_KIEP,indoors=(3.6,330.,620.),light=dict(moon=.9))      # su khong ghi nam; chon dem ram thang Gieng: trang that o phuong vi 103, cao 21 do, truoc mat ong
def _():
    KH=scene_frame(292,0.); g=lambda x,y: .62+.10*noise.noise(Vector((x*.35,y*.35,0)))*min(1,(x*x+y*y)/6)+.035*noise.noise(Vector((x*1.7,y*1.7,3)))-float(land.sst(y,4.2,9.5))*1.7; g0=.62; ground_patch(((-26,26),(-9,13)),.16,g,core.pbr('soil','brown_mud_leaves_01',.4,(.62,.52,.42))); campfire((0,0,g0),1.,62); ng=((0,1.45),(-1.5,.35),(1.55,.25)); keep_clear=lambda x,y: x*x+y*y<.95 or any(math.hypot(x-a,y-b)<.42 for a,b in ng) or y>8.4
    grass_field(26000,((-13,13),(-6,9.)),(.10,.50),keep_clear,g); T=acting.robed('THD','thd',pose=SEATED_IN_ROBE,color='red',nf=FRAME_COUNT); acting.express(T,[(f_,dict(resolve=.45,talk=(.15,.8,.35,.7)[n_%4] if 30<f_<66 else .0)) for n_,f_ in enumerate(range(1,FRAME_COUNT,7))],[(1,(.45,-.1)),(96,(.45,-.1)),(110,(-.45,-.1)),(200,(-.45,-.1)),(214,(0,-.35)),(FRAME_COUNT,(0,-.35))]); T.location=(.05,1.45,g(.05,1.45)); boats.beam((-.75,1.52,g0+.20),(.85,1.56,g0+.22),.21,core.pbr('cui','bark_brown_02',1.5,(.42,.33,.27)),16,.19); people.idle(T,.03,1)
    for nm,x,y,rz,hg,sd in(('YK',-1.5,.35,1.25,'band',5),('DT',1.55,.25,-1.35,'hair',9)): p=acting.bare_soldier(nm,'yk' if nm=='YK' else 'dt',pose=SEATED_BY_FIRE if nm=='YK' else acting.mirrored(SEATED_BY_FIRE),headband=nm=='YK'); acting.express(p,[(f_,dict(resolve=.45,torn=.45,talk=(.10,.75,.30,.60)[n_%4] if nm=='YK' and 72<f_<160 else .0)) for n_,f_ in enumerate(range(1,FRAME_COUNT,7))],[(1,(0,.15)),(FRAME_COUNT,(0,.15))]); p.location=(x,y,g(x,y)); p.rotation_euler.z=rz; people.idle(p,.03,sd); a_=(math.cos(rz),math.sin(rz)); o_=(x-math.sin(rz)*.07,y+math.cos(rz)*.07); boats.beam((o_[0]-a_[0]*.5,o_[1]-a_[1]*.5,g(x,y)+.19),(o_[0]+a_[0]*.6,o_[1]+a_[1]*.6,g(x,y)+.21),.20,core.pbr('cui','bark_brown_02',1.5,(.42,.33,.27)),16,.18)
    c=kapok_tree(5,12.,620); core.coll_inst(c,(5.4,4.6,g(5.4,4.6)-.1),(0,0,1.),1.); c2=kapok_tree(8,10.,420); core.coll_inst(c2,(-8.4,6.4,g(-8.4,6.4)-.2),(0,0,2.),1.); r,v=viet_crew(); VB=[]
    with core.into('tneo') as c3: boats.viet_boat(None,None,2,frames=2,flag=True)
    for x,y,a in((-6.5,13.5,1.25),(4.2,17.,1.45),(13.,21.,1.7)): b=core.coll_inst(c3,(x,y,0.),(0,0,a)); [(setattr(b,'location',(x,y,.03*math.sin(f/17+x))),keyframe(b,'location',f)) for f in range(1,FRAME_COUNT+8,8)]
    yellow_flags(); falling_petals(70,((-9,9),(-2,9),(.6,8)),wind=(-.25,-.05),fall_speed=.45); attach_all(); set_camera([(1,to_world((1.15,-4.5,g0+1.35)),to_world((0,1.1,g0+1.12)),27,5.4),(FRAME_COUNT,to_world((.40,-2.75,g0+1.02)),to_world((.0,1.4,g0+1.10)),27,4.0)],hh=.6,fst=3.2); lake_backdrop(292)
# ---------------- 09b: 17-4-1288, dang tu binh o Chieu Lang (Long Hung), ngua da chan lam bun; mua hoa gao
LONG_HUNG=(-63900,-35300)
@scene('stone_horses',look='break',frames=288,hour=17.65,water=.0,date=(1288,4,17),place=LONG_HUNG,indoors=(2.,500.,900.))
def _():
    KH=scene_frame(282,0.); dt=lambda x,y: .24+.05*noise.noise(Vector((x*.5,y*.5,1)))-float(land.sst(abs(x),4.2,6.6))*.75; pv=core.pbr('da_lat','concrete_wall_008',.5,(.74,.66,.58),rough=.42); ground_patch(((-9,9),(-10,62)),.2,dt,core.pbr('soil','brown_mud_leaves_01',.4,(.62,.52,.42)))
    for j in range(66):
        for i in(-1,0,1): boats.box((i*1.02+interior_random.uniform(-.02,.02),-9+j*1.02,.24+interior_random.uniform(-.012,.014)),(.985,.985,.12),pv,(interior_random.uniform(-.008,.008),interior_random.uniform(-.008,.008),0),bev=.018)
    me=stone_horse(); X_=2.75
    for k,y in enumerate((0,6.2,12.4,18.6,24.8,31.)):
        for sx in(-1,1): boats.box((sx*X_,y,.32),(2.75,1.0,.26),pv,bev=.03); boats.box((sx*X_,y,.20),(3.05,1.3,.14),pv,bev=.03); o=bpy.data.objects.new('ngua',me); collection.objects.link(o); o.location=(sx*X_,y,.45); o.rotation_euler=(0,0,-sx*math.pi/2); o.scale=(1.,1.,1.+.01*k)
    grass_field(52000,((-6.6,6.6),(-7,40)),(.06,.30),lambda x,y: abs(x)<1.55 or (abs(abs(x)-X_)<1.5 and abs((y+3.1)%6.2-3.1)<.62),dt); GA=[kapok_tree(k,13.5+k,760) for k in(1,2,3)]
    for i in range(12): sx=(-1)**i; core.coll_inst(GA[i%3],(sx*(6.9+interior_random.uniform(-.6,1.2)),3.2+(i//2)*8.2+interior_random.uniform(-1,1),-.35),(0,0,interior_random.uniform(0,6)),interior_random.uniform(.85,1.1))
    da=pv; [boats.box((0,46+i*.6,.3+i*.22),(9-i*.7,8-i*.6,.24),da,bev=.02) for i in range(4)]; gm=core.pbr('go_lang','aerial_grass_rock',.3,(.42,.55,.28)); people.lathe('mo',[(8.5,0),(7.9,1.4),(6.2,3.),(3.6,4.1),(1.2,4.5),(0,4.55)],gm,48,(0,60,.3)); boats.box((0,49.2,1.9),(1.5,.28,2.2),da,bev=.04); boats.box((0,49.2,3.05),(1.8,.4,.22),da,bev=.06)
    falling_petals(230,((-8,8),(-4,38),(.3,10)),wind=(.35,-.12),fall_speed=.5); m2=[m for m in bpy.data.meshes if m.name.startswith('canh')]; [(lambda o,x,y: (setattr(o,'location',(x,y,(.315 if abs(x)<1.5 else dt(x,y)+.05 if abs(x)<5.6 else .02))),setattr(o,'rotation_euler',(0,0,interior_random.random()*6)),collection.objects.link(o)))(bpy.data.objects.new('canh_rung',m2[i%len(m2)]),interior_random.gauss(0,3.4),interior_random.uniform(-5,34)) for i in range(520)]; attach_all()
    set_camera([(1,to_world((-.55,-3.0,.70)),to_world((-2.3,-.1,.78)),30,3.2),(115,to_world((-.30,-3.7,.92)),to_world((-2.2,.6,1.10)),30,4.2),(FRAME_COUNT,to_world((.22,-6.4,1.95)),to_world((-.10,10,2.35)),27,9.)],hh=.6,fst=4.); lake_backdrop(282); tree_line(282,62,900,420.,2600.,zmin=.2,big=2.2)
# ---------------- 10a: thang sau am lich 1300, Van Kiep: "khoan thu suc dan"
@scene('last_counsel',look='window',frames=288,hour=18.12,water=.0,date=(1300,7,10),place=VAN_KIEP,indoors=(3.6,900.,1500.))
def _():
    KH=scene_frame(290,.62); pavilion(); bedstead(); blanket(-1.19,.50,lambda x,y: .45*math.exp(-(abs(x)/.38)**4)*float(land.sst(y,-.80,-.42))*(1-.45*float(land.sst(y,-.35,.3))),ground=(.017,.022,.034),figured=.2); bedding.bolster('goi_to',(0,.98,.72),.55,.175,*pillow_cloth(),dents=[(0,.22,.03)],seed=5,collection=collection); bedding.bolster('goi_tren',(0,.90,.98),.47,.135,*pillow_cloth(),dents=[(0,.19,.025)],seed=6,collection=collection)
    sitting={'pre':[('spine_01','X',-6)],'thigh_l':(.12,-1,-.03),'calf_l':(.02,-1,-.06),'foot_l':(0,-.5,.8),'thigh_r':(-.12,-1,-.03),'calf_r':(-.02,-1,-.06),'foot_r':(0,-.5,.8),'upperarm_l':(.30,-.35,-1),'lowerarm_l':(-.25,-1,-.10),'hand_l':(-.3,-1,-.25),'grip_l':25,'upperarm_r':(-.32,-.35,-1),'lowerarm_r':(.22,-1,-.10),'hand_r':(.3,-1,-.25),'grip_r':25,'turn':[('neck_01','X',6),('head','Z',14)]}; speaking=dict(sitting,upperarm_l=(.45,-.62,-.75),lowerarm_l=(.42,-1,.38),hand_l=(.35,-1,.30),grip_l=14,turn=[('neck_01','X',4),('head','Z',26)]); palm_up=dict(sitting,upperarm_l=(.36,-.42,-.95),lowerarm_l=(.12,-1,-.10),hand_l=(.05,-1,-.02),grip_l=10,turn=[('neck_01','X',6),('head','Z',14),('hand_l','Y',72)])      # ngua: ban tay ha xuong chan, ngua va mo
    T=acting.robed('THD','thd_old',pose=sitting,color='ivory',nf=FRAME_COUNT,plaque_belt=False); acting.express(T,[(f_,dict(grief=.12,talk=(.15,.7,.3,.6)[n_%4] if 70<f_<235 else 0.)) for n_,f_ in enumerate(range(1,FRAME_COUNT,7))],[(1,(.2,-.3)),(66,(.2,-.3)),(82,(.35,.05)),(FRAME_COUNT,(.35,.05))]); T.location=(0,.55,.52); ha=int(SCENE.get('lower',226)); people.animate(T,[(1,sitting),(70,sitting),(112,speaking),(ha,speaking),(ha+34,palm_up),(FRAME_COUNT,palm_up)]); people.idle(T,.018,2)      # ha: khung bat dau ha tay
    K_=acting.robed('ANH','anh',pose=SEATED_IN_ROBE,color='yellow',crown=True,nf=FRAME_COUNT); acting.express(K_,[(1,dict(grief=.45)),(140,dict(grief=.3,resolve=.4)),(FRAME_COUNT,dict(grief=.2,resolve=.8))],[(1,(0,0)),(FRAME_COUNT,(0,0))]); K_.location=(1.62,-.62,0); K_.rotation_euler.z=math.atan2(-1.17,-1.62)+math.pi/2+.0; people.idle(K_,.02,7); w,fl,red,da=wood_materials(); people.lathe('don',[(0,.0),(.20,.0),(.235,.12),(.235,.30),(.20,.42),(0,.42)],red,24,(1.62+.10,-.62-.02,0))
    silk_curtain(-4.85,-3.3,3.3,3.3,seed=1,tie=(1.7,.45,-1),color=(.92,.78,.66)); silk_curtain(3.3,4.85,3.3,3.3,seed=2,tie=(1.7,.45,1),color=(.92,.78,.66)); silk_curtain(-2.0,-1.15,3.3,3.3,seed=3,tie=(1.8,.5,-1),color=(.92,.78,.66)); silk_curtain(1.15,2.0,3.3,3.3,seed=4,tie=(1.8,.5,1),color=(.92,.78,.66)); candle_stand(-1.25,1.35,1.05,wax=.055,e=9,seed=1); core.light('AREA',(-1.0,-3.0,2.3),78,(1,.80,.70),1.8,target=(.3,.3,1.1)); lotus_pond(620,8.,60.,keep_clear=lambda x,y: abs(x-.6)<1.+y*.05,seed=6)
    attach_all(); set_camera([(1,to_world((-1.55,-4.3,1.62)),to_world((.42,.4,1.18)),30,4.8),(FRAME_COUNT,to_world((-.35,-2.75,1.52)),to_world((.60,.4,1.24)),29,3.3)],hh=.55,fst=3.6); lake_backdrop(290); misty_shore(290)
