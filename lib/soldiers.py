"""Quan Dai Viet nhin tu xa / vua: dung mot lan bang bo may nhan vat moi (heroes.py), nuong thanh luoi tinh, cat vao models/viet_army.blend; canh phim chi viec goi load_soldiers().
Minh tran, vay kho, chan dat, toc ngan hoac bui (tranh 1363); rong xam o bung/lung/dui, 'Sat That' tren tay (Toan thu). Khan do va that lung do la tuong tuong de de nhin."""
import bpy,math,random,numpy as np,os
from mathutils import Vector,Matrix
import people, heroes, armor
from node_builder import *
ARMY_FILE=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','ep01_tran_hung_dao','models','viet_army.blend')); rad=math.radians
D=people.POSES
SOLDIER_POSES={
 'bow':dict(D['bow'],turn=[('head','Z',26)]),
 'spear':D['spear'],
 'slash':{'pre':[('spine_01','X',6),('spine_02','Z',-14)],'upperarm_r':(-.42,-.10,.95),'lowerarm_r':(.05,.25,1),'hand_r':(.05,.1,1),'grip_r':78,'upperarm_l':(.45,-.75,-.45),'lowerarm_l':(-.15,-1,.35),'hand_l':(-.2,-1,.3),'grip_l':78,'thigh_l':(.24,-.62,-1),'calf_l':(.04,.18,-1),'thigh_r':(-.24,.40,-1),'calf_r':(-.05,.55,-1),'turn':[('head','X',-6)]},
 'war_cry':{'pre':[('spine_01','X',-5),('spine_02','Z',12)],'upperarm_r':(-.30,-.42,.92),'lowerarm_r':(.10,-.22,1),'hand_r':(0,-.05,1),'grip_r':80,'upperarm_l':(.42,.12,-1),'lowerarm_l':(.15,-.62,-.55),'hand_l':(.05,-1,-.3),'grip_l':80,'thigh_l':(.22,-.22,-1),'thigh_r':(-.24,.16,-1),'turn':[('head','X',-12)]},
 'raise':{'pre':[('spine_01','X',-4)],'upperarm_r':(-.35,-.35,.95),'lowerarm_r':(-.02,-.05,1),'hand_r':(0,-.25,1),'grip_r':78,'upperarm_l':(.28,.02,-1),'lowerarm_l':(.10,-.30,-1),'grip_l':80,'thigh_l':(.2,-.18,-1),'thigh_r':(-.22,.14,-1),'turn':[('head','X',-10)]},
 'stand':{'upperarm_r':(-.30,-.45,-1),'lowerarm_r':(-.10,-1,.10),'hand_r':(0,-1,.1),'grip_r':78,'upperarm_l':(.42,.10,-1),'lowerarm_l':(-.45,-.35,-.75),'hand_l':(-.6,-.3,-.4),'grip_l':55,'thigh_l':(.18,-.05,-1),'thigh_r':(-.18,.03,-1)},
 'row':D['row'],
 'row_low':dict(D['row'],pre=[('spine_01','X',32),('spine_02','X',6)],turn=[('neck_01','X',-16),('head','X',-14)]),
 'maul':D['hammer'],
 'push':{'pre':[('spine_01','X',20),('spine_02','X',8)],'upperarm_l':(.12,-1,.10),'lowerarm_l':(-.10,-1,.30),'hand_l':(0,-.6,1),'grip_l':40,'upperarm_r':(-.12,-1,-.25),'lowerarm_r':(.10,-1,.02),'hand_r':(0,-.7,.8),'grip_r':40,'thigh_l':(.14,-.72,-1),'calf_l':(.02,.30,-1),'thigh_r':(-.16,.62,-1),'calf_r':(-.04,.75,-1),'turn':[('head','X',-10)]},
 'haul':{'pre':[('spine_01','X',-16),('spine_02','Z',10)],'upperarm_l':(.10,-1,-.35),'lowerarm_l':(-.12,-1,.0),'hand_l':(0,-1,.05),'grip_l':80,'upperarm_r':(-.20,-.80,-.62),'lowerarm_r':(.10,-1,.05),'hand_r':(0,-1,.05),'grip_r':80,'thigh_l':(.18,-.85,-1),'calf_l':(.02,-.25,-1),'thigh_r':(-.20,-.15,-1),'calf_r':(-.02,.35,-1)},
 'point':D['point'],
}
SOLDIER_POSES['attention']={'pre':[('spine_02','X',-3)],'upperarm_l':(.30,-.45,-1),'lowerarm_l':(.10,-1,.10),'hand_l':(0,-1,.1),'grip_l':78,'upperarm_r':(-.26,.02,-1),'lowerarm_r':(-.10,-.22,-1),'hand_r':(0,-.15,-1),'grip_r':74,'thigh_l':(.17,-.04,-1),'thigh_r':(-.17,.04,-1),'turn':[('head','X',-4)]}
SOLDIER_POSES['oath']=dict(SOLDIER_POSES['attention'],pre=[('spine_01','X',-4),('spine_02','Z',7)],upperarm_r=(-.46,-.34,.86),lowerarm_r=(.06,-.20,1),hand_r=(.03,-.05,1),grip_r=82,turn=[('head','X',-12)])
SOLDIER_POSES['oath_wide']=dict(SOLDIER_POSES['oath'],upperarm_r=(-.80,-.42,.34),lowerarm_r=(.30,-.10,1),turn=[('head','X',-5)])
HAND_TARGETS={'row':dict(l=(.10,-.50,.98),r=(-.10,-.50,.98)),'row_low':dict(l=(.10,-.62,.92),r=(-.10,-.62,.92)),'maul':dict(l=(.02,.06,.40,1),r=(-.02,-.10,.24,1)),'haul':dict(l=(.03,-.62,-.42,1),r=(-.03,-.36,-.46,1))}      # ban tay cham vao mai cheo / can bua / day keo (4 so = tinh tu dau)
def hair_mesh_material():
    m=bpy.data.materials.get('toc_luoi')
    if m: return m
    m,z,out=new_material('toc_luoi'); m.use_fake_user=True; a=z.n('ShaderNodeAttribute'); a.attribute_name='sac'; c=z.mix(a.outputs['Fac'],(.42,.40,.38),(.012,.009,.008)); b=z.n('ShaderNodeBsdfPrincipled',{'Roughness':.42,'Specular IOR Level':.6}); z.set(b.inputs['Base Color'],c); z.t.links.new(b.outputs[0],out); return m
