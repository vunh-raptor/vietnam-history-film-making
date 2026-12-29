"""Do dung chung tren song: tau Nguyen, thuyen Dai Viet, nguoi cheo, lua, khoi, ten. history_shot.py nap vao chung mot khong gian ten. Thuyen huong -Y."""
import math,random; import bpy, core, people, boats
from node_builder import NB, new_material
from mathutils import Vector, noise, Matrix
river_random=random.Random(201); bpy_scene=core.reset(); core.quality(bpy_scene,samples=int(core.argv('spp','16')))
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
    o=people.mesh_obj(name,V,F,None)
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
    with core.into('vsrc'): import soldiers; return soldiers.load_soldiers('rower'),soldiers.load_soldiers('fighter')
def arm(o,kind):
    """gan vu khi vao mesh nhan vat da nuong (uoc luong vi tri tay theo dang)"""
    w=people.flat_mat('wood',(.16,.09,.04),.6); st=people.flat_mat('steel',(.3,.3,.3),.3,.9); L=[]
    if kind=='bow':
        c=Vector((.52,-.72,1.36)); d=Vector((.7,-.75,0)).normalized(); pr=None
        for i in range(13): t=i/6-1; q=c-d*(.26*t*t)+Vector((0,0,.72*t)); L.append(boats.beam(pr,q,.016,w,5)) if pr else 0; pr=q
        L.append(boats.beam(c-d*.55,c+d*.35,.007,w,4))
    if kind=='spear': c=Vector((-.12,-.55,.98)); d=Vector((.12,-1,.05)).normalized(); L.append(boats.beam(c-d*1.0,c+d*1.7,.018,w,6)); L.append(boats.beam(c+d*1.7,c+d*2.0,.035,st,4,.002))
    if kind=='sword': c=Vector((.42,-.35,1.95)); L.append(boats.beam(c,c+Vector((.10,-.25,.75)),.022,st,4,.006))
    bpy.ops.object.select_all(action='DESELECT')
    for x in L+[o]: x.select_set(True)
    bpy.context.view_layer.objects.active=o; bpy.ops.object.join()
def yuan_crew():
    with core.into('ysrc'):
        L=[people.bake(people.person('y%d'%i,skin=k,outfit='yuan',col=c,headgear='yuan',detail=False,pose_name=p,seed=i),decimate=.3) for i,(c,p,k) in enumerate([((.05,.07,.14),'stand','middleage_asian_male'),((.14,.05,.04),'spear','young_asian_male'),((.10,.08,.05),'bow','middleage_asian_male'),((.05,.07,.14),'fall','young_asian_male'),((.08,.07,.06),'point','middleage_asian_male')])]
        arm(L[1],'spear'); arm(L[2],'bow'); return L
def staff(rig,side='r',L=1.75,mat=None,ang=(0,0,1)):
    p=people.hand_pos(rig,side); d=Vector(ang).normalized(); z=p.z-rig.location.z; o=boats.beam(p-d*z,p+d*(L-z),.017,mat or people.flat_mat('wood',(.16,.09,.04),.5),10); people.bone_attach(o,rig,'hand_'+side); return o
FLAME_SHAPE = ((0, 0), (.52, .03), (.88, .11), (1., .23), (.93, .37), (.68, .55), (.38, .74), (.14, .90), (0, 1.))  # bán kính, độ cao của một lưỡi lửa


def flame_material():
    """Lửa không phải khối đặc phát sáng: lõi thấp vàng trắng, lên ngọn và ra rìa thì ngả cam rồi trong dần."""
    m = bpy.data.materials.get("fire")
    if m:
        return m
    m, z, out = new_material("fire")
    m.use_fake_user = True
    height = z.xyz(z.n("ShaderNodeTexCoord").outputs["Generated"])[2]
    edge = z.n("ShaderNodeLayerWeight", {"Blend": .42}).outputs["Facing"]
    heat = z.m("MULTIPLY", z.m("SUBTRACT", 1., edge), z.ss(height, 1.05, .10, .16, 1.))
    color = z.ramp(heat, [(0, (1., .11, .008)), (.30, (1., .27, .035)), (.62, (1., .50, .13)), (1, (1., .74, .36))])
    haze = z.m("EXPONENT", z.m("DIVIDE", z.n("ShaderNodeLightPath").outputs["Ray Length"], -260.))
    glow = z.n("ShaderNodeEmission", {0: color, 1: z.m("MULTIPLY", haze, z.m("MULTIPLY_ADD", z.m("POWER", heat, 1.6), 9., .8))}).outputs[0]
    solid = z.m("MULTIPLY", z.ss(edge, .98, .50), z.ss(height, 1., .60))
    z.t.links.new(z.mxs(solid, z.n("ShaderNodeBsdfTransparent").outputs[0], glow), out)
    m.cycles.emission_sampling = "NONE"  # đèn điểm lo phần chiếu sáng
    globals().get("WRAPPED", set()).add(m.name)  # vật liệu trong suốt không bọc sương được: bọc vào là hiện thành khối
    return m


