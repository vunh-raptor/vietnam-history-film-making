"""Ham dung hien vat canh tran (exec trong history_shot.py): coc phu co, tau Nguyen, thuyen Dai Viet, quan, ten, nuoc, duoc, may, hat sang."""
R1=np.random.default_rng(118); R2=np.random.default_rng(77); cam0=np.zeros(2)
def set_camera(K_,**k):      # dat may anh, ghi vi tri goc dung chung; co goc may rieng (camera_setups.py) thi thay han goc mac dinh cua canh
    global CAMERA_PATH,cam0,VIEW
    if SETUP: K_=SETUP.camera(); k=SETUP.options()
    P_=K_ if callable(K_) else camera_keys(K_); CAMERA_PATH=bake_camera(P_,**k); cam0=CAMERA_PATH[-1][:2].copy()
    if SETUP: d_=sum((np.array(P_(f)[1][:2],float)-np.array(P_(f)[0][:2],float) for f in SETUP.span(FRAME_COUNT)),np.zeros(2)); VIEW=math.degrees(math.atan2(*d_))%360; print('huong nhin',round(VIEW),flush=True)
    print('may tu',CAMERA_PATH[0].round(1),'den',CAMERA_PATH[-1].round(1),flush=True)
def facing(az): return az if VIEW is None else VIEW      # huong nhin that cua goc may dang dung
def fan_apex(az,back_off=7.):      # dinh luoi hinh quat: lui sau moi vi tri may quay de khong ho mep
    f_=heading_vector(az); a=CAMERA_PATH[:,:2]@f_; r_=np.array([f_[1],-f_[0]]); return f_*(a.min()-back_off)+r_*float((CAMERA_PATH[:,:2]@r_).mean())
# ---- vo tau: cung cong thuc voi boats.hull (de coc, nuoc biet than tau o dau)
def hull_section(ly): t=np.clip((np.asarray(ly,'f8')+13.5)/27,0,1); b=3.6*np.minimum(1,.45+.55*np.sin(np.minimum(1,t/.45)*math.pi/2))*np.where(t<.6,1,1-.2*((t-.6)/.4)**2*(t>=.6)); zt=1.75+2.*np.abs(2*t-1)**2.4*np.where(t<.5,1,1.25); zk=1.75-3.6*(1-(1-np.minimum(1,t/.22))**2*.92)*np.where(t<.8,1,1-.45*(np.maximum(t-.8,0)/.2)**1.5); return b,zt,zk
def hull_height(lx,ly): b,zt,zk=hull_section(ly); return zk+(zt-zk)*np.minimum(1,np.abs(lx)/b)**(1.25*2.1)
def waterline(ly): b,zt,zk=hull_section(ly); q=np.clip(-zk/(zt-zk),0,1); return b*q**(1/2.625)
# ---- 1. coc Yen Giang: vi tri trung voi canh ha tu quy dao; co phu (Toan thu q.5: phu co ram len tren)
def stake_mesh(r,h,rg,fine):
    ns=22 if fine else 11; zs=np.r_[-.45,np.arange(-.05,h-.12,.075 if fine else .38),h-.05,h]; ph=rg.uniform(0,6.28,8); cut=rg.uniform(.05,.22); ca=rg.uniform(0,6.28); bd=rg.normal(size=2)*.03; th=np.arange(ns)/ns*math.tau; Z,TH=np.meshgrid(zs,th,indexing='ij'); rr=r*(1.06-.10*Z/2); rr[-1]*=.93; k=1+.055*np.sin(2*TH+ph[0]+Z*1.3)+.045*np.sin(3*TH+ph[1]-Z*2)
    if fine: k+=.035*np.sin(5*TH+ph[2]+Z*5)+.026*np.sin(9*TH+ph[3]+1.6*np.sin(Z*3.1+ph[4]))+.018*np.sin(13*TH+ph[5]+2.2*np.sin(Z*5.7+ph[6]))+.012*rg.normal(size=k.shape)
    X=rr*k*np.cos(TH)+bd[0]*np.sin(Z*2); Y=rr*k*np.sin(TH)+bd[1]*np.sin(Z*2+1); ZZ=Z.copy(); ZZ[-2:]+=cut*np.cos(TH[-2:]-ca); V=np.stack([X,Y,ZZ],-1).reshape(-1,3); n=len(zs); i=np.arange((n-1)*ns).reshape(n-1,ns); j=np.roll(i,-1,1); F=np.stack([i,j,j+ns,i+ns],-1).reshape(-1,4); m_=np.arange(ns)/ns; uo=rg.random()*9; U=np.stack([np.stack([np.broadcast_to(a,(n-1,ns)),np.broadcast_to(b[:,None],(n-1,ns))],-1) for a,b in((m_,zs[:-1]*.7+uo),(m_+1/ns,zs[:-1]*.7+uo),(m_+1/ns,zs[1:]*.7+uo),(m_,zs[1:]*.7+uo))],2).reshape(-1,2)
    c=len(V); V=np.vstack([V,V[-ns:].mean(0)+[0,0,.004]]); k_=np.arange(c-ns,c); F=np.vstack([F,np.stack([k_,np.roll(k_,-1),np.full(ns,c),np.full(ns,c)],1)]); return V,F,U
def stake_material():
    m,z,o=new_material('go_coc'); g=z.n('ShaderNodeNewGeometry').outputs; t=z.grp(SCENE_VALUES); zz=z.xyz(g['Position'])[2]; uv=z.v('MULTIPLY',z.n('ShaderNodeUVMap').outputs[0],(1.,.55,1.)); c=z.img(TEXTURES+'bark_brown_02_diff.jpg',uv); tp=z.n('ShaderNodeAttribute',attribute_name='top').outputs['Fac']; top=z.m('GREATER_THAN',tp,.004); ob=z.n('ShaderNodeTexCoord').outputs['Object']; rings=z.ss(z.m('SINE',z.m('MULTIPLY_ADD',tp,62.,z.m('MULTIPLY',z.noi(ob,11.,3.).outputs[0],13.))),-1.,.8); cracks=z.ss(z.m('ABSOLUTE',z.m('SUBTRACT',z.noi(ob,6.5,2.,.45,.5).outputs[0],.5)),.0,.007,1.,0.); silt=z.ss(z.noi(ob,24.,4.,.6).outputs[0],.36,.62)      # mat cat: van vong nam, vet nut, bun ngam
    hh=z.n('ShaderNodeRGBToBW',{0:c}).outputs[0]; n=z.noi(g['Position'],3.,3.).outputs[0]
    wet=z.ss(z.m('ADD',z.m('SUBTRACT',zz,t['W']),z.m('MULTIPLY_ADD',n,.9,-.45)),.25,1.75,1.,.12); c=z.mix(1.,c,(1.55,1.22,.98),'MULTIPLY'); c=z.mix(z.m('MULTIPLY',wet,.62),c,z.mix(1.,c,(.42,.33,.27),'MULTIPLY')); mud=z.m('MULTIPLY',z.ss(z.m('ADD',zz,z.m('MULTIPLY',n,.8)),-1.15,-.45,1.,0.),.75); c=z.mix(mud,c,(.105,.068,.046)); c=z.mix(top,c,z.mix(z.m('MULTIPLY',cracks,.6),z.mix(z.m('MULTIPLY',silt,.75),z.mix(rings,(.104,.069,.042),(.158,.106,.064)),(.092,.066,.044)),(.018,.012,.008)))
    bp=z.n('ShaderNodeBump',{'Strength':1.,'Distance':1.,'Height':z.m('ADD',z.m('MULTIPLY',hh,.045),z.m('MULTIPLY',top,z.m('SUBTRACT',z.m('MULTIPLY',rings,.0016),z.m('MULTIPLY',cracks,.004))))}); b=z.n('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':z.m('SUBTRACT',.88,z.m('MULTIPLY',wet,z.m('MULTIPLY_ADD',top,0. if UNDERWATER else -.40,0. if UNDERWATER else .55))),'Specular IOR Level':.12 if UNDERWATER else z.m('MULTIPLY_ADD',top,-.32,.5),'Normal':bp.outputs[0]}); z.t.links.new(b.outputs[0],o); return m