def hair_mesh(h,dg,inv,keep,r):      # soi toc Curves -> dai mong
    e=h.evaluated_get(dg).data; n=len(e.points); X=np.empty(n*3,'f4'); e.attributes['position'].data.foreach_get('vector',X); X=X.reshape(-1,3); M=np.array(inv@h.matrix_world); X=X@M[:3,:3].T+M[:3,3]; nc=len(e.curves); shade=np.ones(nc,'f4'); e.attributes['sac'].data.foreach_get('value',shade); st=np.array([c.first_point_index for c in e.curves]); ln=np.array([c.points_length for c in e.curves]); rg=np.random.default_rng(3); L=np.array([np.linalg.norm(X[a+l-1]-X[a]) for a,l in zip(st,ln)]); ok=np.where(L>.004)[0]; ch=KEPT_STRANDS.setdefault(h.name,rg.choice(ok,min(keep,len(ok)),False) if len(ok) else []); V=[];F=[];S=[]; c0=X[st].mean(0)-[0,0,.05]
    for i in ch:
        p=X[st[i]:st[i]+ln[i]]; t=np.gradient(p,axis=0); d=p-c0; w=np.cross(t,d); w/=np.linalg.norm(w,axis=1)[:,None]+1e-9; k=r*(1-.65*np.linspace(0,1,len(p))**2)[:,None]; j=len(V)*0+sum(map(len,V)); V+=[p-w*k,p+w*k]; m=len(p); F+=[(j+a,j+a+1,j+m+a+1,j+m+a) for a in range(m-1)]; S+=[shade[i]]*(2*m)
    if not V: return None
    me=bpy.data.meshes.new('toc'); me.from_pydata(np.concatenate(V).tolist(),[],F); me.attributes.new('sac','FLOAT','POINT').data.foreach_set('value',np.array(S,'f4')); me.materials.append(hair_mesh_material()); me.polygons.foreach_set('use_smooth',[True]*len(F)); o=bpy.data.objects.new('toc',me); bpy.context.collection.objects.link(o); return o