def _torch_material(name, albedo, embers, lit=True):
    """Cán tre và giẻ cháy: gần đen, chỗ sát lửa hồng lên khi đuốc còn cháy; embers: độ sáng của than trong giẻ."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m, z, out = new_material(name)
    m.use_fake_user = True
    place = z.n("ShaderNodeTexCoord").outputs
    near_fire = z.ss(z.xyz(place["Generated"])[2], .70, 1.)
    coal = z.ss(z.noi(place["Object"], 46., 5.).outputs[0], .56, .74)
    shine = z.m("ADD", z.m("MULTIPLY", near_fire, .10 if lit else 0.), z.m("MULTIPLY", coal, embers))
    z.t.links.new(z.n("ShaderNodeBsdfPrincipled", {"Base Color": albedo, "Roughness": .85, "Emission Color": (1., .24, .04), "Emission Strength": shine}).outputs[0], out)
    m.cycles.emission_sampling = "NONE"
    return m


def torch_body(loc, h=1.7, seed=0, embers=1.1):
    """Cán tre và đầu quấn giẻ tẩm nhựa, không có lửa. loc: gốc ngọn lửa; embers=0: đuốc đã tắt, cháy đen."""
    x, y, z = loc
    lit = embers > 0
    rg = random.Random(seed)
    tilt = rg.uniform(-.05, .05), rg.uniform(-.05, .05)
    pole = boats.beam((x - tilt[0] * h, y - tilt[1] * h, z - h), (x, y, z - .06), .024, _torch_material("torch_bamboo" if lit else "torch_bamboo_out", (.060, .040, .022), 0., lit), 8, .019, "torch_pole")
    wrap = people.lathe("torch_pole_head", [(0, -.34), (.026, -.34), (.045, -.27), (.056, -.13), (.053, 0), (.040, .07), (0, .09)], _torch_material("torch_rag" if lit else "torch_rag_out", (.011, .009, .008), embers, lit), 14, loc)
    for v in wrap.data.vertices:
        out = Vector((v.co.x - x, v.co.y - y, 0))
        v.co += out * (.34 * noise.noise(v.co * 21) + .22 * noise.noise(v.co * 53))
    return pole, wrap


def torch(loc, e=160, seed=0, n=300, h=1.7):
    """Đuốc: bốn năm lưỡi lửa chồng nhau quanh đầu giẻ cháy, gió tạt về một phía.

    Cán và đầu đuốc không nhận ánh của đèn đuốc: đèn điểm nằm sát bên sẽ đốt cán trắng bệch, trông như cây nến."""
    x, y, z = loc
    rg = random.Random(seed)
    parts = torch_body(loc, h, seed)
    ripple = bpy.data.textures.get("flame_ripple") or bpy.data.textures.new("flame_ripple", "CLOUDS")
    ripple.noise_scale = .11
    rise = bpy.data.objects.get("flame_rise")
    if not rise:
        rise = bpy.data.objects.new("flame_rise", None)
        bpy.context.collection.objects.link(rise)
        for f in (1, n):
            rise.location.z = (f - 1) / 24 * 1.5
            rise.keyframe_insert("location", frame=f)
        core.linear(rise)
    for i in range(5):
        angle, away = rg.uniform(0, 6.28), rg.uniform(.030, .058) if i else 0.
        tall, wide = (rg.uniform(.26, .45), rg.uniform(.042, .060)) if i else (.60, .076)
        f = people.lathe("torch_flame", [(r * wide, k * tall) for r, k in FLAME_SHAPE], flame_material(), 10)
        f.location = (x + away * math.cos(angle), y + away * math.sin(angle), z - .08 + (rg.uniform(-.05, .06) if i else 0.))
        f.visible_shadow = f.visible_diffuse = False
        smooth = f.modifiers.new("smooth", "SUBSURF")
        smooth.levels = smooth.render_levels = 2
        lick = f.modifiers.new("lick", "DISPLACE")
        lick.texture, lick.texture_coords, lick.texture_coords_object, lick.strength, lick.mid_level = ripple, "OBJECT", rise, wide * 1.7, .5
        for k in range(1, n + 3, 3):
            gust = .24 + .13 * math.sin(k / 13 + seed) + rg.uniform(-.09, .09)
            f.scale = (rg.uniform(.78, 1.18), rg.uniform(.78, 1.18), rg.uniform(.68, 1.28))
            f.rotation_euler = (gust * .35 + rg.uniform(-.06, .06), gust, rg.uniform(-.2, .2))
            f.keyframe_insert("scale", frame=k)
            f.keyframe_insert("rotation_euler", frame=k)
    l = core.light("POINT", (x, y, z + .3), e, (1, .5, .18), .12)
    core.flicker(l, e, .22, 1, n, 2, seed)
    unlit = bpy.data.collections.get("torch_parts") or bpy.data.collections.new("torch_parts")
    for part in parts:
        unlit.objects.link(part)
    for member in unlit.collection_objects:
        member.light_linking.link_state = "EXCLUDE"
    l.light_linking.receiver_collection = unlit
    return l


def move(o,n,p0,p1,rz=0,bob=.12,roll=.02,seed=0,step=8):
    """di chuyen + dap denh"""
    r=random.Random(seed); a,b=r.random()*6,r.random()*6
    for f in range(1,n+step,step):
        t=(f-1)/n; o.location=(p0[0]+(p1[0]-p0[0])*t,p0[1]+(p1[1]-p0[1])*t,(p0[2] if len(p0)>2 else 0)+bob*math.sin(f/17+a)); o.rotation_euler=(roll*.6*math.sin(f/21+b),roll*math.sin(f/26+a),rz); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
def heading(p0,p1): return math.atan2(p1[1]-p0[1],p1[0]-p0[0])+math.pi/2
def fleet(ship,pos,n,d,rz=0,wake=True,bob=.14):
    for i,p in enumerate(pos):
        o=core.coll_inst(ship[i%len(ship)] if isinstance(ship,list) else ship,(*p,0)); q=(p[0]+d[0],p[1]+d[1]); move(o,n,p,q,heading(p,q),bob,.03,i)
        if wake:
            f=foam(34,13,'foamY',.7); f.data=f.data; move(f,n,(p[0],p[1],0),(q[0],q[1]),heading(p,q),0,0,i)
MUDW=(.060,.042,.024)
