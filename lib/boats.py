"""Thuyen: chien thuyen Nguyen (~27 m, day chu V, buom canh doi - tham chieu xac tau Takashima) va thuyen cheo Dai Viet. Mui huong -Y."""
import bpy, math, random
import core, people
from mathutils import Vector
def hull(name,L,B,D,mat,sheer=1.6,stern=.75,bow=.12,n=36,m=9,vee=1.25,z0=0,inner=True,thick=.12):
    """t: 0 mui -> 1 lai. mat boong nam o z0; day o z0-D."""
    def st(t):
        b=B/2*min(1,(bow+(1-bow)*math.sin(min(1,t/.45)*math.pi/2)))*(1 if t<.6 else 1-(1-stern)*((t-.6)/.4)**2)
        zt=z0+sheer*(abs(2*t-1)**2.4)*(1.0 if t<.5 else 1.25); zk=z0-D*(1-(1-min(1,t/.22))**2*.92)*(1 if t<.8 else 1-.45*((t-.8)/.2)**1.5); return b,zt,zk
    V=[];F=[]; w=2*m+1
    for i in range(n+1):
        t=i/n; b,zt,zk=st(t); y=-L/2+L*t
        for j in range(-m,m+1):
            u=j/m; a=abs(u); V.append((b*math.copysign(a**(1/vee) if a else 0,u),y-(1-t)**6*L*.07*(a**2),zk+(zt-zk)*a**2.1))
    for i in range(n):
        for j in range(2*m): k=i*w+j; F.append((k,k+w,k+w+1,k+1))
    F.append(tuple(range(w))); F.append(tuple(reversed(range(n*w,n*w+w))))
    o=people.mesh_obj(name,V,F,mat); s=o.modifiers.new('t','SOLIDIFY'); s.thickness=thick; s.offset=-1; e=o.modifiers.new('e','EDGE_SPLIT'); return o,st
def beam(a,b,r,mat,seg=8,r2=None,name='beam'):
    a,b=Vector(a),Vector(b); d=b-a; q=d.to_track_quat('Z','Y'); V=[];F=[]
    for z,rr in((0,r),(d.length,r2 if r2 is not None else r)):
        for i in range(seg): V.append(a+q@Vector((rr*math.cos(6.2832*i/seg),rr*math.sin(6.2832*i/seg),z)))
    for i in range(seg): k=(i+1)%seg; F.append((i,k,seg+k,seg+i))
    F.append(tuple(range(seg,2*seg))); F.append(tuple(reversed(range(seg)))); return people.mesh_obj(name,V,F,mat,seg>6)
def box(c,s,mat,rot=(0,0,0),bev=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=rot); o=bpy.context.object; o.scale=s; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2
    o.data.materials.append(mat); return o
def sailmat(name,col):
    m=bpy.data.materials.get(name)
    if m: return m
    m=core.pbr(name,'rough_linen',.5,col,rough=.95); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(.45,.28,.14,1); b.inputs['Emission Strength'].default_value=.10; return m
def sail(y,z,w,h,mat,bam,yaw=20,battens=9,belly=.5,torn=0,rnd=random):
    """buom canh doi: tam cong + nep tre ngang."""
    V=[];F=[];nx,nz=12,battens*3; a=math.radians(yaw); L=[]
    pos=lambda u,v:Vector((0,y,z))+Vector((math.cos(a)*(u-.28)*w*(1-.18*v*v),math.sin(a)*(u-.28)*w*(1-.18*v*v),0))+Vector((-math.sin(a),math.cos(a),0))*(-belly*math.sin(math.pi*u)*(.6+.4*math.sin(v*math.pi)))+Vector((0,0,v*h+u*h*.10*(v)))
    for j in range(nz+1):
        for i in range(nx+1): V.append(pos(i/nx,j/nz)+Vector((0,0,0)))
    for j in range(nz):
        for i in range(nx):
            if torn and rnd.random()<torn: continue
            k=j*(nx+1)+i; F.append((k,k+1,k+nx+2,k+nx+1))
    o=people.mesh_obj('sail',V,F,mat); s=o.modifiers.new('t','SOLIDIFY'); s.thickness=.03
    for b in range(battens+1):
        for i in range(0,nx,3): beam(pos(i/nx,b/battens)+Vector((0,-.05,0)),pos((i+3)/nx,b/battens)+Vector((0,-.05,0)),.045,bam,5)
