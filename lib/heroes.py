"""Nhan vat Dai Viet, the he 2: khuon mat rieng tung nguoi (target MPFB, CC0), co mat bieu cam, da tan xa + lo chan long, mat uot biet liec, toc rau tung soi bam da.
Dung: r=AH.character('THD',AH.CHARACTERS['thd']); AH.express(r,[(1,dict(resolve=1)),(40,dict(shout=1))]); AH.gaze(r,[(1,(0,0))]). rig giu nguyen ten xuong 'game_engine' nen P.pose / P.animate / P.reach dung nhu cu.
Tu lieu hinh: ref/characters (tuong Kim Cuong chua Doi Son, tranh Truc Lam dai si 1363). KHONG co chan dung that cua nhan vat nao: guong mat la tuong tuong."""
import bpy,os,math,random,glob,types,numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
import people
from bl_ext.blender_org.mpfb.services.targetservice import TargetService as TS
from bl_ext.blender_org.mpfb.services.humanservice import HumanService as HS
from bl_ext.blender_org.mpfb.entities.clothes.mhclo import Mhclo
import bl_ext.blender_org.mpfb as _mp
TARGET_DIR=os.path.join(os.path.dirname(_mp.__file__),'data','targets'); TARGETS={os.path.basename(f).replace('.target.gz','').replace('.target',''):f for f in glob.glob(TARGET_DIR+'/**/*.target*',recursive=True) if 'expression' not in f}; EXPRESSION_TARGETS={os.path.basename(f).replace('.target.gz',''):f for f in glob.glob(TARGET_DIR+'/expression/units/asian/*.target.gz')}
rad=math.radians
# ================= bieu cam: tong cac co mat. LR = ca hai ben
EXPRESSIONS={'resolve':{'eyebrows-LR-down':.75,'eye-LR-slit':.30,'mouth-compression':.55,'nose-LR-dilatation':.35,'mouth-depression':.15},
 'anger':{'eyebrows-LR-down':1.15,'eye-LR-slit':.42,'nose-LR-elevation':.75,'nose-LR-dilatation':.9,'mouth-upward-retraction':.45,'mouth-part-later':.35,'mouth-depression':.25,'neck-platysma':.4},
 'shout':{'mouth-open':1.05,'mouth-retraction':.35,'mouth-upward-retraction':.65,'eyebrows-LR-down':1.0,'nose-LR-elevation':.9,'nose-LR-dilatation':1.,'eye-LR-slit':.25,'neck-platysma':1.},
 'grief':{'eyebrows-LR-inner-up':1.,'eyebrows-LR-down':.35,'eye-LR-slit':.50,'mouth-depression':.75,'mouth-compression':.35},
 'torn':{'eyebrows-LR-inner-up':.85,'eyebrows-LR-down':.60,'eye-LR-slit':.30,'mouth-angles-down':1.,'mouth-depression':.55,'mouth-compression':.55,'nose-LR-dilatation':.25},      # giang xe: khoe moi tre han, moi mim, may nhiu
 'smile':{'mouth-corner-puller':.55,'eye-LR-slit':.22,'eyebrows-LR-extern-up':.25},
 'wide_eyes':{'eye-LR-opened-up':.8,'eyebrows-LR-up':.5,'mouth-parling':.4},
 'eyes_shut':{'eye-LR-closure':1.}, 'talk':{'mouth-open':.32,'mouth-parling':.4}}
def _both_sides(d):
    o={}
    for k,w in d.items():
        for q in((k.replace('LR','left'),k.replace('LR','right')) if 'LR' in k else (k,)): o[q]=w
    return o
def _coords(me): a=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',a); return a.reshape(-1,3)
MUSCLES={'LR-upperarm-muscle-incr':.85,'LR-upperarm-shoulder-muscle-incr':.75,'LR-lowerarm-muscle-incr':.8,'stomach-tone-incr':1.,'LR-lowerleg-muscle-incr':.7,'LR-upperleg-muscle-incr':.6,'LR-upperarm-fat-decr':.6,'LR-lowerarm-fat-decr':.5,'torso-muscle-pectoral-incr':.8,'torso-muscle-dorsi-incr':.7,'neck-scale-horiz-incr':.4}      # than hinh vo si
def body_mesh(name,vm,shape):
    d={"gender":1.0,"age":vm[0],"muscle":vm[1],"weight":vm[2],"proportions":vm[4] if len(vm)>4 else .7,"height":vm[3],"cupsize":.5,"firmness":.5,"race":{"asian":1.0,"caucasian":0.0,"african":0.0}}
    b=HS.create_human(macro_detail_dict=d); b.name=name+'_body'
    for k,w in {**({q:e*(vm[1]-.7)/.25 for q,e in MUSCLES.items()} if vm[1]>.79 else {}),**shape}.items():
        for q in((k.replace('LR-','l-'),k.replace('LR-','r-')) if 'LR-' in k else (k,)): TS.load_target(b,TARGETS[q],weight=w,name='$'+q)
    b.shape_key_add(name='mix',from_mix=True); a=np.empty(len(b.data.vertices)*3,'f4'); b.data.shape_keys.key_blocks['mix'].data.foreach_get('co',a); b.shape_key_clear(); b.data.vertices.foreach_set('co',a); b.data.update()
    return b
def face_shapes(b,parts):      # them shape key bieu cam cho than va cac phu kien (mi, rang, luoi)
    V0=_coords(b.data); b.shape_key_add(name='Basis'); U={}
    for q in {q for e in EXPRESSIONS.values() for q in _both_sides(e)}: k=TS.load_target(b,EXPRESSION_TARGETS.get(q) or TARGETS[q],weight=0.,name='tam'); a=np.empty(V0.size,'f4'); k.data.foreach_get('co',a); U[q]=a.reshape(-1,3)-V0; b.shape_key_remove(k)
    D={e:sum(U[q]*w for q,w in _both_sides(c).items()) for e,c in EXPRESSIONS.items()}
    for e,dv in D.items(): b.shape_key_add(name=e,from_mix=False).data.foreach_set('co',(V0+dv).ravel())
    for o,path in parts:
        if not path: continue
        m=Mhclo(); m.load(path); v0=_coords(o.data); o.shape_key_add(name='Basis'); n=len(v0); I=np.array([m.verts[i]['verts'] for i in range(n)]); W=np.array([m.verts[i]['weights'] for i in range(n)],'f4')
        for e,dv in D.items(): o.shape_key_add(name=e,from_mix=False).data.foreach_set('co',(v0+(dv[I]*W[...,None]).sum(1)).ravel())
# ================= vat lieu
from node_builder import *
def skin_material(name,age,tone=(.80,.62,.50),sweat=.35,tattoo=None,mud=0.,scars=0.,pallor=0.):
    """tuoi 0 tre .. .5 trung nien .. 1 gia (tron 3 bo da). tong: nhan mau (ram nang). mo: do bong mo hoi. xam: anh hinh xam (rest xz) hoac None. bun: cao do dinh bun (m).
    pallor: da tái của người ốm nặng, 0 khoẻ .. 1 bạc hẳn; bớt cả sắc đỏ thấm qua da, nếu không vùng tối hoá đỏ gạch."""
    m,z,out=new_material(name); S=people.MH+'/skins/'; T=[S+'young_asian_male/young_lightskinned_male_diffuse3.png',S+'middleage_asian_male/middleage_lightskinned_male_diffuse2.png',S+'old_asian_male/old_lightskinned_male_diffuse2.png']
    im=[]; uv=z.n('ShaderNodeUVMap').outputs[0]
    for f in T: n=z.n('ShaderNodeTexImage'); n.image=bpy.data.images.load(f,check_existing=True); n.interpolation='Cubic'; z.t.links.new(uv,n.inputs[0]); im.append(n.outputs[0])
    c=z.mix(min(1,age*2),im[0],im[1]) if age<=.5 else z.mix(age*2-1,im[1],im[2]); at=z.n('ShaderNodeAttribute'); at.attribute_name='rest'; r=at.outputs['Vector']; x,y,zz=z.xyz(r)
    no=lambda sc,de=3.,di=0.: z.noi(r,sc,de,di=di).outputs[0]
    c=z.mix(1.,c,tone,'MULTIPLY'); k=z.m('MULTIPLY',z.ss(no(26.),.42,.72),.35); c=z.mix(k,c,z.mix(1.,c,(1.12,.78,.70),'MULTIPLY')); k=z.m('MULTIPLY',z.ss(no(9.),.45,.75),.35); c=z.mix(k,c,z.mix(1.,c,(.72,.66,.62),'MULTIPLY'))      # do hong, chay nang loang
    if pallor: c=z.n('ShaderNodeHueSaturation',{'Color':c,'Saturation':1-pallor,'Value':1+.3*pallor}).outputs[0]
    mu=None
    if tattoo: c,mu=tattoo(z,c,x,y,zz)
    luminance=z.n('ShaderNodeRGBToBW'); z.t.links.new(z.mix(.5+.5*age,im[1],im[2]),luminance.inputs[0]); vo=z.n('ShaderNodeTexVoronoi'); vo.feature='SMOOTH_F1'; vo.inputs['Scale'].default_value=950.; z.t.links.new(r,vo.inputs['Vector']); vo2=z.n('ShaderNodeTexVoronoi'); vo2.feature='DISTANCE_TO_EDGE'; vo2.inputs['Scale'].default_value=860.; z.t.links.new(r,vo2.inputs['Vector'])
    h=z.m('ADD',z.m('MULTIPLY',luminance.outputs[0],.0030*(.35+age)),z.m('ADD',z.m('MULTIPLY',vo.outputs[0],.00009),z.m('ADD',z.m('MULTIPLY',z.ss(vo2.outputs[0],0.,.25),.00004),z.m('MULTIPLY',no(60.,5.),.0003))))
    bp=z.n('ShaderNodeBump',{'Strength':1.,'Distance':1.}); z.t.links.new(h,bp.inputs['Height']); ro=z.m('ADD',.40,z.m('MULTIPLY',no(38.,4.),.22))
    if mud: k=z.m('MULTIPLY',z.ss(z.m('ADD',zz,z.m('MULTIPLY',no(14.),.22)),mud+.13,mud),.92); c=z.mix(k,c,(.055,.040,.030)); ro=z.m('SUBTRACT',ro,z.m('MULTIPLY',k,.12))
    b=z.n('ShaderNodeBsdfPrincipled',{'Subsurface Weight':.16*(1-.5*pallor),'Subsurface Scale':.011,'Subsurface Radius':(1.,.32+.3*pallor,.16+.3*pallor),'Specular IOR Level':.5,'Coat Weight':sweat,'Coat Roughness':.28}); z.t.links.new(c,b.inputs['Base Color']); z.t.links.new(ro,b.inputs['Roughness']); z.t.links.new(bp.outputs[0],b.inputs['Normal']); z.t.links.new(bp.outputs[0],b.inputs['Coat Normal']); z.t.links.new(b.outputs[0],out); return m
