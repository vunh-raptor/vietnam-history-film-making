"""Ham dung canh trong nha / tren bo (exec trong history_shot.py sau river_site.py): thuy dinh go ben ho, man lua, den nen, sen, dong lua, cay gao, ngua da.
Toa do dia phuong: x phai, y theo huong nhin, z=0 mat san; attach_all() gan tat ca vao mot goc xoay theo phuong vi az. HU CAU: hinh dang nha, ho sen, hoa dang; THAT: nui va song o xa."""
import bedding
R3=np.random.default_rng(1251); interior_random=random.Random(1300); FRAME=None
def scene_frame(az,z0=0.,c=(0.,0.)):
    global FRAME; e=bpy.data.objects.new('khung',None); collection.objects.link(e); e.location=(*c,z0); e.rotation_euler=(0,0,-radians(az)); bpy.context.view_layer.update(); FRAME=e; e['truoc']=0; return e
def to_world(v): return tuple(FRAME.matrix_world@Vector(v))
def attach_all(keep=()):      # gan moi vat vua dung (khong cha) vao khung
    for o in list(collection.objects):
        if o.parent is None and o not in (FRAME,camera) and o.name not in keep and not o.get('ngoai'): o.parent=FRAME
def plain_material(name,c,rough=.6,translucency=0.,spec=.5,em=None,noise=None,metal=0.):      # vat lieu gon: mau, nham, xuyen sang
    m=bpy.data.materials.get(name)
    if m: return m
    m,z,o=new_material(name); p=z.n('ShaderNodeTexCoord').outputs['Object']; c_=c
    if noise: n=z.noi(p,noise[0],5.,.6).outputs[0]; c_=z.mix(z.ss(n,.35,.65),c,noise[1])
    b=z.n('ShaderNodeBsdfPrincipled',{'Base Color':c_,'Roughness':rough,'Specular IOR Level':spec,'Metallic':metal}).outputs[0]
    if translucency: b=z.mxs(translucency,b,z.n('ShaderNodeBsdfTranslucent',{0:c_}).outputs[0])
    if em: a=z.n('ShaderNodeAddShader'); z.t.links.new(b,a.inputs[0]); z.t.links.new(z.n('ShaderNodeEmission',{0:em[:3],1:em[3]}).outputs[0],a.inputs[1]); b=a.outputs[0]
    z.t.links.new(b,o); return m
def candle(x,y,z,e=30,seed=0,h=.22):      # cay nen
    w=people.lathe('nen',[(0,h-.006),(.010,h-.0065),(.0165,h-.003),(.0200,h),(.0218,h-.003),(.0216,h*.70),(.0222,h*.35),(.0226,.0)],natural_look.candle_wax_material(h),28); w.location=(x,y,z); w.visible_shadow=False      # sap khong tu che anh lua cua minh
    f=people.lathe('fl',natural_look.candle_flame_profile(),people.flat_mat('cflame',(1,.5,.13),emit=1),24); f.location=(x,y,z+h+.004); f.visible_shadow=False; r_=random.Random(seed); [[setattr(p_,'use_smooth',True) for p_ in o_.data.polygons] for o_ in(w,f)]; boats.beam((x,y,z+h-.007),(x+.0012,y,z+h+.013),.0011,plain_material('bac_nen',(.012,.008,.006),.9),6)
    for k in range(1,FRAME_COUNT+3,3): f.scale=(r_.uniform(.9,1.1),r_.uniform(.9,1.1),r_.uniform(.88,1.18)); keyframe(f,'scale',k); f.rotation_euler=(r_.uniform(-.07,.07),r_.uniform(-.07,.07),0); keyframe(f,'rotation_euler',k)
    l=core.light('POINT',(x,y,z+h+.07),e,(1,.55,.23),.035); core.flicker(l,e,.10,1,FRAME_COUNT,3,seed); return l
def melted_wax(x,y,z,h):      # nen gan tan: sap chay thanh vung tren dia, vai dong dong lai ben than; dinh luoi mang toa do canh nen vat lieu can cao do that cua dinh nen
    m=natural_look.candle_wax_material(z+h); R_=random.Random(8); o=people.lathe('sap',[(0,.012),(.024,.012),(.038,.0095),(.046,.0080),(.049,.004)],m,40,(x,y,z)); o.visible_shadow=False
    for v in o.data.vertices: a=math.atan2(v.co.y,v.co.x); k=1+.05*math.sin(2*a+1)+.03*math.sin(5*a+2); v.co.x*=k; v.co.y*=k
    for i in range(7):
        a=i*.9+R_.uniform(-.2,.2); l=h*R_.uniform(.45,.95); r=R_.uniform(.0030,.0052); q=people.lathe('dong_sap',[(0,-l),(r*1.25,-l+r),(r*1.3,-l+2.2*r),(r,-l*.55),(r*.8,-.004),(0,0)],m,12,(x+.0222*math.cos(a),y+.0222*math.sin(a),z+h-.0045)); q.visible_shadow=False; [setattr(p_,'use_smooth',True) for p_ in q.data.polygons]
    [setattr(p_,'use_smooth',True) for p_ in o.data.polygons]
