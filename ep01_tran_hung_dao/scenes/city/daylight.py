"""Lop 'tu nhien' (nat=1): nang/troi theo gio chup anh, ban dung cho, do bong khong deu, la/co loang mau, canh vat, la rung. exec() cuoi planting.py.
Mau can theo anh 360 do t07-t10 (16-4-2024, nang sang tu phia dong) bang tools/compare_daylight.py."""
ND_=np.array([float(v) for v in core.argv('natc','62,262').split(',')]); NR=float(core.argv('natr','120'))
class MaterialEditor(NodeTree):      # sua vat lieu co san
    def __init__(z,m): z.m=m; z.N,z.L=m.node_tree.nodes,m.node_tree.links; z.b=next((n for n in z.N if n.type=='BSDF_PRINCIPLED'),None)
    def get(z,k,n=None): i=(n or z.b).inputs[k]; return i.links[0].from_socket if i.links else (tuple(i.default_value) if hasattr(i.default_value,'__len__') else i.default_value)
    def set(z,k,v,n=None): z.L.new(v,(n or z.b).inputs[k]) if hasattr(v,'node') else setattr((n or z.b).inputs[k],'default_value',v)
    def g3(z,v): return z.n('CombineColor',{0:v,1:v,2:v}).outputs[0]
    def hsv(z,c,h=.5,s=1.,v=1.): return z.n('HueSaturation',{'Hue':h,'Saturation':s,'Value':v,'Color':c}).outputs[0]