KEPT_STRANDS={}
def _merge(rig,name,strands_kept=3200):      # moi thu cua nhan vat o khung hien tai -> mot luoi tinh, goc toa do o chan
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); inv=rig.matrix_world.inverted(); new=[]
    for o in sorted(rig.children_recursive,key=lambda o:o.name):
        if o.hide_render: continue
        if o.type in('MESH','CURVE'): me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); n=bpy.data.objects.new('b',me); n.matrix_world=inv@o.matrix_world; bpy.context.collection.objects.link(n); new.append(n)
        elif o.type=='CURVES' and not o.name.endswith('_toc_to'): n=hair_mesh(o,dg,inv,*((strands_kept,.0011) if '_toc' in o.name else (900,.0004))); new+=[n] if n else []
    bpy.ops.object.select_all(action='DESELECT'); [n.select_set(True) for n in new]; bpy.context.view_layer.objects.active=new[0]; bpy.ops.object.convert(target='MESH'); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); bpy.ops.object.join(); r=bpy.context.view_layer.objects.active; r.vertex_groups.clear(); r.name=r.data.name=name; return r
def freeze(rig,name,two_poses=False):      # hai=True: khung 1 -> luoi goc, khung 2 -> shape key 'ho' (cung so dinh)
    s=bpy.context.scene; s.frame_set(1); r=_merge(rig,name)
    if two_poses:
        s.frame_set(2); q=_merge(rig,name+'_b'); assert len(q.data.vertices)==len(r.data.vertices),(len(q.data.vertices),len(r.data.vertices)); V=np.empty(len(q.data.vertices)*3,'f4'); q.data.vertices.foreach_get('co',V); r.shape_key_add(name='Basis'); k=r.shape_key_add(name='war_cry',from_mix=False); k.data.foreach_set('co',V); k.value=0.; bpy.data.objects.remove(q,do_unlink=True); s.frame_set(1)
    for o in list(rig.children_recursive)+[rig]: bpy.data.objects.remove(o,do_unlink=True)
    r.name=r.data.name=name; assert r.name==name,r.name; print('BAKED',name,len(r.data.polygons),flush=True); return r
# ----------------- vu khi
def steel_material(): return people.flat_mat('thep_kiem',(.55,.56,.60),.22,.95)
def shaft_material(): return people.flat_mat('go_can',(.13,.055,.022),.45)
def _blade_mesh(ds,name,material):      # ds: (tam, truc rong, nua rong, truc day, nua day)
    V=[];F=[]
    for c,w,a,d,t in ds: c,w,d=map(np.array,(c,w,d)); V+=[c-w*a,c+d*t,c+w*a,c-d*t]
    for i in range(len(ds)-1): F+=[(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j) for j in range(4)]
    F+=[(3,2,1,0),tuple(4*(len(ds)-1)+j for j in range(4))]; return people.mesh_obj(name,[tuple(map(float,v)) for v in V],F,material,False)