def yuan_ship(crew=None,seed=0,sails=True,torn=0,flag=(.45,.02,.02),lantern=False):
    """Goi trong C.into(...). Boong z=1.7, mon nuoc z=0, song day z=-1.9."""
    R=random.Random(seed); wood=core.pbr('ywood','weathered_brown_planks',.35,(.55,.42,.32)); dk=core.pbr('ydeck','wood_planks_dirt',.4,(.8,.68,.55)); dw=core.pbr('ydark','dark_wooden_planks',.5,(.6,.45,.35)); red=core.pbr('yred','weathered_brown_planks',.35,(.75,.16,.10)); bam=people.flat_mat('bamboo',(.22,.13,.05),.6); rope=people.flat_mat('rope',(.16,.11,.06),.9)
    L,B,D=27,7.2,3.6; h,st=hull('yhull',L,B,D,wood,sheer=2.0,stern=.8,bow=.45,z0=1.75)
    V=[];F=[]  # boong
    for i in range(37):
        t=i/36; b,zt,zk=st(t); y=-L/2+L*t; V+=[(-b*.97,y,1.62+max(0,zt-2.6)*.6),(b*.97,y,1.62+max(0,zt-2.6)*.6)]
        if i: k=2*i; F.append((k-2,k-1,k+1,k))
    people.mesh_obj('deck',V,F,dk,False)
    for sg in(-1,1):   # be mat, lan can, khien
        prev=None
        for i in range(1,36):
            t=i/36; b,zt,_=st(t); p=(sg*b,-L/2+L*t,zt)
            if prev: beam(prev,p,.11,red,6); beam((prev[0],prev[1],prev[2]+.75),(p[0],p[1],p[2]+.75),.06,dw,5); beam((sg*(abs(prev[0])+.02),prev[1],prev[2]-.75),(sg*(b+.02),p[1],p[2]-.75),.09,dw,6)
            if i%2==0: beam(p,(p[0],p[1],p[2]+.8),.05,dw,5)
            if i%2==0 and 5<i<32:
                o=box((p[0]+sg*.07,p[1],p[2]+.45),(.06,.78,.95),R.choice([red,dw,dw]),bev=.02)
            prev=p
    box((0,L*.36,2.9),(5.4,5.8,2.3),red,bev=.05); box((0,L*.36,4.12),(6.0,6.6,.14),dw); 
    for x in(-1.6,0,1.6): box((x,L*.36-2.92,2.8),(1.0,.05,1.5),dw)
    for sg in(-1,1): beam((sg*2.9,L*.36-3.2,4.95),(sg*2.9,L*.36+3.2,4.95),.06,red); [beam((sg*2.9,L*.36+a,4.15),(sg*2.9,L*.36+a,4.95),.05,red,5) for a in(-3.2,-1.6,0,1.6,3.2)]
    beam((-2.9,L*.36-3.2,4.95),(2.9,L*.36-3.2,4.95),.06,red); box((0,-1.2,1.95),(2.2,2.4,.6),dw,bev=.04); box((0,13.9,.4),(.18,1.5,3.6),dw)
    sm=sailmat('ysail',(1.0,.72,.45))
    for y,H,w in((-8.2,12,5.6),(-.2,17,8.6),(6.0,11.5,5)):
        beam((0,y,1.2),(0,y-.03*H,H+1.7),.24 if H>14 else .17,wood,10,.09)
        if sails: sail(y-.35,3.6 if y<5 else 5.6,w,H-(4.4 if y<5 else 6.2),sm,bam,yaw=14+R.uniform(-6,6),battens=9 if H>14 else 7,torn=torn,rnd=R)
        for sg in(-1,1): beam((0,y-.02*H,H+1),(sg*3.2,y+2.2,2.4),.022,rope,4); beam((0,y-.02*H,H+1),(sg*3.2,y-1.6,2.4),.022,rope,4)
    fm=core.pbr('yflag%d'%int(flag[0]*100),'rough_linen',1,tuple(min(1,c*2) for c in flag),rough=.9); H=18.6; V=[];F=[]
    for i in range(11):
        for z in(0,1): V.append((.25*math.sin(i*.9),-.7+i*.28,H-.2-(z*1.1)*(1-i/13)))
        if i: k=2*i; F.append((k-2,k-1,k+1,k))
    people.mesh_obj('flag',V,F,fm)
    if lantern: 
        o=people.lathe('lan',[(0,-.2),(.16,-.15),(.2,0),(.16,.15),(0,.2)],people.flat_mat('lantern',(1,.42,.1),emit=16),14,(0,L*.36-3.3,4.6))
    if crew:
        spots=[(sg*(st((y+L/2)/L)[0]-.75),y) for y in range(-10,8,2) for sg in(-1,1)]+[(R.uniform(-1.6,1.6),R.uniform(-9,6)) for _ in range(9)]
        for x,y in spots:
            if R.random()<.85 and not(abs(x)<1.3 and abs(y+1.2)<1.5): core.inst(R.choice(crew),(x,y,1.63),(0,0,R.uniform(-.5,.5)+(math.pi/2 if x>1.8 else -math.pi/2 if x<-1.8 else 0)))
        for x in(-1.8,.2,1.7): core.inst(R.choice(crew),(x,L*.36-1.6,4.2),(0,0,R.uniform(-.4,.4)))