NodeTree.hsv=MaterialEditor.hsv
def edit_material(k): m=MATERIALS.get(k) or bpy.data.materials.get(k); return MaterialEditor(m) if m and m.node_tree else None
# ---- 1. nang + troi: 8 gio sang, mat troi phuong vi 83 do, cao 36 do
wt=bpy_scene.world.node_tree; bg=next(n for n in wt.nodes if n.type=='BACKGROUND'); sk=wt.nodes.new('ShaderNodeTexSky'); sk.sky_type='MULTIPLE_SCATTERING'; sk.sun_disc=False; AZ,EL=float(core.argv('az','83').replace('auto','255')),float(core.argv('el','36')); sk.sun_elevation=math.radians(EL); sk.sun_rotation=math.radians(AZ); sk.aerosol_density=.9; sk.ozone_density=2.0; hs=wt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=1.18; hs.inputs['Value'].default_value=1.12; lp=wt.nodes.new('ShaderNodeLightPath'); wt.links.new(sk.outputs[0],hs.inputs['Color']); tc=wt.nodes.new('ShaderNodeTexCoord'); mx_=wt.nodes.new('ShaderNodeVectorMath'); mx_.operation='MAXIMUM'; mx_.inputs[1].default_value=(-2,-2,.006); wt.links.new(tc.outputs['Generated'],mx_.inputs[0]); wt.links.new(mx_.outputs[0],sk.inputs[0]); wt.links.new(lp.outputs['Is Camera Ray'],hs.inputs['Fac']); wt.links.new(hs.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=float(core.argv('nsky','.085'))
for o in bpy_scene.objects:
    if o.type=='LIGHT' and o.data.type=='SUN': o.rotation_euler=(math.radians(90-EL),0,math.radians(180-AZ)); o.data.energy=float(core.argv('nsun','6.0')); o.data.color=(1,.90,.76); o.data.angle=math.radians(.55)
# ---- 2. tuong, be tong: vet nuoc chay, bui chan tuong, ban trong goc (AO), canh vat
def grime(k,amt=1.,tint=(.52,.46,.37),sat=1.,val=1.,bevel=0,moss=0):
    z=edit_material(k)
    if not z or not z.b: return
    c=z.hsv(z.get('Base Color'),.5,sat,val); PP=z.pos(); zz=z.n('SeparateXYZ',{0:PP}).outputs[2]
    st=z.n('TexNoise',{'Vector':z.n('VectorMath',{0:PP,1:(2.6,2.6,.045)},operation='MULTIPLY').outputs[0],'Scale':1,'Detail':7,'Roughness':.62}).outputs[0]; big=z.noise(.07,5)
    a=z.math('MULTIPLY',z.mr(st,.50,.72,0,.55),z.mr(big,.35,.65,.25,1)); ao=z.n('AmbientOcclusion',{'Distance':.7},samples=4).outputs[1]; b=z.math('MULTIPLY',z.math('SUBTRACT',1,ao),.75); d=z.math('MULTIPLY',z.mr(z.math('ADD',zz,z.math('MULTIPLY',z.noise(.9,5),1.2)),.5,2.2,.55,0),1)
    f=z.n('Math',{0:z.math('MULTIPLY',z.math('ADD',z.math('ADD',a,b),d),amt),1:0},operation='ADD',use_clamp=True).outputs[0]; c=z.mix(f,c,z.mul(c,(*tint,1)))
    if moss: c=z.mix(z.math('MULTIPLY',z.math('MULTIPLY',b,z.mr(z.noise(1.7,6),.45,.65,0,1)),moss),c,(.045,.060,.022,1))
    z.set('Base Color',c); r=z.get('Roughness'); z.set('Roughness',z.n('Math',{0:r,1:z.mr(z.noise(.8,6),.3,.7,-.10,.10)},operation='ADD',use_clamp=True).outputs[0])
    if bevel:
        bv=z.n('Bevel',{'Radius':bevel},samples=4); bm=z.b.inputs['Normal'].links
        if bm and bm[0].from_node.type=='BUMP': z.L.new(bv.outputs[0],bm[0].from_node.inputs['Normal'])
        elif not bm: z.set('Normal',bv.outputs[0])
for k,a in dict(wht=.75,pink=.6,yel=.9,yelt=.9,beige=.7,rnc=.8,rnw=.7,vsl=.6,ibw=.8,ibt=.8,louv=.7,w_cream=.8,w_white=1,w_grey=.8,w_yel=1,w_blue=.9,w_pink=.9,w_beige=.9,roofg=1,lmk=.65,lpod=.7,exb=.8,rbw=.6,ifs=.35).items(): grime(k,a)
grime('conc',1.1,(.42,.37,.29),1,.92,.02,.8); grime('concw',.85,(.45,.41,.34),1,.95,.025,.25); grime('gutter',.8,(.42,.37,.30),1,1.15); grime('gran',1.0,(.40,.36,.30),.8,float(core.argv('vgran','.55')),.022,.5); grime('walk2',.9,(.50,.44,.35),.55,.85,.0,.3); grime('yard2',.8,(.50,.45,.37),.9,.62,.0,.4); grime('steel',.7,(.75,.62,.48),.9,1.35)
# ---- 3. kinh: moi tam hoi phong, lech nhe; sau kinh co phong toi/sang
for k in[n for n in MATERIALS if n.startswith('g_')]:
    z=edit_material(k); uv=z.n('UVMap').outputs[0]; fr=z.n('VectorMath',{0:uv},operation='FRACTION').outputs[0]; ce=z.n('VectorMath',{0:fr,1:(.5,.5,.5)},operation='SUBTRACT').outputs[0]; q=z.n('SeparateXYZ',{0:ce}).outputs; g=z.n('NewGeometry').outputs
    tg=z.n('VectorMath',{0:(0,0,1),1:g['Normal']},operation='CROSS_PRODUCT').outputs[0]; w=z.n('TexWhiteNoise',{'Vector':z.n('VectorMath',{0:uv},operation='FLOOR').outputs[0]},noise_dimensions='2D').outputs[0]; pk=z.mr(w,0,1,-.010,.022)
    a=z.n('VectorMath',{0:tg,3:z.math('MULTIPLY',q[0],pk)},operation='SCALE').outputs[0]; b=z.n('CombineXYZ',{2:z.math('MULTIPLY',q[1],pk)}).outputs[0]; n0=z.get('Normal'); n0=n0 if hasattr(n0,'node') else g['Normal']; z.set('Normal',z.n('VectorMath',{0:z.n('VectorMath',{0:z.n('VectorMath',{0:n0,1:a},operation='ADD').outputs[0],1:b},operation='ADD').outputs[0]},operation='NORMALIZE').outputs[0])
    du=z.mr(z.noise(.35,7),.35,.75,0,.10); z.set('Base Color',z.mix(du,z.get('Base Color'),(.30,.28,.24,1))); z.set('Roughness',z.n('Math',{0:z.get('Roughness'),1:z.math('MULTIPLY',du,.9)},operation='ADD').outputs[0])
# ---- 4. nhua duong: toi, soi da, vet banh xe bong, dau loang, va cu
for k,va in(('asphalt2',float(core.argv('vasp','.62'))),('deckroad',.72),('patch',.62)):
    z=edit_material(k); c=z.get('Base Color'); PP=z.pos(); ag=z.n('TexVoronoi',{'Vector':PP,'Scale':85}); sp=z.n('SeparateColor',{0:ag.outputs['Color']}).outputs; pe=z.mr(sp[0],.80,.97,1,2.1); c=z.mul(c,z.g3(pe)); c=z.hsv(c,.5,1,va); c=z.mul(c,(1.14,1.0,.86,1))
    oil=z.math('MULTIPLY',z.mr(z.noise(.55,4),.62,.74,0,.6),z.mr(z.noise(6,3),.35,.6,.4,1)); c=z.mix(oil,c,(.008,.008,.009,1)); dust=z.mr(z.noise(.22,8),.52,.75,0,.16); c=z.mix(dust,c,(.13,.115,.09,1)); z.set('Base Color',c); r=z.mr(sp[1],0,1,.40,.72); r=z.math('SUBTRACT',r,z.math('MULTIPLY',oil,.25)); z.set('Roughness',z.math('ADD',r,z.math('MULTIPLY',dust,.8)))
    bp=z.b.inputs['Normal'].links[0].from_node; h=bp.inputs['Height'].links[0].from_socket; z.L.new(z.math('ADD',h,z.math('MULTIPLY',ag.outputs['Distance'],-.9)),bp.inputs['Height'])
z=edit_material('wear'); z.set('Roughness',.30)
for k in('pw','py'): z=edit_material(k); a=z.get('Alpha'); z.set('Alpha',z.math('MULTIPLY',a,z.mr(z.noise(1.6,7),.34,.58,.30,.92))); z.set('Base Color',z.hsv(z.get('Base Color'),.5,.9,.62))
# ---- 5. la cay, co: moi cay mot sac, la non/ua, co vang loang
for m in bpy.data.materials:
    if not m.name.startswith('l_') or not m.node_tree: continue
    z=MaterialEditor(m); gr=m.name.startswith('l_grass'); rnd=z.n('ObjectInfo').outputs['Random']; isl=z.n('NewGeometry').outputs['Random Per Island']; dry=z.mr(z.noise(.33,6),.40,.62,0,.85) if gr else None
    for n in list(z.N):
        for i in n.inputs:
            if i.type=='RGBA' and i.name in('Base Color','Color') and n.type in('BSDF_PRINCIPLED','BSDF_TRANSLUCENT'):
                c=i.links[0].from_socket if i.links else tuple(i.default_value)
                if gr: c=z.mix(z.math('MULTIPLY',dry,z.mr(isl,0,1,.6,1)),z.hsv(c,.492,.88,1.5),(.30,.235,.085,1))
                else: c=z.hsv(c,z.mr(rnd,0,1,.482,.508),z.mr(rnd,0,1,1.0,.80),z.mr(isl,0,1,.90,1.75)); c=z.mix(z.mr(isl,.955,.965,0,.8),c,(.17,.11,.030,1))
                z.L.new(c,i)
z=edit_material('soil'); c=z.get('Base Color'); z.set('Base Color',z.mix(z.mr(z.noise(.5,6),.42,.60,.15,.85),z.hsv(c,.485,.8,.8),(.060,.040,.024,1)))
for k in('b_grey','b_dark'):
    z=edit_material(k)
    if z and z.b: z.set('Base Color',z.hsv(z.get('Base Color'),.5,.75,2.1 if k=='b_grey' else 1.5))
z=edit_material('pink'); z.set('Base Color',z.hsv(z.get('Base Color'),.5,.72,1.22))
# ---- 5b. ven song Ton Duc Thang theo anh t07-t09: bo via | co 2,8 m + cay non | loi di lat da xam | lan can
YS=np.array([a for a,_ in CITY_DATA['tdt']]); KX=np.array([b for _,b in CITY_DATA['tdt']]); kx=lambda y:float(np.interp(y,YS,KX)); nn=len(YS); LV2=np.r_[0,np.cumsum(np.hypot(np.diff(KX),np.diff(YS)))]
MATERIALS['stone']=tiles('stone',(.40,.375,.33),(.33,.31,.275),.60,.40,.007,.75,'uv',.4,(.12,.105,.085)); MATERIALS['tact']=tiles('tact',(.17,.17,.165),(.20,.20,.195),.30,.30,.012,.8,'uv',.8,(.07,.065,.06)); grime('stone',.8,(.50,.44,.35)); grime('tact',.7)
edge_bag=Bag()
for m,o0,o1,z_ in(('soil',.20,2.30,.206),('stone',2.30,4.05,.216),('tact',3.05,3.42,.219),('gran',2.22,2.36,.232)):
    l0,l1=[(x+o0,y) for x,y in zip(KX,YS)],[(x+o1,y) for x,y in zip(KX,YS)]; F=[(i,nn+i,nn+i+1,i+1) for i in range(nn-1)]; edge_bag.add(m,[(*p,z_) for p in l0+l1],F,[((o0 if j<nn else o1),LV2[j%nn]) for f in F for j in f])
led=[(kx(y)+4.35,y) for y in np.arange(192,239,4)]+[(kx(y)+12,y) for y in np.arange(236,191,-4)]      # them dat ngoai lan can cho cay si lon (t08)
prism('conc',led if signed_area(led)>0 else led[::-1],-3,.05,'soil') if False else edge_bag.add('soil',[(*p,.06) for p in led],[tuple(range(len(led)))],[(0,0)]*len(led)); edge_bag.add('conc',[(*p,z) for z in(-3,.06) for p in led],[(i,(i+1)%len(led),len(led)+(i+1)%len(led),len(led)+i) for i in range(len(led))],[(0,0)]*4*len(led))
CITY_DATA['grass'].append([[(x+.22,y) for x,y in zip(KX,YS)]+[(x+2.25,y) for x,y in zip(KX,YS)][::-1]]); CITY_DATA['nograss']=[[(x+2.25,y) for x,y in zip(KX,YS)]+[(x+16,y) for x,y in zip(KX,YS)][::-1]]
for i in range(3):      # cum co tron, thua dan ra ria -> mep co khong con vuong
    g=TREE_MESHES['grass_%d'%i]; co=np.empty(len(g.vertices)*3,'f'); g.vertices.foreach_get('co',co); co=co.reshape(-1,3); ed=np.empty(len(g.edges)*2,'i'); g.edges.foreach_get('vertices',ed); ed=ed.reshape(-1,2); lb=np.arange(len(co))
    while True:
        o_=lb.copy(); mn=np.minimum(lb[ed[:,0]],lb[ed[:,1]]); np.minimum.at(lb,ed[:,0],mn); np.minimum.at(lb,ed[:,1],mn)
        if (o_==lb).all(): break
    c_=co[lb]-(co.min(0)+co.max(0))/2; rr=np.hypot(c_[:,0],c_[:,1]); rv=np.random.default_rng(i).random(len(co))[lb]; keep=rr<.5*(1-rv**1.6*.75); off_=(co.min(0)+co.max(0))/2; co2=co-[off_[0],off_[1],0]
    fs=[tuple(p.vertices) for p in g.polygons]; fs=[f for f in fs if keep[f[0]]]; us=sorted({v for f in fs for v in f}); mp={v:j for j,v in enumerate(us)}; me=bpy.data.meshes.new('tuft_%d'%i); me.from_pydata([tuple(co2[v]) for v in us],[],[tuple(mp[v] for v in f) for f in fs]); [me.materials.append(m) for m in g.materials]; TREE_MESHES['tuft_%d'%i]=me
MATERIALS['yfl']=make_material('yfl',(.85,.62,.03),.5)
def shrub(seed,H,flower=0,trunk=0):      # bui thua nhieu than, la moc doc canh (anh t07, t09); flower: huynh lien hoa vang
    g=np.random.default_rng(seed); Pp,Nn,Fp,V,F=[],[],[],[],[]
    def tube(a,b,r0,r1):
        d=b-a; d=d/max(1e-6,np.linalg.norm(d)); u=np.cross(d,[.3,.9,.1]); u/=np.linalg.norm(u); w=np.cross(d,u); k=len(V)
        for c,r in((a,r0),(b,r1)): V.extend(tuple(c+(u*math.cos(t)+w*math.sin(t))*r) for t in np.arange(5)*math.tau/5)
        F.extend((k+j,k+(j+1)%5,k+5+(j+1)%5,k+5+j) for j in range(5))
    def grow(p,d,l,r,lev):
        n=6
        for i in range(n):
            q=p+d*l/n; tube(p,q,r*(1-i/n*.6),r*(1-(i+1)/n*.6)); d=d+g.normal(size=3)*.13+np.array([0,0,.05]); d/=np.linalg.norm(d)
            if lev<2 and i>0:
                for _ in range(2 if lev else 2): e=d+g.normal(size=3)*.75; e[2]=abs(e[2])*.6+.12; e/=np.linalg.norm(e); grow(q,e,l*g.uniform(.34,.58),r*.55,lev+1)
            if lev>0:
                m=5 if lev>1 else 2; Pp.extend(q-d*l/n*g.random()+g.normal(size=3)*.012 for _ in range(m)); Nn.extend([d*.3+g.normal(size=3)*.4+[0,0,.8] for _ in range(m)])
            p=q
        if flower and lev==2 and p[2]>H*.62 and g.random()<flower: Fp.extend(p+g.normal(size=3)*.035 for _ in range(9))
    base=np.array([0,0,0.]); 
    if trunk: top=np.array([.05,.03,trunk]); tube(base,top,.028,.022); base=top
    for _ in range(9 if not trunk else 7): e=np.array([*g.normal(size=2)*.55,1.]); e/=np.linalg.norm(e); grow(base+(0 if trunk else g.normal(size=3)*[.06,.06,0]),e,(H-trunk)*g.uniform(.55,.95),.011,0)
    a=leafmesh(np.array(Pp),np.array(Nn),.075 if flower else .055,.030 if flower else .026,g,bpy.data.materials['l_young']); b=bpy.data.meshes.new('st'); b.from_pydata(V,[],F); b.materials.append(bpy.data.materials['b_grey']); r_=[a,b]
    if Fp: r_.append(leafmesh(np.array(Fp),g.normal(size=(len(Fp),3)),.034,.028,g,MATERIALS['yfl']))
    return r_
SHB=[shrub(40+i,(.85,1.05,.7)[i]) for i in range(3)]; TEC=[shrub(50+i,(2.3,2.7)[i],.55,.55) for i in range(2)]
for o in list(bpy_scene.objects):
    if o.type!='MESH' or not o.data: continue
    x,y=o.location[:2]
    if YS[0]<y<YS[-1] and kx(y)<x<kx(y)+17:
        if o.data.name.startswith('ball_'): bpy.data.objects.remove(o)
        elif x<kx(y)+4.3 and o.data.name.startswith(('young_','me_','viet_','bang_','dau_')): o.location.x=kx(y)+1.25; o.location.z=.2
TP=[tuple(o.location[:2]) for o in bpy_scene.objects if o.type=='MESH' and o.data and o.data.name.startswith(('young_','me_','viet_','bang_','dau_'))]; CAMS=[(71.3,278.8),(66.5,247)]
y=121.
while y<330:
    if tree_random.random()<.30: ms,k=TEC[tree_random.randrange(2)],tree_random.uniform(.85,1.15)
    else: ms,k=SHB[tree_random.randrange(3)],tree_random.uniform(.75,1.25)
    x=kx(y)+tree_random.uniform(.75,1.75); z=tree_random.uniform(0,6.28); far_=min(math.hypot(x-a,y-b) for a,b in TP)>(2.6 if len(ms)>2 else 1.3) and min(math.hypot(x-a,y-b) for a,b in CAMS)>4; far_ and [place(m,(x,y,.2),z,k) for m in ms]; y+=tree_random.uniform(1.6,6.5)
MATERIALS['sblue']=make_material('sblue',(.012,.085,.36),.4); MATERIALS['swh']=make_material('swh',(.75,.75,.73),.45)      # bien chi lan o dau nhanh cau (t09, yaw 2-14)
W=Wall((70.6,319.6),(83.0,319.0)); W.box=lambda m,u0,u1,z0,z1,o0,o1:edge_bag.add(m,[W.p(u,o,z) for z in(z0,z1) for u,o in((u0,o0),(u1,o0),(u1,o1),(u0,o1))],BOX_FACES,[(0,0)]*24)
W.box('steel',W.L-.12,W.L+.12,0,7.1,-.12,.12); W.box('steel',0,W.L,6.75,6.9,-.06,.06); W.box('steel',0,W.L,5.75,5.86,-.05,.05)
for u in(1.6,7.4,10.8):
    W.box('swh',u-.80,u+.80,5.45,7.25,.07,.10); W.box('sblue',u-.76,u+.76,5.49,7.21,.09,.112); W.box('swh',u-.07,u+.07,5.8,6.6,.10,.120); edge_bag.add('swh',[W.p(u-.26,.121,6.55),W.p(u+.26,.121,6.55),W.p(u,.121,7.0)],[(0,1,2)],[(0,0)]*3)
B_keep=bag; bag=edge_bag; bag.make('ven_'); bag=B_keep
# ---- 6. chi tiet gan may: khe bo via, la rung, goc cay, coc chong, day dien, ban cat ven bo via
nature_bag=Bag(); rn=np.random.default_rng(3); MATERIALS['joint']=make_material('joint',(.030,.027,.023),.95); MATERIALS['mulch']=make_material('mulch',(.060,.036,.022),.95); MATERIALS['stake']=make_material('stake',(.16,.125,.085),.85); MATERIALS['wire']=make_material('wire',(.012,.012,.012),.6)
def litter_material(n,c):
    z=NodeTree(n); isl=z.n('NewGeometry').outputs['Random Per Island']; z.base(z.hsv((*c,1),z.mr(isl,0,1,.475,.52),1,z.mr(isl,0,1,.5,1.35)),.75)
litter_material('lit1',(.17,.095,.030)); litter_material('lit2',(.095,.050,.022)); litter_material('lit3',(.10,.115,.030)); z=NodeTree('sand'); z.base((.15,.128,.098),.95); uv=z.n('SeparateXYZ',{0:z.n('UVMap').outputs[0]}).outputs[0]; z.alpha(z.math('MULTIPLY',z.math('MULTIPLY',z.math('SUBTRACT',1,uv),z.mr(z.noise(1.1,7),.38,.66,0,.85)),z.mr(z.noise(30,4),.35,.6,.3,1)))
def litter(pts_,z0):
    for x,y in pts_:
        a=rn.uniform(0,6.28); l=rn.uniform(.018,.048); w=l*rn.uniform(.35,.55); c,s_=math.cos(a),math.sin(a); u=rn.uniform(.002,.016,4); f=lambda i,j,h:(x+i*c-j*s_,y+i*s_+j*c,z0+h); nature_bag.add('lit%d'%rn.choice((1,1,2,2,3)),[f(-l,0,u[0]),f(0,-w,u[1]),f(l,0,u[2]),f(0,w,u[3])],[(0,1,2),(0,2,3)],[(0,0)]*6)
nj=0
for q in CITY_DATA['kerb']:
    q=np.asarray(q,float)
    if len(q)<2 or np.min(np.hypot(*(q-ND_).T))>NR: continue
    r_,_=resample(q,1.0); i_=offset_line(r_,.20); o_=offset_line(r_,-.004); g_=offset_line(r_,-.55); k=np.hypot(*(r_-ND_).T)<NR
    for i in range(len(r_)-1):
        if not k[i]: continue
        t=(r_[i+1]-r_[i]); t=t/max(1e-6,np.linalg.norm(t))*.005; nature_bag.add('joint',[(*(o_[i]-t),.006),(*(o_[i]+t),.006),(*(o_[i]+t),.1715),(*(o_[i]-t),.1715),(*(i_[i]+t),.1715),(*(i_[i]-t),.1715)],[(0,1,2,3),(3,2,4,5)],[(0,0)]*8); nj+=1
    n=len(r_); V=[(*p,.0075) for p in r_]+[(*p,.0075) for p in g_]; F=[(j,n+j,n+j+1,j+1) for j in range(n-1) if k[j]]; nature_bag.add('gutter',[(x,y,.005) for x,y,_ in V],F,[(0,0)]*4*len(F)); nature_bag.add('sand',V,F,[((0 if a<n else 1),0) for f in F for a in f])
    for i in range(n-1):
        if k[i]: m=rn.poisson(1.8*(1+2*math.sin(r_[i][0]*.21+r_[i][1]*.13)**4)); litter([r_[i]+(r_[i+1]-r_[i])*rn.random()+(g_[i]-r_[i])*rn.beta(1,2.6) for _ in range(m)],.010)
TK=('dau_','me_','viet_','bang_','si_','young_'); nt=0
for o in list(bpy_scene.objects):
    if o.type!='MESH' or not o.data.name.startswith(TK): continue
    x,y=o.location[:2]
    if math.hypot(x-ND_[0],y-ND_[1])>NR: continue
    yg=o.data.name.startswith('young_'); R_=.42 if yg else .75; nt+=1; nature_bag.add('mulch',[(x+R_*(1+.12*math.sin(3*a+x))*math.cos(a),y+R_*(1+.12*math.sin(3*a+x))*math.sin(a),.212) for a in np.arange(18)*math.tau/18],[tuple(range(18))],[(0,0)]*18)
    litter([(x+r*math.cos(a),y+r*math.sin(a)) for r,a in zip(rn.exponential(1.6,60 if yg else 150)+.2,rn.uniform(0,6.28,150)) if r<5],.222)
    if yg:
        for a in np.arange(3)*math.tau/3+x: p,q=np.array([x+.62*math.cos(a),y+.62*math.sin(a),.15]),np.array([x+.05*math.cos(a),y+.05*math.sin(a),1.75]); nature_bag.add('stake',[tuple(e+np.array([.022*math.cos(b),.022*math.sin(b),0])) for e in(p,q) for b in np.arange(6)*math.tau/6],[(j,(j+1)%6,6+(j+1)%6,6+j) for j in range(6)],[(0,0)]*24)
B_keep=bag; bag=nature_bag; bag.make('nat_'); bag=B_keep
print('nat: khe',nj,'cay',nt,flush=True)