def sword(rig,side='r',toward=None,length=.74):      # guom luoi cong nhe, dom dong, chuoi quan day
    p=np.array(people.hand_pos(rig,side)); h=rig.pose.bones['hand_'+side]; R=rig.matrix_world.to_3x3(); fw=(R@h.vector).normalized(); d=np.array((Vector(toward) if toward else fw*.35+Vector((0,-.30,1))).normalized()); w=np.array(fw)-d*np.dot(np.array(fw),d); w/=np.linalg.norm(w); n=np.cross(d,w); O=[people.mesh_obj(rig.name+'_chuoi',*(lambda a:([tuple(p+d*z+ (w*math.cos(b)*.016+n*math.sin(b)*.012)) for z in(-.11,.10) for b in a],[(i,(i+1)%10,10+(i+1)%10,10+i) for i in range(10)]+[tuple(range(10))[::-1],tuple(range(10,20))]))([k*math.tau/10 for k in range(10)]),people.flat_mat('chuoi',(.10,.018,.014),.7))]
    O.append(_blade_mesh([(p+d*.10,w,.048,n,.020),(p+d*.114,w,.050,n,.022)],rig.name+'_dom',armor.gold_material())); t=np.linspace(0,1,14); O.append(_blade_mesh([(p+d*(.114+length*u)-w*(.085*u*u),w,(.024+.008*math.sin(u*2.6))*(1 if u<.86 else max(.04,(1-u)/.14)),n,.0042*(1-.5*u)) for u in t],rig.name+'_luoi',steel_material())); [people.bone_attach(o,rig,'hand_'+side) for o in O]; return O
def spear(rig,side='r',toward=None,front=1.45,back=1.0,tassel=True):      # giao: can go, luoi la, ngu do
    p=Vector(people.hand_pos(rig,side)); d=Vector(toward) if toward else (Vector(people.hand_pos(rig,'l'))-p); d.normalize(); O=[]; import core; from boats import beam
    a=np.linspace(0,math.tau,8,endpoint=False); u=d.orthogonal().normalized(); v=d.cross(u); ring=lambda c,r: [tuple(c+u*(math.cos(b)*r)+v*(math.sin(b)*r)) for b in a]; V=ring(p-d*back,.014)+ring(p+d*front,.013); O.append(people.mesh_obj(rig.name+'_can',V,[(i,(i+1)%8,8+(i+1)%8,8+i) for i in range(8)]+[tuple(range(8))[::-1],tuple(range(8,16))],shaft_material())); q=p+d*front; O.append(_blade_mesh([(q+d*(.30*t-.03),u,.030*w_+.002,v,.007*(1-t)+.001) for t,w_ in((0,.35),(.14,.40),(.26,1.),(.42,.92),(.62,.66),(.82,.34),(1,.02))],rig.name+'_mui',steel_material()))
    if tassel:
        V=[];F=[]; rg=random.Random(rig.name)
        for i in range(70): b=rg.uniform(0,6.28); e=u*math.cos(b)+v*math.sin(b); w=e.cross(d)*.0035; L=rg.uniform(.10,.17); k=len(V); c=[q-d*.01+e*.014,q-d*(L*.4)+e*.045,q-d*L*.8+e*.040+Vector((0,.02,-L*.45))]; V+=[tuple(x+s*w) for x in c for s in(-1,1)]; F+=[(k,k+1,k+3,k+2),(k+2,k+3,k+5,k+4)]
        O.append(people.mesh_obj(rig.name+'_ngu',V,F,people.flat_mat('ngu_do',(.42,.012,.010),.7)))
    [people.bone_attach(o,rig,'hand_'+side) for o in O]; return O
