"""Cong truong Me Linh dung theo so do: OSM + dam may diem + anh 360. shot=A|B|p:<id anh>|hero ; don vi met, x dong, y bac, goc = photocam."""
import sys,os,json,math,random; HERE=os.path.dirname(os.path.abspath(__file__)); EP=os.path.abspath(os.path.join(HERE,'..','..')); sys.path.insert(0,os.path.join(EP,'..','lib'))
def load_part(name): exec(compile(open(f'{HERE}/{name}.py',encoding='utf8').read(),name+'.py','exec'),globals())      # nap vao chung mot khong gian ten
import bpy,core,people,photo_camera, numpy as np
from mathutils import Vector
shot=core.argv('shot','A'); R=random.Random(3); bpy_scene=core.reset(); DATA=photo_camera.D
OSM_SHIFT_X,OSM_SHIFT_Y=1.5,2.5                       # lech giua OSM va he toa do anh (do bang dam may diem)
EL=json.load(open(DATA+'/osm.json',encoding='utf8'))['elements']
def to_metres(p): return ((p['lon']-photo_camera.LO)*111320*math.cos(math.radians(photo_camera.LA))+OSM_SHIFT_X,(p['lat']-photo_camera.LA)*110574+OSM_SHIFT_Y)
WAY={e['id']:[to_metres(p) for p in e['geometry']] for e in EL if e['type']=='way' and 'geometry' in e}; TAG={e['id']:e.get('tags',{}) for e in EL}
def signed_area(q): return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(q,q[1:]+q[:1]))/2
def way_ring(k,off=(0,0)):
    q=[(x+off[0],y+off[1]) for x,y in WAY[k]]; q=q[:-1] if q[0]==q[-1] else q; return q if signed_area(q)>0 else q[::-1]