def eye_material(color=(.055,.022,.008)):      # con nguoi thu tuc: 'mat' = toa do don vi quanh truc nhin (y am = phia truoc)
    m=bpy.data.materials.get('mat_AH')
    if m: return m
    m,z,out=new_material('mat_AH'); m.use_fake_user=True; at=z.n('ShaderNodeAttribute'); at.attribute_name='mat'; x,y,zz=z.xyz(at.outputs['Vector']); rr=z.m('SQRT',z.m('ADD',z.m('MULTIPLY',x,x),z.m('MULTIPLY',zz,zz))); an=z.m('ARCTAN2',zz,x)
    cb=z.n('ShaderNodeCombineXYZ'); z.t.links.new(z.m('MULTIPLY',an,7.),cb.inputs[0]); z.t.links.new(z.m('MULTIPLY',rr,5.),cb.inputs[1]); fi=z.noi(cb.outputs[0],2.4,4.).outputs[0]; ir=z.mix(z.ss(fi,.3,.7),tuple(q*.45 for q in color),tuple(min(1,q*3.0) for q in color)); ir=z.mix(z.ss(rr,.40,.53),ir,(.004,.003,.003)); ir=z.mix(z.ss(rr,.215,.19),ir,(.0015,.0015,.0015))
    vn=z.noi(at.outputs['Vector'],9.,5.).outputs[0]; sc=z.mix(z.m('MULTIPLY',z.ss(vn,.50,.62),.35),(.62,.55,.48),(.50,.16,.11)); sc=z.mix(z.ss(rr,.55,1.),sc,(.42,.20,.15)); c=z.mix(z.ss(rr,.52,.565),ir,sc); fr=z.ss(y,.05,-.05)
    b=z.n('ShaderNodeBsdfPrincipled',{'Roughness':.30,'Subsurface Weight':.05,'Subsurface Scale':.004,'Coat Weight':1.,'Coat Roughness':.015,'Coat IOR':1.45}); z.t.links.new(c,b.inputs['Base Color']); z.t.links.new(b.outputs[0],out); return m
def hair_material(name='toc_AH',do=.35):
    m=bpy.data.materials.get(name)
    if m: return m
    m,z,out=new_material(name); m.use_fake_user=True; b=z.n('ShaderNodeBsdfHairPrincipled'); b.parametrization='MELANIN'; b.inputs['Roughness'].default_value=.26; b.inputs['Radial Roughness'].default_value=.40; b.inputs['Melanin Redness'].default_value=do; b.inputs['Random Roughness'].default_value=.3; at=z.n('ShaderNodeAttribute'); at.attribute_name='sac'; z.t.links.new(at.outputs['Fac'],b.inputs['Melanin']); z.t.links.new(b.outputs[0],out); return m
# ================= toc rau: Curves that, bam be mat than (theo ca co mat lan xuong)
def _curves_group():
    g=bpy.data.node_groups.get('TocTheoDa')
    if g: return g
    g=bpy.data.node_groups.new('TocTheoDa','GeometryNodeTree'); g.use_fake_user=True; g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); a=g.nodes.new('NodeGroupInput'); d=g.nodes.new('GeometryNodeDeformCurvesOnSurface'); o=g.nodes.new('NodeGroupOutput'); g.links.new(a.outputs[0],d.inputs[0]); g.links.new(d.outputs[0],o.inputs[0]); return g
class Skin:      # tra cuu be mat than o tu the goc
    def __init__(s,b):
        s.b=b; me=b.data; gi=b.vertex_groups['body'].index; s.body={v.index for v in me.vertices if any(g.group==gi for g in v.groups)}; s.V=[v.co.copy() for v in me.vertices]; s.F=[p for p in me.polygons if all(i in s.body for i in p.vertices)]; s.T=[]; s.LP=[]
        for p in s.F:
            for j in range(1,len(p.vertices)-1): s.T.append((p.vertices[0],p.vertices[j],p.vertices[j+1])); s.LP.append((p.loop_start,p.loop_start+j,p.loop_start+j+1))
        s.bvh=BVHTree.FromPolygons(s.V,s.T); s.uv=me.uv_layers.active; J={}
        for g in b.vertex_groups:
            if g.name.startswith('joint-') and any(q in g.name for q in('eye','mouth','jaw','head')): J[g.name[6:]]=[]
        idx={b.vertex_groups['joint-'+k].index:k for k in J}
        for v in me.vertices:
            for g in v.groups:
                if g.group in idx: J[idx[g.group]].append(v.co)
        s.J={k:sum(q,Vector())/len(q) for k,q in J.items() if q}; vs=[s.V[i] for i in s.body]; zt=max(v.z for v in vs); h=[v for v in vs if v.z>zt-.12]; s.zt=zt; s.cy=(min(v.y for v in h)+max(v.y for v in h))/2; s.rx=(max(v.x for v in h)-min(v.x for v in h))/2; s.ry=(max(v.y for v in h)-min(v.y for v in h))/2; s.cc=Vector((0,s.cy,zt-.095)); s.rs=max(v.x for v in vs if v.z>zt-.075); s.find_landmarks()
    def find_landmarks(s):      # moc tren duong giua mat: mui, moi, cam (quet tia theo z)
        ez=s.J['l-eye'].z; Z=np.arange(ez-.005,ez-.155,-.0015); Y=[]
        for z in Z: h=s.front(0.,z)[0]; Y.append(h.y if h else 9)
        Y0=np.array(Y)
        for ker in([.2]*5,[.25,.5,.25],[1.]):      # moi mong: bot lam min cho toi khi thay du cac moc
            h_=len(ker)//2; Y=np.convolve(np.pad(Y0,h_,'edge') if h_ else Y0,ker,'valid'); i=int(np.argmin(Y[:int(.06/.0015)])); E=[]      # chop mui
            for j in range(i+2,len(Z)-2):
                if (Y[j]-Y[j-1])*(Y[j+1]-Y[j])<=0 and (not E or j-E[-1]>2): E.append(j)
            if len(E)>=4: break
        else: E=[i+q for q in(10,18,24,27,35,41)]
        s.M=dict(nose=Z[i],philtrum=Z[E[0]],upper_lip=Z[E[1]],mouth=Z[E[2]],lower_lip=Z[E[3]],crease=Z[E[4]] if len(E)>4 else Z[E[3]]-.012,chin=Z[E[5]] if len(E)>5 else Z[E[3]]-.03); print('moc mat',{k:round(ez-v,4) for k,v in s.M.items()},flush=True)
    def ray(s,o,d): return s.bvh.ray_cast(Vector(o),Vector(d))
    def front(s,x,z): r=s.bvh.ray_cast(Vector((x,-1,z)),Vector((0,1,0))); return r
    def uvw(s,p):
        q,n,i,_=s.bvh.find_nearest(p); a,b,c=(s.V[k] for k in s.T[i]); v0,v1,v2=b-a,c-a,q-a; d00,d01,d11,d20,d21=v0.dot(v0),v0.dot(v1),v1.dot(v1),v2.dot(v0),v2.dot(v1); D=d00*d11-d01*d01 or 1e-12; v=(d11*d20-d01*d21)/D; w=(d00*d21-d01*d20)/D; U=[s.uv.data[l].uv for l in s.LP[i]]; return U[0]*(1-v-w)+U[1]*v+U[2]*w
def strand_curves(name,skin,S,r,material,shade=.95,grey=0.,rnd=None,anchor=None,root=1.):
    """S: danh sach soi (moi soi list Vector, goc truoc). r: ban kinh goc. bac: ti le soi bac.
    root: sợi ở sát da mảnh còn bao nhiêu phần, để chân tóc không thành mép dày."""
    rg=np.random.default_rng(7); c=bpy.data.hair_curves.new(name); n=[len(q) for q in S]; c.add_curves(n); P_=np.array([p[:] for q in S for p in q],'f4'); c.attributes['position'].data.foreach_set('vector',P_.ravel()); t=np.concatenate([np.linspace(0,1,k) for k in n]); q=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT'); q.data.foreach_set('value',(r*(1-.85*t**2)*(root+(1-root)*np.minimum(1,t*5))).astype('f4'))
    w=rg.random(len(S)); sc=np.where(w<grey,rg.uniform(.02,.16,len(S)),np.clip(rg.normal(shade,.05,len(S)),0,1)).astype('f4'); a=c.attributes.new('sac','FLOAT','CURVE'); a.data.foreach_set('value',sc); u=c.attributes.new('surface_uv_coordinate','FLOAT2','CURVE'); u.data.foreach_set('vector',np.array([(anchor if anchor is not None and i>=anchor[2] else skin.uvw(q[0]))[:2] for i,q in enumerate(S)],'f4').ravel())
    c.surface=skin.b; c.surface_uv_map=skin.uv.name; c.materials.append(material); o=bpy.data.objects.new(name,c); bpy.context.collection.objects.link(o); skin.b.add_rest_position_attribute=True; m=o.modifiers.new('theo','NODES'); m.node_group=_curves_group(); return o