def candle_stand(x,y,h=1.1,wax=.22,**k): bz=plain_material('dong_den',(.20,.12,.05),.32,metal=.9); boats.beam((x,y,0),(x,y,h),.014,bz,10); people.lathe('dia',[(0,0),(.05,.0),(.085,.02),(.095,.034),(.088,.034),(.04,.012),(0,.012)],bz,24,(x,y,h)); people.lathe('de',[(.16,0),(.15,.02),(.05,.05),(.02,.12),(.014,.2)],bz,24,(x,y,0)); [people.lathe('dot',[(.014,-.02),(.032,0),(.014,.02)],bz,16,(x,y,h*q)) for q in(.35,.7)]; wax<.1 and melted_wax(x,y,h+.012,wax); return candle(x,y,h+.01,h=wax,**k)
_SILK_WIND=None
def silk_in_wind(o,strength=.13):      # man lua khe dua trong phong kin gio (o.data co thuoc tinh 'hh' 0 o day treo, 1 o gau); strength .13: gau dua chung 20 cm
    global _SILK_WIND
    if _SILK_WIND is None:
        g=bpy.data.node_groups.new('MANLUA','GeometryNodeTree'); [g.interface.new_socket('Geometry',in_out=x,socket_type='NodeSocketGeometry') for x in('INPUT','OUTPUT')]; z=NB(g); N=g.nodes.new; L=g.links.new; gi=N('NodeGroupInput'); go=N('NodeGroupOutput'); a=N('GeometryNodeInputNamedAttribute'); a.data_type='FLOAT'; a.inputs['Name'].default_value='hh'; h=a.outputs[0]; p=z.xyz(N('GeometryNodeInputPosition').outputs[0]); t=N('ShaderNodeValue').outputs[0]
        for f in(1,FRAME_COUNT): t.default_value=f/24; t.keyframe_insert('default_value',frame=f)
        core.linear(g); M=z.m; S=lambda k,w,ph,q=0.: M('SINE',M('ADD',M('ADD',M('MULTIPLY',p[0],k),M('MULTIPLY',p[2],q)),M('MULTIPLY_ADD',t,w,ph))); h15=M('MULTIPLY',M('POWER',h,1.6),strength); dy=M('MULTIPLY',h15,M('ADD',M('ADD',M('MULTIPLY',S(1.1,.9,0.,.7),.55),M('MULTIPLY',S(2.7,-1.7,1.,1.6),.25)),M('MULTIPLY_ADD',S(.2,.55,2.),.35,.35))); dx=M('MULTIPLY',h15,M('MULTIPLY',S(.4,.7,.6),.35)); sp_=N('GeometryNodeSetPosition'); L(gi.outputs[0],sp_.inputs[0]); L(z.com(M('MULTIPLY',dx,.6),dy,M('MULTIPLY',M('ABSOLUTE',dy),.12)),sp_.inputs['Offset']); L(sp_.outputs[0],go.inputs[0]); _SILK_WIND=g
    q=o.modifiers.new('gio','NODES'); q.node_group=_SILK_WIND; return o
def silk_curtain(x0,x1,y,z1,z0=.12,color=(.86,.80,.74),tie=None,seed=0,folds=9.,axis='x'):      # man lua mong co nep; kn: that lai o do cao kn
    rg=np.random.default_rng(seed); nx,nz=90,46; u=np.linspace(0,1,nx+1); w=np.linspace(0,1,nz+1); U,Wz=np.meshgrid(u,w); ph=rg.uniform(0,6,3); xw=x0+(x1-x0)*U; k=1.
    if tie is not None: t=(z1-(z1+(z0-z1)*Wz)-tie[0]); k=1-tie[1]*np.exp(-(t/.55)**2)-tie[1]*.55*(t>0)*(1-np.exp(-(t/.55)**2)); xw=(x0 if tie[2]<0 else x1)+(xw-(x0 if tie[2]<0 else x1))*k
    am=.045*(.5+.5*Wz)*(1 if tie is None else 1); dy=am*(np.sin(U*folds*6.28+ph[0]+.6*np.sin(Wz*2+ph[1]))+.4*np.sin(U*folds*12.9+ph[2])); X_=np.stack([xw,y+dy,z1+(z0-z1)*Wz],-1).reshape(-1,3)
    if axis=='y': X_=X_[:,[1,0,2]]
    m=bpy.data.materials.get('lua_%.2f%.2f'%color[:2])
    if not m: m,z,o=new_material('lua_%.2f%.2f'%color[:2]); b=z.mxs(.55,z.n('ShaderNodeBsdfDiffuse',{0:color}).outputs[0],z.n('ShaderNodeBsdfTranslucent',{0:color}).outputs[0]); z.t.links.new(z.mxs(.62,z.n('ShaderNodeBsdfTransparent').outputs[0],b),o)
    o=mesh('man',X_,grid_faces(nz+1,nx+1),m); o.data.attributes.new('hh','FLOAT','POINT').data.foreach_set('value',Wz.ravel().astype('f4')); return silk_in_wind(o)
