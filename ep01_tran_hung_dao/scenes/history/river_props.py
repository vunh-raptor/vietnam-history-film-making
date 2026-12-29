"""Do dung chung tren song: tau Nguyen, thuyen Dai Viet, nguoi cheo, lua, khoi, ten. history_shot.py nap vao chung mot khong gian ten. Thuyen huong -Y."""
import math,random; import bpy, core as C, people as P, boats as B
from mathutils import Vector, noise, Matrix
R=random.Random(201); s=C.reset(); C.quality(s,samples=int(C.argv('spp','16')))
RIVER_HALF_WIDTH=130   # nua be rong long song
def key(o,path,*kv,idx=-1):
    for f,v in kv:
        if idx<0: setattr(o,path,v)
        else: getattr(o,path)[idx]=v
        o.keyframe_insert(path,frame=f,index=idx)
# ---------- moi truong
KS=[(-330,-620,110,150),(-210,-760,85,115),(-470,-560,140,190),(300,-900,120,120),(-90,-1050,95,140),(480,-760,150,160),(80,-1250,140,125),(-650,-900,190,230),(230,-1400,120,170),(-260,640,120,120),(-60,900,130,150),(170,760,110,105),(420,620,150,170),(-480,560,150,175),(330,1000,160,150),(-300,1050,150,140)]
_st=None
def foam(L=26,W=9,name='foam',a=.75):
    """vet nuoc sau thuyen"""
    V=[];F=[];n=26
    for i in range(n+1):
        t=i/n; w=.5+W/2*t**.75
        for j in range(9): u=j/4-1; V.append((u*w,L*t,.035))
    for i in range(n):
        for j in range(8): k=i*9+j; F.append((k,k+1,k+10,k+9))
    m=bpy.data.materials.get(name)
    o=P.mesh_obj(name,V,F,None)
    if not m:
        m=bpy.data.materials.new(name); m.use_nodes=True; N,K=m.node_tree.nodes,m.node_tree.links; b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(.62,.58,.5,1); b.inputs['Roughness'].default_value=.6
        t=N.new('ShaderNodeTexCoord'); g=N.new('ShaderNodeSeparateXYZ'); K.new(t.outputs['Generated'],g.inputs[0]); ns=N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=1.3; ns.inputs['Detail'].default_value=8; ge=N.new('ShaderNodeNewGeometry'); K.new(ge.outputs['Position'],ns.inputs['Vector'])
        def M(op,a,c):
            x=N.new('ShaderNodeMath'); x.operation=op; x.use_clamp=op in('MULTIPLY_ADD','SUBTRACT')
            for i,v in enumerate((a,c)):
                if isinstance(v,(int,float)): x.inputs[i].default_value=v
                else: K.new(v,x.inputs[i])
            return x.outputs[0]
        ed=M('ABSOLUTE',M('ADD',M('MULTIPLY',g.outputs[0],2),-1),0); fade=M('MULTIPLY',M('SUBTRACT',1,g.outputs[1]),M('MULTIPLY',M('SUBTRACT',1,M('POWER',ed,6)),M('ADD',.35,M('POWER',ed,3))))
        K.new(M('MULTIPLY',M('MULTIPLY',M('SUBTRACT',ns.outputs[0],.47),6*a),fade),b.inputs['Alpha']); m.surface_render_method='BLENDED'
    o.data.materials.append(m); o.visible_shadow=False; return o
# ---------- nguoi
VP=[('row',1),('bow',0),('spear',0),('stand',0),('raise',0)]
def viet_crew():      # quan Dai Viet moi (lib/soldiers.py -> models/viet_army.blend)
    with C.into('vsrc'): import soldiers as Q; return Q.load_soldiers('rower'),Q.load_soldiers('fighter')