HAIRLINE=[(0,-.031),(12,-.029),(26,-.020),(38,-.027),(50,-.050),(58,-.078),(66,-.112),(73,-.138),(82,-.146),(89,-.116),(104,-.112),(110,-.148),(135,-.186),(180,-.200)]      # duong chan toc: (goc tu tran, do sau duoi dinh dau)
def _hairline(a):
    for (x0,y0),(x1,y1) in zip(HAIRLINE,HAIRLINE[1:]):
        if a<=x1: return y0+(y1-y0)*(a-x0)/(x1-x0)
    return HAIRLINE[-1][1]
def _scalp_point(skin,an,t,z0=0.):      # huong tren da dau: an quanh dau (0 = tran), t: 0 chan toc .. 1 dinh bui
    a=abs((math.degrees(an)+180)%360-180); return Vector((math.sin(an)*skin.rx,-math.cos(an)*skin.ry,skin.zt+_hairline(a)+z0-skin.cc.z)).normalized()
def _ellipse_distance(skin,d):      # ban kinh so theo huong d; chan vanh tai bang elip
    r=skin.ray(skin.cc+d*.4,-d)[0]; e=1/math.sqrt((d.x/(skin.rs+.003))**2+(d.y/(skin.ry+.012))**2+(d.z/.125)**2); return .1 if not r else min((r-skin.cc).length,e) if abs(d.x)>.55 else (r-skin.cc).length
def _topknot_seat(skin):      # cho ngoi cua bui toc: sat da dau that, hoi lui sau dinh
    y=skin.cy+.036; h=skin.bvh.ray_cast(Vector((0,y,skin.zt+.2)),Vector((0,0,-1)))[0]; return Vector((0,y,h.z+.001))
def _anchor(skin,p):
    """UV ở giữa mặt lưới ngay dưới p. Rơi đúng mép nối UV thì nút bám tóc không tìm ra mặt nào, cả búi tóc đứng lại ở tư thế gốc."""
    face=skin.bvh.ray_cast(p+Vector((0,0,.2)),Vector((0,0,-1)))[2]
    return skin.uvw(sum((skin.V[i] for i in skin.T[face]),Vector())/3)
def topknot_tie(rig,skin,color=(.105,.013,.011)):      # day vai quan hai vong o chan bui
    G=armor.Merger(types.SimpleNamespace(rig=rig),rig.name+'_daybui',people.flat_mat('day_bui',color,.75)); c=_topknot_seat(skin); q=np.linspace(0,2*math.pi,36,endpoint=False); e=np.linspace(0,2*math.pi,9)
    for z0 in(.0018,.0066): G.add(np.concatenate([np.stack([c.x+np.sin(q)*(.0205+.0027*math.cos(t)),c.y-np.cos(q)*(.0205+.0027*math.cos(t)),q*0+c.z+z0+.0027*math.sin(t)],-1) for t in e]),armor.grid_faces(36,9,True),None,[('head',1.)])
    return G.build()
def _hairline_waver(an):
    """Chân tóc thật không thẳng: nhấp nhô vài milimét, không đều. an: góc quanh đầu; trả về độ lệch cao, mét."""
    return .0030*math.sin(an*9)+.0024*math.sin(an*22+1.3)+.0017*math.sin(an*39+.6)
def topknot(name,skin,rnd,n=15000,grey=0.):      # toc chai nguoc, bui tren dinh dau (tranh 1363: vua bui toc)
    bun=_topknot_seat(skin); db=(bun-skin.cc).normalized(); S=[]
    for _ in range(n):
        an=rnd.random()*math.tau; d0=_scalp_point(skin,an,0,.007-abs(rnd.gauss(0,.0085))+_hairline_waver(an)); th=d0.angle(db); t0=max(0,rnd.random()*1.25-.35)*.75; h1=rnd.uniform(.0015,.0050); lo=rnd.gauss(0,.0016) if rnd.random()>.05 else rnd.gauss(0,.007); Q=[]; ph=rnd.random()*6
        for i in range(9):
            u=i/8; t=t0+(1-t0)*u; d=((d0*math.sin((1-t)*th)+db*math.sin(t*th))/math.sin(th)).normalized(); sd=Vector((math.cos(an),math.sin(an),0)); Q.append(skin.cc+d*(_ellipse_distance(skin,d)+(-.0003 if i==0 else .0006+h1*math.sin(math.pi*min(1,u*1.1+.02))**.6))+sd*(lo*math.sin(u*math.pi)+.0008*math.sin(u*9+ph)))
        S.append(Q)
    n0=len(S); u0=_anchor(skin,bun); anchor=(u0[0],u0[1],n0)
    for _ in range(2600):
        a=rnd.random()*6.283; b_=rnd.uniform(.5,1.2)*rnd.choice((1,1,1,-1)); r0=rnd.uniform(.0195,.0255); S.append([bun+Vector((math.cos(a+k*.5*b_)*r0*r_,math.sin(a+k*.5*b_)*r0*r_,-.003+.0068*k)) for k,r_ in enumerate((.76,.90,1.10,1.15,1.03,.72,.24))])
    return strand_curves(name+'_toc',skin,S,.00016,hair_material(),grey=grey,anchor=anchor,root=.45)
def hairline_down(name,skin,rnd,n=5200,grey=0.):
    """Tóc tơ dọc chân tóc: mảnh, ngắn, thưa dần xuống trán và thái dương. Thiếu lớp này thì mép tóc thẳng như mép mũ."""
    bun=_topknot_seat(skin); db=(bun-skin.cc).normalized(); S=[]
    while len(S)<n:
        an=rnd.uniform(-1.75,1.75); drop=abs(rnd.gauss(0,.0095)); d0=_scalp_point(skin,an,0,.003+_hairline_waver(an)-drop); th=d0.angle(db)
        reach=rnd.uniform(.008,.024)*(1-.6*min(1,drop/.022))/(th*.1); lean=rnd.gauss(0,.0022); side=Vector((math.cos(an),math.sin(an),0)); lift=rnd.uniform(.0006,.0022)
        S.append([skin.cc+(d:=((d0*math.sin((1-t)*th)+db*math.sin(t*th))/math.sin(th)).normalized())*(_ellipse_distance(skin,d)-.0003+lift*math.sin(u*2.4))+side*(lean*u*u) for u in(0,.25,.5,.75,1) for t in(u*reach,)])
    return strand_curves(name+'_toc_to',skin,S,.00009,hair_material(),grey=grey)
def cropped_hair(name,skin,rnd,length=.060,n=15000,grey=0.):      # toc cat ngang tai (tranh 1363: phu khieng vong)
    S=[]
    for _ in range(n):
        an=rnd.random()*math.tau; d0=_scalp_point(skin,an,0,rnd.uniform(-.004,.004)); db=Vector((0,.12,1)).normalized(); th=d0.angle(db); t=rnd.random()**.8; d=((d0*math.sin((1-t)*th)+db*math.sin(t*th))/math.sin(th)).normalized(); r0=_ellipse_distance(skin,d); p=skin.cc+d*(r0-.0005); L=length*rnd.uniform(.75,1.15)*(1. if abs((math.degrees(an)+180)%360-180)>35 else .62); outward=Vector((d.x,d.y,0)); outward=(outward.normalized() if outward.length>.05 else Vector((rnd.gauss(0,1),rnd.gauss(0,1),0)).normalized()); v=(d*.30+outward*.60+Vector((rnd.gauss(0,.18),rnd.gauss(0,.18)+(.35 if d.y<-.1 and abs(d.x)<.6 else 0)*0,-.10))).normalized(); Q=[p]; looseness=rnd.random()
        for i in range(7):
            v=(v+Vector((rnd.gauss(0,.05),rnd.gauss(0,.05),-.42))).normalized(); p=p+v*(L/7); w=p-skin.cc; dd=w.normalized(); m=_ellipse_distance(skin,dd)+.0015+.0075*looseness*min(1,(i+1)/3)
            if w.length<m: p=skin.cc+dd*m; v=(p-Q[-1]).normalized()
            Q.append(p)
        S.append(Q)
    return strand_curves(name+'_toc',skin,S,.00019,hair_material(),grey=grey)
def eyebrows(name,skin,rnd,density=1.,slant=.5,grey=0.,n=620):      # long may 'luoi kiem': dam trong, vuot nguoc ra ngoai
    S=[]
    for sg,k in((1,'l-eye'),(-1,'r-eye')):
        e=skin.J[k]
        for _ in range(int(n*density)):
            u=rnd.random()**.9; x=sg*(.0135+u*.0425); zc=e.z+.0165+.0075*math.sin(min(1,u*1.35)*math.pi*.5)*(.6+slant)+(-.0055*max(0,u-.72)/.28); w=.0050*(1-u*.70)*density**.4*(.75+.5*rnd.random()); h=skin.front(x,zc+rnd.uniform(-1,1)*w)
            if not h[0]: continue
            L=rnd.uniform(.0065,.0105)*(1.05-.35*u); up=.62*(1-u)**1.4+.08; d=Vector((sg*1.,.0,up)); d=(d-h[1]*d.dot(h[1])).normalized(); S.append([h[0]+d*(L*t)+h[1]*(.0002+.0016*math.sin(t*2.6))+Vector((0,0,-.0014*t*t*L/.008)) for t in(0,.33,.66,1)])
    return strand_curves(name+'_may',skin,S,.00013,hair_material(),grey=grey)