def _bow_axes(rig): c=Vector(people.hand_pos(rig,'l')); k=Vector(people.hand_pos(rig,'r')); d=(c-k).normalized(); return c,k,d,(Vector((0,0,1))-d*d.z).normalized()      # tay giu cung, tay keo day, huong ban, huong doc canh cung
def bow(rig):      # cung canh cong nguoc, tay trai giu, tay phai keo day, ten dat san
    c,k,d,up=_bow_axes(rig); s=d.cross(up); T=np.linspace(-1,1,41); X=[c-d*(.34*abs(t)**1.8)+d*(.16*max(0,abs(t)-.80)/.20)+up*(.66*t) for t in T]; O=[_blade_mesh([(x,s,.017*(1-.55*abs(t))+.002,d,.011*(1-.45*abs(t))+.001) for x,t in zip(X,T)],rig.name+'_cung',shaft_material())]; g=lambda a,b,r,m,n: people.mesh_obj(rig.name+n,[tuple(q+s*(math.cos(i*math.tau/6)*r)+up.cross(s)*(0)+ (b-a).normalized().cross(s)*(math.sin(i*math.tau/6)*r)) for q in(a,b) for i in range(6)],[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)],m); w=people.flat_mat('day_cung',(.55,.50,.40),.8); O+=[g(X[0],k,.0016,w,'_d1'),g(k,X[-1],.0016,w,'_d2'),g(k,c+d*.12,.0042,people.flat_mat('ten',(.42,.30,.16),.6),'_ten'),_blade_mesh([(c+d*(.12+t),s,q,up,.003) for t,q in((0,.004),(.015,.012),(.06,.001))],rig.name+'_muiten',steel_material())]; [people.bone_attach(o,rig,'hand_l') for o in O]; return O
def release_bow(rig,frame):
    """Buong day o khung nay: day dang keo va mui ten bien mat, thay bang day bat thang. Goi ngay sau bow(), khi nguoi con o tu the giuong cung."""
    c,_,d,up=_bow_axes(rig); from boats import beam; straight=beam(c-d*.18-up*.66,c-d*.18+up*.66,.0016,people.flat_mat('day_cung',(.55,.50,.40),.8),6); people.bone_attach(straight,rig,'hand_l')
    for o in(straight,*(bpy.data.objects[rig.name+n] for n in('_d1','_d2','_ten','_muiten'))):
        for f in(1,frame): o.hide_render=(o is straight)==(f==1); o.keyframe_insert('hide_render',frame=f)
def maul(rig):
    h=Vector(people.hand_pos(rig,'r')); d=(Vector(people.hand_pos(rig,'l'))-h).normalized(); from boats import beam; O=[beam(h-d*.14,h+d*.74,.019,shaft_material(),8),beam(h+d*.72-Vector((.17,0,0)),h+d*.72+Vector((.17,0,0)),.085,people.flat_mat('vo_go',(.17,.085,.04),.85),14)]; [people.bone_attach(o,rig,'hand_r') for o in O]
def build_soldier(name,who,pose,expression,weapon=None,headband=True,tattoo=True,loincloth=(.045,.032,.028),sash=(.40,.018,.012),seed=0,length=.60,mud=0.,sweat=.55,toward=None,taller=0.,**kw):
    M=dict(heroes.CHARACTERS[who]); build=list(M['build']); build[3]=min(1,build[3]+taller); M['build']=tuple(build); r=heroes.character(name,M,pose_spec=SOLDIER_POSES[pose],seed=seed,detail=False,tattoo=tattoo,mud=mud,sweat=sweat); heroes.loincloth(r,loincloth,length,sash); heroes.headband(r) if headband else None; heroes.express(r,[(1,expression)]); bpy.context.scene.frame_set(1); people.ground(r); bpy.context.view_layer.update(); h=r.pose.bones['head'].head.copy()
    for s_,q in HAND_TARGETS.get(pose,{}).items(): people.reach(r,s_,Vector(q[:3])+(h if len(q)>3 else Vector()),(1 if s_=='l' else -1,.3,-.5))
    if weapon: {'sword':sword,'spear':spear,'bow':bow,'maul':maul}[weapon](r,**({'toward':toward} if toward else {}))
    return freeze(r,name)