# ================= vat lieu
def make_material(name,col,rough=.7,metal=0,emit=0): return people.flat_mat(name,col,rough,metal,emit)
def glass(name,col,cell=(1.5,1.5,3.3),var=.35,rough=.06,metal=.75,wob=.02):
    """Kinh: moi tam sang/toi va nghieng hoi khac nhau -> phan chieu vo vun nhu that."""
    m=bpy.data.materials.new(name); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; b=N['Principled BSDF']
    g=N.new('ShaderNodeNewGeometry'); d=N.new('ShaderNodeVectorMath'); d.operation='DIVIDE'; d.inputs[1].default_value=cell; L.new(g.outputs['Position'],d.inputs[0]); f=N.new('ShaderNodeVectorMath'); f.operation='FLOOR'; L.new(d.outputs[0],f.inputs[0])
    w=N.new('ShaderNodeTexWhiteNoise'); L.new(f.outputs[0],w.inputs['Vector']); r=N.new('ShaderNodeMapRange'); r.inputs[3].default_value=1-var; r.inputs[4].default_value=1+var; L.new(w.outputs['Value'],r.inputs[0])
    x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[6].default_value=(*col,1); L.new(r.outputs[0],x.inputs[7]); L.new(x.outputs[2],b.inputs['Base Color'])
    v=N.new('ShaderNodeVectorMath'); v.operation='SUBTRACT'; v.inputs[1].default_value=(.5,.5,.5); L.new(w.outputs['Color'],v.inputs[0]); sc=N.new('ShaderNodeVectorMath'); sc.operation='SCALE'; sc.inputs['Scale'].default_value=wob; L.new(v.outputs[0],sc.inputs[0]); a=N.new('ShaderNodeVectorMath'); L.new(g.outputs['Normal'],a.inputs[0]); L.new(sc.outputs[0],a.inputs[1]); n=N.new('ShaderNodeVectorMath'); n.operation='NORMALIZE'; L.new(a.outputs[0],n.inputs[0]); L.new(n.outputs[0],b.inputs['Normal'])
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; return m
def tiles(name,c1,c2,w,h,mortar=.012,rough=.6,coord='xy',bump=.3,mcol=(.13,.12,.11)):
    m=bpy.data.materials.new(name); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; b=N['Principled BSDF']; t=N.new('ShaderNodeTexBrick'); t.inputs['Color1'].default_value=(*c1,1); t.inputs['Color2'].default_value=(*c2,1); t.inputs['Mortar'].default_value=(*mcol,1); t.inputs['Scale'].default_value=1; t.inputs['Brick Width'].default_value=w; t.inputs['Row Height'].default_value=h; t.inputs['Mortar Size'].default_value=mortar; t.offset=.5
    uv=N.new('ShaderNodeUVMap') if coord=='uv' else N.new('ShaderNodeNewGeometry'); L.new(uv.outputs['UV' if coord=='uv' else 'Position'],t.inputs['Vector']); 
    no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=.35; no.inputs['Detail'].default_value=8; g=N.new('ShaderNodeNewGeometry'); L.new(g.outputs['Position'],no.inputs['Vector']); r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; r.inputs[3].default_value=.78; r.inputs[4].default_value=1.12; L.new(no.outputs[0],r.inputs[0])
    x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; L.new(t.outputs['Color'],x.inputs[6]); L.new(r.outputs[0],x.inputs[7]); L.new(x.outputs[2],b.inputs['Base Color']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.01; bp.invert=True; L.new(t.outputs['Fac'],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=rough; return m
def asphalt_base():
    m=bpy.data.materials.new('asphalt'); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; b=N['Principled BSDF']; g=N.new('ShaderNodeNewGeometry')
    def no(sc,lo,hi,a,c,d=6): n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=d; L.new(g.outputs['Position'],n.inputs['Vector']); r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value=lo; r.inputs[2].default_value=hi; r.inputs[3].default_value=a; r.inputs[4].default_value=c; L.new(n.outputs[0],r.inputs[0]); return r.outputs[0],n.outputs[0]
    a,_=no(.12,.35,.65,.80,1.15); c,h=no(60,.3,.7,.70,1.30,3); d,_=no(1.4,.35,.65,.92,1.08); k=N.new('ShaderNodeMath'); k.operation='MULTIPLY'; L.new(a,k.inputs[0]); L.new(c,k.inputs[1]); k2=N.new('ShaderNodeMath'); k2.operation='MULTIPLY'; L.new(k.outputs[0],k2.inputs[0]); L.new(d,k2.inputs[1])
    x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[6].default_value=(.074,.074,.078,1); L.new(k2.outputs[0],x.inputs[7]); L.new(x.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.78; bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.4; bp.inputs['Distance'].default_value=.006; L.new(h,bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
MATERIALS=dict(
 asphalt=asphalt_base(),kerb=core.pbr('kerb','concrete_wall_008',.6,(.40,.385,.36)),white=make_material('white',(.55,.55,.53),.6),red=make_material('red',(.27,.055,.045),.6),
 pave=tiles('pave',(.185,.160,.135),(.225,.195,.165),.2,.1,.006),walk=tiles('walk',(.17,.165,.16),(.20,.195,.185),.4,.4,.01),stone=tiles('stone',(.150,.088,.048),(.178,.106,.058),1.47,.76,.006,.42,'uv',.35,(.075,.048,.030)),terra=None,
 grass=core.pbr('grass','aerial_grass_rock',.5,(.55,.8,.35)),
 cream=make_material('cream',(.50,.41,.225),.8),cream2=make_material('cream2',(.56,.47,.28),.8),dark=glass('darkglass',(.05,.055,.06),(1.2,1.2,1.8),.4,.08,.5),
 ren=make_material('ren',(.34,.30,.25),.8),renb=make_material('renb',(.17,.075,.050),.75),teal=glass('teal',(.06,.125,.115),(1.1,1.1,1.6),.45,.08,.55),frame=make_material('frame',(.10,.10,.10),.5),
 brick=tiles('brick',(.085,.026,.018),(.108,.034,.023),.6,.3,.01,.8,'uv',.2,(.16,.06,.045)),mteal=glass('mteal',(.035,.115,.12),(1.5,1.5,1.45),.45,.05,.8,.03),mband=make_material('mband',(.085,.034,.025),.7),
 hgl=glass('hgl',(.125,.14,.155),(1.5,1.5,3.6),.35,.05,.85,.02),hfin=make_material('hfin',(.30,.33,.37),.35,.5),hcr=make_material('hcr',(.33,.31,.25),.5,.4),hdk=glass('hdk',(.05,.06,.075),(1.5,1.5,3.6),.3,.08,.6),
 vgl=glass('vgl',(.21,.245,.28),(1.5,1.5,4.0),.22,.06,.85,.02),vfin=make_material('vfin',(.60,.59,.56),.4,.3),vst=make_material('vst',(.44,.40,.335),.7),vcore=glass('vcore',(.07,.11,.17),(1.5,1.5,2),.3,.05,.8),
 bgte=glass('bgte',(.04,.10,.10),(2,2,3.5),.3,.06,.8),bgw=make_material('bgw',(.36,.345,.32),.8),bgb=glass('bgb',(.20,.30,.40),(2,2,3.6),.25,.06,.8),metal=make_material('metal',(.25,.25,.26),.4,.9),pole=make_material('pole',(.035,.035,.038),.4,.6),lamp=make_material('lampg',(.85,.83,.75),.3),letter=make_material('letter',(.62,.62,.60),.35,.2),gold=make_material('letters',(.62,.60,.56),.35,.8),navy=make_material('navy',(.012,.018,.055),.5),awn=make_material('awn',(.02,.02,.02),.8))
# ================= gom hop theo vat lieu (mot mesh / vat lieu)
class Bag:
    def __init__(z): z.d={}
    def add(z,m,V,F,U=None): d=z.d.setdefault(m,([],[],[])); n=len(d[0]); d[0].extend(V); d[1].extend(tuple(i+n for i in f) for f in F); d[2].extend(U or [(0,0)]*sum(len(f) for f in F))
    def make(z,tag):
        for m,(V,F,U) in z.d.items():
            me=bpy.data.meshes.new(tag+m); me.from_pydata(V,[],F); me.materials.append(MATERIALS[m]); uv=me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv',np.array(U,'f').ravel()); me.update(); o=bpy.data.objects.new(tag+m,me); bpy_scene.collection.objects.link(o)
bag=Bag(); BOX_FACES=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
class Wall:
    """Mat dung a->b, phap tuyen huong ra ngoai (ben phai khi di a->b voi da giac nguoc chieu kim dong ho)."""
    def __init__(w,a,b): w.a=Vector(a); d=Vector(b)-w.a; w.L=d.length; w.t=d/w.L; w.n=Vector((w.t.y,-w.t.x))
    def p(w,u,o,z): q=w.a+w.t*u+w.n*o; return (q.x,q.y,z)
    def box(w,m,u0,u1,z0,z1,o0=0,o1=.1):
        V=[w.p(u0,o0,z0),w.p(u1,o0,z0),w.p(u1,o0,z1),w.p(u0,o0,z1),w.p(u0,o1,z0),w.p(u1,o1,z0),w.p(u1,o1,z1),w.p(u0,o1,z1)]; uz=[(u0,z0),(u1,z0),(u1,z1),(u0,z1)]; U=[]
        for f in BOX_FACES: U+= [(uz[i%4]) for i in f]
        bag.add(m,V,[f[::-1] for f in BOX_FACES],[x for f_ in range(6) for x in U[f_*4:f_*4+4][::-1]])
    def quad(w,m,u0,u1,z0,z1,o=.0): bag.add(m,[w.p(u0,o,z0),w.p(u1,o,z0),w.p(u1,o,z1),w.p(u0,o,z1)],[(0,1,2,3)],[(u0,z0),(u1,z0),(u1,z1),(u0,z1)])
def prism(m,q,z0,z1,top=None,cap=True):
    q=[p for i,p in enumerate(q) if math.dist(p,q[i-1])>1e-4]
    n=len(q); u=0
    for a,b in zip(q,q[1:]+q[:1]): Wall(a,b).quad(m,0,math.dist(a,b),z0,z1)
    if cap: bag.add(top or m,[(x,y,z1) for x,y in q],[tuple(range(n))],[(x,y) for x,y in q])
def scale(q,k=1,off=0):
    n=len(q); r=[]
    for i in range(n):
        a,b,c=Vector(q[i-1]),Vector(q[i]),Vector(q[(i+1)%n]); d1=(b-a).normalized(); d2=(c-b).normalized(); n1=Vector((d1.y,-d1.x)); n2=Vector((d2.y,-d2.x)); m=(n1+n2); m=m/max(.35,m.length_squared)*2; r.append(tuple(b+m*off))
    return r
def walls(q): return [Wall(a,b) for a,b in zip(q,q[1:]+q[:1]) if math.dist(a,b)>.3]
# ================= mat dat
def flat(m,q,z): bag.add(m,[(x,y,z) for x,y in q],[tuple(range(len(q)))],[(x,y) for x,y in q])
def kerbed_plot(q,z,m,kw=.22,kz=None,red=False):
    kz=kz or z; inn=scale(q,off=-kw); n=len(q)
    for i in range(n):
        j=(i+1)%n; L=math.dist(q[i],q[j]); k=max(1,round(L/1.0)) if red else 1
        for t in range(k):
            f=lambda a,b,e:(a[0]+(b[0]-a[0])*e,a[1]+(b[1]-a[1])*e); a,b,c,d=f(q[i],q[j],t/k),f(q[i],q[j],(t+1)/k),f(inn[i],inn[j],(t+1)/k),f(inn[i],inn[j],t/k); mm=('white' if t%2 else 'red') if red else 'kerb'
            bag.add(mm,[(*a,0),(*b,0),(*b,kz),(*a,kz),(*c,kz),(*d,kz),(*c,z-.05),(*d,z-.05)],[(0,1,2,3),(3,2,4,5),(5,4,6,7)],[(0,0)]*12)
    flat(m,inn,z)
WAY[1047597845]=[(-.2,36),(2.4,54),(3.3,62),(-8,60),(-10.5,41),(-3,36.2),(-.2,36)]; WAY[1047597844]=[(-31.7,48.8),(-14,50.4),(-14,46.4),(-31.6,45.3),(-31.7,48.8)]
def hedge(q,h,col=0,z=.1): HEDGES.append((q,h,col,z))
HEDGES=[]; SQ=193085674; POND=741084350; PLINTH=1047597846
kerbed_plot(way_ring(SQ),.16,'pave')
for k in(1056572948,): kerbed_plot(way_ring(k),.16,'walk')
for k,t in TAG.items():
    if k not in WAY or t.get('landuse')!='grass' or WAY[k][0]!=WAY[k][-1] or len(WAY[k])<4: continue
    q=way_ring(k); c=np.mean(q,0)
    if math.hypot(c[0]+25,c[1]+10)>130: continue
    if c[0]>8: continue
    isl=k in(1047597844,1047597845,1244567334,1244567335,1244567336); inpark=c[0]>8
    kerbed_plot(q,.30 if not inpark else .22,'grass',.18,.36 if not inpark else .24,red=k in(1047597844,1047597845))
    if not inpark and abs(signed_area(q))>6: hedge(scale(q,off=-.42),.42 if k in(1150225326,1150225327) else (.95 if abs(signed_area(q))>45 else .55),1 if k in(1150225326,1150225327) else (3 if abs(signed_area(q))>45 else 0))
# ho ban nguyet quanh tuong: thanh da + nuoc
q=way_ring(POND); kerbed_plot(q,.10,'pave',.35,.55); MATERIALS['pond']=make_material('pond',(.02,.035,.03),.05,.0); flat('pond',scale(q,off=-.36),.30)
# vach ke (do tren anh truc giao)
def west_kerb(y): return np.interp(y,[-110,-48,-6,18,32,62,110],[-13,-8.2,-5.2,-1.2,.8,3.5,14])      # mep tay duong Ton Duc Thang
def east_kerb(y): return np.interp(y,[-110,-70,-34,32,62,110],[4.6,7,10.4,15,17.4,29])
def road_strip(pts,w,z=.012,m='pw'):
    for a,b in zip(pts,pts[1:]): W=Wall(a,b); bag.add(m,[W.p(0,-w/2,z),W.p(0,w/2,z),W.p(W.L,w/2,z),W.p(W.L,-w/2,z)],[(0,1,2,3)],[(0,0)]*4)
for f in(.27,.5,.74):
    y=-105.
    while y<105:
        if not(-31<y<-19 or 5<y<12): road_strip([(west_kerb(y)+(east_kerb(y)-west_kerb(y))*f,y),(west_kerb(y+1.6)+(east_kerb(y+1.6)-west_kerb(y+1.6))*f,y+1.6)],.14)
        y+=4.7
road_strip([(west_kerb(y)+.45,y) for y in np.arange(-60,18,4)],.12); road_strip([(east_kerb(y)-.35,y) for y in np.arange(-100,100,4)],.12)
for y0,y1 in((-29,-21.5),(7,11)):
    x=west_kerb(y0)+.9
    while x<east_kerb(y0)-.6: road_strip([(x,y0),(x+(y1-y0)*.07,y1)],.42); x+=1.02
def lane_arrow(x,y,ang,L=4):
    a=math.radians(ang); d=Vector((math.sin(a),math.cos(a))); n=Vector((d.y,-d.x)); c=Vector((x,y)); road_strip([tuple(c),tuple(c+d*L*.65)],.16); h=c+d*L*.65; bag.add('pw',[(*(h+n*.34),.012),(*(h+d*L*.35),.012),(*(h-n*.34),.012)],[(0,1,2)],[(0,0)]*3)
road_strip([(.6,33.2),(.1,36)],.18); road_strip([(.6,33.2),(-3.4,36)],.18); lane_arrow(.3,16,5); lane_arrow(1.2,-19,5); lane_arrow(5,-19,5); lane_arrow(9.3,-19,5)
# ================= be tuong lang tru tam giac + chu
PL=way_ring(PLINTH); c=Vector(np.mean(PL,0)); PLINTH_POINT=Vector((-18.35,-17.0)); k=float(core.argv('pk','1.20'))
PL=[tuple(PLINTH_POINT+(Vector(p)-c)*k) for p in PL]; PH=float(core.argv('ph','11.1')); Z0=.75
import json; _r=json.load(open(EP+'/data/melinh/statue_pts.json'))['points']; _q=[Vector(_r[k][:2]) for k in('cSW','cE','cN')]; _c=(_q[0]+_q[1]+_q[2])/3; _sa=lambda P_:sum(P_[i-1][0]*P_[i][1]-P_[i][0]*P_[i-1][1] for i in range(len(P_))); print('plinth cu',[tuple(round(v,2) for v in p) for p in PL])
_n=[tuple(PLINTH_POINT+p-_c) for p in _q]; PL=_n if _sa(_n)*_sa(PL)>0 else _n[::-1]; print('plinth moi',[tuple(round(v,2) for v in p) for p in PL]); STATUE_OFFSET=Vector(_r['finial'][:2])-_c     # goc be + tam tuong do tu 9 anh (tools/statue_landmarks.py)
for i,(off,z) in enumerate(((2.4,.32),(1.7,.52),(.95,.75))): prism('kerb',scale(PL,off=off),0,z,'pave')
_m=MATERIALS['stone']; _N,_L=_m.node_tree.nodes,_m.node_tree.links; next(n for n in _N if n.type=='TEX_BRICK').offset=0       # granit nau lom dom (anh s2, s3)
_b=next(n for n in _N if n.type=='BSDF_PRINCIPLED'); _src=_b.inputs['Base Color'].links[0].from_socket; _g=_N.new('ShaderNodeNewGeometry'); _t=_N.new('ShaderNodeTexNoise'); _t.inputs['Scale'].default_value=38; _t.inputs['Detail'].default_value=3; _L.new(_g.outputs['Position'],_t.inputs['Vector']); _r=_N.new('ShaderNodeMapRange'); _r.inputs[1].default_value=.35; _r.inputs[2].default_value=.65; _r.inputs[3].default_value=.55; _r.inputs[4].default_value=1.40; _L.new(_t.outputs[0],_r.inputs[0]); _x=_N.new('ShaderNodeMix'); _x.data_type='RGBA'; _x.blend_type='MULTIPLY'; _x.inputs[0].default_value=1; _L.new(_src,_x.inputs[6]); _L.new(_r.outputs[0],_x.inputs[7]); _L.new(_x.outputs[2],_b.inputs['Base Color'])
prism('stone',PL,Z0,PH)
MATERIALS['terra']=core.pbr('terra','brown_mud_leaves_01',1.1,(.62,.26,.16),rough=.8,bump=3)
def facade_text(txt,W,u,z,size,m='gold',o=.06,ex_=.05,font=None):
    cu=bpy.data.curves.new('t','FONT'); cu.body=txt; cu.size=size; cu.extrude=ex_; cu.align_x='LEFT'; cu.font=bpy.data.fonts.load(font or 'C:/Windows/Fonts/arialbd.ttf',check_existing=True); ob=bpy.data.objects.new('t',cu); bpy_scene.collection.objects.link(ob); ob.location=W.p(u,o,z); ob.rotation_euler=(math.pi/2,0,math.atan2(W.t.y,W.t.x)); cu.materials.append(MATERIALS[m]); return ob
for W in walls(PL):
    z_=W.L/9.6; facade_text('ĐỨC THÁNH',W,W.L*.09,PH-.80,z_*.62,'letter'); facade_text('TRẦN HƯNG ĐẠO',W,W.L*.09,PH-1.52,z_,'letter')
    for u0,u1 in((.13,.42),(.58,.87)): W.box('terra',W.L*u0,W.L*u1,1.15,3.6,0,.09)
# tuong dong
with bpy.data.libraries.load(EP+'/models/statue.blend') as (a,b): b.objects=['tuong']
T=b.objects[0]; bpy_scene.collection.objects.link(T); T.location=(PLINTH_POINT.x+STATUE_OFFSET.x,PLINTH_POINT.y+STATUE_OFFSET.y,PH); T.rotation_euler.z=math.radians(115)     # chieu cao that 6,8 m, nguc huong phuong vi 65
# ================= toa nha
def lathe_arc(m,c,r,a0,a1,z0,z1,n=16,o=0):
    q=[(c[0]+(r+o)*math.cos(math.radians(a0+(a1-a0)*i/n)),c[1]+(r+o)*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
    for a,b in zip(q,q[1:]): Wall(a,b).quad(m,0,math.dist(a,b),z0,z1)
    return q
load_part('facades')      # chi tiet mat tien
ibc_tower(); renaissance(); me_linh_point(); hilton(); vietcombank_tower(); times_square(); bitexco()
# nha phia sau: duong bao OSM ban kinh 750 m (data/melinh/osm2); chieu cao theo the height/levels, thieu thi doan theo dien tich
done={165491082,193142021,193142016,741084351,402859385,741094458,PLINTH}; KEEP=[(-246,-416,48)]
MAIN=[np.mean(way_ring(k),0) for k in done if k in WAY and k!=PLINTH]
load_part('city_blocks')      # duong, song, cau Ba Son, day nha, nha nen
bag.make('ml_')
load_part('planting')      # cay, bui, co, den, anh sang
sp=int(core.argv('spp','96')); setup_cycles(sp)
VIEWS=dict(top=[((20,-120,150),(-40,-10,0),28)],eye=[(eval(core.argv('from','(4,-34,1.7)')),eval(core.argv('to','(-19,-17,9)')),float(core.argv('lens','24')))],
 bay=[((600,336,38),(105,450,52),24)],mo1=[((13,-9,1.75),(-19,-17,10.5),24)],mo2=[((33,136,1.8),(84,400,17),26)],mo3=[((150,150,3.0),(385,470,40),28)],      # goc cho lop khong khi mo=1
 bridge=[((222,440,2.2),(395,470,42),20)],deck=[((222,539,16.5),(385,458,42),20)],tdt=[((30,128,1.9),(98,420,26),24)],tdtw=[((85,300,8),(20,200,14),20)],aerial=[((330,90,150),(60,470,20),24)],city=[((420,-380,330),(-80,120,0),26)],ramp=[((47,722,2.0),(150,600,10),22)],river=[((150,60,3.0),(280,520,38),30)])
_multi=shot.split(',')
for shot in _multi:
    if shot=='A': photo_camera.persp('636136145225989',262,18,100)
    elif shot=='B': photo_camera.persp('817456283232810',215,14,100)
    elif shot.startswith('p:'): photo_camera.flat(shot[2:],1200)
    elif shot.startswith('t:'):      # so voi pano doc tuyen: t:<tag>:yaw:pitch:fov
        _t=shot.split(':'); _i=next(i for i in json.load(open(DATA+'/corr_sel.json')) if i['tag']==_t[1]); photo_camera.meta('0') if False else None; photo_camera._M=photo_camera._M or {i['id']:i for i in json.load(open(DATA+'/mly_meta.json'))}; _i['computed_altitude']=float(dict(v.split('@') for v in core.argv('alts','').split(',') if v).get(_t[1],core.argv('alt',_i.get('computed_altitude',2)))); photo_camera._M[_i['id']]=_i; photo_camera.persp(_i['id'],*[float(v) for v in _t[2:5]],1600,1240)
    elif shot in VIEWS: _p,_q,_l=VIEWS[shot][0]; core.camera(bpy_scene,[(1,_p,_q)],lens=_l)
    if bpy_scene.camera: bpy.context.view_layer.update(); grass_near([tuple(bpy_scene.camera.matrix_world.translation)])
    if core.argv('mo','0')=='1': load_part('autumn')      # chi dung 1 goc moi lan chay
    if len(_multi)==1: break
    bpy_scene.render.image_settings.file_format='JPEG'; bpy_scene.render.image_settings.quality=94; bpy_scene.render.filepath=f"{EP}/render/stills/ml_{shot.replace(':','_')}{core.argv('tag','')}.jpg"; bpy.ops.render.render(write_still=True); print('DONE',shot,flush=True)
if len(_multi)>1: sys.exit()
if core.argv('save'): bpy.ops.wm.save_as_mainfile(filepath=EP+'/models/melinh.blend',compress=True)
if core.argv('hd'): bpy_scene.render.resolution_x,bpy_scene.render.resolution_y=1920,int(core.argv('hd')) 
if shot=='orbit':     # 10 giay: mot vong quanh tuong
    n=240; c_=(PLINTH_POINT.x+STATUE_OFFSET.x,PLINTH_POINT.y+STATUE_OFFSET.y); ks=[(1+(n-1)*i/12,(c_[0]+13*math.sin(math.radians(60+30*i)),c_[1]+13*math.cos(math.radians(60+30*i)),12.4+1.2*math.sin(i*.52)),(c_[0],c_[1],14.5)) for i in range(13)]; core.camera(bpy_scene,ks,lens=40); grass_near([(*c_,0)],45)
    bpy_scene.render.resolution_x,bpy_scene.render.resolution_y=1280,720; bpy_scene.frame_end=n; bpy_scene.render.image_settings.file_format='JPEG'; bpy_scene.render.image_settings.quality=93; bpy_scene.render.use_overwrite=True; bpy_scene.render.filepath=EP+'/render/frames/statue_orbit/f_'; bpy.ops.render.render(animation=True); print('DONE orbit'); sys.exit()
SHORT_CUTS=dict(c1=(120,[(1,(6.5,30,1.6),(-17,-15,9)),(120,(2,-20,5),(-18.8,-17,13))],24),      # tung canh ngan, render/frames/ml_<ten>
 c2=(120,[(1,(26,132,2.0),(88,400,24)),(120,(50,235,4.5),(110,480,26))],24),
 c3=(120,[(1,(150,150,14),(330,480,40)),(120,(235,300,24),(385,462,48))],24),
 c4=(120,[(1,(330,60,130),(60,440,20)),(120,(250,-120,150),(-10,120,20))],24))
if shot in SHORT_CUTS:
    n,ks,le=SHORT_CUTS[shot]; core.camera(bpy_scene,ks,lens=le); grass_near([tuple(np.array(ks[0][1])*(1-t)+np.array(ks[1][1])*t) for t in(0,.25,.5,.75,1)] if ks[0][1][2]<10 else [(0,0,9e9)],60 if ks[0][1][2]<10 else -1)
    bpy_scene.render.resolution_x,bpy_scene.render.resolution_y=1280,536; bpy_scene.frame_end=n; bpy_scene.render.image_settings.file_format='JPEG'; bpy_scene.render.image_settings.quality=93; bpy_scene.render.use_overwrite=False; _fd=EP+f"/render/frames/{core.argv('fd','ml')}_{shot}/f_"      # fd= thu muc khac; fr=1,60,120 chi dung vai khung
    for _k in [int(v) for v in core.argv('fr','').split(',') if v]: bpy_scene.frame_set(_k); bpy_scene.render.filepath=_fd+f'{_k:04d}.jpg'; bpy.ops.render.render(write_still=True)
    if not core.argv('fr',''): bpy_scene.render.filepath=_fd; bpy.ops.render.render(animation=True)
    print('DONE',shot,flush=True); sys.exit()
if shot=='fly':     # 10 giay: tu mat duong len ngang tuong, vong ra lo cac toa nha
    n=240; core.camera(bpy_scene,[(1,(6.5,30,1.3),(-17,-15,9)),(100,(4,2,2.2),(-18.3,-17,11.5)),(180,(2,-26,8),(-18.8,-17,14)),(n,(-3,-36,14.5),(-20,-14,15.2))],lens=24); grass_near([(4,20,0),(2,-20,0),(5,-40,0)],70)
    bpy_scene.render.resolution_x,bpy_scene.render.resolution_y=1920,804; bpy_scene.frame_end=n; bpy_scene.render.image_settings.file_format='JPEG'; bpy_scene.render.image_settings.quality=93; bpy_scene.render.use_overwrite=False; bpy_scene.render.filepath=EP+'/render/frames/melinh_fly/f_'; bpy.ops.render.render(animation=True); print('DONE fly'); sys.exit()
bpy_scene.render.image_settings.file_format='JPEG'; bpy_scene.render.image_settings.quality=94; bpy_scene.render.filepath=f"{EP}/render/stills/ml_{shot.replace(':','_')}{core.argv('tag','')}.jpg"; bpy.ops.render.render(write_still=True); print('DONE',shot,flush=True)