def viet_boat(rower=None,fighters=None,seed=0,L=15,oars=8,torch=False,flag=True,frames=0):
    """Thuyen cheo dai, thon, hai dau cong. mon nuoc z=0; san z=.25"""
    R=random.Random(seed); wood=core.pbr('vwood','dark_wooden_planks',.6,(1.0,.72,.5)); dk=core.pbr('vdeck','weathered_brown_planks',.7,(.8,.6,.45)); bam=people.flat_mat('bamboo',(.22,.13,.05),.6)
    h,st=hull('vhull',L,2.1,1.15,wood,sheer=1.15,stern=.3,bow=.10,z0=.62,thick=.06,vee=1.4)
    V=[];F=[]
    for i in range(3,34):
        t=i/36; b,zt,_=st(t); V+=[(-b*.86,-L/2+L*t,.22+max(0,zt-1.0)*.8),(b*.86,-L/2+L*t,.22+max(0,zt-1.0)*.8)]
        if i>3: k=2*(i-3); F.append((k-2,k-1,k+1,k))
    people.mesh_obj('vdeck',V,F,dk,False)
    for i in range(oars):
        y=-L*.23+i*L*.55/(oars-1)
        box((0,y+.42,.45),(1.7,.24,.06),dk)
        for sg in(-1,1):
            if rower: core.inst(R.choice(rower),(sg*.5,y+.35,.24),(0,0,0))
            sw=math.radians(16); root=bpy.data.objects.new('oar',None); root.location=(sg*.95,y-.1,.95); bpy.context.collection.objects.link(root)
            o=beam((-sg*.55,.0,.22),(sg*2.6,.0,-1.02),.03,bam,6); o.parent=root; bl=box((sg*2.75,0,-1.08),(.75,.035,.24),dk,rot=(0,sg*.37,0)); bl.parent=root
            ph=R.uniform(-.8,.8)
            for f in range(1,(frames or 1)+1,6):
                a=f/44*2*math.pi; root.rotation_euler=(0,sg*(-.10*math.cos(a)+.02),sg*.36*math.sin(a)); root.keyframe_insert('rotation_euler',frame=f+int(ph))
    if fighters:
        for y in(-L*.41,-L*.355): core.inst(R.choice(fighters),(R.uniform(-.12,.12),y,.42),(0,0,R.uniform(-.3,.3)))
        core.inst(R.choice(fighters),(0,L*.38,.42),(0,0,R.uniform(-.3,.3)))
        for y in(-L*.18,0,L*.2): core.inst(R.choice(fighters),(R.uniform(-.1,.1),y,.24),(0,0,R.uniform(-.4,.4)))
    if flag:
        beam((0,L*.42,.6),(0,L*.42,4.4),.035,bam); fm=core.pbr('vflag','rough_linen',1,(.95,.55,.08),rough=.9); V=[];F=[]
        for i in range(9):
            for z in(0,1): V.append((.12*math.sin(i*1.1),L*.42+i*.17,4.35-z*.95*(1-i/9)))
            if i: k=2*i; F.append((k-2,k-1,k+1,k))
        people.mesh_obj('vfl',V,F,fm)