ROSTER=[      # ten, nguoi, dang, bieu cam, vu khi, ...
 ('rower0','l1','row',dict(anger=.45,shout=.25),None,dict(seed=1)),('rower1','l2','row_low',dict(resolve=1.),None,dict(seed=2,headband=False,loincloth=(.10,.06,.03))),('rower2','l3','row',dict(shout=.8,anger=.3),None,dict(seed=3)),('rower3','l4','row_low',dict(anger=.8),None,dict(seed=4,headband=False,sash=(.10,.07,.04))),
 ('fighter0','l1','bow',dict(resolve=1.),'bow',dict(seed=5)),('fighter1','l2','spear',dict(shout=1.,anger=.4),'spear',dict(seed=6,loincloth=(.10,.055,.028))),('fighter2','l3','slash',dict(shout=1.1),'sword',dict(seed=7)),('fighter3','l4','bow',dict(anger=.6,resolve=.4),'bow',dict(seed=8,headband=False,loincloth=(.05,.05,.055))),('fighter4','dt','war_cry',dict(shout=1.2),None,dict(seed=9,headband=False)),('fighter5','l1','raise',dict(shout=1.),'spear',dict(seed=10,toward=(.02,-.06,1.),taller=.1)),('fighter6','yk','slash',dict(anger=1.,shout=.3),'sword',dict(seed=11)),('fighter7','l4','stand',dict(resolve=1.),'spear',dict(seed=12,toward=(0,0,1.),headband=True)),
 ('stake_worker0','l3','maul',dict(anger=.7),'maul',dict(seed=13,mud=.55,headband=False)),('stake_worker1','l1','push',dict(anger=.8),None,dict(seed=14,mud=.62)),('stake_worker2','l2','haul',dict(shout=.4,anger=.6),None,dict(seed=15,mud=.5)),('stake_worker3','l4','point',dict(shout=.7),None,dict(seed=16,mud=.45,headband=False)),('stake_worker4','l2','maul',dict(resolve=.8),'maul',dict(seed=17,mud=.6)),('stake_worker5','l3','push',dict(resolve=1.),None,dict(seed=18,mud=.7,loincloth=(.10,.06,.03)))]
for i_,(who_,band_,cloth_) in enumerate((('l1',True,(.045,.032,.028)),('l2',True,(.10,.06,.03)),('l3',True,(.05,.05,.055)),('l4',False,(.045,.032,.028)),('l2',False,(.035,.030,.034)))): ROSTER.append(('parade%d'%i_,who_,None,None,None,dict(headband=band_,loincloth=cloth_,seed=30+i_)))      # hang quan duyet binh: hai dang (nghiem / ho Sat That)
def build_two_pose_soldier(name,who,headband=True,loincloth=(.045,.032,.028),seed=0):
    r=heroes.character(name,heroes.CHARACTERS[who],pose_spec=SOLDIER_POSES['attention'],seed=seed,detail=False,tattoo=True,sweat=.55); heroes.loincloth(r,loincloth); heroes.headband(r) if headband else None; spear(r,'l',(0,0,1.)); people.animate(r,[(1,SOLDIER_POSES['attention']),(2,SOLDIER_POSES['oath'])]); heroes.express(r,[(1,dict(resolve=.9)),(2,dict(shout=1.05,anger=.35))]); return freeze(r,name,True)
def build_army(only=None):
    O=[build_two_pose_soldier(t,a,**k) if d is None else build_soldier(t,a,d,b,v,**k) for t,a,d,b,v,k in ROSTER if not only or t in only]; bpy.data.libraries.write(ARMY_FILE,set(O),path_remap='ABSOLUTE',fake_user=True,compress=False) if not only else None; return O
def load_soldiers(prefix):      # lay cac luoi co ten bat dau bang 'dau' vao collection dang mo
    names=sorted(n for n in(t[0] for t in ROSTER) if n.startswith(prefix)); O=[bpy.data.objects[n] for n in names if n in bpy.data.objects]
    if len(O)<len(names):
        with bpy.data.libraries.load(ARMY_FILE,link=False) as (a,b): b.objects=[n for n in a.objects if n in names]
        O=[o for o in b.objects]; [bpy.context.collection.objects.link(o) for o in O]
    return sorted(O,key=lambda o:o.name)