def beard(name,skin,rnd,goatee=0.,moustache=0.,sideburns=0.,stubble=0.,grey=0.):
    """cam: dai chom rau cam (m); ria: dai ria mep (m); quai: rau quai ham ngan (m); lun: mat do rau lun."""
    S=[]; mz=skin.M['mouth']; ch=skin.front(0,skin.M['chin'])[0]
    def root(x,z): return skin.front(x,z)
    n=int(1500*min(1,goatee/.05)) if goatee else 0
    for _ in range(n):
        u=max(-1.7,min(1.7,rnd.gauss(0,.62))); h=root(u*.0165,ch.z+rnd.uniform(-.010,.011)+abs(u)*.003)
        if not h[0]: continue
        L=goatee*(1-min(.72,abs(u)*.42))*rnd.uniform(.72,1.08); f=rnd.gauss(0,1); xx=h[0].x; S.append([h[0]+Vector((-xx*.75*t**1.3+f*.0035*t*math.sin(t*3),-.011*math.sin(min(1,t*2.2)*1.57)+.012*t*t,-L*t+.004*math.sin(t*1.5))) for t in(0,.08,.2,.36,.54,.72,.87,1)])
    for _ in range(int(430*min(1,moustache/.03)) if moustache else 0):
        sg=rnd.choice((-1,1)); t0=rnd.random(); h=root(sg*(.0025+.0225*t0),skin.M['philtrum']*.55+skin.M['upper_lip']*.45-.0050*t0**1.5+rnd.gauss(0,.0016))
        if not h[0]: continue
        L=moustache*(.45+.75*t0)*rnd.uniform(.75,1.1); S.append([h[0]+Vector((sg*(L*.62*t-.10*L*t*t),-.0042*math.sin(min(1,t*1.8)*1.57)+.010*t*t,-L*(.22*t+.78*t*t))) for t in(0,.15,.32,.52,.75,1)])
    for _ in range(int(2600*stubble+(2600 if sideburns else 0))):
        a=rnd.gauss(0,.55); x=math.sin(a)*.068; zz=rnd.uniform(-.062,.020) if abs(x)>.034 else rnd.uniform(-.060,-.014); o=Vector((0,ch.y+.075,mz+zz)); d=Vector((math.sin(a*1.7),-math.cos(a*1.7),0)); h=skin.ray(o+d*.3,-d)
        if not h[0] or h[0].z>mz+.012+.05*max(0,abs(h[0].x)-.045)*20: continue
        L=(sideburns*rnd.uniform(.6,1.2) if sideburns and rnd.random()<.6 else rnd.uniform(.0008,.0026)); d=(Vector((0,0,-1))+h[1]*(.55 if L<.004 else .30)+Vector((rnd.gauss(0,.15),0,0))).normalized(); S.append([h[0]+d*L*t+Vector((0,0,-.2*L*t*t)) for t in(0,.5,1)])
    short=np.array([(q[-1]-q[0]).length<.004 for q in S]); return strand_curves(name+'_rau',skin,S,.00012,hair_material(),grey=np.where(short,max(0.,grey-.6),grey if grey>.8 else grey*.6)) if S else None      # rau lun bac bat nang nguoc thanh dom trang
# ================= ghep
SKINS={}
CHARACTERS={
 'thd':dict(build=(.66,.78,.50,.62),age=.62,tone=(.80,.65,.55),grey=.42,hair='topknot',beard=dict(goatee=.105,moustache=.045,stubble=.25),brows=1.15,
  shape={'head-rectangular':.40,'LR-cheek-bones-incr':.75,'LR-cheek-inner-decr':.55,'LR-cheek-volume-decr':.45,'chin-width-incr':.35,'chin-prominent-incr':.35,'chin-bones-incr':.55,'eyebrows-trans-forward':.65,'eyebrows-angle-up':.35,'eyebrows-trans-down':.25,'LR-eye-bag-incr':.45,'LR-eye-scale-incr':.35,'nose-hump-incr':.35,'nose-scale-vert-incr':.25,'nose-width2-decr':.2,'nose-scale-depth-incr':.25,'mouth-laugh-lines-in':.7,'mouth-scale-horiz-incr':.25,'mouth-lowerlip-volume-decr':.2,'forehead-temple-decr':.3,'neck-scale-horiz-incr':.45,'neck-scale-depth-incr':.3,'torso-vshape-incr':.55,'measure-shoulder-dist-incr':.55}),
 'yk':dict(build=(.46,1.,.30,.58),age=.12,tone=(.66,.47,.35),hair='cropped',beard=dict(stubble=.35),brows=1.1,shape={'head-square':.35,'LR-cheek-bones-incr':.8,'LR-cheek-inner-decr':.7,'LR-cheek-volume-decr':.5,'chin-prominent-incr':.45,'chin-width-incr':.3,'chin-bones-incr':.5,'eyebrows-trans-forward':.6,'LR-eye-scale-incr':.45,'nose-width2-incr':.25,'nose-volume-incr':.1,'mouth-scale-horiz-incr':.3,'mouth-lowerlip-volume-incr':.2,'torso-vshape-incr':1.,'torso-muscle-pectoral-incr':.7,'torso-muscle-dorsi-incr':.8,'measure-waist-circ-decr':.5,'measure-shoulder-dist-incr':.5,'neck-scale-horiz-incr':.5}),
 'dt':dict(build=(.54,1.,.72,.68),age=.35,tone=(.60,.43,.33),hair='cropped',beard=dict(sideburns=.016,moustache=.012,stubble=1.),brows=1.5,shape={'head-square':.8,'head-scale-horiz-incr':.35,'LR-cheek-bones-incr':.5,'chin-width-incr':.9,'chin-prominent-incr':.4,'chin-jaw-drop-incr':.2,'eyebrows-trans-forward':.9,'eyebrows-trans-down':.35,'LR-eye-scale-incr':.25,'nose-width2-incr':.55,'nose-volume-incr':.45,'nose-hump-incr':.3,'mouth-scale-horiz-incr':.45,'neck-scale-horiz-incr':1.,'neck-scale-depth-incr':.9,'torso-scale-horiz-incr':.5,'torso-scale-depth-incr':.45,'torso-muscle-pectoral-incr':1.,'torso-muscle-dorsi-incr':1.,'measure-shoulder-dist-incr':1.}),
 'l1':dict(build=(.50,.85,.42,.52),age=.25,tone=(.70,.51,.39),hair='cropped',beard=dict(moustache=.014,goatee=.022,stubble=.5),shape={'head-oval':.4,'LR-cheek-bones-incr':.6,'LR-cheek-inner-decr':.5,'chin-prominent-incr':.3,'eyebrows-angle-up':.5,'eyebrows-trans-forward':.5,'LR-eye-scale-incr':.35,'nose-width2-incr':.3,'torso-vshape-incr':.8,'torso-muscle-pectoral-incr':.5}),
 'l2':dict(build=(.40,.80,.34,.46),age=.0,tone=(.78,.58,.45),hair='cropped',shape={'head-triangular':.4,'LR-cheek-bones-incr':.5,'chin-width-decr':.2,'LR-eye-scale-incr':.6,'nose-width2-incr':.15,'mouth-scale-horiz-incr':.2,'torso-vshape-incr':.7}),
 'l3':dict(build=(.62,.86,.55,.50),age=.55,tone=(.62,.45,.35),hair='cropped',grey=.18,beard=dict(goatee=.045,moustache=.022,sideburns=.010,stubble=.8),brows=1.3,shape={'head-rectangular':.5,'LR-cheek-bones-incr':.9,'LR-cheek-volume-decr':.6,'chin-width-incr':.5,'eyebrows-trans-forward':.8,'LR-eye-bag-incr':.4,'LR-eye-scale-incr':.2,'nose-hump-incr':.5,'nose-width2-incr':.4,'mouth-laugh-lines-in':.8,'torso-vshape-incr':.5}),
 'l4':dict(build=(.48,.95,.50,.66),age=.20,tone=(.72,.52,.40),hair='topknot',beard=dict(moustache=.016,stubble=.7),brows=1.2,shape={'head-square':.6,'LR-cheek-bones-incr':.4,'chin-width-incr':.6,'chin-cleft-incr':.4,'eyebrows-trans-forward':.6,'LR-eye-scale-incr':.35,'nose-width2-incr':.35,'nose-point-up':.2,'mouth-scale-horiz-incr':.35,'mouth-lowerlip-volume-incr':.3,'torso-vshape-incr':.8,'torso-muscle-pectoral-incr':.8}),
 'tuan':dict(build=(.44,.72,.42,.62),age=.10,tone=(.88,.74,.65),hair='topknot',beard=dict(moustache=.007,stubble=.12),brows=.9,slant=.3,shape={'head-rectangular':.35,'LR-cheek-bones-incr':.6,'LR-cheek-inner-decr':.35,'chin-width-incr':.25,'chin-prominent-incr':.3,'chin-bones-incr':.45,'eyebrows-trans-forward':.45,'eyebrows-angle-up':.3,'LR-eye-scale-incr':.45,'nose-hump-incr':.25,'nose-scale-vert-incr':.2,'nose-width2-decr':.2,'mouth-scale-horiz-incr':.15,'neck-scale-horiz-incr':.25,'torso-vshape-incr':.5}),
 'anh':dict(brows=.65,slant=.0,build=(.42,.60,.40,.60),age=.08,tone=(.92,.79,.70),hair='topknot',beard=dict(moustache=.012,stubble=.08),shape={'head-rectangular':.3,'LR-cheek-bones-incr':.55,'LR-cheek-inner-decr':.25,'chin-prominent-incr':.3,'chin-width-decr':.1,'LR-eye-scale-incr':.6,'nose-scale-vert-incr':.3,'nose-width2-decr':.3,'nose-hump-incr':.15,'mouth-scale-horiz-incr':.05}),
 'thd_old':dict(build=(.88,.55,.34,.60),age=.95,tone=(.86,.73,.65),pallor=.45,hair='topknot',grey=.93,beard=dict(goatee=.150,moustache=.060,sideburns=.02,stubble=.3),brows=1.3,shape={'head-rectangular':.40,'LR-cheek-bones-incr':.85,'LR-cheek-inner-decr':.8,'LR-cheek-volume-decr':.7,'chin-width-incr':.25,'chin-prominent-incr':.35,'chin-bones-incr':.55,'eyebrows-trans-forward':.65,'eyebrows-angle-up':.25,'LR-eye-bag-incr':.8,'LR-eye-scale-incr':.25,'nose-hump-incr':.35,'nose-scale-vert-incr':.3,'nose-width2-decr':.2,'nose-scale-depth-incr':.25,'mouth-laugh-lines-in':1.,'mouth-lowerlip-volume-decr':.3,'mouth-upperlip-volume-decr':.3,'forehead-temple-decr':.5}),
 'k1':dict(brows=.85,slant=.15,build=(.62,.66,.55,.55),age=.42,tone=(.90,.77,.68),hair='topknot',beard=dict(goatee=.075,moustache=.030,stubble=.2),shape={'head-oval':.4,'LR-cheek-bones-incr':.4,'chin-prominent-incr':.2,'chin-width-incr':.2,'eyebrows-angle-up':.3,'LR-eye-scale-incr':.35,'nose-scale-vert-incr':.25,'nose-width2-decr':.1,'mouth-scale-horiz-incr':.1,'LR-eye-bag-incr':.3}),
 'k2':dict(brows=.7,slant=.05,build=(.46,.62,.42,.56),age=.12,tone=(.94,.81,.72),hair='topknot',beard=dict(goatee=.035,moustache=.018,stubble=.1),shape={'head-oval':.5,'LR-cheek-bones-incr':.5,'chin-prominent-incr':.25,'LR-eye-scale-incr':.55,'nose-scale-vert-incr':.2,'nose-width2-decr':.25,'mouth-scale-horiz-incr':.1}),
 'lieu':dict(brows=.8,slant=.1,build=(.64,.32,.18,.52),age=.55,tone=(.84,.76,.69),hair='topknot',grey=.25,beard=dict(goatee=.08,moustache=.032,sideburns=.008,stubble=.8),shape={'LR-cheek-bones-incr':1.,'LR-cheek-inner-decr':1.,'LR-cheek-volume-decr':1.,'LR-eye-bag-incr':.9,'eyebrows-trans-forward':.4,'chin-bones-incr':.5,'nose-hump-incr':.3,'forehead-temple-decr':.7,'mouth-laugh-lines-in':.8}),
}
def silver_scalp(body,skin,material,pale=(.50,.37,.30)):
    """Ảnh da gốc vẽ sẵn chân tóc đen; dưới lớp tóc bạc thì phủ lại bằng màu da đầu nhạt, kẻo mái trước nhìn vẫn đen."""
    x,y,height=_coords(body.data).T
    angle=np.degrees(np.abs(np.arctan2(x/skin.rx,-(y-skin.cy)/skin.ry)))
    line=skin.zt+np.interp(angle,*np.array(HAIRLINE).T)
    cover=np.clip((height-line+.006)/.010,0,1).astype('f4')
    body.data.attributes.new('scalp','FLOAT','POINT').data.foreach_set('value',cover)
    tree=material.node_tree
    painted=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color']
    weight=tree.nodes.new('ShaderNodeAttribute'); weight.attribute_name='scalp'
    mix=tree.nodes.new('ShaderNodeMix'); mix.data_type='RGBA'; mix.inputs[7].default_value=(*pale,1)
    tree.links.new(weight.outputs['Fac'],mix.inputs[0]); tree.links.new(painted.links[0].from_socket,mix.inputs[6]); tree.links.new(mix.outputs[2],painted)