def grass_material():
    m,z,o=new_material('co_phu'); r_=z.n('ShaderNodeObjectInfo').outputs['Random']; h_=z.n('ShaderNodeAttribute',attribute_name='tt').outputs['Fac']; c=z.mix(r_,(.20,.21,.045),(.36,.24,.07)); c=z.mix(h_,z.mix(1.,c,(.5,.45,.4),'MULTIPLY'),c); a=z.n('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.42}); b=z.n('ShaderNodeBsdfTranslucent',{0:z.mix(1.,c,(1.6,1.5,1.),'MULTIPLY')}); z.t.links.new(z.mxs(.45,a.outputs[0],b.outputs[0]),o); return m
def grass_clump(k):      # mot om co uot vat qua dau coc
    V=[];F=[];T=[]
    for _ in range(46):
        a=R2.uniform(0,6.28); r=R2.uniform(.02,.13); l=R2.uniform(.22,.78); dr=R2.uniform(.10,.26); wd=R2.uniform(.006,.013)*.6; d=np.array([math.cos(a),math.sin(a)]); p=np.array([-d[1],d[0]]); b=len(V); tw=R2.uniform(-.5,.5); s0=R2.uniform(-.10,.02)
        for i,u in enumerate(np.linspace(0,1,12)): q=d*(r+dr*(1-math.exp(-3*u)))*1.+p*tw*.12*u; zz=s0+.10*math.sin(min(1,u*2.6)*math.pi)-l*max(0,u-.12)**1.15; e=p*wd*(1-u**3*.9); V+=[(*(q-e),zz),(*(q+e),zz)]; T+=[u,u]
        for i in range(11): F.append((b+2*i,b+2*i+1,b+2*i+3,b+2*i+2))
    me=bpy.data.meshes.new(f'co{k}'); me.from_pydata(V,[],F); at_=me.attributes.new('tt','FLOAT','POINT'); at_.data.foreach_set('value',np.array(T,'f4')); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me.materials.append(GRASS_MAT); return me
STAKE_MAT=stake_material(); GRASS_MAT=grass_material(); CLUMPS=[grass_clump(k) for k in range(7)]; STAKE_TIPS=[]; STAKE_LAYOUT=[]
def room_under_hull(P_,gz,SPz):      # khoang cach nho nhat tu day song toi day tau o tung cho, khi tau di qua
    least=np.full(len(P_),99.)
    for (px,py,pz),(pitch,roll,yaw) in SPz: dx,dy=P_[:,0]-px,P_[:,1]-py; lx,ly=math.cos(yaw)*dx+math.sin(yaw)*dy,-math.sin(yaw)*dx+math.cos(yaw)*dy; b,_,_=hull_section(ly); least=np.minimum(least,np.where((np.abs(ly)<13.5)&(np.abs(lx)<b),pz+hull_height(lx,ly)-lx*math.sin(roll)+ly*math.sin(pitch)-gz,99.))
    return least
def stake_field(SPz=None,umin=-20.,umax=999.,skip=None,rmin=1.7):
    P_=[]; st=1.05
    for i,uu in enumerate(np.arange(-14,FIELD_LENGTH-14,st)):
        for vv in np.arange(-FIELD_WIDTH/2+(i%2)*st/2,FIELD_WIDTH/2,st): P_.append(FIELD_ALONG*(uu+R1.normal()*.22)+FIELD_ACROSS*(vv+R1.normal()*.22))
    P_=np.array(P_); P_=P_[R1.random(len(P_))>.17]; u=P_@FIELD_ALONG; P_=P_[(u>umin)&(u<umax)]; dc=np.hypot(*(P_-cam0).T); lat=np.abs((P_-cam0)@np.array([FIELD_ALONG[1],-FIELD_ALONG[0]])); keep=(dc>rmin)&~((dc<rmin*2.5)&(lat<.75)) if not SETUP else np.min([np.hypot(*(P_-CAMERA_PATH[f-1][:2]).T) for f in SETUP.span(FRAME_COUNT)],0)>SETUP.clear; P_=P_[keep]; gz=bed(P_[:,0],P_[:,1]); H_=np.where(R1.random(len(P_))>.12,R1.uniform(1.3,2.1,len(P_)),R1.uniform(.35,1.,len(P_))); AN=R1.uniform(0,6.28,len(P_)); TL=np.abs(R1.normal(size=len(P_)))*.085+np.where(R1.random(len(P_))<.12,R1.uniform(.2,.42,len(P_)),0); fine=np.hypot(*(P_-cam0).T)<17
    if skip is not None: q_=~skip(P_,gz); P_,gz,H_,AN,TL,fine=P_[q_],gz[q_],H_[q_],AN[q_],TL[q_],fine[q_]
    if SPz is not None and SCENE.get('glide'): H_=np.minimum(H_,room_under_hull(P_,gz,SPz)-R1.uniform(.05,.26,len(P_))); SPz=None      # tau chi luot tren dau coc, chua cham cay nao
    fs=np.arange(1,FRAME_COUNT+1,2); TH=np.zeros((len(P_),len(fs))); DI=np.zeros((len(P_),2))      # coc bi than tau de nga: goc nghieng theo khung, chi tang
    for a,f in enumerate(fs if SPz is not None else []):
        (px,py,pz),(pi_,ro,yw)=SPz[f-1]; dx,dy=P_[:,0]-px,P_[:,1]-py; lx=math.cos(yw)*dx+math.sin(yw)*dy; ly=-math.sin(yw)*dx+math.cos(yw)*dy; b,_,_=hull_section(ly); in_=(ly>-13.5)&(ly<13)&(np.abs(lx)<b); c=pz+hull_height(lx,ly)-lx*math.sin(ro)+ly*math.sin(pi_)-gz; th=np.where(in_&(c<H_),np.arccos(np.clip(c/np.maximum(H_,.05),.03,1)),0)
        near=(ly<=-13.0)&(ly>-15.6)&(np.abs(lx)<1.7); th=np.where(near,np.maximum(th,.34*(1-(-13.-ly)/2.6)*(1-np.abs(lx)/2.4)),th); prev=TH[:,a-1] if a else 0*th; new=(prev==0)&(th>0); side=np.array([HULL_AHEAD[1],-HULL_AHEAD[0]]); DI[new]=(HULL_AHEAD[None]+side[None]*(-np.clip(lx/b,-1,1)*.8)[:,None])[new]; TH[:,a]=np.maximum(prev,th)
    mv=TH[:,-1]>.01; VS,FS,US,TP=[],[],[],[]; nb=0
    for i in range(len(P_)):
        r=R1.uniform(.10,.15); V,F,U=stake_mesh(r,H_[i],R1,bool(fine[i])); t_=np.array([math.cos(AN[i]),math.sin(AN[i])])*math.tan(TL[i]); V[:,0]+=t_[0]*V[:,2]; V[:,1]+=t_[1]*V[:,2]; tp=np.zeros(len(V)); tp[-1]=1; tipz=V[-1].copy(); STAKE_TIPS.append((P_[i][0],P_[i][1],gz[i]+H_[i])); nT=int((len(V)-1)/ (22 if fine[i] else 11)); g_=R1.random()<.66 and H_[i]>.9
        if not mv[i]: V=V+[P_[i][0],P_[i][1],gz[i]]; VS.append(V); FS.append(F+nb); nb+=len(V); US.append((U,F.shape[0]-U.shape[0]//4)); TP.append(tp); par=None
        else:
            me=bpy.data.meshes.new('coc_nga'); me.from_pydata(V.tolist(),[],[f if f[2]!=f[3] else f[:3] for f in F.tolist()]); ul=me.uv_layers.new(name='UVMap'); q=np.zeros((len(me.loops),2),'f4'); q[:len(U)]=U; ul.data.foreach_set('uv',q.ravel()); a_=me.attributes.new('top','FLOAT','POINT'); a_.data.foreach_set('value',tp.astype('f4')); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.materials.append(STAKE_MAT); par=bpy.data.objects.new('coc_nga',me); collection.objects.link(par); par.location=(P_[i][0],P_[i][1],gz[i]); par.rotation_mode='QUATERNION'; d=Vector((*DI[i],0)).normalized(); ax=Vector((0,0,1)).cross(d); last=-1
            for a,f in enumerate(fs):
                if a and TH[i,a]==TH[i,a-1] and a<len(fs)-1 and TH[i,a+1]==TH[i,a]: continue
                par.rotation_quaternion=Quaternion(ax,float(TH[i,a])); par.keyframe_insert('rotation_quaternion',frame=int(f))
        if g_ and (dc_:=math.hypot(*(P_[i]-cam0)))<70: o=bpy.data.objects.new('co',CLUMPS[int(R1.integers(7))]); o.location=tipz if par else tipz+[P_[i][0],P_[i][1],gz[i]]; o.rotation_euler=(0,0,R1.uniform(0,6.28)); k_=R1.uniform(.8,1.25); o.scale=(k_,k_,k_); o.parent=par; collection.objects.link(o)
    F=np.vstack(FS); uv=[]
    for U,x in US: uv+=[U,np.zeros((x*4,2))]
    me=bpy.data.meshes.new('coc'); tri=F[:,2]==F[:,3]; me.from_pydata(np.vstack(VS).tolist(),[],[f if f[2]!=f[3] else f[:3] for f in F.tolist()]); uv=np.vstack(uv); kl=np.ones(len(uv),bool); kl[np.nonzero(tri)[0]*4+3]=False; me.uv_layers.new(name='UVMap').data.foreach_set('uv',uv[kl].astype('f4').ravel()); me.attributes.new('top','FLOAT','POINT').data.foreach_set('value',np.concatenate(TP).astype('f4')); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.materials.append(STAKE_MAT); collection.objects.link(bpy.data.objects.new('coc',me)); STAKE_LAYOUT[:]=[P_,gz,H_]; print('coc',len(P_),'bi tau de',int(mv.sum()),flush=True)
# ---- 2. tau Nguyen 27 m
def ship_protos(crew=(0,1,1),pool=None):
    O=[]
    for i,(sd_,fl) in enumerate(((5,(.45,.02,.02)),(6,(.05,.08,.3)),(7,(.45,.02,.02)))):
        with core.into(f'tau{i}') as c:
            boats.yuan_ship(None,seed=sd_,sails=True,torn=0,flag=fl); wd=bpy.data.materials['ydark']; rp=bpy.data.materials['rope']; gn=core.pbr('da_neo','concrete_wall_008',.8,(.62,.60,.58),rough=.9)      # neo go - da kieu Takashima (docs/04, muc 18)
            boats.beam((-2.62,-11.2,3.55),(-3.25,-9.7,-.35),.115,wd,8,.09); [boats.beam((-3.25,-9.7,-.35),(-3.25+dx,-9.7+dy,.75),.09,wd,7,.02) for dx,dy in((-.25,-1.15),(-.25,1.15))]; [boats.beam((-2.80,-10.8+sg*.12,2.5),(-2.86,-10.8+sg*1.25,2.42),.15,gn,7,.09) for sg in(-1,1)]; boats.beam((-2.62,-11.2,3.5),(-1.1,-11.6,2.9),.035,rp,6)
            if crew[i]: deck_crew(c,pool,sd_)
        O.append(c)
    m=bpy.data.materials['ysail']; t=m.node_tree; t.nodes.clear(); z=NB(t); o=t.nodes.new('ShaderNodeOutputMaterial'); p=z.n('ShaderNodeTexCoord').outputs['Object']; c=z.img(TEXTURES+'rough_linen_diff.jpg',z.v('SCALE',p,k=.55),box=.3); n=z.noi(z.v('MULTIPLY',p,(1.,1.,.35)),1.1,6.,.62,.6).outputs[0]; c=z.mix(1.,c,z.mix(z.ss(n,.32,.72),(1.30,.95,.62),(.78,.54,.34)),'MULTIPLY'); w_=z.xyz(p)[2]; seam=z.m('ABSOLUTE',z.m('SUBTRACT',z.m('FRACT',z.m('MULTIPLY',z.xyz(p)[0],1.15)),.5)); c=z.mix(z.ss(seam,.03,.0,0.,.45),c,(.20,.10,.05)); d=z.n('ShaderNodeBsdfDiffuse',{0:c}); tr=z.n('ShaderNodeBsdfTranslucent',{0:z.mix(1.,c,(1.25,1.02,.74),'MULTIPLY')}); t.links.new(z.mxs(.50,d.outputs[0],tr.outputs[0]),o.inputs[0])      # buom: vai/coi day, nang xuyen qua
    t=bpy.data.materials['ywood'].node_tree; z=NB(t); b=t.nodes['Principled BSDF']; i=b.inputs['Base Color']; c=i.links[0].from_socket; q=z.xyz(z.n('ShaderNodeTexCoord').outputs['Object']); st_=z.m('ABSOLUTE',z.m('SUBTRACT',z.m('FRACT',z.m('MULTIPLY',z.m('ADD',q[2],z.m('MULTIPLY',z.m('ABSOLUTE',q[1]),-.012)),3.6)),.5)); c=z.mix(z.ss(st_,.045,0.,0.,.75),c,(.025,.016,.012)); u=z.ss(z.m('ADD',q[2],z.m('MULTIPLY',z.noi(z.n('ShaderNodeTexCoord').outputs['Object'],1.4,5.).outputs[0],.5)),.10,.55); c=z.mix(z.m('SUBTRACT',1.,u),c,z.mix(1.,c,(.36,.36,.30),'MULTIPLY')); t.links.new(c,i); t.links.new(z.m('MULTIPLY_ADD',u,.30,.42),b.inputs['Roughness'])      # van ghep doc than, phan chim tham nuoc
    return O
# ---- 3. quan
def crew_in_collision(ME,SP,Y,F0,FI):
    mats={m for o in Y for m in o.data.materials if m}; rg=random.Random(9); sp=[(sg*(float(hull_section(y)[0])-.78),y,'r') for y in np.arange(-10,8,1.5) for sg in(-1,1)]+[(rg.uniform(-1.5,1.5),rg.uniform(-9.5,5),'d') for _ in range(16)]+[(x,8.1,'p') for x in(-1.9,-.6,.7,1.9)]
    PH=[(1,F0+6,30),(F0+4,150,15),(146,184,11),(180,216,10),(212,FRAME_COUNT+20,13)]; n=0
    for k,(a,b,m_) in enumerate(PH):
        for x,y,w_ in rg.sample([q for q in sp if not(abs(q[0])<1.35 and abs(q[1]+1.2)<1.6)],min(m_,len(sp)-4)):
            src=rg.choice([Y[0],Y[1],Y[2],Y[0],Y[4]] if k==0 else [Y[0],Y[0],Y[1],Y[4]]); o=bpy.data.objects.new('quan',src.data); collection.objects.link(o); o.parent=ME; o.rotation_mode='QUATERNION'; z0=4.2 if w_=='p' else 1.63; yaw=(rg.uniform(-.5,.5)+(1.57 if x>1.5 else -1.57 if x<-1.5 else 0)*(.6 if k==0 else 1.)); yaw=yaw if w_!='r' or rg.random()<.75 else yaw+3.1; qz=Quaternion((0,0,1),yaw); a_=rg.uniform(.6,1.25); ph=rg.uniform(0,6); lag=rg.uniform(0,.12); sl=rg.uniform(.15,.5)
            for f in (range(1,F0+8,2) if k==0 else range(a,min(b,FRAME_COUNT)+1,8)):
                t=(f-FI)/24-lag; e=(1-math.exp(-t/.09))*math.exp(-t/.42)*a_ if t>0 and k==0 else 0; ba=-.10*(1-math.exp(-t/.5))*math.exp(-t/1.1)*a_ if t>0 and k==0 else 0; hl=-SP[min(f,FRAME_COUNT)-1][1][1]*.75; o.rotation_quaternion=Quaternion((0,1,0),hl)@Quaternion((1,0,0),.62*e+ba+.02*math.sin(f/15+ph))@qz; o.location=(x,y-(sl*(1-math.exp(-t/.25)) if t>0 and k==0 else 0),z0); o.keyframe_insert('rotation_quaternion',frame=f); o.keyframe_insert('location',frame=f)
            for f,v in ((a-1,0 if a>1 else 1),(a+7,1),(b-7,1),(b+1,0 if b<FRAME_COUNT else 1)): o.color=(1,1,1,v); o.keyframe_insert('color',frame=max(0,f))
            for f,v in ((0,a>1),(a-1,False),(b+2,b<FRAME_COUNT)): o.hide_render=bool(v); o.keyframe_insert('hide_render',frame=f)
            n+=1
    [add_murk_and_fog(m,alpha=True) for m in mats]; print('quan',n,flush=True)
# ---- giot nuoc ban len khi va cham
def splash(SP,FI,n=22000):
    rg=np.random.default_rng(21); (px,py,pz),(_,_,yw)=SP[FI+1]; ly=-13.4+np.abs(rg.normal(size=n))*2.3; sd=rg.choice((-1,1),n); lx=sd*(waterline(ly)+.05); ow=rg.uniform(.3,1.,n); v=np.stack([sd*ow*rg.uniform(.6,4.2,n),-rg.uniform(-.3,2.6,n)*np.exp(-(ly+13.4)/2.5),rg.uniform(1.4,8.2,n)*rg.uniform(.45,1.,n)*np.exp(-(ly+13.4)/3.6)],1); c_,s_=math.cos(yw),math.sin(yw); rot=lambda a,b: (c_*a-s_*b,s_*a+c_*b); X,Y=rot(lx,ly); VX,VY=rot(v[:,0],v[:,1]); me=bpy.data.meshes.new('giot'); me.from_pydata(np.stack([px+X,py+Y,np.full(n,WATER[FI]+.05)],1).tolist(),[],[])
    me.attributes.new('vel','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.stack([VX,VY,v[:,2]],1).astype('f4').ravel()); me.attributes.new('rad','FLOAT','POINT').data.foreach_set('value',(.006+.030*rg.random(n)**3.5).astype('f4')); me.attributes.new('t0','FLOAT','POINT').data.foreach_set('value',((FI-1)/24+rg.random(n)**1.6*.55).astype('f4')); o=bpy.data.objects.new('giot',me); collection.objects.link(o)
    g=bpy.data.node_groups.new('GIOT','GeometryNodeTree'); [g.interface.new_socket('Geometry',in_out=x,socket_type='NodeSocketGeometry') for x in('INPUT','OUTPUT')]; z=NB(g); N=g.nodes.new; Lk=g.links.new; gi=N('NodeGroupInput'); go=N('NodeGroupOutput')
    def at_(n,ty='FLOAT'): a=N('GeometryNodeInputNamedAttribute'); a.data_type=ty; a.inputs['Name'].default_value=n; return a.outputs[0]
    t=z.m('MAXIMUM',z.m('SUBTRACT',N('GeometryNodeInputSceneTime').outputs['Seconds'],at_('t0')),0.); ps=z.v('ADD',N('GeometryNodeInputPosition').outputs[0],z.v('ADD',z.v('SCALE',at_('vel','FLOAT_VECTOR'),k=t),z.com(0.,0.,z.m('MULTIPLY',z.m('MULTIPLY',t,t),-4.9)))); al_=z.m('MULTIPLY',z.m('GREATER_THAN',t,.001),z.m('GREATER_THAN',z.xyz(ps)[2],float(WATER[FI])-.05)); sp=N('GeometryNodeSetPosition'); Lk(gi.outputs[0],sp.inputs[0]); Lk(ps,sp.inputs['Position']); ic=N('GeometryNodeMeshIcoSphere'); ic.inputs['Subdivisions'].default_value=2; ic.inputs['Radius'].default_value=1.; ii=N('GeometryNodeInstanceOnPoints'); Lk(sp.outputs[0],ii.inputs['Points']); Lk(ic.outputs[0],ii.inputs['Instance']); Lk(z.m('MULTIPLY',at_('rad'),al_),ii.inputs['Scale']); sm=N('GeometryNodeSetMaterial'); Lk(ii.outputs[0],sm.inputs[0]); m,q,out=new_material('giot'); a=q.n('ShaderNodeBsdfPrincipled',{'Base Color':(.93,.95,.95),'Roughness':.18,'Transmission Weight':.0,'IOR':1.33}); m.node_tree.links.new(a.outputs[0],out); sm.inputs['Material'].default_value=m; Lk(sm.outputs[0],go.inputs[0]); o.modifiers.new('g','NODES').node_group=g; o.hide_render=True
    for f,v_ in ((1,True),(FI-1,False),(FI+44,True)): o.hide_render=v_; o.keyframe_insert('hide_render',frame=f)
# ---- rung duoc (Rhizophora): re chan nom, tan la thanh cum o dau canh
def mangroves(az,half,n=7000,dmin=105.,dmax=2600.,sel=None,big=1.,rmin=240.):
    az=facing(az); bk,z,o=new_material('vo_duoc'); c=z.mix(z.noi(z.n('ShaderNodeNewGeometry').outputs['Position'],4.,4.).outputs[0],(.16,.12,.095),(.075,.055,.045)); z.t.links.new(z.n('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.8}).outputs[0],o); lf,z,o=new_material('la_duoc'); r_=z.n('ShaderNodeObjectInfo').outputs['Random']; c=z.mix(r_,(.042,.112,.042),(.105,.168,.046)); a=z.n('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.55,'Specular IOR Level':.22}); b=z.n('ShaderNodeBsdfTranslucent',{0:z.mix(1.,c,(1.8,1.7,.9),'MULTIPLY')}); z.t.links.new(z.mxs(.35,a.outputs[0],b.outputs[0]),o); PT=[]
    def tube(V,F,P_,r):
        P_=np.array(P_); k=len(V); n=len(P_)
        for i,p in enumerate(P_):
            d=P_[min(i+1,n-1)]-P_[max(i-1,0)]; d/=np.linalg.norm(d)+1e-9; u=np.cross(d,(.3,.2,.9)); u/=np.linalg.norm(u)+1e-9; w=np.cross(d,u)
            for a in range(4): V.append(p+r[i]*(u*math.cos(a*1.571)+w*math.sin(a*1.571)))
            if i: F.extend([(k+4*(i-1)+a,k+4*(i-1)+(a+1)%4,k+4*i+(a+1)%4,k+4*i+a) for a in range(4)])
    for k in range(4):
        V,F=[],[]; H=R2.uniform(4.2,5.6); z1=R2.uniform(1.1,1.7); tube(V,F,[(0,0,z1-.3),(.1,.05,z1+.8),(.05,-.1,H*.75)],[.10,.085,.05]); tips=[]
        for i in range(15): a=R2.uniform(0,6.28); rr=R2.uniform(.6,1.9); zs=z1*R2.uniform(.55,1.25); d=np.array([math.cos(a),math.sin(a)]); tube(V,F,[(*(d*rr*u),zs*(1-u**2.3)-.5*(u>=1)) for u in(0,.25,.5,.75,.92,1.)],[.035]*6)
        for i in range(13): a=R2.uniform(0,6.28); rr=R2.uniform(.7,2.1); z0=R2.uniform(z1+.3,H*.7); d=np.array([math.cos(a),math.sin(a)]); e=np.array([*(d*rr),min(H,z0+R2.uniform(.6,1.8))]); tube(V,F,[(0,0,z0),(*(d*rr*.5),z0+.4),e],[.045,.03,.015]); tips+=[e,(e+[0,0,z0])*.5+[0,0,.4]]
        nb=len(F); L_v,LF=[],[]
        for t in tips+[np.array([0,0,H])]:
            for _ in range(int(R2.integers(9,14))):
                c0=t+R2.normal(size=3)*[.42,.42,.26]
                for a in np.arange(6)*1.047+R2.uniform(0,1):      # chum la 6 chiec
                    d=np.array([math.cos(a),math.sin(a),R2.uniform(-.1,.7)]); d/=np.linalg.norm(d); q=np.cross(d,(0,0,1.)); q/=np.linalg.norm(q)+1e-9; l=R2.uniform(.13,.22); b=len(V)+len(L_v); L_v+=[c0,c0+d*l*.5+q*l*.24,c0+d*l,c0+d*l*.5-q*l*.24]; LF.append((b,b+1,b+2,b+3))
        me=bpy.data.meshes.new(f'duoc{k}'); me.from_pydata([tuple(v) for v in V+L_v],[],F+LF); me.materials.append(bk); me.materials.append(lf); me.polygons.foreach_set('material_index',np.r_[np.zeros(nb,int),np.ones(len(LF),int)].astype('i4')); PT.append(me)
    n=int(n*float(option('tree','1'))); a=np.radians(R2.uniform(az-half,az+half,min(n*4,32000))); d=np.exp(R2.uniform(math.log(dmin),math.log(dmax),len(a))); x,y=cam0[0]+d*np.sin(a),cam0[1]+d*np.cos(a); X,Y=x[None].astype('f4'),y[None].astype('f4'); d0=np.hypot(X,Y); E,sd=land.fields(X,Y); g,s_=land.flat(X,Y,sd,d0); fo=land.forest(X,Y,g,s_,np.maximum(d0,rmin).astype('f4'))[0]; ok=(fo>R2.uniform(.2,.75,len(a)))&(E[0]<7)&(True if sel is None else sel(x,y)); x,y,g=x[ok][:n],y[ok][:n],g[0][ok][:n]
    for i in range(len(x)): o=bpy.data.objects.new('duoc',PT[i%4]); o.location=(x[i],y[i],g[i]-.1); k=big*R2.choice((.62,.85,1.,1.2,1.65),p=(.18,.27,.27,.18,.10))*R2.uniform(.88,1.12)*(1+math.hypot(x[i]-cam0[0],y[i]-cam0[1])/2600*.5); o.scale=(k*1.15,k*1.15,k); o.rotation_euler=(0,0,R2.uniform(0,6.28)); collection.objects.link(o)
    print('duoc',len(x),flush=True)
# ---- hat sang (MO)
def motes(az,n=420,f0=1,z0_=None,d0=3.,d1=60.,hi=8.,cols=((1.,.55,.16),(1.,.30,.36)),k_=1.,fade=True):
    n,k_=max(12,n//9),k_*.7      # tan lua thua: day dac thi giong tuyet
    az=facing(az); import bmesh; f_=np.array([math.sin(math.radians(az)),math.cos(math.radians(az))]); rt=np.array([f_[1],-f_[0]]); d=d0*(d1/d0)**R2.random(n); p=cam0+f_*d[:,None]+rt*(R2.uniform(-.8,.8,n)*d)[:,None]; z0=(WATER[-1] if z0_ is None else z0_)+.15+R2.random(n)**1.5*np.minimum(1.6+d*.28,hi)
    for k,cl in enumerate(cols):
        bm=bmesh.new()
        for i in np.nonzero(np.arange(n)%len(cols)==k)[0]: bmesh.ops.create_icosphere(bm,subdivisions=1,radius=R2.uniform(.0014,.0040)*(1+d[i]*.04),matrix=Matrix.Translation(Vector((*p[i],z0[i]))))
        me=bpy.data.meshes.new('hat'); bm.to_mesh(me); bm.free(); m,z,out=new_material(f'hat{k}'); WRAPPED.add(m.name); z.t.links.new(z.mxs(z.ss(z.grp(SCENE_VALUES)['low'],.75,1.) if fade else 1.,z.n('ShaderNodeBsdfTransparent').outputs[0],z.n('ShaderNodeEmission',{0:(*cl,1),1:3.2*k_}).outputs[0]),out); me.materials.append(m); o=bpy.data.objects.new('hat',me); collection.objects.link(o); o.visible_shadow=o.visible_diffuse=False
        for fr1,v in ((f0,(0,0,-.35)),(FRAME_COUNT,(.10*(-1)**k,.06,.12))): o.location=v; o.keyframe_insert('location',frame=fr1)
        for fr1,v in ((0,f0>1),(f0,False)): o.hide_render=v; o.keyframe_insert('hide_render',frame=fr1)
# ================= mat dat quanh may quay (luoi hinh quat, min dan ve gan)
def ground(az,half=62.,ctr=None,dmax=13000.):
    az=facing(az); cx,cy=ctr if ctr is not None else fan_apex(az); aa=np.radians(np.linspace(az-half,az+half,int(1300*QUALITY))); d1=np.r_[np.linspace(.4,3,60)[:-1],np.exp(np.linspace(math.log(3),math.log(dmax),int(1750*QUALITY)))]; D,Az=np.meshgrid(d1,aa,indexing='ij'); X,Y=cx+D*np.sin(Az),cy+D*np.cos(Az); Z=terrain_height(X,Y,D); d0=np.hypot(X+ORIGIN[0],Y+ORIGIN[1]); uv=np.stack([(np.arctan2(X+ORIGIN[0],Y+ORIGIN[1])/(2*math.pi))%1,np.log(np.maximum(d0,20)/20)/math.log(1e7/20)],-1).reshape(-1,2); F=grid_faces(len(d1),len(aa))[:,::-1]
    m,z,o=new_material('bun'); g=z.n('ShaderNodeNewGeometry').outputs; p=g['Position']; t=z.grp(SCENE_VALUES); dc=z.n('ShaderNodeLightPath').outputs['Ray Length']; u=z.n('ShaderNodeUVMap').outputs[0]
    if AT_SEA:      # da voi: vach xam vang, cay xanh bam suon thoai
        n=z.noi(p,.012,8.,.62).outputs[0]; n2=z.noi(z.v('MULTIPLY',p,(1.,1.,.25)),.05,8.,.66).outputs[0]; ht=z.m('ADD',z.m('MULTIPLY',n,26.),z.m('MULTIPLY',n2,14.)); bp=z.n('ShaderNodeBump',{'Strength':.85,'Distance':1.,'Height':ht}).outputs[0]; nz=z.xyz(bp)[2]; k=z.ss(z.m('ADD',nz,z.m('MULTIPLY',z.m('SUBTRACT',n2,.5),.9)),.38,.72); rk=z.mix(n2,(.16,.13,.12),(.46,.40,.34)); gr=z.mix(n,(.030,.105,.040),(.10,.19,.045)); c=z.mix(k,rk,gr); c=z.mix(z.ss(z.xyz(p)[2],1.2,4.5,1.,0.),c,(.07,.055,.05)); b=z.n('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.9,'Normal':bp})
    else:
        far_=1. if INLAND else z.ss(z.v('LENGTH',p),160.,420.); cf=z.img(MAPS+'color.jpg',u); veg=z.xyz(z.img(MAPS+'aux.png',u,'Non-Color'))[2]; hs=z.n('ShaderNodeHueSaturation',{'Color':cf,'Saturation':.95,'Value':.90}).outputs[0]; a1=z.img(TEXTURES+'brown_mud_03_diff.jpg',z.v('SCALE',p,k=.42)); a2=z.img(TEXTURES+'brown_mud_03_diff.jpg',z.v('SCALE',z.v('ADD',p,(3.3,1.7,0)),k=.13)); mud=z.mix(z.ss(z.noi(p,.35,4.).outputs[0],.4,.6),a1,a2); mud=z.mix(1.,mud,(.52,.43,.40),'MULTIPLY'); hs=z.mix(z.m('MULTIPLY',veg,.80),hs,z.mix(z.noi(p,.02,5.).outputs[0],(.036,.092,.046),(.092,.148,.050))); c=z.mix(far_,mud,hs)
        n1=z.noi(p,2.2,4.,.46).outputs[0]; n2=z.noi(z.v('MULTIPLY',p,(1.,.45,1.)),11.,3.,.45).outputs[0]; ht=z.m('ADD',z.m('MULTIPLY',n1,.045),z.m('MULTIPLY',n2,.006));      # bun uot: go em, van triet thoai, khong nhan nhu giay
        bp=z.n('ShaderNodeBump',{'Strength':z.ss(dc,40.,300.,.35 if UNDERWATER else 1.,.15),'Distance':1.,'Height':ht}).outputs[0]
        zz=z.xyz(p)[2]; wet=z.ss(z.m('SUBTRACT',zz,t['W']),.0,2.2,1.,.15); wet=z.m('MULTIPLY',wet,z.m('SUBTRACT',1.,z.m('MULTIPLY',veg,z.ss(dc,30.,140.)))) if not UNDERWATER else 0.; b=z.n('ShaderNodeBsdfPrincipled',{'Base Color':z.mix(z.m('MULTIPLY',wet,.45),c,z.mix(1.,c,(.55,.5,.5),'MULTIPLY')),'Roughness':z.m('SUBTRACT',.92,z.m('MULTIPLY',wet,z.m('MULTIPLY_ADD',n1,.35,.45))),'Specular IOR Level':.08 if UNDERWATER else z.ss(dc,80.,420.,.5,.10),'Normal':bp})
    z.t.links.new(b.outputs[0],o); ob=mesh('dat',np.stack([X,Y,Z],-1).reshape(-1,3),F,m,uv[F.ravel()]); print('dat',len(ob.data.vertices),'cao nhat',Z.max().round(),flush=True); return ob
# ================= tau Nguyen: ham doi, quan tren boong
def deck_crew(c,pool,seed,n=24):
    rg=random.Random(seed*7+1); sp=[(sg*(float(hull_section(y)[0])-.78),y,1.63) for y in np.arange(-10,8,1.6) for sg in(-1,1)]+[(rg.uniform(-1.5,1.5),rg.uniform(-9.5,5),1.63) for _ in range(12)]+[(x,8.1,4.2) for x in(-1.9,.2,1.8)]
    for x,y,z_ in rg.sample([q for q in sp if not(abs(q[0])<1.35 and abs(q[1]+1.2)<1.6)],n): core.inst(rg.choice([pool[0],pool[1],pool[2],pool[4],pool[0]]),(x,y,z_),(0,0,rg.uniform(-.5,.5)+(1.57 if x>1.5 else -1.57 if x<-1.5 else 0)*rg.choice((1,.4))))
def place_collection(c,loc=(0,0,0),rot=(0,0,0),name='x'): o=bpy.data.objects.new(name,None); o.instance_type='COLLECTION'; o.instance_collection=c; o.location=loc; o.rotation_euler=rot; collection.objects.link(o); return o
def fleet(T,PR,wakes=True,stranded=False,seed=5):
    """T: (x,y,huong,mau,toc do m/s). mac=True: mac can/mac coc, nghieng san. Tra ve cac tau."""
    rg=np.random.default_rng(seed); O=[]
    for x,y,hd,pr,v in T:
        g=float(bed(x,y)[0]) if not AT_SEA else -9.
        if g>(-.9 if stranded else -1.1): print('tau',round(x),round(y),'tren bai',round(g,1)); continue
        o=place_collection(PR[pr],name='tau'); h=heading_vector(hd); ph=rg.uniform(0,6,3); hs=rg.choice((-1,1))*rg.uniform(8,16); rest=g+1.85-.30; O.append(o)
        for f in range(1,FRAME_COUNT+4,3):
            w=WATER[min(f,FRAME_COUNT)-1]; sw=.25 if stranded else 1.; ag=(1.2+.3*math.sin(ph[0])) if stranded else max(0,rest-w); z_=max(w+(.22 if stranded else 0),rest); s_=v*(f-1)/24; o.location=(x+h[0]*s_,y+h[1]*s_,z_+.07*sw*math.sin(f/14+ph[2])); o.rotation_euler=(radians(.8)*sw*math.sin(f/16+ph[0])+(radians(1.5)*math.sin(ph[1]) if stranded else 0),radians(1.5)*sw*math.sin(f/20+ph[1])+radians(hs)*float(land.sst(ag,0,1.5)),radians(180-hd)); keyframe(o,'location',f); keyframe(o,'rotation_euler',f)
        if wakes and v>.3: wake(o,44,15,-10.5,.85*min(1,v/3))
    print('tau',len(O),flush=True); return O
STRANDED=[(112,263,62,1),(178,300,95,2),(236,270,75,0),(300,291,110,1),(395,258,60,2),(470,304,120,0),(620,275,100,1),(760,266,90,2),(860,287,130,0),(1010,297,150,1),(1150,272,120,2),(700,252,80,0),(205,248,70,2),(330,240,40,1),(150,281,130,2),(540,290,85,1),(430,276,140,2),(910,258,100,1)]
def stranded_ships(k=len(STRANDED)): return [(*(np.array([-63.7,13.5])+d*heading_vector(a)),hd,pr,0) for d,a,hd,pr in STRANDED[:k]]
HULL_HEADING=70.; HULL_BOW=field_point(92.,1.); HULL_AHEAD=heading_vector(HULL_HEADING); HEEL=-13.
def stuck_pose(f): c=HULL_BOW+HULL_AHEAD*1.15-HULL_AHEAD*13.5; return np.array([c[0],c[1],.60+.01*math.sin(f/30)]),(-.018,radians(HEEL-2.2)+.004*math.sin(f/23.),radians(180-HULL_HEADING-5.5)+.0)
def main_ship(c,SP,flap=True):
    o=place_collection(c,name='tau_chinh')
    for f,(p,q) in zip(FRAMES,SP): keyframe(o,'location',f,p); keyframe(o,'rotation_euler',f,q)
    if flap: flutter(c)
    return o
def flutter(c,key_=('sail','flag')):      # buom, co lay dong theo gio
    tx=bpy.data.textures.new('gio','CLOUDS'); tx.noise_scale=2.4; ge=bpy.data.objects.new('gio',None); collection.objects.link(ge)
    for f in range(1,FRAME_COUNT+1,4): keyframe(ge,'location',f,(f*.055+1.2*float(HOURS[f-1]-HOURS[0]),0,-f*.03))
    for o in c.objects:
        if o.name.startswith(key_): q=o.modifiers.new('gio','DISPLACE'); q.texture=tx; q.texture_coords='OBJECT'; q.texture_coords_object=ge; q.strength=.42 if 'fl' in o.name else .20; q.mid_level=.5; o.modifiers.move(len(o.modifiers)-1,0)
def crew_fight(par,Y,n=26,roll=0.,seed=3,mix=(2,2,1,3,4,1,2),y0=-10.5):      # quan tren tau mac coc: ban, do, nga
    rg=random.Random(seed); sp=[(sg*(float(hull_section(y)[0])-.78),y,1.63) for y in np.arange(y0,8,1.35) for sg in(-1,-1,1)]+[(rg.uniform(-1.5,1.5),rg.uniform(-9.5,5),1.63) for _ in range(14)]+[(x,8.1,4.2) for x in(-1.9,-.5,.7,1.9)]
    for x,y,z_ in rg.sample([q for q in sp if not(abs(q[0])<1.35 and abs(q[1]+1.2)<1.6)],n):
        k=rg.choice(mix); o=bpy.data.objects.new('quan',Y[k].data); collection.objects.link(o); o.parent=par; o.rotation_mode='QUATERNION'; o.location=(x+rg.uniform(-.15,.15),y+rg.uniform(-.25,.25),z_); yaw=(1.57 if x>1.5 else -1.57 if x<-1.5 else 0)+rg.uniform(-.5,.5); ph=rg.uniform(0,6); a=rg.uniform(.03,.09)*(2 if k==3 else 1); w_=rg.uniform(9,17)
        for f in range(1,FRAME_COUNT+6,5): o.rotation_quaternion=Quaternion((0,1,0),-roll*.75)@Quaternion((1,0,0),a*math.sin(f/w_+ph))@Quaternion((0,1,0),a*.7*math.sin(f/w_*.7+ph*2))@Quaternion((0,0,1),yaw); keyframe(o,'rotation_quaternion',f)
# ================= thuyen cheo Dai Viet
def quiet_fighters():
    """Người đứng im, giáo dựng thẳng: cho cảnh nằm chờ, không ai giơ gươm hay giương cung."""
    with core.into('vsrc'): return [o for o in soldiers.load_soldiers('fighter') if o.name=='fighter7']+soldiers.load_soldiers('parade')
def viet_protos(r,v,n=3,flag=True,fight=True):
    O=[]
    for k in range(n):
        with core.into(f'thuyen{k}') as c: boats.viet_boat(r,v if fight else None,seed=k+1,frames=FRAME_COUNT,flag=flag)
        for o in c.objects:
            if o.type=='MESH' and o.data in [q.data for q in r]:      # nguoi cheo do nguoi theo nhip cheo
                y=o.location.y; tt=(y+7.5)/15; b=1.05*(1 if tt<.6 else 1-.7*((tt-.6)/.4)**2)*min(1,.10+.90*math.sin(min(1,tt/.45)*math.pi/2)); o.location.x*=min(1,max(.30,(b-.42)/.5)); o.location.z+=.10*(1-min(1,(b-.42)/.5))
                for f in range(1,FRAME_COUNT+8,6): o.rotation_euler.x=.17*math.sin(f/44*math.tau+.4); keyframe(o,'rotation_euler',f)
        flutter(c,('vfl',)); O.append(c)
    yellow_flags(); return O
def yellow_flags():
    m=bpy.data.materials.get('vflag')
    if m and 'sang' not in m: m['sang']=1; z=NB(m.node_tree); b=m.node_tree.nodes['Principled BSDF']; o_=next(n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL'); c_=z.img(TEXTURES+'rough_linen_diff.jpg',z.v('SCALE',z.n('ShaderNodeTexCoord').outputs['Object'],k=1.),box=.3); c_=z.mix(1.,c_,(2.0,1.05,.20),'MULTIPLY'); m.node_tree.links.new(z.mxs(.5,z.n('ShaderNodeBsdfDiffuse',{0:c_}).outputs[0],z.n('ShaderNodeBsdfTranslucent',{0:c_}).outputs[0]),o_.inputs[0])
def crewed_boats(L,VB,wakes=True,seed=1):
    """L: danh sach duong di [(khung,x,y),...]; thuyen tu quay mui theo duong."""
    O=[]; rg=random.Random(seed)
    for i,K_ in enumerate(L):
        f_=[k[0] for k in K_]; X=np.array([k[1:3] for k in K_],float); g=pchip(f_,X,axis=0) if len(K_)>2 else (lambda a,b,X=X: (lambda x: X[0]+(X[1]-X[0])*((np.asarray(x)-a)/(b-a))[...,None]))(f_[0],f_[-1]); o=place_collection(VB[i%len(VB)],name='thuyen'); ph=rg.uniform(0,6); fs=np.arange(1,FRAME_COUNT+4,3); q=g(fs.astype(float)); d=np.gradient(q,axis=0)*8; sp=np.hypot(*d.T); hd=np.unwrap(np.arctan2(d[:,1],d[:,0]))+math.pi/2; hd=np.where(sp<.15,hd[np.argmax(sp)],hd)
        for f,p,a in zip(fs,q,hd): sway=.05*math.sin(f/44*math.tau+ph); o.location=(p[0],p[1],WATER[min(f,FRAME_COUNT)-1]+.035*math.sin(f/13+ph)); o.rotation_euler=(.018*math.sin(f/44*math.tau+ph),.028*math.sin(f/19+ph*2),a); keyframe(o,'location',f); keyframe(o,'rotation_euler',f)
        if wakes and sp.mean()>.5: wake(o,20,5.2,-6.2,.8*min(1,sp.mean()/3))
        O.append(o)
    print('thuyen',len(O),flush=True); return O
WAKE_MATERIAL=None
def wake(o,L,Wd,y0,a):      # vet nuoc trang sau thuyen, gan theo thuyen
    global WAKE_MATERIAL
    if WAKE_MATERIAL is None:
        m,z,out=new_material('vet'); u=z.xyz(z.n('ShaderNodeUVMap').outputs[0]); p=z.n('ShaderNodeNewGeometry').outputs['Position']; ed=z.m('ABSOLUTE',z.m('MULTIPLY_ADD',u[0],2.,-1.)); n=z.noi(p,.75,8.,.66).outputs[0]; k=z.m('MULTIPLY',z.m('POWER',z.m('SUBTRACT',1.,u[1]),1.4),z.m('MULTIPLY',z.ss(ed,1.,.86),z.m('ADD',z.m('MULTIPLY',z.ss(ed,.55,.9),.8),z.m('MULTIPLY',z.ss(ed,.55,.0),z.m('MULTIPLY',z.ss(u[1],.6,.05),.95))))); al_=z.m('MULTIPLY',z.ss(z.m('ADD',n,z.m('MULTIPLY',k,.62)),.56,.76),z.m('MULTIPLY',z.ss(k,.0,.25),z.n('ShaderNodeObjectInfo').outputs['Alpha'])); z.t.links.new(z.mxs(z.m('MULTIPLY',al_,.96),z.n('ShaderNodeBsdfTransparent').outputs[0],z.n('ShaderNodeBsdfDiffuse',{0:(.78,.74,.72)}).outputs[0]),out); add_murk_and_fog(m,murk=False); WAKE_MATERIAL=m
    V,F,U=[],[],[]; n=22
    for i in range(n+1):
        t=i/n
        for j in range(9): u=j/8; V.append(((2*u-1)*(.4+Wd/2*t**.8),y0+L*t,.10+.03*(1-t))); U.append((u,t))
    for i in range(n):
        for j in range(8): k=i*9+j; F.append((k,k+1,k+10,k+9))
    q=mesh('vet',V,F,WAKE_MATERIAL,np.array(U)[np.array(F).ravel()]); q.parent=o; q.color=(1,1,1,a); q.visible_shadow=False; return q
# ================= ten: duong dan cong that, ghim lai noi roi neu trung go
def volley(n,src,dst,f0,f1,v=34.,stick=1.,seed=1,big=1.15):
    """src(rg,n), dst(rg,n) -> (n,3). Ban rai rac tu khung f0 den f1."""
    rg=np.random.default_rng(seed); p0,p1=src(rg,n),dst(rg,n); T=np.linalg.norm(p1-p0,axis=1)/v*rg.uniform(.92,1.12,n); vel=(p1-p0)/T[:,None]; vel[:,2]+=4.9*T; t0=(f0+rg.random(n)*(f1-f0)-1)/24; me=bpy.data.meshes.new('ten'); me.from_pydata(p0.tolist(),[],[]); [me.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',np.asarray(q,'f4')) for k,q in(('t0',t0),('T',T),('dinh',rg.random(n)<stick))]; me.attributes.new('vel','FLOAT_VECTOR','POINT').data.foreach_set('vector',vel.astype('f4').ravel()); o=bpy.data.objects.new('ten',me); collection.objects.link(o); g=bpy.data.node_groups.get('TEN')
    if not g:
        with core.into('mten') as c:
            w_=people.flat_mat('than_ten',(.42,.26,.12),.5); a=[boats.beam((0,0,-.45),(0,0,.42),.0085,w_,5),boats.beam((0,0,.42),(0,0,.52),.013,people.flat_mat('steel',(.3,.3,.3),.3,.9),4,.001)]; fe=people.flat_mat('long_ten',(.75,.66,.55),.8)
            for i in range(3): b=i*2.094; a.append(people.mesh_obj('long',[(0,0,-.44),(.045*math.cos(b),.045*math.sin(b),-.45),(.040*math.cos(b),.040*math.sin(b),-.28),(0,0,-.23)],[(0,1,2,3)],fe,False))
            bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in a]; bpy.context.view_layer.objects.active=a[0]; bpy.ops.object.join(); src_=a[0]
        g=bpy.data.node_groups.new('TEN','GeometryNodeTree'); [g.interface.new_socket('Geometry',in_out=x,socket_type='NodeSocketGeometry') for x in('INPUT','OUTPUT')]; z=NB(g); N=g.nodes.new; Lk=g.links.new; gi=N('NodeGroupInput'); go=N('NodeGroupOutput')
        def at_(n,ty='FLOAT'): a=N('GeometryNodeInputNamedAttribute'); a.data_type=ty; a.inputs['Name'].default_value=n; return a.outputs[0]
        el=z.m('SUBTRACT',N('GeometryNodeInputSceneTime').outputs['Seconds'],at_('t0')); t=z.m('MINIMUM',z.m('MAXIMUM',el,0.),at_('T')); vl=at_('vel','FLOAT_VECTOR'); ps=z.v('ADD',N('GeometryNodeInputPosition').outputs[0],z.v('ADD',z.v('SCALE',vl,k=t),z.com(0.,0.,z.m('MULTIPLY',z.m('MULTIPLY',t,t),-4.9)))); dr=z.v('ADD',vl,z.com(0.,0.,z.m('MULTIPLY',t,-9.8))); on=z.m('MULTIPLY',z.m('GREATER_THAN',el,0.),z.m('MAXIMUM',at_('dinh'),z.m('LESS_THAN',el,at_('T')))); sp=N('GeometryNodeSetPosition'); Lk(gi.outputs[0],sp.inputs[0]); Lk(ps,sp.inputs['Position']); ar=N('FunctionNodeAlignRotationToVector'); ar.axis='Z'; Lk(dr,ar.inputs['Vector']); oi=N('GeometryNodeObjectInfo'); oi.inputs[0].default_value=src_; oi.transform_space='ORIGINAL'; ii=N('GeometryNodeInstanceOnPoints'); Lk(sp.outputs[0],ii.inputs['Points']); Lk(oi.outputs['Geometry'],ii.inputs['Instance']); Lk(ar.outputs[0],ii.inputs['Rotation']); Lk(z.m('MULTIPLY',on,big),ii.inputs['Scale']); Lk(ii.outputs[0],go.inputs[0])
    o.modifiers.new('g','NODES').node_group=g; return o
def random_in_box(c,r): return lambda rg,n: np.array(c)[None]+rg.uniform(-1,1,(n,3))*np.array(r)[None]
def on_ship(SPz,yr=(-12,11),up=(1.,4.5),sail=.35):      # diem trung tren than tau, boong, buom (toa do canh)
    def f(rg,n):
        (p,(pi_,ro,yw))=SPz; ly=rg.uniform(*yr,n); b,zt,zk=hull_section(ly); lx=rg.uniform(-1,1,n)*b; lz=np.where(rg.random(n)<.5,1.7+rg.uniform(0,.3,n),rg.uniform(-.3,1.8,n)); hull=lz<1.65; lx=np.where(hull,np.sign(lx)*b*np.clip((np.maximum(lz-zk,.01)/(zt-zk)),0,1)**(1/2.625),lx); u=rg.random(n)<sail; ly=np.where(u,rg.choice((-8.5,-.5,5.7),n),ly); lx=np.where(u,rg.uniform(-1.6,3.2,n),lx); lz=np.where(u,rg.uniform(5,13,n),lz); M=Matrix.Translation(Vector(p))@Euler((pi_,ro,yw)).to_matrix().to_4x4(); return np.array([M@Vector(q) for q in np.stack([lx,ly,lz],1).tolist()])
    return f
from mathutils import Euler
# ================= nuoc: song that + song mui thuyen + bot quanh coc; duoi mat la nuoc phu sa duc (ham wrap)
def river_surface(az,half=66.,ctr=None,hulls=(),wind=4.2,wave=.17,calm=None,stk=True,dmax=14000.,fd=(70.,18.),refl=1.):
    """hulls: [(vat, 'tau'|'thuyen', toc do 0..1 theo khung, va cham 0..1 theo khung hoac None)]"""
    az=facing(az); cx,cy=ctr if ctr is not None and VIEW is None else fan_apex(az); aa=np.radians(np.linspace(az-half,az+half,int(1100*QUALITY))); d1=np.r_[.05,np.exp(np.linspace(math.log(.25),math.log(dmax),int(1150*QUALITY)))]; D,Az=np.meshgrid(d1,aa,indexing='ij'); V=np.stack([cx+D*np.sin(Az),cy+D*np.cos(Az),0*D],-1).reshape(-1,3); m,z,out=new_material('nuoc'); o=mesh('nuoc',V,grid_faces(len(d1),len(aa))[:,::-1],m); o.data.attributes.new('dd','FLOAT','POINT').data.foreach_set('value',D.astype('f4').ravel())
    for f,w in zip(FRAMES,WATER): keyframe(o,'location',f) if 0 else (setattr(o,'location',(0,0,w)),o.keyframe_insert('location',index=2,frame=int(f)))
    oc=o.modifiers.new('song','OCEAN'); oc.geometry_mode='DISPLACE'; oc.spatial_size=36; oc.resolution=oc.viewport_resolution=16; oc.wind_velocity=wind; oc.choppiness=.9; oc.wave_alignment=.25; oc.wave_direction=radians(200); oc.damping=.3; oc.depth=4; oc.wave_scale_min=.02; oc.random_seed=4; T=0.
    for i,f in enumerate(FRAMES): T+=(1+1.6*TIME_RATE[i])/24*.9; oc.time=T; oc.keyframe_insert('time',frame=int(f)); oc.wave_scale=wave*(1-.80*TIME_RATE[i]**.5)*(1-.45*LOW_SUN[i]); oc.keyframe_insert('wave_scale',frame=int(f))
    g=bpy.data.node_groups.new('NUOC','GeometryNodeTree'); [g.interface.new_socket('Geometry',in_out=x,socket_type='NodeSocketGeometry') for x in('INPUT','OUTPUT')]; z=NB(g); N=g.nodes.new; Lk=g.links.new; gi=N('NodeGroupInput'); go=N('NodeGroupOutput'); pos=N('GeometryNodeInputPosition').outputs[0]; xy=z.xyz(pos); fl_=z.com(xy[0],xy[1],0.); M=z.m
    def attr(n): a=N('GeometryNodeInputNamedAttribute'); a.data_type='FLOAT'; a.inputs['Name'].default_value=n; return a.outputs[0]
    def val(arr):
        v=N('ShaderNodeValue')
        for f,x in zip(FRAMES,arr): v.outputs[0].default_value=float(x); v.outputs[0].keyframe_insert('default_value',frame=int(f))
        return v.outputs[0]
    up,fm=0.,0.; E=lambda a,k: M('EXPONENT',M('MULTIPLY',a,k)); pos_=lambda a: M('MAXIMUM',a,0.)
    for ob,kind,sp_a,hit in hulls:
        hl,wm,sc=(13.5,4.,1.) if kind=='tau' else (7.5,1.2,.42); oi=N('GeometryNodeObjectInfo'); oi.transform_space='RELATIVE'; oi.inputs[0].default_value=ob; iv=N('FunctionNodeInvertMatrix'); Lk(oi.outputs['Transform'],iv.inputs[0]); tp=N('FunctionNodeTransformPoint'); Lk(pos,tp.inputs[0]); Lk(iv.outputs[0],tp.inputs[1]); lx,ly,_=z.xyz(tp.outputs[0]); ax=M('ABSOLUTE',lx); fc=N('ShaderNodeFloatCurve'); z.set(fc.inputs[1],M('DIVIDE',M('ADD',ly,hl),2*hl)); cv=fc.mapping.curves[0]; tt=np.linspace(0,1,14); ww=(waterline(-13.5+27*tt) if kind=='tau' else .92*np.maximum(0,1-np.abs(2*tt-1)**2.3))/wm
        for i,(a,b) in enumerate(zip(tt,ww)): (setattr(cv.points[0 if i==0 else -1],'location',(a,b)) if i in(0,13) else cv.points.new(a,b))
        fc.mapping.update(); hw=M('MULTIPLY',fc.outputs[0],wm); fw=pos_(M('SUBTRACT',-hl+.2,ly)); lat=pos_(M('SUBTRACT',ax,hw)); bk=pos_(M('SUBTRACT',ly,hl-.3)); dh=M('SQRT',M('ADD',M('MULTIPLY',lat,lat),M('ADD',M('MULTIPLY',fw,fw),M('MULTIPLY',bk,bk)))); sv=val(sp_a); aft=pos_(M('ADD',ly,hl-.5)); bow=M('MULTIPLY',E(dh,-1.5/sc),E(pos_(M('ADD',ly,hl-2*sc)),-.16/sc)); wd=M('SUBTRACT',lat,M('MULTIPLY',aft,.30)); wk=M('MULTIPLY',M('MULTIPLY',E(M('MULTIPLY',wd,wd),-1.6/sc**1.5),E(aft,-.055/sc**.6)),M('GREATER_THAN',ly,-hl+.5)); inw=M('MULTIPLY',z.ss(M('SUBTRACT',lat,M('MULTIPLY',aft,.26)),.6*sc,-.8*sc),M('GREATER_THAN',ly,-hl+1.))
        up=M('ADD',up,M('MULTIPLY',sv,M('ADD',M('MULTIPLY',bow,.42*sc),M('MULTIPLY',wk,.17*sc)))); fm=M('ADD',fm,M('MULTIPLY',M('MULTIPLY',sv,1. if kind=='tau' else 1.9),M('ADD',M('ADD',M('MULTIPLY',bow,.85),M('MULTIPLY',wk,.5)),M('MULTIPLY',M('MULTIPLY',inw,.5),E(aft,-.045/sc**.7)))))
        if hit is not None: h0,rr=hit; im=M('MULTIPLY',val(h0),E(pos_(M('ADD',ly,hl-2*sc)),-.20/sc)); rq=M('SUBTRACT',dh,val(rr)); rg_=M('MULTIPLY',E(M('MULTIPLY',rq,rq),-2.2),M('SQRT',im)); up=M('ADD',up,M('ADD',M('MULTIPLY',im,M('MULTIPLY',E(dh,-1.1),.5)),M('MULTIPLY',rg_,.26))); fm=M('ADD',fm,M('MULTIPLY',M('ADD',M('MULTIPLY',im,E(dh,-.55)),M('MULTIPLY',rg_,.7)),.6))      # cu va don o mui, lan dan ve lai; bot vo ra chu khong dac
    fs_=0.
    if stk and STAKE_TIPS:
        pts=bpy.data.meshes.new('dinh_coc'); q=np.array(STAKE_TIPS); pts.from_pydata([(a,b,0) for a,b,_ in STAKE_TIPS],[],[]); pts.attributes.new('top','FLOAT','POINT').data.foreach_set('value',q[:,2].astype('f4')); po=bpy.data.objects.new('dinh_coc',pts); collection.objects.link(po); po.hide_render=True; sn=N('GeometryNodeSampleNearest'); sn.domain='POINT'; op=N('GeometryNodeObjectInfo'); op.transform_space='ORIGINAL'; op.inputs[0].default_value=po; Lk(op.outputs['Geometry'],sn.inputs[0]); Lk(fl_,sn.inputs['Sample Position'])
        def samp(ty,v): q=N('GeometryNodeSampleIndex'); q.data_type=ty; q.domain='POINT'; Lk(op.outputs['Geometry'],q.inputs[0]); Lk(v,q.inputs['Value']); Lk(sn.outputs[0],q.inputs['Index']); return q.outputs[0]
        ds=z.v('DISTANCE',samp('FLOAT_VECTOR',N('GeometryNodeInputPosition').outputs[0]),fl_); fs_=M('MULTIPLY',z.ss(ds,.44,.14),z.ss(M('SUBTRACT',samp('FLOAT',attr('top')),val(WATER)),-.38,-.02)); fm=M('ADD',fm,M('MULTIPLY',fs_,.26))
    fade=z.ss(attr('dd'),fd[0],fd[1]); sp_=N('GeometryNodeSetPosition'); Lk(gi.outputs[0],sp_.inputs[0]); Lk(z.com(xy[0],xy[1],M('ADD',M('MULTIPLY',xy[2],fade),M('ADD',up,M('MULTIPLY',fs_,.018)))),sp_.inputs['Position']); st1=N('GeometryNodeStoreNamedAttribute'); st1.data_type='FLOAT'; st1.domain='POINT'; st1.inputs['Name'].default_value='bot'; Lk(sp_.outputs[0],st1.inputs[0]); z.set(st1.inputs['Value'],fm); Lk(st1.outputs[0],go.inputs[0]); o.modifiers.new('n','NODES').node_group=g
    z=NB(m.node_tree); t=z.grp(SCENE_VALUES); p=z.n('ShaderNodeNewGeometry').outputs['Position']; dc=z.n('ShaderNodeLightPath').outputs['Ray Length']; tw=z.n('ShaderNodeValue')
    for f in (1,FRAME_COUNT): tw.outputs[0].default_value=f*.045; tw.outputs[0].keyframe_insert('default_value',frame=f)
    core.linear(m.node_tree); cal=z.m('MULTIPLY',z.m('SUBTRACT',1.,z.m('MULTIPLY',t['rate'],.75)),1. if calm is None else calm); h_=z.m('ADD',z.m('MULTIPLY',z.noi(z.v('MULTIPLY',p,(1.,1.5,1.)),3.4,4.,.55,w=tw.outputs[0]).outputs[0],.030),z.m('MULTIPLY',z.noi(z.v('MULTIPLY',p,(.6,1.,1.)),.45,3.,.5,w=tw.outputs[0]).outputs[0],z.m('MULTIPLY',z.ss(dc,20.,120.),.20))); bp=z.n('ShaderNodeBump',{'Strength':1.,'Distance':1.,'Height':z.m('MULTIPLY',h_,z.m('MULTIPLY',cal,z.ss(dc,60.,2500.,1.,.35)))}).outputs[0]
    fr=z.n('ShaderNodeFresnel',{'IOR':1.33,'Normal':bp}).outputs[0]; gl=z.n('ShaderNodeBsdfGlossy',{'Roughness':z.ss(dc,20.,900.,.035,.22),'Normal':bp}); reds=[tuple(1+(v-1)*min(1.,REDNESS*1.12) for v in q) for q in((.215,.046,.040),(.42,.21,.185),(.095,.020,.018),(.27,.115,.100))]; far=z.ss(dc,12.,260.); sheen=z.m('MULTIPLY',z.ss(z.noi(z.v('MULTIPLY',p,(1.,.26,1.)),.34,6.,.62,.5).outputs[0],.32,.78),z.m('MULTIPLY_ADD',far,.20,.42)) if REDNESS else None; z.set(gl.inputs['Color'],z.mix(sheen,z.mix(z.ss(z.noi(z.v('MULTIPLY',p,(1.,.45,1.)),.13,5.,.58,.9).outputs[0],.34,.68),z.mix(far,reds[0],reds[1]),z.mix(far,reds[2],reds[3])),(.88,.84,.80)) if REDNESS else (1.,1.,1.,1.));      # nuoc do sam, vet loang dam nhat; sheen: nhung vat mat nuoc con phan chieu troi, khong nhuom do
    sh=z.mxs(fr,z.n('ShaderNodeBsdfTransparent',{0:(.75,1.,.88) if UNDERWATER else (1.,1.,1.)}).outputs[0],gl.outputs[0]); fo=z.n('ShaderNodeAttribute',attribute_name='bot').outputs['Fac']; ps=z.v('ADD',p,z.v('SCALE',z.v('SUBTRACT',z.noi(p,.8,3.).outputs['Color'],(.5,.5,.5)),k=.9)); vo=z.n('ShaderNodeTexVoronoi',{'Vector':ps,'Scale':2.6,'Randomness':1.},feature='DISTANCE_TO_EDGE').outputs['Distance']; vo2=z.n('ShaderNodeTexVoronoi',{'Vector':ps,'Scale':8.5},feature='DISTANCE_TO_EDGE').outputs['Distance']; nn=z.noi(p,1.7,8.,.68).outputs[0]; la=z.m('ADD',z.ss(vo,.22,.0),z.m('MULTIPLY',z.ss(vo2,.20,0.),.6)); ff=z.ss(z.m('ADD',z.m('MULTIPLY',fo,.80),z.m('MULTIPLY',z.m('SUBTRACT',z.m('ADD',nn,z.m('MULTIPLY',la,.34)),.78),1.5)),.16,.80); ff=z.m('MULTIPLY',ff,z.ss(fo,.02,.22)); fd_=z.n('ShaderNodeBsdfDiffuse',{0:(.80-.35*REDNESS,.76-.58*REDNESS,.72-.56*REDNESS)}); sh=z.mxs(z.m('MULTIPLY',ff,.92),sh,fd_.outputs[0]); m.node_tree.links.new(sh,out); add_murk_and_fog(m,murk=False); o.visible_shadow=False; o.visible_diffuse=False; print('nuoc',len(V),flush=True); return o
