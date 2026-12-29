"""Thanh pho quanh cong truong (ban kinh ~1 km): mat dat, duong, song, cau Ba Son, day nha Ton Duc Thang, nha nen. exec() trong me_linh_square.py.
Du lieu: data/melinh/city.json (tools/city_prep.py). Can cu hinh dang: pano Mapillary t05-t19, b00-b05 (data/melinh/corr_sel.json) + Commons (data/melinh/bason)."""
from mathutils.geometry import tessellate_polygon
CITY_DATA=json.load(open(DATA+('/city_nat.json' if core.argv('nat','0')=='1' else '/city.json'))); TEX2=os.path.join(EP,'..','assets','tex2k')
class NodeTree:
    """Viet node gon."""
    def __init__(z,name,blend=False): z.m=bpy.data.materials.new(name); z.m.use_nodes=True; z.N,z.L=z.m.node_tree.nodes,z.m.node_tree.links; z.b=z.N['Principled BSDF']; z.out=next(n for n in z.N if n.type=='OUTPUT_MATERIAL'); MATERIALS[name]=z.m
    def n(z,t,ins=None,**k):
        q=z.N.new('ShaderNode'+t); [setattr(q,a,v) for a,v in k.items()]
        for i,v in (ins or {}).items():
            if hasattr(v,'links') and hasattr(v,'node'): z.L.new(v,q.inputs[i])
            else: q.inputs[i].default_value=v
        return q
    def math(z,op,a,b=0): return z.n('Math',{0:a,1:b},operation=op).outputs[0]
    def mr(z,v,a,b,c,d): return z.n('MapRange',{0:v,1:a,2:b,3:c,4:d}).outputs[0]
    def mul(z,a,b,f=1.): return z.n('Mix',{0:f,6:a,7:b},data_type='RGBA',blend_type='MULTIPLY').outputs[2]
    def mix(z,f,a,b): return z.n('Mix',{0:f,6:a,7:b},data_type='RGBA').outputs[2]
    def pos(z): return z.n('NewGeometry').outputs['Position']
    def noise(z,sc,det=5,v=None): return z.n('TexNoise',{'Vector':v or z.pos(),'Scale':sc,'Detail':det}).outputs[0]
    def tex(z,name,suf,sc,rot=0):
        mp=z.n('Mapping',{0:z.pos()}); mp.inputs['Scale'].default_value=(sc,)*3; mp.inputs['Rotation'].default_value[2]=rot; t=z.n('TexImage',{0:mp.outputs[0]}); t.image=bpy.data.images.load(f'{TEX2}/{name}_{suf}.jpg',check_existing=True); t.image.colorspace_settings.name='sRGB' if suf=='diff' else 'Non-Color'; return t.outputs[0]
    def base(z,c=None,r=None,h=None,dist=.01,st=.5):
        if c is not None: z.L.new(c,z.b.inputs['Base Color']) if hasattr(c,'node') else setattr(z.b.inputs['Base Color'],'default_value',(*c,1))
        if r is not None: z.L.new(r,z.b.inputs['Roughness']) if hasattr(r,'node') else setattr(z.b.inputs['Roughness'],'default_value',r)
        if h is not None: z.L.new(z.n('Bump',{'Height':h,'Strength':st,'Distance':dist}).outputs[0],z.b.inputs['Normal'])
    def alpha(z,a): z.L.new(a,z.b.inputs['Alpha'])
    def gray(z,c,k): return z.n('Vector' 'Math',{0:c,1:(k,k,k)},operation='MULTIPLY').outputs[0]
def asphalt_material(name,k=1.):
    """Nhua duong: 2 lop anh 2K xoay lech nhau tron theo nhieu (khong thay lap), vet o dau/bui lon, vet nut nho."""
    z=NodeTree(name); f=z.mr(z.noise(.09,4),.44,.56,0,1); a=z.tex('asphalt_02','diff',.36); b=z.tex('clean_asphalt','diff',.29,.9); c=z.mix(f,a,b); hv=z.n('RGBToBW',{0:c}).outputs[0]
    v=z.mr(hv,.13,.50,.016,.100); v=z.math('MULTIPLY',v,z.mr(z.noise(.045,3),.35,.65,.80,1.22)); v=z.math('MULTIPLY',v,z.mr(z.noise(.7,6),.3,.7,.86,1.12)); v=z.math('MULTIPLY',v,k)
    w=z.n('VectorMath',{0:z.pos(),1:z.n('VectorMath',{0:z.n('TexNoise',{'Vector':z.pos(),'Scale':.8,'Detail':6}).outputs[1],3:1.1},operation='SCALE').outputs[0]},operation='ADD').outputs[0]
    cr=z.n('TexVoronoi',{'Vector':w,'Scale':.16},feature='DISTANCE_TO_EDGE').outputs[0]; cm=z.math('MULTIPLY',z.math('LESS_THAN',cr,.0009),z.math('GREATER_THAN',z.noise(.06,2),.53)); v=z.math('MULTIPLY',v,z.math('SUBTRACT',1,z.math('MULTIPLY',cm,.30)))
    col=z.n('CombineColor',{0:v,1:v,2:z.math('MULTIPLY',v,1.03)}).outputs[0]; 
    if name=='asphalt2':      # ngoai o du lieu +-1079 m: nen do thi/cay xanh lan mau, khong phai nhua duong
        q=z.n('SeparateXYZ',{0:z.pos()}).outputs; m_=z.math('MAXIMUM',z.math('ABSOLUTE',q[0]),z.math('ABSOLUTE',q[1])); col=z.mix(z.mr(m_,1070,1110,0,1),col,z.mix(z.mr(z.noise(.012,8),.42,.58,0,1),(.035,.050,.022,1),(.15,.14,.125,1)))
    r1=z.mix(f,z.tex('asphalt_02','rough',.36),z.tex('clean_asphalt','rough',.29,.9)); z.base(col,z.mr(z.n('RGBToBW',{0:r1}).outputs[0],0,1,.52,1.0),z.math('ADD',hv,z.math('MULTIPLY',z.noise(95,2),.5)),.006,.75); return z.m
asphalt_material('asphalt2'); asphalt_material('deckroad',.86)
def wheel_wear_material():      # vet dau giua lan + vet banh xe: u = ngang lan 0..1
    z=NodeTree('wear'); u=z.n('SeparateXYZ',{0:z.n('UVMap').outputs[0]}).outputs[0]
    g=lambda c,s: z.math('EXPONENT',z.math('MULTIPLY',z.math('POWER',z.math('SUBTRACT',u,c),2),-1/(s*s)))
    a=z.math('ADD',z.math('MULTIPLY',g(.5,.13),.42),z.math('MULTIPLY',z.math('ADD',g(.22,.09),g(.78,.09)),.20)); z.base((.018,.018,.019),.5); z.alpha(z.math('MULTIPLY',a,z.mr(z.noise(.35,5),.3,.7,.25,1.15)))
wheel_wear_material()
def road_paint(name,c):      # son vach: mon, nut
    z=NodeTree(name); h=z.noise(70,8); f=z.math('MULTIPLY',z.mr(h,.34,.50,.45,1),z.mr(z.noise(.5,4),.30,.52,.62,.96)); z.base(z.gray(z.mix(z.noise(2.5,5),(*c,1),(*[x*.72 for x in c],1)),1),.62); z.alpha(f)
road_paint('pw',(.60,.60,.57)); road_paint('py',(.55,.34,.045))
def paver(name,tex,sc,k,tint=(1,1,1)):
    z=NodeTree(name); c=z.tex(tex,'diff',sc); hv=z.n('RGBToBW',{0:c}).outputs[0]; c=z.mul(c,(*[t*k for t in tint],1)); st=z.math('MULTIPLY',z.mr(z.noise(.18,6),.3,.7,.68,1.10),z.mr(z.noise(1.3,5),.3,.7,.88,1.08)); c=z.mul(c,z.n('CombineColor',{0:st,1:st,2:st}).outputs[0]); z.base(c,z.mr(z.n('RGBToBW',{0:z.tex(tex,'rough',sc)}).outputs[0],0,1,.35,1),hv,.008,.6)