def silver_hair():
    """Tóc bạc tán sáng rộng hơn tóc đen và gần như không còn sắc tố: nhìn từ phía nào cũng ra màu bạc, không chỉ lúc ngược nắng."""
    material=bpy.data.materials.get('silver_hair')
    if material: return material
    material=hair_material().copy(); material.name='silver_hair'; material.use_fake_user=True
    tree=material.node_tree
    strand=next(n for n in tree.nodes if n.type=='BSDF_HAIR_PRINCIPLED')
    strand.inputs['Roughness'].default_value=.50; strand.inputs['Radial Roughness'].default_value=.72
    pigment=strand.inputs['Melanin']
    fade=tree.nodes.new('ShaderNodeMath'); fade.operation='MULTIPLY'; fade.inputs[1].default_value=.22
    tree.links.new(pigment.links[0].from_socket,fade.inputs[0]); tree.links.new(fade.outputs[0],pigment)
    return material
def character(name,M,pose_name='stand',pose_spec=None,seed=0,detail=True,tattoo=None,mud=0.,sweat=.35):
    b=body_mesh(name,M['build'],M['shape']); me=b.data; a=me.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',_coords(me).ravel()); rig=HS.add_builtin_rig(b,'game_engine'); rig.name=name; skin=Skin(b); rnd=random.Random(seed or name); parts=[]
    A=lambda t,p: (HS.add_mhclo_asset(os.path.join(people.MH,p),b,asset_type=t,subdiv_levels=1 if t=='Teeth' else 0),os.path.join(people.MH,p))
    ey=A('Eyes','eyes/high-poly/high-poly.mhclo')[0]; parts+=[A('Eyelashes','eyelashes/eyelashes01/eyelashes01.mhclo'),A('Teeth','teeth/teeth_base/teeth_base.mhclo'),A('Tongue','tongue/tongue01/tongue01.mhclo')]; face_shapes(b,parts); eyeballs(ey,skin)
    if tattoo: map_tattoos(rig,b,skin,**(tattoo if isinstance(tattoo,dict) else {})); tattoo=tattoo_ink
    b.data.materials.clear(); b.data.materials.append(skin_material(name+'_da',M['age'],M['tone'],sweat,tattoo,mud,pallor=M.get('pallor',0.)))
    s=b.modifiers.new('sub','SUBSURF'); s.levels=s.render_levels=2 if detail else 1
    grey=M.get('grey',0.); silver_scalp(b,skin,b.data.materials[0]) if grey>.9 else None; H=[{'topknot':topknot,'cropped':cropped_hair}[M['hair']](name,skin,rnd,grey=grey*.8 if grey<.9 else .985)] if M.get('hair') else []; H+=[hairline_down(name,skin,rnd,grey=grey*.8 if grey<.9 else .985)] if M.get('hair')=='topknot' else []
    [setattr(k,'value',0.) for o in(b,ey,*[q[0] for q in parts]) for k in o.data.shape_keys.key_blocks[1:]]
    H+=[eyebrows(name,skin,rnd,M.get('brows',1.),M.get('slant',.5),grey*.5 if grey<.9 else .86)]; q=beard(name,skin,rnd,grey=grey,**M['beard']) if M.get('beard') else None; H+=[q] if q else []; topknot_tie(rig,skin) if M.get('hair')=='topknot' else None
    for h in H: h.parent=rig
    if grey>.9:
        for h in H: h.data.materials[0]=silver_hair()
    rig['AH']=name; SKINS[name]=skin; people.pose(rig,pose_spec or people.POSES[pose_name]); people.ground(rig); return rig
def eyeballs(ey,skin):      # nhan cau: toa do 'mat' quanh tung con mat + key liec
    V=_coords(ey.data); U=np.zeros_like(V); ey['tam']=0; K={k:V.copy() for k in('look_side','look_up')}
    for sg in(1,-1):
        i=np.where(V[:,0]*sg>0)[0]; c=np.array([(V[i,0].min()+V[i,0].max())/2,0,(V[i,2].min()+V[i,2].max())/2]); r=(V[i,2].max()-V[i,2].min())/2; c[1]=V[i,1].min()+r*1.03; q=V[i]-c; U[i]=q/r; a=rad(25); R=lambda ax: np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]) if ax=='z' else np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]])
        K['look_side'][i]=q@R('z').T+c; K['look_up'][i]=q@R('x').T+c
    at=ey.data.attributes.new('mat','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',U.astype('f4').ravel()); ey.shape_key_add(name='Basis')
    for k,v in K.items(): q=ey.shape_key_add(name=k,from_mix=False); q.slider_min=-1; q.data.foreach_set('co',v.astype('f4').ravel())
    ey.data.materials.clear(); ey.data.materials.append(eye_material()); ey.name=ey.name+'_NHANCAU'
def _shape_meshes(rig): return [o for o in rig.children_recursive if o.type=='MESH' and o.data.shape_keys]
def express(rig,keys):
    """keys [(khung, dict(quyet=.8,...))]: dat bieu cam; key khong nhac toi = 0."""
    for o in _shape_meshes(rig):
        kb=o.data.shape_keys.key_blocks
        for f,d in keys:
            for e in EXPRESSIONS:
                if e in kb and e!='eyes_shut': kb[e].value=d.get(e,0.); kb[e].slider_max=2.; kb[e].keyframe_insert('value',frame=f)
def gaze(rig,keys):      # [(khung,(ngang,doc))] -1..1 ~ 25 do; ngang + = nhin sang trai nhan vat
    for o in _shape_meshes(rig):
        kb=o.data.shape_keys.key_blocks
        if 'look_side' not in kb: continue
        for f,(a,b) in keys: kb['look_side'].value=a; kb['look_up'].value=b; kb['look_side'].keyframe_insert('value',frame=f); kb['look_up'].keyframe_insert('value',frame=f)
def blink(rig,nf,seed=0,interval=95):      # chop mat ngau nhien, nhanh dong cham mo
    rg=random.Random(seed); f=rg.randint(8,60); L=[]
    while f<nf: L.append(f); f+=int(rg.uniform(.55,1.5)*interval)
    for o in _shape_meshes(rig):
        k=o.data.shape_keys.key_blocks.get('eyes_shut')
        if not k: continue
        k.value=0; k.keyframe_insert('value',frame=1)
        for f in L:
            for g,v in((f,0),(f+2,1),(f+3,1),(f+7,0)): k.value=v; k.keyframe_insert('value',frame=g)

