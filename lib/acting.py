"""Vai dien cua tap phim: dung nhan vat Dai Viet bang heroes.py, mac do, roi 'dien' (bieu cam, anh mat, chop mat, tho) va phong that vai. Canh phim goi: armored_lord / robed / bare_soldier -> P.pose, P.animate, P.reach... -> express -> finish(NF, khung)."""
import bpy,math,random,numpy as np
from mathutils import Vector,Matrix
import people, heroes, armor, soldiers
rad=math.radians; CLOTH_START=-64; CAST=[]
ROBE_COLORS={      # ao: (nen, vien co, hoa theu). Mau la tuong tuong; kieu co cheo, tay rong, dai ban vuong theo tranh 1363
 'red':dict(color=(.24,.020,.016),trim=(.60,.42,.16),pattern=(.62,.36,.10)),'indigo':dict(color=(.035,.070,.17),trim=(.62,.50,.30),pattern=(.16,.26,.46)),'yellow':dict(color=(.62,.36,.06),trim=(.30,.02,.015),pattern=(.85,.62,.22)),'gold':dict(color=(.52,.27,.05),trim=(.09,.03,.05),pattern=(.80,.55,.20)),
 'ivory':dict(color=(.60,.54,.44),trim=(.34,.05,.03),pattern=(.78,.70,.52)),'white':dict(color=(.60,.55,.47),trim=(.38,.31,.22),pattern=None),'ash':dict(color=(.075,.060,.052),trim=(.26,.20,.13),pattern=None),'black':dict(color=(.030,.028,.034),trim=(.30,.05,.03),pattern=None)}
# dang dung oai phong: chong guom, ha guom, gio guom, chi guom
HANDS_ON_SWORD={'pre':[('spine_02','X',-3)],'upperarm_l':(.34,-.42,-1),'lowerarm_l':(-.40,-1,-.25),'hand_l':(-.3,-1,-.2),'grip_l':62,'upperarm_r':(-.34,-.42,-1),'lowerarm_r':(.40,-1,-.25),'hand_r':(.3,-1,-.2),'grip_r':62,'thigh_l':(.20,-.06,-1),'thigh_r':(-.20,.04,-1),'turn':[('head','X',-3)]}
PROUD={'pre':[('spine_02','X',-4)],'upperarm_r':(-.36,-.02,-1),'lowerarm_r':(-.20,-.38,-1),'hand_r':(-.10,-.60,-.9),'grip_r':78,'upperarm_l':(.55,.16,-1),'lowerarm_l':(-.42,-.62,-.62),'hand_l':(-.70,-.35,-.30),'grip_l':45,'thigh_l':(.20,-.16,-1),'thigh_r':(-.20,.12,-1),'turn':[('head','X',-4)]}
SWORD_RAISED=dict(PROUD,pre=[('spine_01','X',-5),('spine_02','Z',-12)],upperarm_r=(-.50,.05,.86),lowerarm_r=(-.02,-.02,1),hand_r=(.05,.10,1),turn=[('head','X',-8)])
SWORD_POINTING=dict(PROUD,pre=[('spine_01','X',7),('spine_02','Z',13)],upperarm_r=(-.20,-1,.14),lowerarm_r=(-.05,-1,.13),hand_r=(0,-1,.10),thigh_l=(.18,-.42,-1),calf_l=(.02,.12,-1),thigh_r=(-.20,.30,-1),calf_r=(-.03,.42,-1),turn=[('neck_01','X',-3),('head','X',-5)])
ONE_KNEE={'pre':[('spine_01','X',7)],'thigh_l':(.24,-1,-.02),'calf_l':(.02,.10,-1),'foot_l':(0,-1,-.22),'thigh_r':(-.16,.06,-1),'calf_r':(-.04,1,-.06),'foot_r':(0,.35,-1),'upperarm_l':(.26,-.62,-.95),'lowerarm_l':(-.12,-1,-.12),'hand_l':(-.05,-1,-.35),'grip_l':40,'upperarm_r':(-.52,.12,-1),'lowerarm_r':(.42,-.72,-.55),'hand_r':(.62,-.42,-.35),'grip_r':72,'turn':[('neck_01','X',-6),('head','X',-8)]}      # quy mot goi, khuyu tay tren goi, tay kia chong hong
mirrored=lambda d: {**{k[:-1]+('r' if k[-1]=='l' else 'l') if k[-2:] in('_l','_r') else k:((-v[0],)+tuple(v[1:]) if isinstance(v,tuple) else v) for k,v in d.items()}}      # doi ben
def rest_on_sword(r,height=1.04,front=-.33):      # hai tay dat len chuoi guom, mui cham dat
    M=r.matrix_world; bpy.context.view_layer.update(); [people.reach(r,k,M@Vector((x,front,height+z)),(M.to_3x3()@Vector((1 if k=='l' else -1,.2,-.3)))) for k,x,z in(('r',-.015,-.03),('l',.02,.035))]; [people.grip(r,k,66) for k in 'lr']; soldiers.sword(r,toward=M.to_3x3()@Vector((.0,-.10,-1.)),length=.84)