def wood_materials(): return core.pbr('go_toi','dark_wooden_planks',.7,(.80,.50,.34),rough=.5),core.pbr('san_go','weathered_brown_planks',.55,(.52,.34,.24),rough=.16),core.pbr('cot_son','weathered_brown_planks',.5,(.62,.10,.055),rough=.24),core.pbr('da_tang','concrete_wall_008',1,(.8,.76,.7))
def pavilion(lanterns=True):
    """Thuy dinh go: 3 gian, mo ba phia, mat san z=0, mep ngoai y=6,2; nuoc ngay duoi san."""
    w,fl,red,da=wood_materials(); X_=(-5.0,-2.15,2.15,5.0); Y_=(-3.8,-.2,3.4)
    for i in range(34): boats.box((-6.4+12.8*(i+.5)/34,.7,-.045),(12.8/34-.008,11.2,.09),fl,bev=.004)      # van san rieng tung tam
    boats.box((0,6.24,-.13),(13.,.14,.26),w,bev=.02); [boats.box((sx,.7,-.13),(.14,11.2,.26),w,bev=.02) for sx in(-6.45,6.45)]; [boats.beam((x,y,-3.),(x,y,-.1),.14,w,12) for x in np.linspace(-6.2,6.2,6) for y in(6.0,2.8,-.6)]
    for x in X_:
        for y in Y_: boats.beam((x,y,.16),(x,y,4.3),.165,red,28,.15); people.lathe('tang',[(.33,0),(.34,.05),(.30,.10),(.24,.12),(.215,.165),(0,.165)],da,32,(x,y,0))
    for y in Y_: boats.box((0,y,3.78),(12.6,.17,.30),w,bev=.02); boats.box((0,y,3.36),(12.6,.08,.12),w,bev=.01)
    for x in X_: boats.box((x,.0,4.02),(.17,9.4,.26),w,bev=.02)
    for y in(-3.8,3.4):      # dau dua hoa van duoi xa: cung go
        for a,b in zip(X_,X_[1:]):
            for sx,x in((1,a),(-1,b)): boats.beam((x+sx*.10,y,2.86),(x+sx*.62,y,3.34),.045,w,8); boats.beam((x+sx*.10,y,3.06),(x+sx*.40,y,3.34),.03,w,8)
    for i in range(30): boats.box((-6.6+i*.455,1.2,4.52+0*i),(.08,13.,.11),w)
    boats.box((0,1.2,4.62),(13.6,13.,.06),w); boats.box((0,7.55,4.40),(13.6,.10,.22),w,bev=.02)
    for a,b in((-6.35,-2.0),(2.0,6.35)):      # lan can truoc, chua loi xuong nuoc
        boats.box(((a+b)/2,5.98,.62),(b-a,.09,.07),red,bev=.015); boats.box(((a+b)/2,5.98,.22),(b-a,.07,.06),red,bev=.01); [boats.box((x,5.98,.36),(.06,.06,.72 if j%4==0 else .40),red,bev=.01) for j,x in enumerate(np.linspace(a,b,17))]
    for sx in(-6.3,6.3): boats.box((sx,1.2,.62),(.09,9.6,.07),red,bev=.015); boats.box((sx,1.2,.22),(.07,9.6,.06),red,bev=.01); [boats.box((sx,y,.36),(.06,.06,.72 if j%4==0 else .40),red,bev=.01) for j,y in enumerate(np.linspace(-3.6,6.,33))]
    tr=core.pbr('manh_tre','rough_linen',1.2,(.72,.50,.26),rough=.7)      # manh tre cuon lung
    for a,b in zip(X_,X_[1:]): boats.beam((a+.25,3.4,3.02),(b-.25,3.4,3.02),.075,tr,16); boats.box(((a+b)/2,3.4,3.18),(b-a-.5,.012,.30),tr); [boats.beam((x,3.36,3.0),(x,3.36,2.45),.006,red,6) for x in((a*.8+b*.2),(a*.2+b*.8))]
    if lanterns:      # den long giay treo hien
        lm,z,o=new_material('den_long'); g=z.xyz(z.n('ShaderNodeTexCoord').outputs['Object'])[2]; z.t.links.new(z.n('ShaderNodeEmission',{0:z.mix(z.ss(g,-.2,.16),(1.,.40,.10),(1.,.66,.28)),1:z.ss(g,-.24,.02,.9,2.4)}).outputs[0],o); bz=plain_material('dong_den',(.20,.12,.05),.32,metal=.9)
        for k,x in enumerate((-3.,0.,3.)):
            l=people.lathe('den',[(.07,-.2),(.13,-.16),(.17,-.06),(.175,.04),(.14,.15),(.07,.2)],lm,28); l.location=(x,6.9,3.55); l.visible_shadow=False; boats.beam((x,6.9,3.75),(x,6.9,4.35),.006,bz,6); people.lathe('nap',[(.0,.0),(.08,.0),(.075,.03),(0,.035)],bz,20,(x,6.9,3.74)); people.lathe('nap',[(.0,.0),(.08,.0),(.075,-.03),(0,-.035)],bz,20,(x,6.9,3.355)); core.light('POINT',(x,6.9,3.5),42,(1,.52,.22),.16)
            for f in range(1,FRAME_COUNT+6,6): l.rotation_euler=(.03*math.sin(f/31+k),.03*math.sin(f/27+2*k),0); keyframe(l,'rotation_euler',f)
def pillow_cloth():      # vai than goi xanh ngoc nhat, nap va day vien do sam: khong lan voi mau da duoi anh nen
    return core.pbr('goi','rough_linen',2.4,(.50,.62,.50)),core.pbr('goi_vien','rough_linen',3,(.30,.045,.035))
def bedstead():
    w,fl,red,da=wood_materials(); boats.box((0,0,.42),(1.56,2.56,.10),red,bev=.025); boats.box((0,0,.30),(1.44,2.44,.14),w,bev=.01)
    for x in(-.70,.70):
        for y in(-1.2,1.2): boats.box((x,y,.21),(.13,.13,.42),red,bev=.03); people.lathe('chan',[(.0,0),(.10,0),(.09,.05),(.05,.08),(0,.08)],red,20,(x,y,0))
    boats.box((0,0,.485),(1.40,2.40,.05),core.pbr('dem','rough_linen',1.4,(.86,.74,.56)),bev=.02); bedding.sedge_mat(1.38,2.37,.5105,collection=collection); return bedding.bolster('goi',(0,.98,.60),.36,.108,*pillow_cloth(),dents=[(0,.085,.016)],seed=3,collection=collection)