paver('walk2','square_concrete_pavers',.42,.62,(1.0,.97,.93)); paver('yard2','concrete_floor_worn_001',.25,.60,(1,.98,.94)); paver('gran','granite_tile_03',.55,.42); 
def concrete(name,sc,c):      # be tong: chi lay sang/toi cua anh, mau rieng + vet nuoc doc
    z=NodeTree(name); hv=z.n('RGBToBW',{0:z.tex('concrete_wall_008','diff',sc)}).outputs[0]; st=z.n('TexNoise',{'Vector':z.n('VectorMath',{0:z.pos(),1:(1.3,1.3,.07)},operation='MULTIPLY').outputs[0],'Scale':1,'Detail':6}).outputs[0]
    v=z.math('MULTIPLY',z.math('MULTIPLY',z.mr(hv,.12,.42,.80,1.10),z.mr(z.noise(.10,6),.3,.7,.84,1.08)),z.mr(st,.35,.65,.86,1.05)); z.base(z.mul((*c,1),z.n('CombineColor',{0:v,1:v,2:v}).outputs[0]),.82,hv,.006,.5)
concrete('gutter',.30,(.25,.24,.22)); concrete('roofg',.10,(.17,.165,.155)); concrete('conc',.22,(.25,.24,.22)); concrete('concw',.16,(.30,.29,.27)); MATERIALS['kerb']=MATERIALS['conc']; MATERIALS['vsl']=tiles('vsl',(.40,.375,.335),(.43,.40,.36),1.4,1.33,.014,.5,'uv',.25,(.25,.23,.20)); paver('soil','aerial_grass_rock',.12,.55,(.62,.86,.40)); paver('far','aerial_grass_rock',.02,.42,(.9,1.0,.8))
MATERIALS['cable']=make_material('cable',(.72,.72,.70),.35,.0); MATERIALS['steel']=make_material('steel',(.115,.130,.142),.45,.5); MATERIALS['redst']=make_material('redst',(.30,.025,.020),.5,.2); MATERIALS['wood']=make_material('wood',(.10,.06,.035),.7)
def river_material():
    z=NodeTree('river'); p=z.pos(); mp=z.n('Mapping',{0:p}); fc=mp.inputs['Location'].driver_add('default_value'); [setattr(c.driver,'expression',e) for c,e in zip(fc,('frame*.006','frame*.018','frame*.012'))]; mp.inputs['Scale'].default_value=(1,.55,1); h=None
    for sc,w in((.10,.9),(.55,.42),(2.6,.13),(9,.035)): q=z.math('MULTIPLY',z.noise(sc,3,mp.outputs[0]),w); h=q if h is None else z.math('ADD',h,q)
    z.base(z.mix(z.mr(z.noise(.012,4),.35,.65,0,1),(.062,.054,.032,1),(.085,.076,.047,1)),.09,h,.55,1.0); z.b.inputs['IOR'].default_value=1.33
river_material()
# ================= mat phang tu da giac co lo
def ground_sheet(m,ps,z):
    for p in ps:
        rs=[r for r in p if len(r)>2]
        if not rs: continue
        V=[(x,y,z) for r in rs for x,y in r]; T=tessellate_polygon([[Vector((x,y,0)) for x,y in r] for r in rs]); F=[]
        for a,b,c in T:
            A,B_,C_=V[a],V[b],V[c]; k=(B_[0]-A[0])*(C_[1]-A[1])-(B_[1]-A[1])*(C_[0]-A[0])
            if abs(k)>1e-9: F.append((a,b,c) if k>0 else (a,c,b))
        bag.add(m,V,F)
def offset_line(q,o):      # doi song song polyline (trai duong = ben trai)
    q=np.asarray(q,float); t=np.gradient(q,axis=0) if len(q)>1 else q; t[0]=q[1]-q[0]; t[-1]=q[-1]-q[-2]; t/=np.maximum(1e-9,np.linalg.norm(t,axis=1))[:,None]
    for i in range(1,len(q)-1):
        a,b=q[i]-q[i-1],q[i+1]-q[i]; a/=max(1e-9,np.linalg.norm(a)); b/=max(1e-9,np.linalg.norm(b)); m=a+b; m/=max(.3,np.linalg.norm(m)); t[i]=m/max(.5,float(m@a))
    return q+np.c_[-t[:,1],t[:,0]]*o
def ribbon(m,q,o0,o1,z0,z1=None,uv=False,zf=None):
    z1=z0 if z1 is None else z1; a,b=offset_line(q,o0),offset_line(q,o1); n=len(q); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.asarray(q,float),axis=0),axis=1))]; h=(lambda i:zf[i]) if zf is not None else (lambda i:0); V=[(*a[i],z0+h(i)) for i in range(n)]+[(*b[i],z1+h(i)) for i in range(n)]
    F=[(i,i+1,n+i+1,n+i) for i in range(n-1)] if o1>o0 or (o1==o0 and z1<z0) else [(i+1,i,n+i,n+i+1) for i in range(n-1)]
    U=[]
    for f in F: U+=[((0 if k<n else 1),d[k%n]) for k in f]
    bag.add(m,V,F,U)