def _pose_args(k): return dict(pose_spec=k) if isinstance(k,dict) else dict(pose_name=k)
def _register(r,**k): r['acting']=1; CAST.append(dict(r=r,**k)); return r
def armored_lord(name='THD',pose='stand',who='thd',helmet=False,cloak=True,nf=200,**k):      # Hung Dao Vuong mac giap
    r=heroes.character(name,heroes.CHARACTERS[who],**_pose_args(pose)); heroes.battle_dress(r,helmet=helmet,cloak=cloak,nf=nf,f0=CLOTH_START,**k); return _register(r,cloth=cloak)
def robed(name,who,pose='stand',color='red',crown=False,hat=False,nf=200,shoes=True,**k):      # ao dai tay rong, vai phong that
    r=heroes.character(name,heroes.CHARACTERS[who],**_pose_args(pose)); heroes.robe(r,f0=CLOTH_START,nf=nf,**{**ROBE_COLORS[color],**k}); heroes.topknot_crown(r) if crown else 0; heroes.cloth_hat(r) if hat else 0; return _register(r,cloth=True,settle=True)
def bare_soldier(name,who,pose='stand',headband=True,loincloth=(.045,.032,.028),sash=(.40,.018,.012),mud=0.,sweat=.55,length=.60,tattoo=True):      # linh hoac gia tuong minh tran xam rong
    r=heroes.character(name,heroes.CHARACTERS[who],tattoo=tattoo,mud=mud,sweat=sweat,**_pose_args(pose)); heroes.loincloth(r,loincloth,length,sash); heroes.headband(r) if headband else 0; return _register(r,cloth=False)
def express(r,keys,gaze=None,seed=None):      # keys: [(khung,{'quyet':.8})]
    heroes.express(r,keys); heroes.gaze(r,gaze) if gaze else None; next(v for v in CAST if v['r'] is r).update(blink=False if seed==-1 else True,seed=seed or len(CAST)*7+1)
def face_light(r,offset,e,color,size=.5):      # den nho di theo dau, cho mat co hon (chi soi nhan vat o gan)
    bpy.context.view_layer.update(); h=r.matrix_world@r.pose.bones['head'].head+Vector((0,0,.07)); l=bpy.data.lights.new('face_light','AREA'); l.energy=e; l.color=color; l.size=size; o=bpy.data.objects.new('face_light',l); bpy.context.scene.collection.objects.link(o); p=h+r.matrix_world.to_3x3().normalized()@Vector(offset); o.matrix_world=Matrix.Translation(p)@(h-p).to_track_quat('-Z','Y').to_matrix().to_4x4(); mw=o.matrix_world.copy(); o.parent=r; o.matrix_parent_inverse=r.matrix_world.inverted(); o.matrix_world=mw; return o