def blanket(y0=-1.19,y1=.35,height=lambda x,y:0.,**k): return bedding.quilt(y0,y1,height,collection=collection,**k)      # chan phu len nguoi; ground: mau nen
# ---- sen: la va hoa, trai tren mat ho (toa do dia phuong)
def lotus_pond(n=520,y0=7.,y1=70.,half=62.,level=-.55,keep_clear=lambda x,y: False,flowers=.24,seed=3):
    rg=np.random.default_rng(seed); lm,z,o=new_material('la_sen'); u=z.xyz(z.n('ShaderNodeUVMap').outputs[0]); r_=z.n('ShaderNodeObjectInfo').outputs['Random']; an=z.m('MULTIPLY',u[0],6.2832*11); vn=z.m('MULTIPLY',z.ss(z.m('ABSOLUTE',z.m('SINE',an)),.10,.0),z.ss(u[1],1.05,.1)); c=z.mix(r_,(.030,.125,.060),(.075,.175,.045)); c=z.mix(z.m('MULTIPLY',vn,.5),c,(.22,.34,.14)); z.t.links.new(z.mxs(.35,z.n('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.45}).outputs[0],z.n('ShaderNodeBsdfTranslucent',{0:z.mix(1.,c,(1.8,1.8,1.),'MULTIPLY')}).outputs[0]),o); st=plain_material('cuong_sen',(.06,.13,.05),.6)
    fm,z,o=new_material('canh_sen'); u=z.xyz(z.n('ShaderNodeUVMap').outputs[0]); c=z.mix(z.ss(u[1],.15,1.),(1.,.80,.74),(.92,.20,.42)); z.t.links.new(z.mxs(.5,z.n('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.5}).outputs[0],z.n('ShaderNodeBsdfTranslucent',{0:c}).outputs[0]),o); ym=plain_material('nhi_sen',(.85,.55,.10),.7); LEAVES=[]; BLOSSOMS=[]
    with core.into('sen_src'):
        for k in range(4):      # la: dia long chao, mep gon
            nr,na=9,40; rr=np.linspace(0,1,nr); th=np.linspace(0,math.tau,na,endpoint=False); ph=rg.uniform(0,6,3); H_=(.0,.0,.36,.62)[k]; V=[];F=[];U=[]
            for i,r in enumerate(rr):
                for j,t in enumerate(th): V.append((.34*r*math.cos(t)*(1+.05*math.sin(3*t+ph[0])),.34*r*math.sin(t)*(1+.05*math.sin(2*t+ph[1])),H_+(.10 if H_ else .012)*r**2*1.0+(.03 if H_ else .008)*r**3*math.sin(5*t+ph[2])-(.02 if H_ else 0)*math.exp(-(r/.12)**2)))
            for i in range(nr-1):
                for j in range(na): q=(j+1)%na; F.append((i*na+j,i*na+q,(i+1)*na+q,(i+1)*na+j)); U+=[(j/na,rr[i]),((j+1)/na,rr[i]),((j+1)/na,rr[i+1]),(j/na,rr[i+1])]
            o_=mesh('la_sen',V,F,lm,np.array(U)); 
            if H_: c_=boats.beam((0,0,-.5),(0,0,H_-.02),.008,st,8); bpy.ops.object.select_all(action='DESELECT'); c_.select_set(True); o_.select_set(True); bpy.context.view_layer.objects.active=o_; bpy.ops.object.join()
            LEAVES.append(o_.data); [c_.objects.unlink(o_) for c_ in list(o_.users_collection)]
        for k in range(3):      # hoa: 3 vong canh, do mo khac nhau
            V=[];F=[];U=[]; op=(.95,.62,.25)[k]; H_=(.42,.6,.72)[k]
            for ring,(np_,ln_,tilt) in enumerate(((8,.19,1.05*op),(8,.175,.68*op),(6,.14,.36*op))):
                for i in range(np_):
                    a=i*math.tau/np_+ring*.4+rg.normal()*.05; ca,sa=math.cos(a),math.sin(a); b0=len(V)
                    for p_ in range(8):
                        t=p_/7; wd=.052*math.sin(math.pi*min(1,t*.86+.06))**.8*(1 if t<1 else .05); ang=tilt*(.55+.75*t); rx=.02+ln_*t*math.sin(ang); hz=ln_*t*math.cos(ang)
                        for q in(-1,0,1): cup=.018*(q*q)*math.sin(math.pi*t); rr_=rx-cup*0; V.append((rr_*ca-q*wd*sa,rr_*sa+q*wd*ca,H_+hz+cup)); 
                    for p_ in range(7):
                        for q in range(2): j=b0+p_*3+q; F.append((j,j+1,j+4,j+3)); U+=[(q/2,p_/7),((q+1)/2,p_/7),((q+1)/2,(p_+1)/7),(q/2,(p_+1)/7)]
            o_=mesh('hoa_sen',V,F,fm,np.array(U)); c_=boats.beam((0,0,-.5),(0,0,H_),.007,st,8); y_=people.lathe('g',[(0,0),(.018,.01),(.026,.05),(.022,.055),(0,.055)],ym,14,(0,0,H_)); bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in(c_,y_,o_)]; bpy.context.view_layer.objects.active=o_; bpy.ops.object.join(); BLOSSOMS.append(o_.data); [c_.objects.unlink(o_) for c_ in list(o_.users_collection)]
    cl=[(rg.uniform(-half,half),float(np.exp(rg.uniform(math.log(y0),math.log(y1)))),rg.uniform(1.2,4.5)) for _ in range(46)]; k=0; t=0
    while k<n and t<n*20:
        t+=1; cx,cy,r=cl[rg.integers(len(cl))]; x,y=cx/62*cy+rg.normal()*r*.7,cy+rg.normal()*r*.6
        if y<y0-.4 or keep_clear(x,y): continue
        fl_=rg.random()<flowers; me=BLOSSOMS[rg.integers(3)] if fl_ else LEAVES[rg.choice(4,p=(.36,.30,.2,.14))]; o=bpy.data.objects.new('sen',me); o.location=(x,y,level+(.02 if not fl_ else 0)); s_=rg.uniform(.75,1.45); o.scale=(s_,)*3; o.rotation_euler=(rg.normal()*.05,rg.normal()*.05,rg.uniform(0,6.28)); collection.objects.link(o); k+=1
# ---- cay: tan la phong theo khoi (dung duoc cho nen xa) va cay gao no hoa do
def tree_line(az,half,n,dmin,dmax,zmin=.3,big=1.,seed=9):      # rung xa tren dia hinh that; nguon hinh: cay duoc
    PT=[m for m in bpy.data.meshes if m.name.startswith('duoc')]
    if not PT: mangroves(az,half,1,dmin=9e3,dmax=9.1e3,sel=lambda x,y: x<-1e9); PT=[m for m in bpy.data.meshes if m.name.startswith('duoc')]
    rg=np.random.default_rng(seed); a=np.radians(rg.uniform(az-half,az+half,n*6)); d=np.exp(rg.uniform(math.log(dmin),math.log(dmax),n*6)); x,y=cam0[0]+d*np.sin(a),cam0[1]+d*np.cos(a); Z=terrain_height(x[None],y[None],d[None])[0]; ok=(Z>zmin)&(rg.random(n*6)<.35+.65*(np.sin(x/90)*np.cos(y/70)>-.2)); x,y,Z,d=[v[ok][:n] for v in(x,y,Z,d)]
    for i in range(len(x)): o=bpy.data.objects.new('cay',PT[i%4]); k=big*rg.uniform(.8,1.7); o.location=(x[i],y[i],Z[i]-1.2*k); o.scale=(k*1.2,k*1.2,k); o.rotation_euler=(0,0,rg.uniform(0,6.28)); o['ngoai']=1; collection.objects.link(o)
    print('cay',len(x),flush=True)
def misty_shore(az,half=62.,near=185.,trees=560,seed=12,big=2.0):
    """Bờ đầm bên kia, mờ trong sương: dải đất thấp uốn theo cung, chỗ liền chỗ đứt, cây thưa dày từng cụm. Bờ này là tưởng tượng."""
    rg = np.random.default_rng(seed)
    n = 400
    u = np.linspace(0, 1, n)
    a = np.radians(az - half + 2 * half * u)
    far = near * (1 + .34 * np.sin(u * 9.1 + .6) + .13 * np.sin(u * 23. + 2.))
    top = np.clip(.75 + .75 * np.sin(u * 14.3 + 1.) + .45 * np.sin(u * 37.), -.8, 1.7)
    V, F = [], []
    for back, rise in ((-9, -1.), (-4, .45), (0, 1.), (11, .85), (22, -1.)):
        z = np.where(rise < 0, -.9, top * rise)
        V += [(cam0[0] + (d + back) * math.sin(b), cam0[1] + (d + back) * math.cos(b), float(h)) for d, b, h in zip(far, a, z)]
    for j in range(4):
        F += [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for i in range(n - 1)]
    bank = mesh("bo_dam", V, F, core.pbr("bo_dam", "aerial_grass_rock", .3, (.34, .38, .24)))
    bank["ngoai"] = 1
    kinds = [m for m in bpy.data.meshes if m.name.startswith("duoc")]
    if not kinds:
        mangroves(az, half, 1, dmin=9e3, dmax=9.1e3, sel=lambda x, y: x < -1e9)
        kinds = [m for m in bpy.data.meshes if m.name.startswith("duoc")]
    clump = .5 + .5 * np.sin(u * 41. + 3. * np.sin(u * 11.))
    chance = np.where(top > .2, .12 + clump ** 2, 0)
    for i in rg.choice(n, trees, p=chance / chance.sum()):
        d = far[i] + rg.uniform(-2, 15)
        b = a[i] + math.radians(rg.uniform(-.16, .16))
        k = big * rg.choice((.55, .8, 1., 1.2, 1.45), p=(.20, .27, .27, .18, .08)) * rg.uniform(.9, 1.1)
        o = bpy.data.objects.new("cay", kinds[rg.integers(len(kinds))])
        o.location = (cam0[0] + d * math.sin(b), cam0[1] + d * math.cos(b), top[i] * .9 - .9 * k)
        o.scale = (k * 1.2, k * 1.2, k)
        o.rotation_euler = (0, 0, rg.uniform(0, 6.28))
        o["ngoai"] = 1
        collection.objects.link(o)


def kapok_tree(seed=1,H=13.,flowers=520):      # gao (Bombax ceiba) thang ba: tru than thang, canh ngang tung tang, troi la, hoa do
    rg=np.random.default_rng(seed); V=[];F=[]; bk=bpy.data.materials.get('vo_gao')
    def tube(P_,r,ns=8):
        P_=np.array(P_,float); k=len(V); n=len(P_)
        for i,p in enumerate(P_):
            d=P_[min(i+1,n-1)]-P_[max(i-1,0)]; d/=np.linalg.norm(d)+1e-9; u=np.cross(d,(.3,.2,.93)); u/=np.linalg.norm(u)+1e-9; w=np.cross(d,u)
            for a in range(ns): q=a*math.tau/ns; V.append(tuple(p+r[i]*(u*math.cos(q)+w*math.sin(q))))
            if i: F.extend([(k+ns*(i-1)+a,k+ns*(i-1)+(a+1)%ns,k+ns*i+(a+1)%ns,k+ns*i+a) for a in range(ns)])
    z_=np.linspace(-.4,H,14); bend=np.cumsum(rg.normal(size=(14,2))*.10,0); T_r=np.c_[bend,z_]; rt=.34*(1-z_/H*.82)+.20*np.exp(-np.maximum(z_,0)/.5); tube(T_r,rt,14); tips=[]
    for tier,h in enumerate(np.arange(H*.30,H*.97,H*.105)):
        nb=int(rg.integers(4,6)); a0=rg.uniform(0,6.28); L=(H*.36)*(1-(h/H)**2.2*.75)
        for b in range(nb):
            a=a0+b*math.tau/nb+rg.normal()*.18; d=np.array([math.cos(a),math.sin(a),0]); i=np.interp(h,z_,np.arange(14)); base=np.array([*[np.interp(h,z_,bend[:,k]) for k in(0,1)],h]); l=L*rg.uniform(.75,1.15); w=np.array([-d[1],d[0],0]); pts=[base+d*l*u+w*l*.10*math.sin(u*4+a)+np.array([0,0,l*(.10*u+.22*u**3)]) for u in(0,.2,.4,.6,.8,1.)]; r0=.10*(1-h/H*.6); tube(pts,[r0*(1-.8*u) for u in(0,.2,.4,.6,.8,1.)],7)
            for u in(.42,.58,.72,.86,1.):
                for sg in(-1,1):
                    p0=base+d*l*u+w*l*.10*math.sin(u*4+a)+np.array([0,0,l*(.10*u+.22*u**3)]); q=d*.55+w*sg*rg.uniform(.6,1.1)+np.array([0,0,rg.uniform(.2,.9)]); q/=np.linalg.norm(q); l2=l*.26*rg.uniform(.6,1.2); p1=p0+q*l2; tube([p0,(p0+p1)/2+[0,0,-.03],p1],[.026,.018,.008],5); tips+=[p1,(p0+p1)/2,p0*.3+p1*.7]
    if not bk: bk=core.pbr('vo_gao','bark_brown_02',.55,(.95,.86,.78),rough=.9)
    with core.into('gao_src%d'%seed) as c:
        people.mesh_obj('gao',V,F,bk); fm=bpy.data.materials.get('hoa_gao')
        if not fm: fm,z,o=new_material('hoa_gao'); cc=z.mix(z.n('ShaderNodeObjectInfo').outputs['Random'],(.80,.050,.020),(.92,.16,.035)); z.t.links.new(z.mxs(.42,z.n('ShaderNodeBsdfPrincipled',{'Base Color':cc,'Roughness':.5}).outputs[0],z.n('ShaderNodeBsdfTranslucent',{0:cc}).outputs[0]),o)
        VH=[];FH=[]; tips=np.array(tips); idx=rg.integers(len(tips),size=flowers)
        for i in idx:      # hoa 5 canh day, up len troi
            c0=tips[i]+rg.normal(size=3)*[.10,.10,.05]; sc=rg.uniform(.09,.15); tl=rg.normal(size=2)*.5; yaw=rg.uniform(0,6.28)
            for k in range(5):
                a=yaw+k*math.tau/5; b0=len(VH)
                for t,wd,rr,hz in((0.,.10,.10,0.),(.5,.42,.62,.42),(.85,.36,1.05,.52),(1.05,.06,1.25,.40)):
                    for q in(-1,1): v=np.array([(rr*math.cos(a)-q*wd*math.sin(a)),(rr*math.sin(a)+q*wd*math.cos(a)),hz])*sc; v[2]+=0; v[0]+=v[2]*tl[0]; v[1]+=v[2]*tl[1]; VH.append(tuple(c0+v))
                FH+=[(b0+2*j,b0+2*j+1,b0+2*j+3,b0+2*j+2) for j in range(3)]
        people.mesh_obj('hoa',VH,FH,fm)
    return c
def kapok_petals(k,size,m):      # mot canh hoa gao: thuon o goc, tron o dau, cong lung va hoi khum
    V=[]
    for i in range(9):
        u=i/8; w=.72*math.sin(math.pi*(.07+.80*u**1.25))**.75
        for j in range(5): v=j/2-1; V.append((size*v*w,size*(1.8*math.sin(.7*u)/.7-.8),size*(1.8*(1-math.cos(.7*u))/.7+.22*v*v*w+.03*math.sin(7*u+3*v+k))))
    q=bpy.data.meshes.new('canh'); q.from_pydata(V,[],[(i*5+j,i*5+j+1,i*5+j+6,i*5+j+5) for i in range(8) for j in range(4)]); q.materials.append(m); q.polygons.foreach_set('use_smooth',[True]*32); return q
def falling_petals(n=170,area=((-14,14),(-2,40),(0,11)),color=((.85,.06,.02),(.95,.20,.05)),size=.055,fall_speed=.55,wind=(.5,.1),seed=2):      # canh hoa roi cham, xoay (mo)
    rg=np.random.default_rng(seed); me=[kapok_petals(k,size,plain_material('canh%d'%k,m,.5,.5)) for k,m in enumerate(color)]
    for i in range(n):
        o=bpy.data.objects.new('canh_roi',me[i%len(me)]); collection.objects.link(o); p=np.array([rg.uniform(*v) for v in area]); w1,w2,ph=rg.uniform(.6,1.6),rg.uniform(.5,1.3),rg.uniform(0,6.28); hh=area[2][1]-area[2][0]; v=fall_speed*rg.uniform(.7,1.3)
        for f in range(1,FRAME_COUNT+5,5):
            t=f/24; zz=p[2]-v*t; w=math.floor((zz-area[2][0])/hh); o.location=(p[0]+wind[0]*t+.35*math.sin(w1*t+ph),p[1]+wind[1]*t+.3*math.cos(w2*t+ph),zz-w*hh); o.rotation_euler=(w1*t*1.7+ph,w2*t*1.3,ph*2+t*.8); keyframe(o,'location',f); keyframe(o,'rotation_euler',f)
            o.hide_render=False
def grass_field(n,area,height=(.10,.42),keep_clear=lambda x,y: False,ground_at=lambda x,y: 0.,color=((.10,.19,.035),(.24,.27,.06)),seed=4,w_=.0055):      # co: moi ngon 3 dot, cong
    rg=np.random.default_rng(seed); x=rg.uniform(*area[0],n*2); y=rg.uniform(*area[1],n*2); ok=~np.array([keep_clear(a,b) for a,b in zip(x,y)]); x,y=x[ok][:n],y[ok][:n]; k=len(x); g=np.array([ground_at(a,b) for a,b in zip(x,y)]); h=rg.uniform(*height,k)*(.6+.4*np.sin(x*1.7)*np.cos(y*1.3)); a=rg.uniform(0,6.28,k); b=rg.uniform(.15,.75,k); d=np.stack([np.cos(a),np.sin(a)],1); p=np.stack([-d[:,1],d[:,0]],1); Vv=[]; 
    for u,wd in((0,1.),(.4,.85),(.75,.5),(1.,.05)): c=np.stack([x+d[:,0]*h*b*u**2,y+d[:,1]*h*b*u**2,g-.02+h*u*(1-.25*b*u)],1); e=np.c_[p*w_*wd,np.zeros(k)]; Vv+=[c-e,c+e]
    V=np.stack(Vv,1).reshape(-1,3); i=np.arange(k)[:,None]*8; F=np.concatenate([np.c_[i+2*j,i+2*j+1,i+2*j+3,i+2*j+2] for j in range(3)]); m,z,o=new_material('co'); q=z.noi(z.n('ShaderNodeNewGeometry').outputs['Position'],1.3,3.).outputs[0]; c=z.mix(z.ss(q,.35,.65),*color); z.t.links.new(z.mxs(.4,z.n('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.55}).outputs[0],z.n('ShaderNodeBsdfTranslucent',{0:c}).outputs[0]),o); return mesh('co',V,F,m)
def ground_patch(area,step,f,m):      # mat dat cuc bo theo ham f(x,y)
    xs=np.arange(area[0][0],area[0][1]+step,step); ys=np.arange(area[1][0],area[1][1]+step,step); X,Y=np.meshgrid(xs,ys); Z=np.vectorize(f)(X,Y); return mesh('dat_gan',np.stack([X,Y,Z],-1).reshape(-1,3),grid_faces(len(ys),len(xs))[:,::-1][:,::-1],m)
def embers(c,n=90,height=3.2,e=5.,seed=3,r=.22):      # tan lua bay len
    rg=np.random.default_rng(seed); m=bpy.data.materials.get('tan') or new_material('tan')[0]; WRAPPED.add('tan')
    if not m.get('x'): m['x']=1; z=NB(m.node_tree); o=next(q for q in m.node_tree.nodes if q.type=='OUTPUT_MATERIAL'); z.t.links.new(z.n('ShaderNodeEmission',{0:(1.,.34,.06),1:e}).outputs[0],o.inputs[0])
    import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1.); me=bpy.data.meshes.new('tan'); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for i in range(n):
        o=bpy.data.objects.new('tan',me); collection.objects.link(o); o.visible_shadow=o.visible_diffuse=False; T0=rg.uniform(0,3.2); life=rg.uniform(1.6,3.2); a=rg.uniform(0,6.28); q=r*rg.random()**.5; sw=rg.uniform(.1,.5); w1=rg.uniform(1.5,4); s0=rg.uniform(.0025,.0065)
        for f in range(1,FRAME_COUNT+4,4):
            t=((f/24+T0)%life)/life; o.location=(c[0]+q*math.cos(a)*(1+t*1.6)+sw*t*math.sin(w1*t*life+a)+.35*t*t,c[1]+q*math.sin(a)*(1+t*1.6)+sw*t*math.cos(w1*t*life),c[2]+.2+height*t**.85); s_=s0*(1-t)**.5*min(1,t*12); o.scale=(s_,)*3; keyframe(o,'location',f); keyframe(o,'scale',f)
        for fc in core.fcurves(o):
            for k in fc.keyframe_points: k.interpolation='LINEAR'
def campfire(c,k=1.,e=230):      # dong lua trai
    wd=core.pbr('cui','bark_brown_02',1.5,(.42,.33,.27)); r_=random.Random(3)
    for a in(.2,1.1,2.1,3.2,4.2,5.3): boats.beam((c[0]+.50*k*math.cos(a),c[1]+.50*k*math.sin(a),c[2]+.03),(c[0]-.07*math.cos(a),c[1]-.07*math.sin(a),c[2]+.36*k),.05*k,wd,10,.035*k)
    for i in range(13): a=i*math.tau/13+.2; q=.62*k; o=bpy.data.objects.new('da_bep',HEARTH_STONES[i*2%5]); collection.objects.link(o); o.location=(c[0]+q*math.cos(a),c[1]+q*math.sin(a),c[2]+.02); o.scale=(.11*k,.10*k,.08*k); o.rotation_euler=(0,0,i*1.3)
    tx=bpy.data.textures.new('lua','CLOUDS'); tx.noise_scale=.13; ge=bpy.data.objects.new('lua_tex',None); collection.objects.link(ge); ge.location=(0,0,0); keyframe(ge,'location',1); ge.location=(.2,.1,2.3*FRAME_COUNT/24*.55); keyframe(ge,'location',FRAME_COUNT); core.linear(ge)
    for i in range(16):
        a=r_.random()*6.28; q=r_.uniform(0,.20)*k; hh=r_.uniform(.6,1.25)*(1-q*1.6); f=people.lathe('fl',[(b_*.070,t_*.52) for b_,t_ in FLAME_SHAPE],flame_material(),12); f.location=(c[0]+q*math.cos(a),c[1]+q*math.sin(a),c[2]+.12); f.visible_shadow=f.visible_diffuse=False
        for t in range(1,FRAME_COUNT+3,3): f.scale=(k*r_.uniform(.7,1.2),k*r_.uniform(.7,1.2),k*hh*r_.uniform(.75,1.3)); f.rotation_euler=(r_.uniform(-.16,.16),r_.uniform(-.16,.16),r_.random()*.4); keyframe(f,'scale',t); keyframe(f,'rotation_euler',t)
        q_=f.modifiers.new('s','SUBSURF'); q_.levels=q_.render_levels=2; q_=f.modifiers.new('d','DISPLACE'); q_.texture=tx; q_.texture_coords='OBJECT'; q_.texture_coords_object=ge; q_.strength=.075*k; q_.mid_level=.5
    l=core.light('POINT',(c[0],c[1],c[2]+.55*k),e,(1,.56,.25),.18); core.flicker(l,e,.16,1,FRAME_COUNT,2,1); embers(c); return l
def _stones(n=4,sooty=False):      # sooty: da ke bep, co mat vo phang, am khoi; khong thi da cuoi nhan
    import bmesh; O=[]; rg=np.random.default_rng(14)
    for k in range(n):
        bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=5 if sooty else 3,radius=1.)
        for v in bm.verts: v.co*=1+.28*noise.noise(v.co*1.1+Vector((k*7,0,0)))+.10*noise.noise(v.co*3+Vector((k*5,0,0)))
        if sooty:
            for _ in range(9):
                d=Vector(rg.normal(size=3)).normalized(); cut=rg.uniform(.58,.86)
                for v in bm.verts: v.co-=d*max(0,v.co.dot(d)-cut)*.93
            for v in bm.verts: v.co*=1+.045*noise.noise(v.co*6.5+Vector((k*3,0,0)))+.020*noise.noise(v.co*17)
        me=bpy.data.meshes.new('da%d'%k); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(core.pbr('da_bep','concrete_wall_008',1.3,(.27,.235,.20),rough=.92,bump=1.6) if sooty else core.pbr('da_tang','concrete_wall_008',1,(.8,.76,.7))); O.append(me)
    return O
STONES=_stones(); HEARTH_STONES=_stones(5,True)
# ---- ngua da Chieu Lang: khong con hien vat; nan theo loi tuong thu da thoi Tran (khoi tron, chac, it chi tiet)
def stone_horse(h=.013):
    import openvdb; lo=np.array([-.42,-1.36,-.03]); n=np.ceil(np.array([.84,2.36,2.02])/h).astype(int); g=[(lo[k]+np.arange(n[k])*h).astype('f4').reshape([-1 if j==k else 1 for j in range(3)]) for k in range(3)]; x,y,z=g; d=np.full(n,1.,'f4'); ax=np.abs(x)
    def smin(a,b,k): q=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-q*q*k*.25
    def cone(X,a,b,ra,rb,sx=1.):      # hinh nem tron noi hai diem; sx: bop be ngang
        a,b=np.array(a,'f4'),np.array(b,'f4'); ba=b-a; X_=(X-a[0])/sx; ba0=ba[0]/sx; l2=ba0**2+ba[1]**2+ba[2]**2; t=np.clip((X_*ba0+(y-a[1])*ba[1]+(z-a[2])*ba[2])/l2,0,1); return (np.sqrt((X_-ba0*t)**2+(y-a[1]-ba[1]*t)**2+(z-a[2]-ba[2]*t)**2)-(ra+(rb-ra)*t))*min(sx,1.)
    B_=[((0,-.40,1.00),(0,.02,.97),.262,.268,.95,.08),((0,.02,.97),(0,.44,1.04),.268,.272,.98,.1),((0,-.26,1.17),(0,.44,1.20),.13,.13,1.,.14),((0,-.50,.98),(0,-.56,1.10),.17,.15,1.,.1),((0,-.42,1.14),(0,-.66,1.46),.205,.135,.80,.12),((0,-.66,1.46),(0,-.755,1.66),.135,.105,.80,.08),((0,-.765,1.665),(0,-.91,1.52),.112,.104,.80,.05),((0,-.91,1.53),(0,-1.035,1.385),.094,.080,.82,.05),((0,-1.03,1.375),(0,-1.075,1.325),.084,.078,.98,.03),((0,-1.0,1.33),(0,-1.045,1.285),.055,.050,1.,.03),((0,-.80,1.735),(0,-1.04,1.45),.045,.036,1.,.04)]
    for a,b,ra,rb,sx,k in B_: d=smin(d,cone(x,a,b,ra,rb,sx),k)
    L_=[((.050,-.845,1.535),(.046,-.895,1.485),.088,.070,.04),((.15,-.42,.98),(.15,-.40,.76),.135,.088,.10),((.15,-.40,.76),(.14,-.41,.44),.082,.056,.05),((.14,-.41,.44),(.14,-.40,.16),.058,.046,.03),((.14,-.40,.16),(.14,-.425,.09),.052,.050,.03),((.15,.46,1.00),(.165,.36,.76),.185,.115,.10),((.165,.36,.76),(.145,.55,.46),.110,.060,.06),((.145,.55,.46),(.142,.52,.17),.062,.047,.03),((.142,.52,.17),(.142,.495,.09),.052,.050,.03)]
    for a,b,ra,rb,k in L_: d=smin(d,cone(ax,a,b,ra,rb),k)
    for yy in(-.44,.48): q=np.sqrt((ax-.141)**2+(y-yy)**2)-(.074-.12*(z-.0)*.5); d=smin(d,np.maximum(q,z-.085),.018)      # mong
    d=smin(d,cone(ax,(.055,-.715,1.73),(.072,-.755,1.90),.036,.008),.03); d=smin(d,np.maximum(cone(x,(0,.66,1.16),(0,.80,.92),.050,.068),-9),.04); d=smin(d,cone(x,(0,.80,.92),(0,.775,.42),.068,.030),.04)
    # bom: go chay doc gay, khac ranh
    Tm=np.array([(-.70,1.80),(-.60,1.72),(-.52,1.56),(-.42,1.42),(-.30,1.31),(-.18,1.27)]); m=np.full(d.shape,9.,'f4')
    for a,b in zip(Tm,Tm[1:]): m=np.minimum(m,cone(x,(0,*a),(0,*b),.055,.055,.62))
    d=smin(d,m+.007*np.sin((y*1.2+z)*95),.015); d=smin(d,cone(x,(0,-.76,1.77),(0,-.90,1.66),.034,.016,.8),.015)
    sh=np.maximum(np.maximum(d-.020,np.maximum(y-.24,-y-.24)),.86-z+.0*ax); d=np.minimum(d,sh); sh2=np.maximum(np.maximum(d-.012,np.maximum(y-.20,-y-.20)),.90-z); d=np.minimum(d,np.where((np.abs(np.abs(y)-.17)<.012)|(np.abs(z-.94)<.012),sh2,9.)); sd=smin(cone(x,(0,-.17,1.36),(0,.17,1.38),.085,.095,1.5),cone(x,(0,.0,1.30),(0,.05,1.30),.13,.13,1.4),.10); d=smin(d,np.maximum(sd,-(z-1.24)),.02)
    st=lambda f,r: np.maximum(np.abs(f)-r,d-.010)      # dai cuong: mat phang giao voi than
    d=np.minimum(d,np.maximum(st((y+1.02)*.75-(z-1.44)*-.66,.012),-(z-1.20))) if False else d; d=np.minimum(d,np.where((y<-.45)&(z>.8)&(z<1.3),st((z-1.05)-(y+.6)*.35,.018),9.)); ha=(y+.94)*-.723+(z-1.49)*-.69; hz=(y<-.70)&(z>1.16); d=np.minimum(d,np.where(hz,np.minimum(np.maximum(np.abs(ha-.085)-.013,d-.011),np.maximum(np.abs(ha+.150)-.013,d-.011)),9.)); d=np.maximum(d,-(np.sqrt((ax-.098)**2+((y+.895)*.8)**2+((z-1.605)*1.25)**2)-.026)); e=np.sqrt((ax-.084)**2+(y+.895)**2+(z-1.605)**2)-.019; d=np.minimum(d,e); nl=np.sqrt((ax-.046)**2+(y+1.142)**2+(z-1.355)**2)-.017; mm=np.where(y<-1.0,np.maximum(np.abs((z-1.298)-(y+1.10)*.55)-.005,np.abs(d+.0)-.016),9.); d=np.maximum(d,-mm); d=np.maximum(d,-nl); d=np.maximum(d,-np.where(y<-1.03,np.abs((z-1.305)+(y+1.12)*.55)-.004,9.)*1.-.0*ax) if False else d
    v=openvdb.FloatGrid(1.); v.copyFromArray(np.clip(d,-1,1)); v.transform=openvdb.createLinearTransform(voxelSize=h); pt,qd=v.convertToQuads(isovalue=0.); pt=pt+lo; me=bpy.data.meshes.new('ngua_da'); me.from_pydata(pt.tolist(),[],qd[:,::-1].tolist()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.update()
    m,z_,o=new_material('da_ngua'); p=z_.n('ShaderNodeTexCoord').outputs['Object']; q=z_.xyz(p); n1=z_.noi(p,3.2,8.,.66).outputs[0]; n2=z_.noi(p,46.,5.,.7).outputs[0]; n3=z_.noi(p,9.,6.,.7).outputs[0]; c=z_.mix(z_.ss(n1,.34,.66),(.33,.30,.27),(.62,.57,.50)); c=z_.mix(z_.ss(z_.m('MULTIPLY_ADD',z_.xyz(z_.n('ShaderNodeNewGeometry').outputs['Normal'])[2],.22,n3),.60,.74),c,(.17,.20,.085)); lv=z_.m('ADD',q[2],z_.m('ADD',z_.m('MULTIPLY',z_.m('SUBTRACT',n3,.5),.95),z_.m('MULTIPLY',z_.m('SUBTRACT',z_.noi(p,2.1,2.).outputs[0],.5),.9))); mud=z_.m('MAXIMUM',z_.ss(lv,.52,.30),z_.m('MULTIPLY',z_.ss(z_.noi(p,30.,3.,.6).outputs[0],.64,.70),z_.ss(q[2],.95,.45))); c=z_.mix(mud,c,z_.mix(n2,(.085,.042,.020),(.17,.090,.045))); hb=z_.m('ADD',z_.m('MULTIPLY',n2,.006),z_.m('ADD',z_.m('MULTIPLY',n1,.02),z_.m('MULTIPLY',mud,.007))); z_.t.links.new(z_.n('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':z_.m('SUBTRACT',.86,z_.m('MULTIPLY',mud,.52)),'Normal':z_.n('ShaderNodeBump',{'Strength':.75,'Distance':1.,'Height':hb}).outputs[0]}).outputs[0],o); me.materials.append(m); print('ngua da',len(pt),flush=True); return me