import armor
def skin_of(rig): return SKINS[rig['AH']]
# ================= hinh xam: 'thai long' (rong o bung, lung, dui) va hai chu Sat That o bap tay (Toan thu q.5, q.6)
def map_tattoos(rig,b,skin,belly=True,back=True,thighs=True,arms=True):      # toa do hinh xam tren tung dinh: xamA (minh: u,v,mat na) xamB (dui) xamC (tay)
    k=armor.BodyFrame(rig,skin); n=len(skin.V); A=np.zeros((n,3),'f4'); L=np.zeros((n,3),'f4'); D=np.zeros((n,3),'f4'); T=np.zeros((n,3),'f4'); W=[k.w[i][0][0] if k.w[i] else '' for i in range(n)]; z0,z1=k.hip_z+.02,k.shoulder_z+.01
    for i in skin.body:
        v=skin.V[i]; w=W[i]
        if w[:5] in('spine','pelvi','clavi'):
            f=v.y<k.yc(v.z)+.01; u=.5+v.x/.40; q=(z1-v.z)/(z1-z0)
            if f and belly: A[i]=(u,q,1)
            if not f and back: L[i]=(u,q,1)
        for s in 'lr':
            for bone,X,on in(('thigh_'+s,D,thighs),('upperarm_'+s,T,arms)):
                a,e=k.B[bone]; ax=(e-a); l=ax.length; ax=ax/l; p=v-a; t=p.dot(ax)/l
                if not on or w!=bone: continue
                r=(p-ax*(t*l)); sg=1 if s=='l' else -1; e1=Vector((sg*1.,-.75,0)) if bone[0]=='t' else Vector((sg*-.14,-1.,0.)); e1=(e1-ax*e1.dot(ax)).normalized(); e2=ax.cross(e1)*sg; ph=math.atan2(r.dot(e2),r.dot(e1)); X[i]=(.5+ph/3.9,t*1.02-.02,1) if bone[0]=='t' else (.5-ph/1.55,1-(t-.36)/.50,1)      # hai chữ Sát Thát ở mặt trước bắp tay, đứng thẳng khi tay giơ lên thề
    for nm,X in(('xamA',A),('xamL',L),('xamD',D),('xamT',T)): a=b.data.attributes.new(nm,'FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',X.ravel())
def tattoo_ink(z,c,x,y,zz):
    HVd=armor.PATTERN_DIR; tone=None
    for nm,f,strength in(('xamA','dragon_front',.88),('xamL','dragon_back',.88),('xamD','dragon_thigh',.88),('xamT','sat_that',.94)):
        at=z.n('ShaderNodeAttribute'); at.attribute_name=nm; u,v,m=z.xyz(at.outputs['Vector']); im=z.img(HVd+f+'.png',z.com(u,z.m('SUBTRACT',1.,v),0.),'Non-Color','Cubic','EXTEND'); inside=z.m('MULTIPLY',z.m('MULTIPLY',z.ss(u,.0,.02),z.ss(u,1.,.98)),z.m('MULTIPLY',z.ss(v,.0,.02),z.ss(v,1.,.98))); k=z.m('MULTIPLY',z.m('MULTIPLY',z.m('SUBTRACT',1.,im),z.ss(m,.90,.99)),z.m('MULTIPLY',inside,strength)); tone=k if tone is None else z.m('MAXIMUM',tone,k)
    no=z.noi(z.com(x,y,zz),120.,4.).outputs[0]; k=z.m('MULTIPLY',tone,z.m('ADD',.72,z.m('MULTIPLY',no,.5)),cl=True); return z.mix(k,c,(.012,.020,.030)),None
def boots(rig,skin,k,material=None,toe=.012):      # hia: than loft quanh ban chan, de dung, mui hoi hat, ong hia vao trong xa cap
    G=armor.Merger(k,rig.name+'_hia',material or armor.leather_material()); De=armor.Merger(k,rig.name+'_de',people.flat_mat('de_hia',(.028,.022,.018),.9))
    for s in 'lr':
        sg=1 if s=='l' else -1; an=k.B['foot_'+s][0]; I=[i for i in skin.body if skin.V[i].x*sg>0 and skin.V[i].z<an.z*1.02 and k.w[i] and k.w[i][0][0][:4] in('foot','ball')]; Q=np.array([skin.V[i][:] for i in I]); y0,y1=Q[:,1].min(),Q[:,1].max(); n=26; R=[]; rg=np.linspace(0,1,17)
        for t in rg:
            y=y1+.010+(y0-.020-y1-.010)*t; m=np.abs(Q[:,1]-np.clip(y,y0+.012,y1-.008))<.014; q=Q[m]; x0,x1=q[:,0].min(),q[:,0].max(); h=min(q[:,2].max(),an.z*1.02); taper=math.sqrt(max(.02,1-max(0,(t-.86)/.14)**2))*math.sqrt(max(.05,1-max(0,(.07-t)/.07)**2)); R.append(((x0+x1)/2,y,(x1-x0)/2*taper+.009*taper,(h+.012)*(.45+.55*taper)+toe*max(0,t-.8)/.2))
        c=np.array(R); 
        for a_ in(0,2,3): c[:,a_]=np.convolve(np.pad(c[:,a_],1,'edge'),[.25,.5,.25],'valid')
        a=np.linspace(0,2*math.pi,n,endpoint=False); V=[]
        for x,y,w,h in c: V+=[(x+w*math.copysign(abs(math.sin(b))**.75,math.sin(b)),y,h*.5+h*.5*math.copysign(abs(math.cos(b))**(.80 if math.cos(b)>0 else .45),math.cos(b))) for b in a]
        W=[('foot_'+s,.8),('ball_'+s,.2)] if 'ball_'+s in k.B else [('foot_'+s,1.)]; G.add(V,armor.grid_faces(n,len(c),True)+[tuple(range(n))[::-1],tuple(range((len(c)-1)*n,len(c)*n))],None,W); De.add([(x+(w+.004)*math.sin(b),y,(-.004 if math.cos(b)<0 else .014)) for x,y,w,h in c for b in a],armor.grid_faces(n,len(c),True),None,W)
        T=[(.80,.016),(.90,.016),(.98,.020),(1.04,.024)]; G.add(np.concatenate([k.limb('calf_'+s,np.full(n,t),a,o)[0] for t,o in T]),armor.grid_faces(n,len(T),True),None,[('calf_'+s,.75),('foot_'+s,.25)])
    return [G.build(0,1),De.build()]
def scarf(rig,skin,k,color=(.34,.012,.012)):      # khan quang co: vai cuon nhieu lop quanh co
    B=k.B['neck_01']; c=np.array(B[0])+[0,-.004,.022]; n=84; m=14; V=[]; rg=random.Random(4); ph=[rg.uniform(0,6) for _ in range(4)]
    for j in range(m):
        f=2*math.pi*j/m
        for i in range(n): a=2*math.pi*i/n; r0=.079+.010*math.cos(a); d=.024+.006*math.sin(3*a+ph[0])+.0075*math.sin(5*f+2*a+ph[1])+.003*math.sin(9*a+ph[2]); V.append((c[0]+math.sin(a)*(r0+d*math.cos(f)),c[1]-math.cos(a)*(r0*1.06+d*math.cos(f)),c[2]+d*1.35*math.sin(f)-.022*math.cos(a)+.006*math.sin(2*a+ph[3])))
    F=[(j*n+i,j*n+(i+1)%n,((j+1)%m)*n+(i+1)%n,((j+1)%m)*n+i) for j in range(m) for i in range(n)]; o=people.mesh_obj(rig.name+'_khan',V,F,armor.silk_material('khan_'+rig.name,color,0.)); a=o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.array(V,'f4').ravel()); g=o.vertex_groups.new(name='neck_01'); g.add(range(len(V)),.45,'REPLACE'); g=o.vertex_groups.new(name='spine_03'); g.add(range(len(V)),.55,'REPLACE'); s=o.modifiers.new('sub','SUBSURF'); s.levels=s.render_levels=1; m_=o.modifiers.new('xuong','ARMATURE'); m_.object=rig; o.parent=rig; return o
def battle_dress(rig,tunic_color=(.085,.010,.010),cloak_color=(.36,.012,.010),helmet=False,cloak=True,nf=200,f0=-30,pattern=(.62,.40,.14),**kw):
    skin=skin_of(rig); n=rig.name; tunic_silk=armor.silk_material('ao_'+n,tunic_color,0.,pattern); people.garment(skin.b,rig,n+'_ao',tunic_silk,sleeve=.012,puff=.016,skirt_z=.40,armlen=.44); people.garment(skin.b,rig,n+'_quan',armor.silk_material('quan_'+n,(.030,.022,.024),0.,coarse=True),skirt=False,zmin=.40,zmax=.95,arms=False,puff=.024,belt=False); k,O=armor.lamellar_armor(rig,skin,**kw); boots(rig,skin,k); scarf(rig,skin,k,cloak_color); R=dict(k=k,O=O)
    if helmet: R['helmet']=armor.helmet(rig,skin,k); [bpy.data.objects.remove(o,do_unlink=True) for o in list(rig.children) if o.name.startswith(n+'_toc')]
    if cloak: R['can']=armor.collider(rig,skin); R['cloak']=armor.cloak(rig,skin,k,cloak_color,f0=f0,nf=nf)
    return R