def parasol(base,height,r=.92,color=(.62,.34,.04),trim=(.42,.02,.015)):      # long vua: tan vai vang, ria do ru tua (kieu long: gia dinh)
    from boats import beam; x,y,z=base; n=48; a=np.linspace(0,2*math.pi,n,endpoint=False); pr=[(.03,.30),(.30*r,.25),(.65*r,.15),(r,.0),(r*1.005,-.02),(r*1.01,-.20)]; V=np.concatenate([np.stack([x+np.sin(a)*q,y-np.cos(a)*q,z+height+h-(.012 if q>.5*r else 0)*np.cos(a*12)],-1) for q,h in pr]); t=people.mesh_obj('long_tan',V.tolist(),armor.grid_faces(n,4,True),armor.silk_material('long_vang',color,.35)); d=people.mesh_obj('long_diem',V[4*n:].tolist(),armor.grid_faces(n,2,True),armor.silk_material('long_do',trim,.25)); O=[t,d]
    for o,v in((t,V),(d,V[4*n:])): q=o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); q.data.foreach_set('vector',v[:len(o.data.vertices)].astype('f4').ravel())
    O+=[beam((x,y,z-.3),(x,y,z+height+.32),.022,people.flat_mat('go_do',(.20,.02,.012),.4),10),people.lathe('long_dinh',[(0,0),(.035,.0),(.045,.03),(.02,.07),(.03,.09),(0,.14)],armor.gold_material(),16,(x,y,z+height+.30))]; return O
def _settle_from_rest(r):      # tu the goc tai F0 -> dang dau canh, de vai roi vao nep that
    s=bpy.context.scene; s.frame_set(1); B=r.pose.bones; rest=[(b,b.rotation_mode,(b.rotation_quaternion if b.rotation_mode=='QUATERNION' else b.rotation_euler).copy(),b.location.copy()) for b in B]
    for b,m,q,l in rest:
        d='rotation_quaternion' if m=='QUATERNION' else 'rotation_euler'
        for f in(CLOTH_START+28,1): setattr(b,d,q); b.location=l; b.keyframe_insert(d,frame=f); b.keyframe_insert('location',frame=f) if b.name=='Root' else 0
        setattr(b,d,(1,0,0,0) if m=='QUATERNION' else (0,0,0)); b.location=(0,0,0); b.keyframe_insert(d,frame=CLOTH_START); b.keyframe_insert('location',frame=CLOTH_START) if b.name=='Root' else 0
    s.frame_set(1)
def finish(NF,frames=None,with_cloth=True):
    """goi sau khi canh dung xong: chop mat, vai. khung: danh sach khung se chup (None = ca canh). with_cloth=False: bo buoc tinh vai (lau nhat), chi de thu goc may."""
    if not CAST: return
    s=bpy.context.scene; size=False; bpy.context.view_layer.update()
    for v in CAST:
        r=v['r']
        if v.get('settle'): _settle_from_rest(r)
        if v.get('blink',True): heroes.blink(r,NF,v.get('seed',3))
    last=(max(frames) if frames else NF)+3; C=[m for o in s.objects for m in o.modifiers if m.type=='CLOTH']
    if not with_cloth: [setattr(m,'show_render',False) for m in C]; C=[]
    if C:
        for m in C: m.point_cache.frame_start=CLOTH_START; m.point_cache.frame_end=last
        a,b=s.frame_start,s.frame_end; s.frame_set(CLOTH_START); import time; t=time.time(); bpy.ops.ptcache.bake_all(bake=True); s.frame_start,s.frame_end=a,b; print('VAI',len(C),'tam, toi khung',last,round(time.time()-t,1),'s; bake',[m.point_cache.is_baked for m in C],flush=True)
    s.frame_set(1)