def arm(o,kind):
    """gan vu khi vao mesh nhan vat da nuong (uoc luong vi tri tay theo dang)"""
    w=P.flat_mat('wood',(.16,.09,.04),.6); st=P.flat_mat('steel',(.3,.3,.3),.3,.9); L=[]
    if kind=='bow':
        c=Vector((.52,-.72,1.36)); d=Vector((.7,-.75,0)).normalized(); pr=None
        for i in range(13): t=i/6-1; q=c-d*(.26*t*t)+Vector((0,0,.72*t)); L.append(B.beam(pr,q,.016,w,5)) if pr else 0; pr=q
        L.append(B.beam(c-d*.55,c+d*.35,.007,w,4))
    if kind=='spear': c=Vector((-.12,-.55,.98)); d=Vector((.12,-1,.05)).normalized(); L.append(B.beam(c-d*1.0,c+d*1.7,.018,w,6)); L.append(B.beam(c+d*1.7,c+d*2.0,.035,st,4,.002))
    if kind=='sword': c=Vector((.42,-.35,1.95)); L.append(B.beam(c,c+Vector((.10,-.25,.75)),.022,st,4,.006))
    bpy.ops.object.select_all(action='DESELECT')
    for x in L+[o]: x.select_set(True)
    bpy.context.view_layer.objects.active=o; bpy.ops.object.join()
def yuan_crew():
    with C.into('ysrc'):
        L=[P.bake(P.person('y%d'%i,skin=k,outfit='yuan',col=c,headgear='yuan',detail=False,pose_name=p,seed=i),decimate=.3) for i,(c,p,k) in enumerate([((.05,.07,.14),'stand','middleage_asian_male'),((.14,.05,.04),'spear','young_asian_male'),((.10,.08,.05),'bow','middleage_asian_male'),((.05,.07,.14),'fall','young_asian_male'),((.08,.07,.06),'point','middleage_asian_male')])]
        arm(L[1],'spear'); arm(L[2],'bow'); return L
def staff(rig,side='r',L=1.75,mat=None,ang=(0,0,1)):
    p=P.hand_pos(rig,side); d=Vector(ang).normalized(); z=p.z-rig.location.z; o=B.beam(p-d*z,p+d*(L-z),.017,mat or P.flat_mat('wood',(.16,.09,.04),.5),10); P.bone_attach(o,rig,'hand_'+side); return o
def torch(loc,e=160,seed=0,n=300,h=1.7):
    B.beam((loc[0],loc[1],loc[2]-h),loc,.03,P.flat_mat('wood',(.16,.09,.04)),6,name='torch_pole'); m=P.flat_mat('flame',(1,.36,.06),emit=38)
    f=P.lathe('torch_flame',[(0,-.05),(.075,.04),(.085,.12),(.05,.27),(.015,.42),(0,.46)],m,10,loc); f.visible_shadow=False
    r=random.Random(seed)
    for k in range(1,n,3): f.scale=(1+r.uniform(-.25,.25),1+r.uniform(-.25,.25),1+r.uniform(-.3,.35)); f.location=(0,0,0); f.keyframe_insert('scale',frame=k)
    f.data.transform(Matrix.Translation(-Vector(loc))); f.location=loc; f.animation_data_clear() if 0 else None
    for fc in C.fcurves(f):
        pass
    l=C.light('POINT',(loc[0],loc[1],loc[2]+.3),e,(1,.5,.18),.12); C.flicker(l,e,.22,1,n,2,seed); return l
def move(o,n,p0,p1,rz=0,bob=.12,roll=.02,seed=0,step=8):
    """di chuyen + dap denh"""
    r=random.Random(seed); a,b=r.random()*6,r.random()*6
    for f in range(1,n+step,step):
        t=(f-1)/n; o.location=(p0[0]+(p1[0]-p0[0])*t,p0[1]+(p1[1]-p0[1])*t,(p0[2] if len(p0)>2 else 0)+bob*math.sin(f/17+a)); o.rotation_euler=(roll*.6*math.sin(f/21+b),roll*math.sin(f/26+a),rz); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
def heading(p0,p1): return math.atan2(p1[1]-p0[1],p1[0]-p0[0])+math.pi/2
def fleet(ship,pos,n,d,rz=0,wake=True,bob=.14):
    for i,p in enumerate(pos):
        o=C.coll_inst(ship[i%len(ship)] if isinstance(ship,list) else ship,(*p,0)); q=(p[0]+d[0],p[1]+d[1]); move(o,n,p,q,heading(p,q),bob,.03,i)
        if wake:
            f=foam(34,13,'foamY',.7); f.data=f.data; move(f,n,(p[0],p[1],0),(q[0],q[1]),heading(p,q),0,0,i)
MUDW=(.060,.042,.024)