def loincloth(rig,color=(.045,.032,.028),length=.60,sash=(.40,.018,.012)):      # minh tran, vay kho cuon ngang hong, that lung vai do (khong giay: tranh 1363 ve linh hau di chan dat)
    skin=skin_of(rig); n=rig.name; k=armor.BodyFrame(rig,skin); g=skin.b.vertex_groups.new(name='duoi_kho'); g.add([i for i in skin.body if length+.05<skin.V[i].z<k.waist_z-.055 and k.w[i] and k.w[i][0][0][:5] in('thigh','pelvi')],1.,'REPLACE'); m=skin.b.modifiers.new('che','MASK'); m.vertex_group='duoi_kho'; m.invert_vertex_group=True; m.threshold=.5; th=armor.silk_material('kho_'+n,color,.06,coarse=True); G=armor.Merger(k,n+'_kho',th); m=22; c=96; a=np.linspace(0,2*math.pi,c,endpoint=False); zz=np.linspace(k.waist_z-.02,length,m); V=[]
    for z in zz: s=float(armor.smoothstep(k.waist_z-.02-z,0,.30)); V.append(k.skirt(a,np.full(c,z),.012+.016*s*np.sin(a*9+1.7*np.sin(a*2))+.006*np.sin(a*23)*s,flare=.20))
    for j in range(m-1):
        w=float(armor.smoothstep(k.waist_z-.05-zz[j],.02,.22))*.80
        for i in range(c):
            q=[V[j][i],V[j][(i+1)%c],V[j+1][(i+1)%c],V[j+1][i]]
        G.V.append(np.zeros((0,3))) if 0 else None
    P_=np.concatenate(V); me=bpy.data.meshes.new(n+'_kho'); me.from_pydata(P_.tolist(),[],armor.grid_faces(c,m,True)); o=bpy.data.objects.new(n+'_kho',me); bpy.context.collection.objects.link(o); at=me.attributes.new('rest','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',P_.astype('f4').ravel()); me.materials.append(th); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); g={q:o.vertex_groups.new(name=q) for q in('pelvis','thigh_l','thigh_r')}
    for j in range(m):
        w=float(armor.smoothstep(k.waist_z-.05-zz[j],.02,.22))*.85
        for i in range(c): u=math.sin(a[i]); l=w*(.5+.5*float(np.clip(u*3,-1,1))); g['pelvis'].add([j*c+i],1-w,'REPLACE'); g['thigh_l'].add([j*c+i],l,'REPLACE'); g['thigh_r'].add([j*c+i],w-l,'REPLACE')
    M=o.modifiers.new('xuong','ARMATURE'); M.object=rig; M=o.modifiers.new('sub','SUBSURF'); M.levels=M.render_levels=1; M=o.modifiers.new('day','SOLIDIFY'); M.thickness=.003; o.parent=rig
    B=armor.Merger(k,n+'_dai',armor.silk_material('dai_'+n,sash,.05,coarse=True)); q=np.linspace(0,2*math.pi,c,endpoint=False); pr=[(-.034,.010),(-.030,.024),(-.016,.030),(-.004,.026),(.004,.029),(.018,.030),(.030,.022),(.034,.010)]; B.add(np.concatenate([k.torso(q,k.waist_z-.01+dz+.006*np.sin(q*2+1)+.0025*np.sin(q*17+dz*90),o_+.0022*np.sin(q*21+dz*160)) for dz,o_ in pr]),armor.grid_faces(c,len(pr),True),None,[('pelvis',.65),('spine_01',.35)])
    for dx,L in((-.02,.36),(.03,.29)):      # hai dau dai buong
        t=np.linspace(0,1,14); u=np.linspace(-1,1,5); B.add(np.stack([np.stack([np.full(14,.055+dx)+uu*.024*(1+.25*t)+.012*np.sin(t*5+dx*50),k.skirt(np.full(14,.30+dx*5),k.waist_z-.02-L*t,.040+.010*np.sin(t*6))[:,1]-.004*(1-uu*uu),k.waist_z-.02-L*t],-1) for uu in u]),armor.grid_faces(14,5),None,[('pelvis',.7),('thigh_l',.3)])
    x=.062; B.add(*_knot((x,float(k.torso(.36,k.waist_z-.01,.034)[1]),k.waist_z-.012),.030),None,[('pelvis',.65),('spine_01',.35)]); r=B.build(.002,1); at=r.data.attributes.new('rest','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',armor.np.concatenate(B.V).astype('f4').ravel()); return k
def _knot(c,r,n=14,m=9): a,b=np.meshgrid(np.linspace(0,2*math.pi,n,endpoint=False),np.linspace(-1.5,1.5,m)); f=1+.10*np.sin(a*3+b*2); return np.stack([c[0]+r*np.cos(b)*np.cos(a)*f,c[1]+r*.75*np.cos(b)*np.sin(a)*f,c[2]+r*np.sin(b)*f],-1),armor.grid_faces(n,m,True)
def headband(rig,color=(.42,.016,.012),tails=True):
    """Khăn buộc trán: ôm sát hộp sọ ngang giữa trán, trên tai, hơi hạ xuống sau gáy; hai dải bay phía sau."""
    skin=skin_of(rig); n=90; a=np.linspace(0,2*math.pi,n,endpoint=False); level=skin.J['l-eye'].z+.050+.004*np.cos(a)-.006*(1-np.cos(a))/2
    def around(dz):      # ban kinh dau theo tung huong o cao do vong khan, lam min cho khoi theo vet lom
        r=np.array([(skin.bvh.ray_cast(Vector((.4*math.sin(t),skin.cy-.4*math.cos(t),z+dz)),Vector((-math.sin(t),math.cos(t),0)))[3] or .4) for t,z in zip(a,level)]); r=.4-r; w=np.hanning(13)[1:-1]; return np.convolve(np.r_[r[-5:],r,r[:5]],w/w.sum(),'valid')+.0085-.0030*np.cos(a)
    low,high=around(-.014),around(.014); rows=[(-.0155,-.004),(-.0150,.0025),(-.0075,.0045),(0,.0034),(.0075,.0045),(.0145,.0020),(.0150,-.005)]
    V=np.concatenate([np.stack([np.sin(a)*(r:=low+(high-low)*(z+.014)/.028+o),skin.cy-np.cos(a)*r,level+z+.0010*np.sin(a*13+z*200)],-1) for z,o in rows]); F=armor.grid_faces(n,len(rows),True)
    if tails:
        back,knot=skin.cy+float(low[n//2]+high[n//2])/2,float(level[n//2])
        for sg in(-1,1): t=np.linspace(0,1,18); u=np.linspace(-1,1,5); i0=len(V); q=np.stack([np.stack([sg*.012+sg*.05*t+.018*np.sin(t*7+sg),back+.004+.24*t,knot+uu*.015*(1+.3*t)-.05*t*t+.022*np.sin(t*8+sg*2)],-1) for uu in u]); V=np.concatenate([V,q.reshape(-1,3)]); F+=[tuple(i+i0 for i in f) for f in armor.grid_faces(18,5)]
    o=people.mesh_obj(rig.name+'_khandau',V.tolist(),F,armor.silk_material('khandau_'+rig.name,color,.1,coarse=True)); at=o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',V.astype('f4').ravel()); m=o.modifiers.new('day','SOLIDIFY'); m.thickness=.002; m=o.modifiers.new('sub','SUBSURF'); m.levels=m.render_levels=1; o.vertex_groups.new(name='head').add(range(len(V)),1.,'REPLACE'); m=o.modifiers.new('xuong','ARMATURE'); m.object=rig; o.parent=rig; return o
# ================= ao dai vua quan (tranh Truc Lam dai si 1363): giao linh (co cheo) hoac vien linh (co tron), tay rong, vai mo phong that
def _cloth_strip(rig,name,P_,N_,width,material,w,thickness=.004,nx=5):      # dai vai doc theo duong P_ (n,3), phap tuyen N_
    P_=np.asarray(P_,'f8'); T=np.gradient(P_,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N_=np.asarray(N_,'f8'); N_/=np.linalg.norm(N_,axis=1)[:,None]; B=np.cross(N_,T); B/=np.linalg.norm(B,axis=1)[:,None]; u=np.linspace(-1,1,nx); V=np.concatenate([P_+B*(q*width/2)+N_*(.0025*(1-q*q)) for q in u]); o=people.mesh_obj(rig.name+name,V.tolist(),armor.grid_faces(len(P_),nx),material); a=o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',V.astype('f4').ravel())
    for i in range(len(V)):
        for b,q in w(V[i]): (o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add([i],q,'REPLACE')
    m=o.modifiers.new('sub','SUBSURF'); m.levels=m.render_levels=1; m=o.modifiers.new('xuong','ARMATURE'); m.object=rig; m=o.modifiers.new('day','SOLIDIFY'); m.thickness=thickness; m.offset=1; o.parent=rig; return o
def robe(rig,color,trim,collar='crossed',sleeve=.17,pattern=None,lining=(.62,.58,.50),length=None,f0=None,nf=200,skirt_length=.06,short=False,belt_color=(.045,.03,.025),plaque_belt=True,floor=0.):
    """f0: khung bat dau mo phong (rig phai o tu the goc tai f0). None = khong mo phong."""
    import bmesh; skin=skin_of(rig); n=rig.name; k=armor.BodyFrame(rig,skin); mt=armor.silk_material('ao_'+n,color,.10,pattern); hx=abs(k.B['hand_l'][0].x)-.012; o=people.garment(skin.b,rig,n+'_ao',mt,sleeve=sleeve,puff=.020,armlen=hx if not short else hx*.72,mut=2.2,skirt_z=skirt_length if not short else k.hip_z-.34)
    rest=np.empty(len(o.data.vertices)*3,'f4'); o.data.attributes['rest'].data.foreach_get('vector',rest); rest=rest.reshape(-1,3)
    from mathutils.bvhtree import BVHTree; BV=BVHTree.FromPolygons([v.co[:] for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]); nk=k.B['neck_01'][0]; zc=k.shoulder_z; bm=bmesh.new(); bm.from_mesh(o.data); collar_line=lambda a: float(np.interp(abs(math.degrees(a)),[0,30,62,75,90,120,180],[-.062,.010,.074,.095,.106,.114,.116]))
    def in_neckline(p):      # phan vai bo di trong vong co
        if collar!='crossed': return p.z>zc+.062
        a=math.atan2(p.x,-(p.y-nk.y-.004)); return p.z>(zc-.062+abs(p.x)/.082*.136 if abs(a)<rad(62) and p.y<nk.y and abs(p.x)<.086 else zc+collar_line(max(abs(a),rad(62))))
    for i in range(3): bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.010 and all(abs(q.co.x)<.14 and q.co.z>zc-.13 for q in e.verts)],cuts=1,use_grid_fill=True)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bmesh.ops.delete(bm,geom=[q for q in bm.verts if in_neckline(q.co)],context='VERTS'); bm.to_mesh(o.data); bm.free(); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    if f0 is not None:
        for m in list(o.modifiers):
            if m.type!='ARMATURE': o.modifiers.remove(m)
        bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.022],cuts=1,use_grid_fill=True,smooth=.3); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bm.to_mesh(o.data); bm.free(); me=o.data; me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); R=np.empty(len(me.vertices)*3,'f4'); me.attributes['rest'].data.foreach_get('vector',R); R=R.reshape(-1,3); a,e=k.B['upperarm_l'],k.B['lowerarm_l']; ax=(a[1]-a[0]).normalized(); L=(a[1]-a[0]).length; g=o.vertex_groups.new(name='ghim'); sx=abs(a[0].x)
        for i,p in enumerate(R):
            q=Vector((abs(p[0]),p[1],p[2])); t=(q-a[0]).dot(ax)/L
            if abs(p[0])>sx-.02 and p[2]>k.hip_z+.05 and t>-.1: w=1-float(armor.smoothstep(t,-.02,.34))
            else: w=float(armor.smoothstep(p[2],k.waist_z-.14,k.waist_z-.03))
            g.add([i],w,'REPLACE')
        if floor is not None: q=people.mesh_obj(n+'_san',[(x*1.6,y*1.6,floor) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],None); q.modifiers.new('can','COLLISION'); q.collision.thickness_outer=.012; q.collision.cloth_friction=20; q.hide_render=True; q.parent=rig
        obstacle=armor.collider(rig,skin,.006); obstacle.collision.thickness_outer=.006; c=armor.cloth_sim(o,'ghim',f0,nf,.32,.9,7,1.4); c.settings.shrink_min=0.; c.collision_settings.use_self_collision=False; s=o.modifiers.new('sub','SUBSURF'); s.levels=s.render_levels=1; t=o.modifiers.new('day','SOLIDIFY'); t.thickness=.005; t.offset=1
    mv=armor.silk_material('vien_'+n,trim,0.); ml=armor.silk_material('lot_'+n,lining,0.); w=lambda p: k.weights_at(p)
    def cham(x,z,d=None):      # diem tren mat ao (chua cat co): ban tu phia truoc hoac tu ngoai vao truc co
        if d is None: r=BV.ray_cast(Vector((x,-1.,z)),Vector((0,1,0)))
        else: r=BV.ray_cast(Vector((nk.x+d[0]*.35,nk.y+.004+d[1]*.35,z)),Vector((-d[0],-d[1],0)))
        return np.array(r[0]) if r[0] else None
    def collar_fold(sg,off,shift,width,material,name):      # nep co: vong om sau gay, qua vai, cheo xuong that lung ben kia
        pts=[]; nn=[]
        for a in np.linspace(math.pi,rad(62),18): d=np.array([math.sin(a)*sg,-math.cos(a),0]); z=zc+collar_line(a); p=cham(0,z,d); pts.append(p if p is not None else np.array([d[0]*.08,nk.y+d[1]*.08,z])); nn.append(d*.92+[0,0,.40])
        xs=abs(pts[-1][0]); zs=pts[-1][2]; zv=zc-.062
        for t in np.linspace(.05,1,28):
            z=zs+(k.waist_z+.012-zs)*t; tv=(zs-zv)/(zs-k.waist_z-.012); x=xs*(1-t/tv) if t<tv else -.125*((t-tv)/(1-tv))**.92; p=cham(x*sg,z); pts.append(p if p is not None else np.array([x*sg,-.13,z])); nn.append([x*sg*2.2,-1.,.45*(1-t)+.05])
        P_=np.array(pts); Q=np.pad(P_,((3,3),(0,0)),'edge'); P_=np.stack([np.convolve(Q[:,i],np.ones(7)/7,'valid') for i in range(3)],-1); N_=np.array(nn); N_/=np.linalg.norm(N_,axis=1)[:,None]; T_=np.gradient(P_,axis=0); T_/=np.linalg.norm(T_,axis=1)[:,None]; B_=np.cross(N_,T_)*sg; P_=P_+N_*(.004+off)+B_*shift*_AIM; return _cloth_strip(rig,name,P_,N_,width,material,w)
    if collar=='crossed': collar_fold(-1,-.004,.020,.026,ml,'_lot2'); collar_fold(1,-.001,.020,.026,ml,'_lot1'); collar_fold(-1,.000,.0,.042,mv,'_co2'); collar_fold(1,.005,.0,.042,mv,'_co1')
    else:
        a=np.linspace(0,2*math.pi,48); d=np.stack([np.sin(a),-np.cos(a),a*0],-1)
        for off,dz,rg,material,name in((.010,.018,.030,ml,'_lot1'),(.018,.0,.034,mv,'_co1')): r=.068+off; _cloth_strip(rig,name,np.stack([d[:,0]*r*1.04,nk.y+.004+d[:,1]*r,zc+.066-.030*np.cos(a)+dz],-1),d+[0,0,.9],rg,material,w)
    T=armor.Merger(k,n+'_dailung',armor.leather_material('dai_'+n,belt_color)); q=np.linspace(0,2*math.pi,90,endpoint=False); pr=[(-.026,.022),(-.026,.031),(.0,.033),(.026,.031),(.026,.022)]; wl=[('spine_01',.6),('pelvis',.4)]; T.add(np.concatenate([k.torso(q,k.waist_z+dz,o_) for dz,o_ in pr]),armor.grid_faces(90,5,True),None,wl); T.build(.002)
    if plaque_belt:      # dai ban vuong (tranh 1363)
        V=armor.Merger(k,n+'_ban',armor.gold_material()); gg=np.linspace(-1,1,12); u,v=np.meshgrid(gg,gg); e=np.maximum(np.abs(u),np.abs(v)); H=.0032*armor.smoothstep(1-e,0,.14)+.002*np.exp(-((e-.70)/.10)**2)+.002*np.exp(-(np.hypot(u,v)/.35)**2)
        for i in range(16): t=2*math.pi*(i+.5)/16; V.add(k.torso(t+u*.13,k.waist_z+v*.020,.0335)+np.array([math.sin(t),-math.cos(t),0])*H[...,None],armor.grid_faces(12,12),np.clip(H/.005,0,1),wl)
        V.build(.002)
    boots(rig,skin,k,armor.silk_material('hia_'+n,(.020,.018,.020),0.,coarse=True),.040); return k