def resample(q,st):
    q=np.asarray(q,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; n=max(1,int(math.ceil(d[-1]/st))); t=np.linspace(0,d[-1],n+1); return np.c_[np.interp(t,d,q[:,0]),np.interp(t,d,q[:,1])],t
ground_sheet('asphalt2',CITY_DATA['far'],0); W_=[[(-4000,-4000),(4000,-4000),(4000,4000),(-4000,4000)]]; ground_sheet('river',[W_],-1.8)
FARB=[[[(-4000,-4000),(4000,-4000),(4000,4000),(-4000,4000)],[(-1079,-1079),(-1079,1079),(1079,1079),(1079,-1079)]]]
import copy
ground_sheet('walk2',CITY_DATA['walk'],.15); ground_sheet('yard2',CITY_DATA['yard'],.15); ground_sheet('soil',CITY_DATA['grass'],.20)
for c in CITY_DATA['kerb']:
    q=np.asarray(c,float)
    if len(q)<2: continue
    ribbon('gran',q,0,0,0,.17) if False else None
    n=len(q); i_=offset_line(q,.20); V=[(*p,0) for p in q]+[(*p,.17) for p in q]+[(*p,.17) for p in i_]+[(*p,.10) for p in i_]; F=[]
    for k in range(n-1): F+=[(k,k+1,n+k+1,n+k),(n+k,n+k+1,2*n+k+1,2*n+k),(2*n+k,2*n+k+1,3*n+k+1,3*n+k)]
    bag.add('gran',V,F); g=offset_line(q,-.45); bag.add('gutter',[(*p,.004) for p in g]+[(*p,.004) for p in q],[(k,k+1,n+k+1,n+k) for k in range(n-1)]) if max(abs(q).max(0))<520 else None      # ranh be tong sat via
for q in CITY_DATA['mid']: r_,_=resample(q,6); ribbon('wear',r_,-1.35,1.35,.004,uv=True)
for f0,f1 in((0,.27),(.27,.5),(.5,.74),(.74,1)): ribbon('wear',[(float(west_kerb(y)+(east_kerb(y)-west_kerb(y))*(f0+f1)/2),float(y)) for y in np.arange(-108,109,6)],-1.4,1.4,.004,uv=True)
def dashes(m,q,w,on,off,z=.010):
    r_,t=resample(q,.5); k=0; per=max(1,int((on+off)/.5)); o=max(1,int(on/.5))
    for i in range(0,len(r_)-o,per): ribbon(m,r_[i:i+o+1],-w/2,w/2,z)
for q in CITY_DATA['lane']: dashes('pw',q,.15,2.0,4.0)
for q in CITY_DATA['cent']: r_,_=resample(q,4); ribbon('py',r_,.09,.21,.010); ribbon('py',r_,-.21,-.09,.010)
NATURAL=core.argv('nat','0')=='1'      # anh 360 do: Ton Duc Thang phia nam cau khong co vach mep, sat via la dai be tong sang
for q in CITY_DATA['edge']:
    if NATURAL and 5<np.mean([p[0] for p in q])<95 and 100<np.mean([p[1] for p in q])<330: continue
    r_,_=resample(q,4); ribbon('pw',r_,-.075,.075,.010)
for a,b in CITY_DATA['zebra']:
    a,b=np.array(a),np.array(b); L=np.linalg.norm(b-a); t=(b-a)/L; n=np.array([-t[1],t[0]])
    for k in range(int(L/1.0)): p=a+t*(.35+k*1.0); bag.add('pw',[(*(p+n*sx*1.6+t*sy*.225),.011) for sx,sy in((-1,-1),(-1,1),(1,1),(1,-1))][::-1],[(0,1,2,3)])
rp=random.Random(8)
for q in CITY_DATA['mid']:      # mieng va + nap cong
    if max(abs(v) for p in q for v in p)>600: continue
    r_,t=resample(q,3)
    for i in range(2,len(r_)-3):
        if rp.random()<.035: a=rp.uniform(-1.2,.2); ribbon('deckroad' if rp.random()<.5 else 'patch',r_[i:i+rp.choice((2,2,3))],a,a+rp.uniform(.8,1.6),.0055)
        elif rp.random()<.028: c=r_[i]; bag.add('cover',[(c[0]+.36*math.cos(k*math.pi/10),c[1]+.36*math.sin(k*math.pi/10),.012) for k in range(20)],[tuple(range(20))])
asphalt_material('patch',.68); z_=NodeTree('cover'); z_.base((.085,.075,.065),.55,z_.n('TexBrick',{'Vector':z_.pos(),'Scale':9}).outputs[1],.004,.8)
# ----------------- bo ke + lan can doc song
ND=[]
for q in CITY_DATA['shore']:
    q=np.asarray(q); n=len(q)
    for a,b in zip(q,q[1:]):
        if max(abs(a).max(),abs(b).max())>1078: continue
        W=Wall(tuple(a),tuple(b)); m=(a+b)/2; d1=m[0]<330-.0*m[1] and m[1]<1000 and m[1]>-560
        bag.add('conc',[(*a,-3),(*b,-3),(*b,.42 if d1 else .15),(*a,.42 if d1 else .15)],[(0,1,2,3),(3,2,1,0)])
        if d1:
            W.box('conc',0,W.L,.0,.42,-.22,.22)
            if W.L>1.2:
                n_=max(1,round(W.L/2.4)); W.box('steel',0,W.L,1.38,1.45,-.035,.035); W.box('steel',0,W.L,.52,.56,-.02,.02); [W.box('steel',W.L*i/n_-.045,W.L*i/n_+.045,.42,1.5,-.045,.045) for i in range(n_)]; k=int(W.L/.14)
                for i in range(k): u=W.L*(i+.5)/k; bag.add('steel',[W.p(u-.009,-.009,.56),W.p(u+.009,-.009,.56),W.p(u+.009,.009,.56),W.p(u-.009,.009,.56),W.p(u-.009,-.009,1.38),W.p(u+.009,-.009,1.38),W.p(u+.009,.009,1.38),W.p(u-.009,.009,1.38)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
for p in CITY_DATA['piers']: prism('conc',p if signed_area(p)>0 else p[::-1],-2.4,-.4,'yard2')
# ================= cau Ba Son
def smooth_curve(q,st):      # duong cong tron qua cac diem
    r_,t=resample(q,st); 
    for _ in range(6): r_[1:-1]=.25*r_[:-2]+.5*r_[1:-1]+.25*r_[2:]
    return r_,np.r_[0,np.cumsum(np.linalg.norm(np.diff(r_,axis=0),axis=1))]
def bridge_deck(q,st,prof,hw,sec='box',walk=0,rail_=(1,1),med=True,lanes=3,skip=None):
    r_,d=smooth_curve(q,st); zf=prof(d); n=len(r_); f=lambda m,o0,z0,o1,z1:ribbon(m,r_,o0,o1,z0,z1,zf=zf)
    e=hw+(walk+.35 if walk else .3); mm='concw'
    f('deckroad',-hw,.0,hw,.0); S=[(e,.95 if not walk else .32),(e+.28,.95 if not walk else .32),(e+.34,-.30),(e*.62 if sec=='box' else e*.80,-1.55 if sec=='box' else -.95),(hw*.50,-2.15 if sec=='box' else -1.25)]
    for sg in(1,-1):
        for (a,za),(b,zb) in zip(S,S[1:]): f(mm,sg*a,za,sg*b,zb) if sg<0 else f(mm,sg*b,zb,sg*a,za); 
    c=[(*p,h) for p,h in zip(offset_line(r_,-hw*.5),zf+S[-1][1])]+[(*p,h) for p,h in zip(offset_line(r_,hw*.5),zf+S[-1][1])]; bag.add(mm,c,[(i+1,i,n+i,n+i+1) for i in range(n-1)])
    for sg in(1,-1):
        if walk:      # via di bo + gac be tong
            a,b=hw+.30,e; f('yard2',*((a,.30,b,.30) if sg>0 else (-b,.30,-a,.30))); J=[(hw-.02,0),(hw+.01,.29),(hw+.04,.31),(hw+.32,.31),(hw+.33,.295)]      # bo via thap nhu anh b06 (truoc day dung nham gac be tong)
            for (o0,z0),(o1,z1) in zip(J,J[1:]): f(mm,sg*o0,z0,sg*o1,z1) if sg<0 else f(mm,sg*o1,z1,sg*o0,z0)
        else: f(mm,sg*(hw-.02) if sg<0 else sg*e,.0 if sg<0 else .95,sg*e if sg<0 else sg*(hw-.02),.95 if sg<0 else .0)
        ro=e+.12; z0=.32 if walk else .95; top=z0+(1.15 if walk else .55)
        o=offset_line(r_,sg*ro)
        for i in range(n-1):
            if skip and skip(sg,(d[i]+d[i+1])/2): continue
            for zz,w_ in(((top,.055),(z0+.16,.024)) if walk else ((top,.05),(top-.28,.025),(z0+.12,.025))): A,B_=o[i],o[i+1]; t=(B_-A)/max(1e-6,np.linalg.norm(B_-A)); nn=np.array([-t[1],t[0]])*w_; za,zb=zf[i]+zz,zf[i+1]+zz; bag.add('steel',[(*(A-nn),za-w_),(*(A+nn),za-w_),(*(A+nn),za+w_),(*(A-nn),za+w_),(*(B_-nn),zb-w_),(*(B_+nn),zb-w_),(*(B_+nn),zb+w_),(*(B_-nn),zb+w_)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
            L=np.linalg.norm(o[i+1]-o[i]); k=max(1,int(L/(3.0 if walk else 2.0))); kk=max(1,int(L/.165)) if walk else 0
            for j in range(k): p=o[i]+(o[i+1]-o[i])*j/k; h=zf[i]+(zf[i+1]-zf[i])*j/k; bag.add('steel',[(p[0]+dx,p[1]+dy,h+zz) for zz in(z0,top) for dx,dy in((-.05,-.05),(.05,-.05),(.05,.05),(-.05,.05))],BOX_FACES,[(0,0)]*24)
            _t=(o[i+1]-o[i])/max(1e-6,L); _n=np.array([-_t[1],_t[0]])*.045      # nan dep dung ngang (anh b06)
            for j in range(kk): p=o[i]+(o[i+1]-o[i])*(j+.5)/kk; h=zf[i]+(zf[i+1]-zf[i])*j/kk; bag.add('steel',[(p[0]+dx,p[1]+dy,h+zz) for zz in(z0+.1,top-.03) for dx,dy in((-_t[0]*.007-_n[0],-_t[1]*.007-_n[1]),(_t[0]*.007-_n[0],_t[1]*.007-_n[1]),(_t[0]*.007+_n[0],_t[1]*.007+_n[1]),(-_t[0]*.007+_n[0],-_t[1]*.007+_n[1]))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    for i,fl in((0,1),(n-1,-1)):      # bit dau gac be tong
        for sg in(1,-1):
            if walk: continue
            c=[(*offset_line(r_,sg*o)[i],zf[i]+h) for o,h in((hw-.02,0),(e,.95),(e+.28,.95),(e+.34,-.3))]; bag.add(mm,c,[(0,1,2,3),(3,2,1,0)])
    if med:      # dai phan cach be tong giua
        J=[(.30,0),(.20,.30),(.12,.90)]
        for sg in(1,-1):
            for (o0,z0),(o1,z1) in zip(J,J[1:]): f(mm,sg*o0,z0,sg*o1,z1) if sg<0 else f(mm,sg*o1,z1,sg*o0,z0)
        f(mm,-.12,.9,.12,.9)
    fine,_=r_,d
    for sg in((1,-1) if med else (0,)):
        c=sg*hw/2 if med else 0; w=hw/lanes if med else 2*hw/lanes
        for k in range(1,lanes): 
            o=sg*(.5+(hw-.9)/lanes*k) if med else -hw+.35+(2*hw-.7)/lanes*k; oo=offset_line(r_,o); L=d
            for s0 in np.arange(3,d[-1]-3,6.5):
                P_=[(np.interp(s_,d,oo[:,0]),np.interp(s_,d,oo[:,1]),np.interp(s_,d,zf)+.012) for s_ in(s0,s0+2.2)]; A,B_=np.array(P_[0][:2]),np.array(P_[1][:2]); t=(B_-A)/max(1e-6,np.linalg.norm(B_-A)); nn=np.array([-t[1],t[0]])*.075; bag.add('pw',[(*(A-nn),P_[0][2]),(*(B_-nn),P_[1][2]),(*(B_+nn),P_[1][2]),(*(A+nn),P_[0][2])][::-1],[(3,2,1,0)])
        for o in((sg*.55,sg*(hw-.40)) if med else (-hw+.35,hw-.35)): f('pw',o-.08,.012,o+.08,.012)
    return r_,d,zf
def bridge_column(x,y,ztop,rx,ry,ang,m='concw'):      # tru loe dau, tiet dien bau duc
    c,s_=math.cos(ang),math.sin(ang); n=20; V=[]; Z=[(0,1.0),(max(.5,ztop-3.4),1.0),(ztop-2.2,1.06),(ztop-1.2,1.22),(ztop-.5,1.50),(ztop,1.78)]
    for h,k in Z:
        for i in range(n): a=math.tau*i/n; u=math.copysign(abs(math.cos(a))**.7,math.cos(a))*rx*(k if True else 1); v=math.copysign(abs(math.sin(a))**.7,math.sin(a))*ry*(1+(k-1)*.35); V.append((x+u*c-v*s_,y+u*s_+v*c,h))
    bag.add(m,V,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(Z)-1) for i in range(n)])
def along(r_,d,s0): p=np.array([np.interp(s0,d,r_[:,0]),np.interp(s0,d,r_[:,1])]); q=np.array([np.interp(s0+1,d,r_[:,0]),np.interp(s0+1,d,r_[:,1])]); p0=np.array([np.interp(s0-1,d,r_[:,0]),np.interp(s0-1,d,r_[:,1])]); t=(q-p0)/max(1e-6,np.linalg.norm(q-p0)); return p,t,np.array([-t[1],t[0]])
def street_lamp(p,t,z0,h=9,dbl=True,m='steel'):      # den tay cong doi (anh b01, b02)
    n=10; 
    for sg in((1,-1) if dbl else (1,)):
        P_=[(0,0,0),(0,0,h*.55),(0,0,h*.80),(.12,0,h*.90),(.55,0,h*.97),(1.3,0,h*1.0),(2.3,0,h*1.015)]; R_=[.10,.075,.06,.05,.045,.04,.035]; V=[]
        for (u,_,z),r in zip(P_,R_): V+=[(p[0]+t[0]*sg*u+math.cos(i*math.tau/8)*r,p[1]+t[1]*sg*u+math.sin(i*math.tau/8)*r,z0+z+(0 if u<.1 else math.sin(i*math.tau/8)*r)) for i in range(8)]
        bag.add(m,V,[(j*8+i,j*8+(i+1)%8,j*8+8+(i+1)%8,j*8+8+i) for j in range(6) for i in range(8)]); c=np.array(p)+np.array(t)*sg*2.55; nn=np.array([-t[1],t[0]]); bag.add('lamp',[(*(c+np.array(t)*a*.38+nn*b*.13),z0+h*1.015+zz) for zz in(-.05,.05) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],BOX_FACES,[(0,0)]*24)
CL=[(-191,898),(-175.5,881.5),(94.5,629),(111.5,615),(128,601.5),(145,589.5),(165,577),(185.5,564.5),(206,552.5),(501,390.5),(648,309),(668,298)]
def ba_son_bridge():
    S1=[(0,.25),(24,.8),(70,3.6),(115,6.0),(180,6.9),(395,7.6),(450,8.6),(528,11.2),(620,12.9),(735,13.3),(800,12.2),(866,9.6),(930,5.8),(1000,1.6),(1055,.15)]; xs,zs=zip(*S1)
    def prof(d): z=np.interp(d,xs,zs); k=np.ones(5)/5; e=np.pad(z,4,mode='edge'); return np.convolve(np.convolve(e,k,'same'),k,'same')[4:-4]
    r0,d0=smooth_curve(CL,3.0); i1=int(np.searchsorted(d0,528))
    A_=r0[:i1+1]; M_=r0[i1:]; z0=prof(d0)
    r1,d1,z1=bridge_deck(A_,3.0,lambda d:prof(d),10.6,'box',0); off=d0[i1]
    ra,da,za=bridge_deck(M_,3.0,lambda d:prof(d+off),10.9,'box',2.1,skip=None)
    # mui bo tron hai ben nhip chinh (anh c117574726)
    for sg in(1,-1):
        c=offset_line(ra,sg*(10.9+2.45+.45)); n=len(ra); R_=[]
        for k in range(9): a=-math.pi/2+math.pi*k/8; o=offset_line(ra,sg*(13.3+1.05*math.cos(a))); R_.append([(*o[i],za[i]-.45+.72*math.sin(a)) for i in range(n)])
        V=[v for r in R_ for v in r]; F=[(k*n+i,k*n+i+1,k*n+n+i+1,k*n+n+i) for k in range(8) for i in range(n-1)]; bag.add('concw',V,F if sg<0 else [f[::-1] for f in F])
    # thap: hai chan nghieng cong ve phia Thu Thiem, chum dinh
    s_t=float(np.interp(0,[0],[0]))+ (np.linalg.norm(np.array([385,456])-np.array([206,552.5]))+528-off); P0,T0,N0=along(ra,da,s_t); zb=-1.8; zd=float(np.interp(s_t,da,za)); H=113.
    HZ=np.array([0,15,33,51,74,90,97,106,113.]); LEAN=np.array([0,0,1.8,5.0,10.8,16.2,18.9,23.2,27.2]); OUT=np.array([20.6,19.2,16.6,14.0,10.7,8.3,7.1,5.3,3.6]); TH=np.array([5.0,4.7,4.2,3.8,3.3,3.0,2.9,2.8,2.7]); DP=np.array([8.2,7.9,7.0,6.2,5.3,4.8,4.6,4.4,4.2])
    f=lambda h,A: float(np.interp(h,HZ,A))
    hs=np.linspace(0,110.4,56); lean=np.convolve(np.pad([f(h,LEAN) for h in hs],3,mode='reflect',reflect_type='odd'),np.ones(7)/7,'valid')
    def ringpts(cx,cz,lx,th,dp,sg,ax=(1,0)):      # tiet dien chu nhat vat goc
        ch=.55; return [(a,b) for a,b in((-th/2+ch,-dp/2),(th/2-ch,-dp/2),(th/2,-dp/2+ch),(th/2,dp/2-ch),(th/2-ch,dp/2),(-th/2+ch,dp/2),(-th/2,dp/2-ch),(-th/2,-dp/2+ch))]
    LEG={}
    for sg in(1,-1):
        V=[];cen=[]
        for h,l in zip(hs,lean):
            th,dp=f(h,TH),f(h,DP); c=f(h,OUT)-th/2; cen.append((c,l,zb+h))
            for a,b in ringpts(0,0,0,th,dp,sg): p=P0+N0*sg*(c+a)+T0*(l+b); V.append((*p,zb+h))
        LEG[sg]=np.array(cen); n=len(hs); F=[(j*8+i,j*8+(i+1)%8,j*8+8+(i+1)%8,j*8+8+i) for j in range(n-1) for i in range(8)]; bag.add('concw',V,F if sg<0 else [q[::-1] for q in F])
    # vom dinh noi hai chan
    V=[]; c0=f(110.4,OUT)-f(110.4,TH)/2; l0=lean[-1]; n=14
    for j in range(n+1):
        a=math.pi*j/n
        for t_,b in ringpts(0,0,0,2.7,4.2,1): r=c0+t_; p=P0+N0*r*math.cos(a)+T0*(l0+b+1.0*math.sin(a)); V.append((*p,zb+110.4+max(0,c0*.95+t_)*math.sin(a)))
    bag.add('concw',V,[(j*8+i,j*8+(i+1)%8,j*8+8+(i+1)%8,j*8+8+i) for j in range(n) for i in range(8)]); 
    for sg in(1,-1):      # be tru + cap
        p=P0+N0*sg*18; a=math.atan2(T0[1],T0[0]); q=[tuple(p+T0*x+N0*y) for x,y in((-8,-5.5),(8,-5.5),(10,0),(8,5.5),(-8,5.5),(-10,0))]; prism('conc',q if signed_area(q)>0 else q[::-1],-5,.2,'conc')
        L_=LEG[sg]
        for side,num_,s0,ds in((-1,14,21,12.9),(1,14,17,7.9)):
            for i in range(num_):
                hh=22+(i/13)*82; c=np.interp(hh,L_[:,2]-zb,L_[:,0]); l=np.interp(hh,L_[:,2]-zb,L_[:,1]); th,dp=f(hh,TH),f(hh,DP); A=P0+N0*sg*(c+.2)+T0*(l+side*dp/2); A=np.array([*A,zb+hh]); s_=s_t+side*(s0+ds*i); p,t,nn=along(ra,da,s_); zz=float(np.interp(s_,da,za)); E_=np.array([*(p+nn*sg*13.6),zz+.75])
                dv=E_-A; Lc=np.linalg.norm(dv); dv/=Lc; u=np.cross(dv,[0,0,1]); u/=np.linalg.norm(u); w=np.cross(dv,u); m=10; V=[]
                for k in range(m+1): x=k/m; c_=A+(E_-A)*x-np.array([0,0,1])*Lc*Lc/9000*4*x*(1-x)*.35; r=.105 if .012<x<.985 else .17; V+=[tuple(c_+u*r*math.cos(j*math.tau/8)+w*r*math.sin(j*math.tau/8)) for j in range(8)]
                bag.add('cable',V,[(k*8+j,k*8+(j+1)%8,k*8+8+(j+1)%8,k*8+8+j) for k in range(m) for j in range(8)])
                t3=np.array([*t,0])*side; q=[E_-t3*1.6-[0,0,.75],E_+t3*1.9-[0,0,.75],E_+t3*1.1+[0,0,.02],E_-t3*.55+[0,0,.55]]; n3=np.array([*nn,0])*.16; bag.add('cable',[tuple(x_-n3) for x_ in q]+[tuple(x_+n3) for x_ in q],BOX_FACES,[(0,0)]*24)      # tai neo hinh vay
    for s_ in np.arange(22,off-14,33):      # tru cap cau dan
        p,t,n_=along(r1,d1,s_); zt=float(np.interp(s_,d1,z1))-2.12
        if zt<1.6: continue
        a=math.atan2(n_[1],n_[0]); near=s_>395
        for sg in((1,-1)): bridge_column(*(p+n_*sg*4.6),zt,1.25,1.05,a)
    for s_ in(2,s_t+126,s_t+158,s_t+190,s_t+222):
        p,t,n_=along(ra,da,s_); zt=float(np.interp(s_,da,za))-2.12; [bridge_column(*(p+n_*sg*6),max(zt,1),1.7,1.3,math.atan2(n_[1],n_[0])) for sg in(1,-1) if zt>1.5]
    for a_,b_,z_,r in((r1,d1,z1,np.arange(30,off,34)),(ra,da,za,np.arange(8,da[-1]-40,34))):
        for s_ in r: p,t,n_=along(a_,b_,s_); street_lamp(p,n_,float(np.interp(s_,b_,z_))+.85,9.5)
    # nhanh N1 (len cau tu phia nam), N2 (xuong phia bac)
    for q,Z in(([(73,305),(78,323),(134,523),(137,530),(140.5,536),(145,542),(150,546),(156,549.5),(163,551.5),(171,552),(180,551)],[(0,.015),(20,.5),(60,2.0),(140,5.2),(200,7.6),(265,9.7),(300,10.4)]),([(192,575),(162,595.5),(142,609),(123,624),(103,641.5),(2,735),(-6,742)],[(0,10.4),(40,8.9),(80,7.4),(140,5.3),(215,2.0),(262,.1)])):
        x_,y_=zip(*Z); rr,dd,zz=bridge_deck(q,3.0,lambda d:np.interp(d,x_,y_),3.7,'slab',0,med=False,lanes=2)
        for i in range(len(rr)-1):      # tuong chan doan dau thap
            if zz[i]<3.2: [bag.add('conc',[(*offset_line(rr,sg*3.9)[i],0),(*offset_line(rr,sg*3.9)[i+1],0),(*offset_line(rr,sg*3.9)[i+1],zz[i+1]),(*offset_line(rr,sg*3.9)[i],zz[i])],[(0,1,2,3),(3,2,1,0)]) for sg in(1,-1)]
        for s_ in np.arange(20,dd[-1]-8,28):
            h=float(np.interp(s_,dd,zz)); p,t,n_=along(rr,dd,s_)
            if h>3.4: bridge_column(*p,h-1.2,1.35,.95,math.atan2(n_[1],n_[0]))
        for s_ in np.arange(25,dd[-1],36): p,t,n_=along(rr,dd,s_); street_lamp(p+n_*4.0,-n_,float(np.interp(s_,dd,zz))+.9,8.5,False)
ba_son_bridge(); DECKL=[CL[1:],[(78,323),(134,523),(171,553)],[(192,575),(103,641),(2,735)]]
for dk in CITY_DATA['deck']:      # cac cau khac: ban don gian, giua cao 6 m
    q=dk['q']; L=sum(math.dist(a,b) for a,b in zip(q,q[1:]))
    if L<30: continue
    bridge_deck(q,8,lambda d:3.0*np.sin(np.clip(d/d[-1],0,1)*math.pi)**.7+.2,dk['w']/2,'slab',0,med=False,lanes=max(1,int(dk['n'])))
# ================= day nha Ton Duc Thang
def curtain_wall(q,h,g='g_blue',mod=1.5,fl=3.8,band=('hso',.5,.05),fin=('vfr',.05,.12,1),slab=None,z0=0,base=None,top=1.2,podium=0,roof='roofg'):
    """Thap kinh: tam kinh, dam san, nep dung. fin=(vat lieu, nua rong, do vuon, moi k modul)."""
    q=drop_collinear(q); roof_cap(roof,q,h-.2); nf=max(1,round((h-z0)/fl)); fh=(h-z0)/nf
    for W in walls(q):
        n=max(1,round(W.L/mod))
        for j in range(nf):
            z=z0+j*fh; gg=base if base and j==0 else g; pane(W,gg,0,W.L,z,z+fh-band[1],n,1); W.box(band[0],0,W.L,z+fh-band[1],z+fh,-.05,band[2])
            if slab: W.box(slab[0],-slab[1]*.6,W.L+slab[1]*.6,z+fh-.16,z+fh,-.05,slab[1])
        for i in range(0,n+1,fin[3]): W.box(fin[0],W.L*i/n-fin[1],W.L*i/n+fin[1],z0,h+top,-.02,fin[2])
        W.box(band[0],0,W.L,h-.2,h+top,-.2,.02)
    c=np.mean(q,0); prism('rnc',[tuple(c+(np.array(p)-c)*.5) for p in q],h-.2,h+3.5,roof)
MATERIALS.update(g_blue=office_glass('g_blue',(.085,.155,.255),.07,.03,.9,.005,.01,(.20,.28,.38)),g_blue2=office_glass('g_blue2',(.12,.18,.245),.10,.04,.9,.006,.05),g_green=office_glass('g_green',(.050,.165,.150),.09,.03,.88,.005,.02,(.2,.33,.3)),g_drk=office_glass('g_drk',(.030,.040,.055),.35,.05,.8,.008,.04),g_grid=office_glass('g_grid',(.060,.11,.12),.35,.07,.6,.01,.35),
 gold2=make_material('gold2',(.42,.27,.07),.35,.6),bronze=make_material('bronze',(.13,.075,.05),.4,.6),pink=tiles('pink',(.56,.43,.35),(.60,.46,.375),3.3,3.4,.02,.75,'uv',.15,(.42,.32,.26)),yel=tiles('yel',(.62,.44,.17),(.65,.46,.18),8,4,.004,.85,'uv',.05,(.5,.36,.15)),yelt=make_material('yelt',(.66,.55,.34),.8),wht=tiles('wht',(.62,.61,.58),(.65,.64,.61),4,3.6,.012,.7,'uv',.1,(.45,.44,.42)),beige=tiles('beige',(.46,.40,.31),(.49,.43,.33),1.6,.8,.012,.6,'uv',.2,(.33,.29,.23)),louv=make_material('louv',(.60,.60,.58),.5),green=make_material('greenp',(.10,.24,.17),.6))
def colonial_house(q,h,nf,arcade=False,m='yel'):      # nha vang kieu Phap doc Ton Duc Thang (anh t05, t06)
    q=drop_collinear(q); roof_cap('roofg',q,h-.3); fh=(h-.8)/nf
    for W in walls(q):
        if W.L<3: W.quad(m,0,W.L,0,h); continue
        n=max(1,round(W.L/(3.6 if arcade else 3.3))); d=W.L/n; rows=[]
        for j in range(nf): z=j*fh; rows.append((z+(.15 if j==0 else .95),z+fh-.62,[(i*d+(.45 if arcade else .85),(i+1)*d-(.45 if arcade else .85),'g_hdk' if arcade or j==0 else 'g_grid',1 if arcade else 3,1 if arcade else 2) for i in range(n)]))
        facade(W,m,0,h,rows,1.1 if arcade else .28,fr=None if arcade else 'fgn',fw=.05,sill=None if arcade else 'yelt')
        for j in range(nf): 
            z=j*fh; W.box('yelt',-.1,W.L+.1,z+fh-.30,z+fh-.05,-.05,.20)
            if arcade and j: W.box('yelt',0,W.L,z+.80,z+.95,-.1,.06); [W.box('yelt',i*W.L/(n*6)-.05,i*W.L/(n*6)+.05,z,z+.8,-.08,.02) for i in range(n*6)]
            if arcade:
                for i in range(n):      # vom cung
                    a,b=i*d+.45,(i+1)*d-.45; c=(a+b)/2; r=(b-a)/2; zt=z+fh-.62; k=10; V=[]
                    for t in range(k+1): x=c-r*math.cos(math.pi*t/k); V+=[W.p(x,.0,zt-.65+.65*math.sin(math.pi*t/k)),W.p(x,.0,zt)]
                    bag.add(m,V,[(2*t,2*t+2,2*t+3,2*t+1) for t in range(k)],[(0,0)]*4*k)
        cornice(W,'yelt',h-.8,((.25,.15),(.25,.35),(.35,.55)))
def slab_hotel(q,h,z0=0,mod=3.3,fl=3.35,m='pink',crown='LOTTE LEGEND HOTEL'):      # Lotte Legend (t10, t11)
    q=drop_collinear(q); roof_cap('roofg',q,h-.4)
    for W in walls(q):
        n=max(1,round(W.L/mod)); d=W.L/n; nf=int((h-z0-4)/fl); facade(W,m,z0,h,[(z0+1+j*fl,z0+1+j*fl+1.75,[(i*d+.85,(i+1)*d-.85,'g_grid',2,1) for i in range(n)] if W.L>4 else []) for j in range(nf)],.32,fr='white',fw=.07,sill='yelt'); cornice(W,'yelt',h-1.0,((.35,.2),(.35,.45),(.3,.8)))
        if crown and W.n.x>.7 and W.L>22: facade_text(crown,W,W.L/2-9,h-3.0,1.7,'mband',.05,.08)
def lotte_hotel(q,h):      # Lotte: khoi giua cao, hai vai thap lui vao, dau hoi tuong dac (anh t09, t10, t11)
    W0=max((w for w in walls(drop_collinear(q)) if w.n.x>.7),key=lambda w:w.L); L=W0.L; D_=abs(signed_area(q))/L; box=lambda u0,u1,o0,o1:[tuple(W0.p(u,o,0)[:2]) for u,o in((u0,-o1),(u1,-o1),(u1,-o0),(u0,-o0))]
    for u0,u1,o0,o1,H,n,crown in((4.8,L-4.8,0,D_,h,13,True),(0,4.8,2.2,D_-2.2,h-27,1,False),(L-4.8,L,2.2,D_-2.2,h-13,1,False)):
        k=box(u0,u1,o0,o1); k=k if signed_area(k)>0 else k[::-1]; roof_cap('roofg',k,H-.3)
        for W in walls(k):
            fr=abs(W.n.dot(W0.n))>.7; rows=[]
            if fr:
                d=W.L/n; z=14.6
                while z+2.9<H-(5.6 if crown else 2.6): rows.append((z,z+1.75,[(i*d+d/2-.66,i*d+d/2+.66,'g_grid',2,1) for i in range(n)])); z+=3.3
                if crown: rows.append((H-4.4,H-2.7,[(i*d+.45,(i+1)*d-.45,'g_hdk',3,1) for i in range(n)]))
            facade(W,'pink',0,H,rows,.34,fr='white',fw=.06)
            for za,zb,ws in rows:
                for a,b,*_ in ws: W.box('yelt',a-.16,b+.16,za-.20,za,-.02,.13); W.box('yelt',a-.14,b+.14,zb,zb+.13,-.02,.07); W.box('yelt',a-.13,a,za,zb,-.02,.06); W.box('yelt',b,b+.13,za,zb,-.02,.06)
            if crown: W.box('yelt',-.12,W.L+.12,H-5.3,H-4.95,-.05,.14)
            cornice(W,'yelt',H-1.0,((.35,.15),(.35,.32),(.3,.55)))
            if crown and fr and W.n.x>.7: facade_text('LOTTE HOTELS',W,W.L/2-7.5,H-2.45,1.35,'wht',.12,.10)
def balcony_tower(q,h,z0=4.5,fl=3.5):      # The Landmark: khung trang, ban cong lom (t08, t09)
    q=drop_collinear(q); roof_cap('roofg',q,h)
    for W in walls(q):
        n=max(1,round(W.L/3.2)); d=W.L/n; nf=round((h-z0)/fl)
        pane(W,'g_ibc',0,W.L,0,z0,n*2,2,-.6); [W.box('wht',i*d-.3,i*d+.3,0,z0,-.6,.05) for i in range(n+1)]
        for j in range(nf):
            z=z0+j*fl
            for i in range(n):
                bal=(.27<(i+.5)/n<.62) if W.L>25 else (W.L>12 and i%4 in(1,2)); a,b=i*d,(i+1)*d
                if bal: pane(W,'g_grid',a,b,z,z+fl,2,1,-1.5); W.box('wht',a,b,z-.12,z+.10,-1.5,.95); rail(W,z+.10,a,b,.85,1.05)
                else: W.quad('wht',a,b,z,z+.95); window_hole(W,'wht',a+.18,b-.18,z+.95,z+2.85,0,.25,'g_blue2',2,1,'white',.06); W.quad('wht',a,b,z+2.85,z+fl); W.quad('wht',a,a+.18,z+.95,z+2.85); W.quad('wht',b-.18,b,z+.95,z+2.85)
        for i in range(n+1):
            if W.L<=25 or i in(0,n) or i%2==0 and not .3<i/n<.6: W.box('wht',i*d-.28,i*d+.28,z0,h+1.2,-.3,.30)
            elif .3<i/n<.6: W.box('wht',i*d-.14,i*d+.14,z0,h,-1.5,-.2)
        W.box('wht',0,W.L,h-.3,h+1.2,-.3,.3)
def residential_tower(q,h,seed,fl=3.7):      # can ho kinh toi, logia (Grand Marina, Golden River)
    q=drop_collinear(q); roof_cap('roofg',q,h); nf=round(h/fl); fh=h/nf
    for W in walls(q):
        n=max(1,round(W.L/3.6)); d=W.L/n
        for i in range(n):
            log=(i*7+seed)%3==1 and W.L>8; a,b=i*d,(i+1)*d; pane(W,'g_drk',a,b,0,h,2,nf,-1.1 if log else 0)
            if log: [W.box('hso',u-.06,u+.06,0,h,-1.1,.05) for u in(a,b)]; [rail(W,j*fh,a,b,.0,1.05) for j in range(1,nf)] if False else [W.box('rail',a,b,j*fh+.1,j*fh+1.1,-.03,.0) for j in range(1,nf)]
        [W.box('hso',0,W.L,j*fh-.16,j*fh+.10,-1.1,.12) for j in range(1,nf+1)]; [W.box('bronze' if i%2 else 'hso',W.L*i/n-.07,W.L*i/n+.07,0,h+3,-.02,.22) for i in range(n+1)]
def lim_tower(q,h):      # Lim Tower: hai dau cong thu lai (t17)
    c=np.mean(q,0); nf=34; f=lambda z:1-.0*z if z<h*.62 else 1-.30*((z-h*.62)/(h*.38))**2
    for j in range(nf):
        z0,z1=h*j/nf,h*(j+1)/nf; k0,k1=f(z0),f(z1); Q0=[c+(np.array(p)-c)*[k0,k0] for p in q]; Q1=[c+(np.array(p)-c)*[k1,k1] for p in q]
        for a,b,a1,b1 in zip(Q0,Q0[1:]+Q0[:1],Q1,Q1[1:]+Q1[:1]):
            W=Wall(tuple(a),tuple(b)); n=max(1,round(W.L/1.5)); g=facade_random.randrange(900); bag.add('g_blue2',[(*a,z0+.7),(*b,z0+.7),(*b1,z1),(*a1,z1)],[(0,1,2,3)],[(g,j),(g+n,j),(g+n,j+1),(g,j+1)]); W.box('hsl',-.1,W.L+.1,z0,z0+.72,-.6,.22); [W.box('fdk',W.L*i/n-.03,W.L*i/n+.03,z0+.7,z1,-.12,.06) for i in range(n+1)]
    roof_cap('roofg',[tuple(c+(np.array(p)-c)*f(h)) for p in q],h)
BUILDINGS={}
for b in CITY_DATA['bld']: BUILDINGS.setdefault(b['id'],b)
def outline(k): q=[tuple(p) for p in BUILDINGS[k]['q']]; return q if signed_area(q)>0 else q[::-1]
def sign(k,txt,z,sz,m='white',nx=.7,o=.12):
    W=max((w for w in walls(drop_collinear(outline(k))) if w.n.x>nx),key=lambda w:w.L,default=None)
    if W: facade_text(txt,W,max(.5,W.L/2-len(txt)*sz*.32),z,sz,m,o,.08)
LANDMARKS={1151192398:lambda q:colonial_house(q,19.5,5),741094459:lambda q:colonial_house(q,18.5,5,True),165887817:lambda q:balcony_tower(q,66),1151169398:lambda q:generic_block(q,18,7,'ww1'),
 165887836:lambda q:curtain_wall(q,48,'g_green',2.2,3.7,('beige',1.05,.22),('beige',.30,.30,2)),165887834:lambda q:curtain_wall(q,31,'g_green',2.0,3.7,('beige',1.0,.15),('beige',.25,.25,2)),1101627942:lambda q:lotte_hotel(q,70),1151169399:lambda q:curtain_wall(q,50,'g_green',1.6,3.5,('wht',1.2,.12),('wht',.30,.2,3)),1151199131:lambda q:slab_hotel(q,13.5,0,4.2,4.2,'pink',None),
 1116582923:lambda q:curtain_wall(q,97.5,'g_blue',1.5,3.9,('fdk',.07,.015),('bronze',.16,.30,4),top=3),1116582924:lambda q:curtain_wall(q,137,'g_blue',1.5,3.9,('fdk',.07,.02),('steel',.05,.10,2),top=4),
 820801081:lambda q:curtain_wall(q,92,'g_green',1.5,4.0,('fdk',.06,.015),('fdk',.025,.05,1),top=3),1435251318:lambda q:curtain_wall(q,137,'g_drk',1.5,3.8,('hso',.6,.08),('bronze',.10,.22,2)),409004246:lambda q:(curtain_wall(q,112,'g_hil',1.5,4.0,('hso',.6,.05),('hsl',.08,.30,2),top=5),[W.box('gold2',u,u+1.3,z,z+3.2,.05,.12) for W in walls(drop_collinear(q)) if W.L>12 for j,z in enumerate(np.arange(14,104,4.0)) for u in(W.L*.42+(j%3)*1.6,)]),
 193085711:lambda q:lim_tower(drop_collinear(q),124),193141998:lambda q:curtain_wall(q,76,'g_green',1.7,3.7,('vfr',1.0,.05),('vfr',.04,.10,1),top=5),1432358258:lambda q:curtain_wall(q,240,'g_drk',1.5,4.3,('hso',.6,.08),('steel',.08,.28,1),top=8),
 1007850435:lambda q:curtain_wall(q,8,'g_ibc',2.4,7.4,('hsl',.9,1.6),('hso',.08,.1,2)),1151188380:lambda q:(prism('louv',drop_collinear(q),0,8.6,'roofg'),[W.box('louv',0,W.L,z,z+.14,0,.22) for W in walls(drop_collinear(q)) for z in np.arange(1.2,8.4,.38)]),
 **{k:(lambda q,k=k:residential_tower(q,188,k)) for k in(1151026866,1595534714,1595534711)},1151026864:lambda q:residential_tower(q,150,2),1151026862:lambda q:residential_tower(q,96,1),1151026863:lambda q:residential_tower(q,96,2),409004249:lambda q:generic_block(q,30,5,'ww1'),409004247:lambda q:generic_block(q,17,6,'ww1')}
LMSKIP={1151129912,1435251319,1432358260,1151186316,1151186317,1432358259,1151188382,1151199132,1595534715}
load_part('ton_duc_thang_buildings')
load_part('skyline')      # Thu Thiem, Golden River, Grand Marina, Landmark 81
for k,f in LANDMARKS.items():
    if k in BUILDINGS: f(outline(k))
# ================= nha nen: cua so lom that, tang tret cua hang, ban cong
KN={165491081:88,39598465:84,39598474:30,165377269:32,287478465:42,138673259:52,187895161:48,165887821:50,165491089:9,39514793:15,39514795:12,341504305:19,193142034:30,193142038:26,39598511:145,39598491:82,165520768:58,187895175:42,289737773:24,39598469:20,39598470:18,39598473:22,261:10}
SHOPC=[make_material('shop%d'%i,c,.5) for i,c in enumerate(((.45,.03,.03),(.03,.10,.32),(.55,.36,.03),(.04,.22,.10),(.55,.55,.52),(.09,.09,.10),(.42,.14,.02)))]; [MATERIALS.__setitem__('shop%d'%i,m) for i,m in enumerate(SHOPC)]
WCOL=[('w_cream',(.52,.45,.32)),('w_white',(.58,.57,.54)),('w_grey',(.38,.38,.37)),('w_yel',(.56,.42,.20)),('w_blue',(.40,.46,.48)),('w_pink',(.50,.37,.31)),('w_beige',(.45,.38,.28))]
for n_,c in WCOL:
    z=NodeTree(n_); st=z.math('MULTIPLY',z.mr(z.noise(.22,7),.3,.7,.62,1.08),z.mr(z.n('TexNoise',{'Vector':z.n('VectorMath',{0:z.pos(),1:(2.2,2.2,.10)},operation='MULTIPLY').outputs[0],'Scale':1,'Detail':5}).outputs[0],.35,.65,.80,1.06)); z.base(z.mul((*c,1),z.n('CombineColor',{0:st,1:st,2:z.math('POWER',st,1.1)}).outputs[0]),.85)
def shophouse(q,h,seed):
    r=random.Random(seed); q=drop_collinear(q)
    if len(q)<3: return
    m=r.choice(WCOL)[0]; tr=r.choice(('rnc','wht','w_white')); roof_cap('roofg',q,h-.1); lv=max(1,round((h-.8)/3.5)); fh=(h-.8)/lv; st=r.randrange(3); g=r.choice(('g_grid','g_ibc','g_hdk')); big=r.uniform(.5,.95)
    for W in walls(q):
        if W.L<1.6: W.quad(m,0,W.L,0,h+.8); continue
        n=max(1,round(W.L/r.uniform(2.8,3.8))); d=W.L/n; e=d*(.5-.36*big*.8)*.6; rows=[(.1,min(3.1,fh-.5),[(i*d+.12,(i+1)*d-.12,'g_ibc',2,1) for i in range(n)])]
        rows+=[(j*fh+.9,j*fh+fh-.55,[(i*d+e,(i+1)*d-e,g,2,1) for i in range(n)]) for j in range(1,lv)]
        facade(W,m,0,h+.8,rows,.20,fr='fdk' if st else 'white',fw=.055)
        if W.L>3.5: 
            i=0
            while i<n: w_=r.randint(1,3); a,b=i*d+.05,min(W.L,(i+w_)*d)-.05; W.box('shop%d'%r.randrange(7),a,b,min(3.15,fh-.45),min(3.15,fh-.45)+r.uniform(.6,.95),0,.16); r.random()<.45 and bag.add('shop%d'%r.randrange(7),[W.p(a,.1,2.95),W.p(b,.1,2.95),W.p(b,1.35,2.5),W.p(a,1.35,2.5)],[(0,3,2,1),(0,1,2,3)]); i+=w_
        for j in range(1,lv):
            z=j*fh
            if st==0: W.box(tr,-.05,W.L+.05,z-.10,z+.08,-.02,.14)
            elif st==1 and W.L>3.5: W.box(tr,.1,W.L-.1,z-.12,z+.06,0,.95); W.box('fdk',.1,W.L-.1,z+1.0,z+1.05,.88,.93); [W.box('fdk',u-.012,u+.012,z+.06,z+1.0,.895,.915) for u in np.arange(.12,W.L-.1,.16)] if abs(q[0][0])<420 and abs(q[0][1])<420 else W.box('rail',.1,W.L-.1,z+.1,z+1.0,.90,.92)
            else: W.box(tr,-.05,W.L+.05,z+fh-.5,z+fh-.38,-.02,.45)
            for i in range(n): r.random()<.16 and W.box('wht',i*d+d/2-.4,i*d+d/2+.4,z+.18,z+.75,.02,.34)
        W.box(tr,-.08,W.L+.08,h+.55,h+.85,-.2,.18)
    c=np.mean(q,0); A2=abs(signed_area(q))
    if A2>50: k=r.uniform(.25,.45); o=np.array([r.uniform(-.12,.12)*(max(p[i] for p in q)-min(p[i] for p in q)) for i in(0,1)]); prism(m,[tuple(c+o+(np.array(p)-c)*k) for p in q],h-.1,h+2.8,'roofg')
    for _ in range(r.randint(1,3) if A2>40 else 0): p=c+(np.array(r.choice(q))-c)*r.uniform(.45,.7); prism('tank',[(p[0]+.6*math.cos(math.tau*i/10),p[1]+.6*math.sin(math.tau*i/10)) for i in range(10)],h+.7,h+2.2,'tank')
done|={193142025} if False else set(); PT=[b for b in CITY_DATA['bld'] if b['part'] and b['h']]; nb=0; from collections import Counter
def inside(p,q):
    x,y=p; k=False
    for (x1,y1),(x2,y2) in zip(q,q[1:]+q[:1]):
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: k=not k
    return k
for b in CITY_DATA['bld']:
    k=b['id']; q=[tuple(p) for p in b['q']]; q=q if signed_area(q)>0 else q[::-1]; c=np.mean(q,0); A_=abs(signed_area(q)); r_=random.Random(k)
    if k in done or k in LANDMARKS or k in LMSKIP or A_<16 or k in(1151203205,1151203206,1151203207,1151203208,1151203209,1151203210): continue
    if any(math.hypot(c[0]-x,c[1]-y)<d for x,y,d in((-246,-416,48),)) or min(np.linalg.norm(c-m_) for m_ in MAIN)<9: continue
    h=b['h'] or KN.get(k,0)
    if not h:
        ph=[p['h'] for p in PT if inside(np.mean(p['q'],0),q)]
        h=min(min(ph)*.6,20) if ph else 0
    if b['part'] and not b['h']: continue
    guess=not h
    if guess: h=5.0 if b['k'] in('roof','construction') else (4.6 if 25<c[0]<95 else 3.5*(r_.choice((3,4,5)) if A_<160 else r_.choice((4,5,6,7)) if A_<700 else r_.choice((5,6,8)) if A_<2500 else r_.choice((3,4)))+.6) if c[0]<330 else (r_.choice((5,8,11)) if A_<900 else 22)
    if k==193142025: h=24
    if h>45: curtain_wall(q,h,r_.choice(('g_blue2','g_green','g_drk','g_hil','g_blue')),1.6,3.8,(r_.choice(('hso','hsl','beige')),r_.choice((.5,.9,1.2)),.10),(r_.choice(('vfr','hsl','fdk')),.07,.2,r_.choice((1,2,3)))) if math.hypot(*c)<760 or r_.random()<.5 else generic_block(q,h,k)
    elif math.hypot(*c)<620 and h>4: shophouse(q,h,k)
    else: generic_block(q,h,k)
    nb+=1
print('nha nen',nb,'mat',sum(len(d[1]) for d in bag.d.values()),flush=True)
def horizon_blocks():      # chan troi: khoi nha xa ngoai 1 km o phia khong co du lieu OSM; vi tri/hinh khoi uoc chung
    r=random.Random(21); ww=('ww0','ww1','ww2','ww3','ww3'); w0=[[tuple(p) for p in q[0]] for q in CITY_DATA['water']]
    for _ in range(900):
        a=r.uniform(0,math.tau); R_=1120+2300*r.random()**1.5; c=(R_*math.cos(a),R_*math.sin(a))
        if any(inside(c,q) for q in w0): continue
        if (150<c[0]<2400 and 1000<c[1]<3100) or (120<c[0]<1500 and -650<c[1]<1100): continue      # vung da co nha OSM that (skyline.py)
        tall=r.random()<.16; h=r.uniform(60,150) if tall else r.uniform(9,30); w,d_=(r.uniform(20,34),r.uniform(18,30)) if tall else (r.uniform(14,46),r.uniform(12,30)); t=r.choice((.75,2.3))+r.uniform(-.1,.1); u=np.array([math.cos(t),math.sin(t)]); v=np.array([-u[1],u[0]]); q=[tuple(np.array(c)+u*x*w/2+v*y*d_/2) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
        if math.sin(a)<.25 and math.cos(a)>.5 and r.random()<.7: continue      # Thu Thiem con trong
        for A,B_ in zip(q,q[1:]+q[:1]): W=Wall(A,B_); pane(W,'ww3' if tall else r.choice(ww),0,W.L,0,h,max(1,round(W.L/3.3)),max(1,round(h/3.4)))
        roof_cap('roofg',q,h)
horizon_blocks(); far_city()