def topknot_crown(rig,height=.052):      # mao vang nho om bui toc, tram ngang (tranh 1363: vua Tran Anh Tong)
    skin=skin_of(rig); k=armor.BodyFrame(rig,skin); G=armor.Merger(k,rig.name+'_mao',armor.gold_material()); c=np.array(_topknot_seat(skin))+[0,0,.003]; W=[('head',1.)]; q=np.linspace(0,2*math.pi,40,endpoint=False); pr=[(.031,-.004),(.036,-.002),(.036,.006),(.032,.010),(.033,.024),(.037,.028),(.036,.034),(.031,.034),(.029,.008)]; G.add(np.concatenate([np.stack([c[0]+np.sin(q)*r,c[1]-np.cos(q)*r,q*0+c[2]+z],-1) for r,z in pr]),armor.grid_faces(40,len(pr),True),.75,W)
    for i in range(7):      # canh mao vuot len phia truoc
        a=(i-3)*.42; h=height*(1-.10*abs(i-3)); u,v=np.meshgrid(np.linspace(-1,1,7),np.linspace(0,1,12)); w=.0085*np.sqrt(np.clip(1-(v*.98)**3,0,1)); r=.034+.007*np.sin(v*2.4); th=a+u*w/r; G.add(np.stack([c[0]+np.sin(th)*r,c[1]-np.cos(th)*r,c[2]+.026+v*h*.75],-1)+.0,armor.grid_faces(7,12),np.clip(np.abs(u)*.6+.4,0,1),W)
    t=np.linspace(-.075,.075,12); b=np.linspace(0,2*math.pi,8,endpoint=False); G.add(np.concatenate([np.stack([x+0*b,c[1]+.0032*np.cos(b)*(1.+(abs(x)>.066)*.9),c[2]+.017+.0032*np.sin(b)*(1.+(abs(x)>.066)*.9)],-1) for x in t]),armor.grid_faces(8,12,True),.8,W); return G.build(.0016)
def cloth_hat(rig,color=(.022,.020,.022)):      # mu vai nhieu mui, hai canh cuon hai ben (tranh 1363: quan va linh hau nha Tran)
    skin=skin_of(rig); k=armor.BodyFrame(rig,skin); G=armor.Merger(k,rig.name+'_muvai',armor.silk_material('muvai_'+rig.name,color,0.,coarse=True)); W=[('head',1.)]; rx,ry=skin.rs+.012,skin.ry+.012; n=96; q=np.linspace(0,2*math.pi,n,endpoint=False); toe=np.abs(np.sin(q*4))**.35; pr=[(1.0,-.062,0),(1.03,-.058,0),(1.035,-.030,0),(1.02,-.012,0),(1.16,-.004,.5),(1.20,.022,1),(1.10,.048,1),(.80,.060,1),(.40,.064,.6),(.0,.065,0)]; G.add(np.concatenate([np.stack([np.sin(q)*rx*r*(1-.07*m*(1-toe)),skin.cy-np.cos(q)*ry*r*(1-.07*m*(1-toe)),skin.zt+z+.024*np.cos(q)*(1-m*.4)-.006*m*(1-toe)],-1) for r,z,m in pr]),armor.grid_faces(n,len(pr),True),None,W)
    for sg in(1,-1):
        t=np.linspace(0,1,22); u=np.linspace(-1,1,7); a=t*5.2; r=.026*(1-.45*t); cx=sg*(rx*1.12+.022); G.add(np.concatenate([np.stack([cx-sg*np.cos(a)*r*1.0,np.full(22,skin.cy+.012)+uu*.020,skin.zt+.004+np.sin(a)*r],-1) for uu in u]),armor.grid_faces(22,7),None,W)
    o=G.build(.003,1); at=o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',np.concatenate(G.V).astype('f4').ravel()); [bpy.data.objects.remove(x,do_unlink=True) for x in list(rig.children) if x.name.startswith(rig.name+'_toc') and _TOPKNOT_ONLY.get(rig.name)]; return o
_TOPKNOT_ONLY={}; _AIM=-1.      # vien ao lot ho ra o mep trong co ao, khong thong xuong duoi gay
def settle_into_pose(rig,spec,f0,f1):      # tu the goc tai f0 -> dang tai f1 (cho vai roi tu nhien)
    people.animate(rig,[(f0,{}),(f1,spec)])
