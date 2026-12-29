"""Giap tru, mu, ao choang cho nhan vat the he 2 (heroes.py). Can cu: tuong Kim Cuong chua Doi Son (the ky 12): hai mieng nguc xoay oc, vai mat ho phu, tam bung hinh khanh, vay giap rua chuoi, mu tru co num, che ma.
Gia dinh: mau son den thep vang, day do, ao choang, ngu mu; so hang la giap; cach ghep. La giap roi, gan cung theo xuong."""
import bpy,math,random,numpy as np,cv2,os
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
import people
from node_builder import *
PATTERN_DIR=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','character')+'/'; rad=math.radians; smoothstep=lambda x,a,b: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(x,'f8')-a)/(b-a),0,1))
_PATTERNS={}
def pattern_map(k):
    if k not in _PATTERNS: _PATTERNS[k]=(cv2.imread(PATTERN_DIR+k+'.png',-1).astype('f4')/65535,cv2.imread(PATTERN_DIR+k+'_m.png',0)>127)
    return _PATTERNS[k]
# ================= vat lieu
def _existing(n): return bpy.data.materials.get(n)
def gold_material(n='giap_vang',color=(.86,.56,.20),wear=.6):      # dong thep vang, hoc toi vi bui va gi
    if _existing(n): return _existing(n)
    m,z,out=new_material(n); m.use_fake_user=True; r=z.n('ShaderNodeTexCoord').outputs['Object']; k=z.n('ShaderNodeAttribute'); k.attribute_name='cao'; h=k.outputs['Fac']; swell=z.noi(r,34.,6.).outputs[0]; no2=z.noi(r,240.,3.).outputs[0]; d=z.m('MULTIPLY',z.ss(z.m('ADD',h,z.m('MULTIPLY',z.m('SUBTRACT',swell,.5),.5)),.52,.18),wear); c=z.mix(d,color,(.030,.022,.014)); c=z.mix(z.m('MULTIPLY',z.ss(swell,.56,.72),.35*wear),c,(.10,.085,.045))
    b=z.n('ShaderNodeBsdfPrincipled',{'Metallic':1.}); z.set(b.inputs['Base Color'],c); z.set(b.inputs['Roughness'],z.m('ADD',.20,z.m('ADD',z.m('MULTIPLY',swell,.16),z.m('MULTIPLY',d,.40)))); z.set(b.inputs['Metallic'],z.m('SUBTRACT',1.,z.m('MULTIPLY',d,.55))); bp=z.n('ShaderNodeBump',{'Strength':.35,'Distance':.0012}); z.set(bp.inputs['Height'],z.m('ADD',no2,z.m('MULTIPLY',swell,1.5))); z.t.links.new(bp.outputs[0],b.inputs['Normal']); z.t.links.new(b.outputs[0],out); return m
def lamella_material(n='giap_la',base=(.020,.012,.011),edge=(.55,.34,.12)):      # la giap son then, mep lo dong
    if _existing(n): return _existing(n)
    m,z,out=new_material(n); m.use_fake_user=True; r=z.n('ShaderNodeTexCoord').outputs['Object']; k=z.n('ShaderNodeAttribute'); k.attribute_name='cao'; swell=z.noi(r,60.,6.).outputs[0]; w=z.ss(z.m('ADD',k.outputs['Fac'],z.m('MULTIPLY',z.m('SUBTRACT',swell,.5),.75)),.62,.86); sc=z.noi(z.v('MULTIPLY',r,(400.,400.,60.)),1.,3.).outputs[0]; c=z.mix(w,z.mix(z.ss(swell,.35,.7),base,tuple(q*2.2 for q in base)),edge)
    b=z.n('ShaderNodeBsdfPrincipled',{'Coat Weight':.55,'Coat Roughness':.16}); z.set(b.inputs['Base Color'],c); z.set(b.inputs['Metallic'],z.m('ADD',.25,z.m('MULTIPLY',w,.75))); z.set(b.inputs['Roughness'],z.m('ADD',.24,z.m('MULTIPLY',z.ss(sc,.4,.75),.28))); bp=z.n('ShaderNodeBump',{'Strength':.25,'Distance':.0008}); z.set(bp.inputs['Height'],z.m('ADD',sc,swell)); z.t.links.new(bp.outputs[0],b.inputs['Normal']); z.t.links.new(b.outputs[0],out); return m
def leather_material(n='da_thuoc',color=(.085,.032,.016)):
    if _existing(n): return _existing(n)
    m,z,out=new_material(n); m.use_fake_user=True; r=z.n('ShaderNodeTexCoord').outputs['Object']; v=z.n('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=260.; z.set(v.inputs['Vector'],r); swell=z.noi(r,18.,5.).outputs[0]; b=z.n('ShaderNodeBsdfPrincipled'); z.set(b.inputs['Base Color'],z.mix(z.ss(swell,.3,.75),tuple(q*.45 for q in color),tuple(min(1,q*1.7) for q in color))); z.set(b.inputs['Roughness'],z.m('ADD',.38,z.m('MULTIPLY',swell,.3))); bp=z.n('ShaderNodeBump',{'Strength':.5,'Distance':.0010}); z.set(bp.inputs['Height'],z.m('ADD',z.ss(v.outputs[0],0.,.12),z.m('MULTIPLY',swell,2.))); z.t.links.new(bp.outputs[0],b.inputs['Normal']); z.t.links.new(b.outputs[0],out); return m
def silk_material(n,color,translucency=.35,pattern=None,torn=0.,coarse=False):      # vai: lua (tho=False) co dich sang nguoc nang, hoac gai tho; hoa: mau theu hoa tron
    if _existing(n): return _existing(n)
    m,z,out=new_material(n); m.use_fake_user=True; a=z.n('ShaderNodeAttribute'); a.attribute_name='rest'; r=a.outputs['Vector']; swell=z.noi(r,5.,5.).outputs[0]; sc=9000. if not coarse else 3200.; x,y,zz=z.xyz(r); s1=z.m('SINE',z.m('MULTIPLY',zz,sc)); s2=z.m('SINE',z.m('MULTIPLY',z.m('ADD',x,y),sc)); w=z.m('MULTIPLY',s1,s2); c=z.mix(z.ss(swell,.25,.75),tuple(q*.62 for q in color),tuple(min(1,q*1.22) for q in color)); c=z.mix(z.m('MULTIPLY',z.ss(z.noi(r,3.2,6.).outputs[0],.52,.75),.35 if coarse else .14),c,tuple(q*.35 for q in color)); ro=.62 if not coarse else .88
    if pattern:
        f=lambda q: z.m('SUBTRACT',z.m('FRACT',q),.5); q=.088; u=z.m('DIVIDE',z.m('ARCTAN2',x,z.m('MULTIPLY',y,-1.)),2*math.pi/round(2*math.pi*.17/q)); v=z.m('DIVIDE',zz,q); xa=z.m('ABSOLUTE',x); on_arm=z.m('GREATER_THAN',xa,.215); u=z.m('ADD',z.m('MULTIPLY',u,z.m('SUBTRACT',1.,on_arm)),z.m('MULTIPLY',z.m('DIVIDE',x,q),on_arm)); cb=z.com(z.m('ADD',f(z.m('ADD',u,z.m('MULTIPLY',z.m('FLOOR',v),.5))),.5),z.m('ADD',z.m('MULTIPLY',f(v),1.),.5),0.); cv=z.v('ADD',z.v('MULTIPLY',z.v('SUBTRACT',cb,(.5,.5,0)),(1.35,1.35,0)),(.5,.5,0)); im=z.img(PATTERN_DIR+'flower.png',cv,'Non-Color','Cubic','CLIP'); k=z.ss(im,.38,.50); k=z.m('MULTIPLY',z.m('MULTIPLY',k,z.m('MAXIMUM',z.ss(zz,1.30,1.22),on_arm)),z.ss(z.m('ABSOLUTE',z.m('SUBTRACT',xa,.215)),.012,.03)); c=z.mix(z.m('MULTIPLY',k,.75),c,pattern); ro=z.m('SUBTRACT',ro,z.m('MULTIPLY',k,.25))
    b=z.n('ShaderNodeBsdfPrincipled',{'Sheen Weight':.35 if not coarse else .15,'Sheen Roughness':.4}); z.set(b.inputs['Base Color'],c); z.set(b.inputs['Roughness'],ro); z.set(b.inputs['Sheen Tint'],tuple(min(1,q*1.5+.1) for q in color)); bp=z.n('ShaderNodeBump',{'Strength':.4,'Distance':.0006 if not coarse else .0014}); z.set(bp.inputs['Height'],z.m('ADD',w,z.m('MULTIPLY',z.noi(r,60.,4.).outputs[0],2.))); z.t.links.new(bp.outputs[0],b.inputs['Normal']); sh=b.outputs[0]
    if translucency: t=z.n('ShaderNodeBsdfTranslucent'); z.set(t.inputs[0],tuple(min(1,q*1.8+.02) for q in color)); sh=z.mxs(translucency,sh,t.outputs[0])
    z.t.links.new(sh,out); return m
# ================= be mat than minh va tay chan (tu the goc)
class BodyFrame:
    def __init__(s,rig,skin):
        s.rig,s.skin=rig,skin; B=rig.data.bones; s.B={b.name:(b.head_local.copy(),b.tail_local.copy()) for b in B}; b=skin.b; dn=set(B.keys()); s.gn={g.index:g.name for g in b.vertex_groups if g.name in dn}; TH={'pelvis','spine_01','spine_02','spine_03','neck_01','clavicle_l','clavicle_r'}; s.w={}
        for v in b.data.vertices: s.w[v.index]=sorted(((s.gn[g.group],g.weight) for g in v.groups if g.group in s.gn and g.weight>.02),key=lambda q:-q[1])[:4]
        th={i for i in skin.body if s.w[i] and s.w[i][0][0] in TH}; T=[t for t in skin.T if all(i in th for i in t)]; s.torso_tree=BVHTree.FromPolygons(skin.V,T); s.shoulder_z=s.B['upperarm_l'][0].z; s.waist_z=s.B['spine_01'][0].z+.045; s.hip_z=s.B['thigh_l'][0].z; s.nt=96; s.z0,s.dz=s.hip_z-.08,.01; Z=np.arange(s.z0,s.shoulder_z+.055,s.dz); s.cy=np.array([np.mean([skin.V[i].y for i in th if abs(skin.V[i].z-z)<.02] or [0]) for z in Z]); s.cy=np.convolve(np.pad(s.cy,4,'edge'),np.ones(9)/9,'valid'); Rr=np.full((len(Z),s.nt),np.nan)
        for j,z in enumerate(Z):
            for i in range(s.nt):
                a=2*math.pi*i/s.nt; d=Vector((math.sin(a),-math.cos(a),0)); o=Vector((0,s.cy[j],z)); h=s.torso_tree.ray_cast(o+d*.5,-d)[0]
                if h and (h-o).length<.30: Rr[j,i]=(h-o).length
        for j in range(len(Z)):
            ok=~np.isnan(Rr[j])
            if ok.sum()>8: i=np.arange(s.nt); xp=np.r_[i[ok]-s.nt,i[ok],i[ok]+s.nt]; Rr[j]=np.interp(i,xp,np.tile(Rr[j][ok],3))
        for j in range(1,len(Z)): Rr[j]=np.where(np.isnan(Rr[j]),Rr[j-1],Rr[j])
        for j in range(len(Z)-2,-1,-1): Rr[j]=np.where(np.isnan(Rr[j]),Rr[j+1],Rr[j])
        q=np.hstack([Rr]*3).astype('f4'); s.R=cv2.GaussianBlur(q,(0,0),2.2)[:,s.nt:2*s.nt]; s.nz=len(Z)
    def r(s,th,z): j=np.clip((np.asarray(z)-s.z0)/s.dz,0,s.nz-1.001); i=(np.asarray(th)/(2*math.pi)*s.nt)%s.nt; j0=j.astype(int); i0=i.astype(int)%s.nt; fj,fi=j-j0,i-np.floor(i); i1=(i0+1)%s.nt; return (s.R[j0,i0]*(1-fi)+s.R[j0,i1]*fi)*(1-fj)+(s.R[j0+1,i0]*(1-fi)+s.R[j0+1,i1]*fi)*fj
    def yc(s,z): return np.interp(z,s.z0+np.arange(s.nz)*s.dz,s.cy)
    def torso(s,th,z,off=0.):      # diem tren minh: th=0 truoc nguc, + sang trai nhan vat
        th,z=np.broadcast_arrays(np.asarray(th,'f8'),np.asarray(z,'f8')); r=s.r(th,z)+off; return np.stack([np.sin(th)*r,s.yc(z)-np.cos(th)*r,z],-1)
    def skirt(s,th,z,off=0.,flare=.28):      # vay giap: xoe dan tu hong xuong
        th,z=np.broadcast_arrays(np.asarray(th,'f8'),np.asarray(z,'f8')); zt=s.waist_z-.02; r=np.maximum(s.r(th,np.maximum(z,s.hip_z+.02)),s.r(th,np.full_like(z,s.hip_z+.02))*smoothstep(zt-z,0,.08))+off+np.clip(zt-z,0,None)*flare; c=s.yc(np.maximum(z,s.hip_z+.02)); return np.stack([np.sin(th)*r,c-np.cos(th)*r,z],-1)
    def limb(s,bone,t,ph,off=0.,shift=0.):      # quanh tay/chan: t 0..1 doc xuong, ph=0 huong ngoai (+lech ve truoc)
        a,b=(np.array(q) for q in s.B[bone]); ax=(b-a)/np.linalg.norm(b-a); sg=1 if bone.endswith('_l') else -1; e=np.array([sg*1.,0,0]) if 'arm' in bone else np.array([0,-1.,0]); e=e-ax*e.dot(ax); e/=np.linalg.norm(e); f=np.cross(ax,e); f=f if f[1]<0 or 'arm' not in bone else -f
        if 'arm' not in bone: f=np.array([sg*1.,0,0]); f=f-ax*f.dot(ax); f/=np.linalg.norm(f)
        t,ph=np.broadcast_arrays(np.asarray(t,'f8'),np.asarray(ph,'f8')); p=a+ax*(t[...,None]*np.linalg.norm(b-a)); g=ph+shift; d=np.cos(g)[...,None]*e+np.sin(g)[...,None]*f; key=(bone,); 
        if not hasattr(s,'_o'): s._o={}
        if key not in s._o:
            tt=np.linspace(-.15,1.1,26); R=np.zeros(26)
            for i,q in enumerate(tt):
                o=a+ax*(q*np.linalg.norm(b-a)); L=[]
                for k in range(12): w=np.cos(k*math.pi/6)*e+np.sin(k*math.pi/6)*f; h=s.skin.bvh.ray_cast(Vector(o+w*.16),Vector(-w))[0]; L.append((np.array(h)-o)@w if h else .05)
                R[i]=np.median(L)
            s._o[key]=(tt,np.convolve(np.pad(R,2,'edge'),[.1,.2,.4,.2,.1],'valid'))
        r=np.interp(t,*s._o[key])+off; return p+d*r[...,None],d
    def weights_at(s,p):      # trong so xuong cua dinh than gan nhat
        _,_,i,_=s.skin.bvh.find_nearest(Vector(p)); w=s.w[s.skin.T[i][0]]; q=sum(b for _,b in w) or 1; return [(a,b/q) for a,b in w]
class Merger:      # gop nhieu manh thanh 1 mesh, moi manh gan cung theo xuong
    def __init__(s,k,name,mat): s.k,s.name,s.mat=k,name,mat; s.V=[];s.F=[];s.C=[];s.W=[];s.n=0
    def add(s,V,F,height=None,w=None):
        V=np.asarray(V,'f8').reshape(-1,3); s.V.append(V); s.F+=[tuple(i+s.n for i in f) for f in F]; s.C.append(np.zeros(len(V)) if height is None else np.broadcast_to(np.asarray(height,'f8').ravel(),(len(V),))); s.W.append((s.n,len(V),w if w is not None else s.k.weights_at(V.mean(0)))); s.n+=len(V)
    def build(s,cord=0.,sub=0,goc=40):
        me=bpy.data.meshes.new(s.name); me.from_pydata(np.concatenate(s.V).tolist(),[],s.F); a=me.attributes.new('cao','FLOAT','POINT'); a.data.foreach_set('value',np.concatenate(s.C).astype('f4')); me.materials.append(s.mat); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new(s.name,me); bpy.context.collection.objects.link(o); G={}
        for i0,n,w in s.W:
            if callable(w): w=w
            for b,q in w: G.setdefault(b,o.vertex_groups.new(name=b) if b not in o.vertex_groups else o.vertex_groups[b]).add(range(i0,i0+n),q,'REPLACE')
        if cord: t=o.modifiers.new('day','SOLIDIFY'); t.thickness=cord; t.offset=-1
        if sub: t=o.modifiers.new('sub','SUBSURF'); t.levels=t.render_levels=sub
        m=o.modifiers.new('xuong','ARMATURE'); m.object=s.k.rig; o.parent=s.k.rig; return o
def grid_faces(n,m,closed=False): return [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m-1) for i in range(n if closed else n-1)]
# --- la giap
_nx,_nz=6,8
def lamella_shape():      # la giap: long mang, duoi bo tron, song giua; tra ve (u,v,n,mep)
    u,v=np.meshgrid(np.linspace(-1,1,_nx+1),np.linspace(0,1,_nz)); bo=np.where(v>.72,np.sqrt(np.clip(1-((v-.72)/.28)**2,0,1))*.55+.45,1.); u2=u*bo; e=np.minimum(1-np.abs(u),1.)*3; edge=np.clip(1-np.minimum(1-np.abs(u),(1-v)*3.2)*2.6,0,1); n=.0030*(1-u**2)+.0012*np.exp(-(u/.16)**2)-.0016*edge**2; return u2,v,n,edge
def lamella_row(G,f,ths,z,w,h,tilt=.006,tw=None,cao0=0.):      # mot hang la doc theo f(th,z): tam tren cua la o z
    u,v,n,edge=lamella_shape(); F=grid_faces(_nx+1,_nz)
    for i,t in enumerate(ths):
        zc=float(z(t)) if callable(z) else z; a,b,c=(np.asarray(f(t+dt,zc-dz_)) for dt,dz_ in((0,0),(.03,0),(0,h))); tx=(b-a)/np.linalg.norm(b-a); up=(a-c)/np.linalg.norm(a-c); outward=np.cross(tx,up); outward/=np.linalg.norm(outward); outward=outward if outward@np.array([a[0],a[1]-G.k.yc(zc),0])>0 else -outward; stagger=.0012*(i%2); Q=a+tx*(u[...,None]*w/2*1.14)-up*(v[...,None]*h)+outward*((n+tilt*v+stagger)[...,None]); G.add(Q,F,.18+.82*edge,tw(t,zc) if tw else None)
def lacing(G,f,ths,z,r=.0021,w=None):      # hang chi do: mui chi ngan
    n=6; ps=[]
    for t in ths:
        for dt in(-.012,.012): a=np.asarray(f(t+dt,z+.004)); b=np.asarray(f(t+dt,z-.012)); ax=b-a; L=np.linalg.norm(ax); ax/=L; e=np.cross(ax,[0,0,1.]) if abs(ax[2])<.9 else np.cross(ax,[1.,0,0]); e/=np.linalg.norm(e); g=np.cross(ax,e); V=[a+ax*L*q+(e*math.cos(k*2*math.pi/n)+g*math.sin(k*2*math.pi/n))*r*s_ for q,s_ in((0,.4),(.2,1),(.8,1),(1,.4)) for k in range(n)]; G.add(V,grid_faces(n,4,True),None,w(t,z) if w else None)
def relief(G,key,pos,n=150,height=.012,w=None,base=0.,scale=(1.,1.)):      # tam cham noi: pos(u,v)->(diem, phap tuyen)
    h,m=pattern_map(key); g=np.linspace(-1,1,n); u,v=np.meshgrid(g,g[::-1]); mp=((u+1)*(h.shape[1]-1)/2).astype('f4'),((1-v)*(h.shape[0]-1)/2).astype('f4'); H=cv2.remap(h,mp[0],mp[1],cv2.INTER_LINEAR); M=cv2.remap(m.astype('f4'),mp[0],mp[1],cv2.INTER_LINEAR)>.5; p,nn=pos(u*scale[0],v*scale[1]); Q=p+nn*((H*height+base)[...,None]); idx=np.full((n,n),-1); 
    F=[(j*n+i,(j+1)*n+i,(j+1)*n+i+1,j*n+i+1) for j in range(n-1) for i in range(n-1) if M[j,i] and M[j,i+1] and M[j+1,i] and M[j+1,i+1]]; used=sorted({q for f in F for q in f}); mp_={q:i for i,q in enumerate(used)}; bl=cv2.GaussianBlur(H,(0,0),n*.030); c=np.clip(.5+(H-bl)*7,0,1); G.add(Q.reshape(-1,3)[used],[tuple(mp_[q] for q in f)[::-1] for f in F],c.reshape(-1)[used],w)
def on_torso(k,th0,z0,rw,rh,off,skirt=False,flatness=0.):      # ham pos cho phu_dieu tren minh / vay
    def f(u,v):
        z=z0+v*rh; r0=float(k.r(th0,z0)) if not skirt else np.linalg.norm(k.skirt(th0,z0,off)[:2]-[0,k.yc(z0)]); th=th0+u*rw/r0; g=k.skirt if skirt else k.torso; p=g(th,z,off); a=g(th+.02,z,off)-p; b=g(th,z+.01,off)-p; n=np.cross(a,b); n/=np.linalg.norm(n,axis=-1,keepdims=True)
        if flatness: p0=g(np.array(th0),np.array(z0),off); a0=g(np.array(th0+.02),np.array(z0),off)-p0; b0=g(np.array(th0),np.array(z0+.01),off)-p0; a0/=np.linalg.norm(a0); b0=b0-a0*(b0@a0); b0/=np.linalg.norm(b0); q=p0+a0*(u*rw)[...,None]+b0*(v*rh)[...,None]; p=p*(1-flatness)+q*flatness; n0=np.cross(a0,b0); n=n*(1-flatness)+n0*flatness
        return p,n
    return f
def on_limb(k,bone,t0,lt,rw,off,shift=0.,mirrored=False):
    L=(k.B[bone][1]-k.B[bone][0]).length
    def f(u,v):
        t=t0+(v if mirrored else -v)*lt/L; ph=u*rw; s=1 if bone.endswith('_l') else -1; p,d=k.limb(bone,t,ph*(-s if 'arm' in bone else 1),off,shift); return p,d
    return f
# ================= bo giap chien
def lamellar_armor(rig,skin,G_=None,lamella_color=(.020,.012,.011),edge=(.55,.34,.12),cord=(.42,.018,.012),gold=(.86,.56,.20),arm_guards=True,skirt=True,shoulders=True,name=''):
    k=BodyFrame(rig,skin); n=rig.name+name; O=[]; L=Merger(k,n+'_la',lamella_material('giap_la'+name,lamella_color,edge)); V=Merger(k,n+'_vang',gold_material('giap_vang'+name,gold)); D=Merger(k,n+'_day',people.flat_mat('day_giap'+name,cord,.75)); T=Merger(k,n+'_da',leather_material()); f=lambda t,z: k.torso(t,z,.030)
    zt,zd=k.shoulder_z-.075,k.waist_z-.005; rows=6; h=.066
    for j in range(rows):      # than giap: hang la doc
        z=zd+.045+(zt-zd-.03)*(j)/(rows-1); nn=46; ths=(np.arange(nn)+.5*(j%2))*2*math.pi/nn; ths=[t for t in ths if not(j>=rows-1 and 1.05<(t%(2*math.pi))<2.1 or j>=rows-1 and 4.18<(t%(2*math.pi))<5.23)]; lamella_row(L,f,ths,z,2*math.pi*.165/nn,h); lacing(D,lambda t,z: k.torso(t,z,.0375),ths,z-.012)
    for sg in(1,-1): relief(V,'chest',on_torso(k,sg*.70,k.shoulder_z-.112,.074,.078,.043,flatness=.70),170,.017)
    relief(V,'flower',on_torso(k,0.,k.shoulder_z-.108,.030,.030,.047,flatness=.9),80,.012); relief(V,'chime_plate',on_torso(k,0.,k.shoulder_z-.180,.034,.040,.043,flatness=.8),90,.008)      # khoa nguc giua      # hai mieng nguc
    for j in range(3):      # yem vai: ba hang la toa quanh co, phu vai
        rr=.112+.047*j; cc=30+7*j; zv=k.shoulder_z+.062-.019*j-.016*(j==2); u,v,nn_,edge_=lamella_shape(); Fv=grid_faces(_nx+1,_nz)
        for i in range(cc):
            t=(i+.5*(j%2))*2*math.pi/cc; d=np.array([math.sin(t),-math.cos(t),0.]); y0=float(k.yc(k.shoulder_z))+.004; ky=.86; rho=lambda q: np.array([d[0]*q*1.12,d[1]*q*ky+y0,0]); ha=lambda q: zv-.55*max(0,q-rr)-.030*abs(d[1])**2*(q/.1-.6)-.35*max(0,q-.17)*abs(d[0]); zb=lambda q: max([h_[2]+.036 for h_ in[k.skin.bvh.ray_cast(Vector((*rho(q)[:2],k.shoulder_z+.055+.05*abs(d[0])**2)),Vector((0,0,-1)))[0]] if h_ and h_[2]>k.shoulder_z-.09]+[ha(q)]); a=rho(rr)+[0,0,zb(rr)-.014]; b=rho(rr+.066)+[0,0,zb(rr+.066)-.014]; dn=(b-a)/np.linalg.norm(b-a); tx=np.array([-d[1]*1.12*-1,0,0]) if 0 else np.cross([0,0,1.],d); tx/=np.linalg.norm(tx); outward=np.cross(dn,tx); outward=outward if outward[2]>0 else -outward; w_=2*math.pi*(rr+.035)/cc
            L.add(a+tx*(u[...,None]*w_/2*1.10*(.86+.20*v[...,None]))+dn*(v[...,None]*.066)+outward*((nn_+.006*v+.0012*(i%2)+.022)[...,None]),Fv,.18+.82*edge_,[('spine_03',.55),('clavicle_l' if d[0]>0 else 'clavicle_r',.45*min(1,abs(d[0])*1.6)),('spine_02',.45-.45*min(1,abs(d[0])*1.6))])
            p=a+dn*.012+outward*.0285; q=a-dn*.006+outward*.0265; m_=6; ax=(p-q)/np.linalg.norm(p-q); g_=np.cross(ax,outward); D.add([q+(p-q)*t_+(outward*math.cos(k_*2*math.pi/m_)+g_*math.sin(k_*2*math.pi/m_))*.0021*s_ for t_,s_ in((0,.4),(.2,1),(.8,1),(1,.4)) for k_ in range(m_)],grid_faces(m_,4,True),None,[('spine_03',.55),('clavicle_l' if d[0]>0 else 'clavicle_r',.45)])
    for sg in(1,-1): relief(V,'flower',lambda u,v,sg=sg: (np.stack([sg*(.118+0*u)+u*.030,-.030-.020*v*0-.062+v*0+u*0+k.yc(k.shoulder_z)-.028+u*0,v*.030+k.shoulder_z+.018],-1),np.broadcast_to(np.array([sg*.25,-.85,.46]),u.shape+(3,))),70,.012,[('spine_03',.6),('clavicle_l' if sg>0 else 'clavicle_r',.4)])      # khuy cai ao choang
    def band(z0,z1,off,ridge,n=120):      # dai vien vong
        a=np.linspace(0,2*math.pi,n,endpoint=False); pr=[(z1,off-.004),(z1,off+ridge),((z0+z1)/2,off+ridge*.55),(z0,off+ridge),(z0,off-.004)]; return np.concatenate([k.torso(a,z,o) for z,o in pr]),grid_faces(n,5,True)
    q=band(k.waist_z-.030,k.waist_z+.030,.036,.004); T.add(*q,w=[('spine_01',.6),('pelvis',.4)])
    for i in range(18):      # dai lung ban vuong (tranh 1363)
        t=2*math.pi*(i+.5)/18; p=lambda u,v,t=t: (lambda a,b,c: (a+(np.stack([u*0,u*0,v*0],-1)),np.broadcast_to(b,a.shape)))(k.torso(t+u*.115,k.waist_z+v*.021,.041),np.array([math.sin(t),-math.cos(t),0]),0)
        g=np.linspace(-1,1,14); u,v=np.meshgrid(g,g); e=np.maximum(np.abs(u),np.abs(v)); H=.0035*smoothstep(1-e,0,.12)+.0022*np.exp(-((e-.72)/.10)**2)+.003*np.exp(-(np.hypot(u,v)/.35)**2); a,b=p(u,v); V.add(a+b*H[...,None],grid_faces(14,14),np.clip(H/.006,0,1),[('spine_01',.6),('pelvis',.4)])
    relief(V,'tiger',on_torso(k,0.,k.waist_z,.058,.050,.046,flatness=.9),120,.018,[('spine_01',.6),('pelvis',.4)])      # khoa dai mat ho
    for sg,s in((1,'l'),(-1,'r')):
        if shoulders:
            for j in range(3): t=.40+.17*j; ph=np.linspace(-1.65,1.65,13)+.06*(j%2); limb_row(L,k,'upperarm_'+s,ph,t,.024,.058,.030); 
            relief(V,'tiger',on_limb(k,'upperarm_'+s,.155,.108,1.30,.046,shift=.34),200,.028,[('upperarm_'+s,.72),('clavicle_'+s,.28)])
        if arm_guards:      # bao co tay
            a=np.linspace(0,2*math.pi,40,endpoint=False); pr=[(.26,.010),(.28,.017),(.32,.013),(.36,.016),(.40,.012),(.60,.012),(.80,.011),(.85,.016),(.89,.012),(.93,.017),(.95,.010)]; Q=np.concatenate([k.limb('lowerarm_'+s,np.full(40,t),a,o)[0] for t,o in pr]); T.add(Q,grid_faces(40,len(pr),True)); relief(V,'flower',on_limb(k,'lowerarm_'+s,.60,.040,.95,.0135,shift=.2),80,.008,[('lowerarm_'+s,1.)])
            for t in(.30,.90): b_=np.linspace(0,2*math.pi,48,endpoint=False); Q=np.concatenate([k.limb('lowerarm_'+s,np.full(48,t+d_),b_,o)[0] for d_,o in((-.028,.012),(-.02,.019),(0,.0215),(.02,.019),(.028,.012))]); V.add(Q,grid_faces(48,5,True),.8)
    if skirt:
        w=lambda t,z: [('pelvis',1-.55*float(smoothstep(k.waist_z-z,.05,.35))),('thigh_l' if math.sin(t)>0 else 'thigh_r',.55*float(smoothstep(k.waist_z-z,.05,.35)))]; fv=lambda t,z: k.skirt(t,z,.034); M=[]
        for lo,hi,nh in((.24,1.42,6),(1.50,2.55,5),(2.62,3.66,5),(3.73,4.78,5),(4.86,6.04,6)):      # nam ta giap
            for j in range(nh): z=k.waist_z-.045-.056*j; r_=.19+.016*j; c=int((hi-lo)*r_/.0245); ths=lo+(hi-lo)*(np.arange(c)+.5)/c; lamella_row(L,fv,ths,z,(hi-lo)*r_/c*1.03,.068,tw=w); lacing(D,lambda t,z: k.skirt(t,z,.0415),ths,z-.012,w=w)
            zc=k.waist_z-.045-.056*nh+.004; ths=np.linspace(lo+.03,hi-.03,int((hi-lo)*.30/.030)); lamella_row(T,fv,ths,zc,.034,.105,tilt=.010,tw=w)      # rua da
            for t in ths:      # hat dong dau rua
                p=np.asarray(k.skirt(t,zc-.098,.050)); a,b=np.meshgrid(np.linspace(0,2*math.pi,10,endpoint=False),np.linspace(-1.45,1.45,6)); V.add(p+.0075*np.stack([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)],-1),grid_faces(10,6,True),.8,w(t,zc))
        relief(V,'chime_plate',on_torso(k,0.,k.waist_z-.155,.108,.125,.047,skirt=True,flatness=.55),190,.013,[('pelvis',.86),('thigh_l',.07),('thigh_r',.07)])
    for s in 'lr':      # ong chan + hoa goi
        a=np.linspace(0,2*math.pi,44,endpoint=False); pr=[(.10,.010),(.13,.018),(.17,.013),(.22,.016),(.5,.013),(.78,.012),(.83,.017),(.87,.012)]; T.add(np.concatenate([k.limb('calf_'+s,np.full(44,t),a,o)[0] for t,o in pr]),grid_faces(44,len(pr),True),None,[('calf_'+s,1.)]); relief(V,'flower',on_limb(k,'calf_'+s,.02,.060,.92,.022),100,.012,[('calf_'+s,.7),('thigh_'+s,.3)])
        for ph in(-.5,0,.5): q=np.linspace(.22,.78,14); u_=np.linspace(-1,1,5); p=np.concatenate([k.limb('calf_'+s,q,np.full(14,ph+u*.10),.014+.005*(1-u*u))[0][None] for u in u_]); V.add(p,grid_faces(14,5),.6,[('calf_'+s,1.)])
    O=[L.build(.0014),V.build(.0025),D.build(),T.build(.003)]; return k,O
def limb_row(G,k,bone,phs,t,w,h,off):      # hang la quanh bap tay
    u,v,n,edge=lamella_shape(); F=grid_faces(_nx+1,_nz); L=(k.B[bone][1]-k.B[bone][0]).length
    for i,ph in enumerate(phs):
        a,d=k.limb(bone,np.array(t),np.array(ph),off,.3); b,_=k.limb(bone,np.array(t),np.array(ph+.05),off,.3); c,_=k.limb(bone,np.array(t+h/L),np.array(ph),off,.3); tx=(b-a)/np.linalg.norm(b-a); up=(a-c)/np.linalg.norm(a-c); G.add(a+tx*(u[...,None]*w/2*1.12)-up*(v[...,None]*h)+d*((n+.007*v+.0012*(i%2))[...,None]),F,.18+.82*edge,[(bone,1.)])
# ================= mu tru
def helmet(rig,skin,k,gold=(.86,.56,.20),plume=(.45,.02,.015),name=''):
    n=rig.name+name; W=[('head',1.)]; V=Merger(k,n+'_mu_vang',gold_material('giap_vang'+name,gold)); L=Merger(k,n+'_mu_la',lamella_material('giap_la'+name)); D=Merger(k,n+'_mu_day',people.flat_mat('day_giap'+name,(.42,.018,.012),.75)); c=np.array([0,skin.cy+.004,skin.zt]); rx,ry=skin.rs+.016,skin.ry+.014; ng=72; a=np.linspace(0,2*math.pi,ng,endpoint=False)
    def ring(r,z,front_dip=0.): return np.stack([c[0]+np.sin(a)*rx*r,c[1]-np.cos(a)*ry*r,c[2]+z+front_dip*np.cos(a)],-1)
    pr=[(1.02,-.075),(1.03,-.060),(1.02,-.040),(.965,-.012),(.86,.012),(.70,.030),(.50,.043),(.30,.050),(.16,.053)]; L.add(np.concatenate([ring(r,z,.018 if i<3 else .010) for i,(r,z) in enumerate(pr)]),grid_faces(ng,len(pr),True),np.repeat([.6,.3,.25,.2,.2,.2,.2,.3,.5],ng),W)
    for i in range(8):      # gan noi doc mu
        t=2*math.pi*(i+.5)/8; q=np.linspace(0,1,16); R_=np.interp(q,np.linspace(0,1,7),[1.02,.965,.86,.70,.50,.30,.16]); Z_=np.interp(q,np.linspace(0,1,7),[-.040,-.012,.012,.030,.043,.050,.053]); u=np.linspace(-1,1,5); Q=np.stack([np.stack([c[0]+np.sin(t+uu*.045/np.maximum(R_,.25))*rx*(R_+.012+.040*(1-uu*uu)),c[1]-np.cos(t+uu*.045/np.maximum(R_,.25))*ry*(R_+.012+.040*(1-uu*uu)),c[2]+Z_+.003+.010*math.cos(t)],-1) for uu in u]); V.add(Q,grid_faces(16,5),.75,W)
    vp=[(1.03,-.082),(1.075,-.080),(1.085,-.070),(1.055,-.064),(1.055,-.052),(1.085,-.046),(1.075,-.036),(1.02,-.034)]; V.add(np.concatenate([ring(r,z,.018) for r,z in vp]),grid_faces(ng,len(vp),True),np.repeat([.3,.8,1,.3,.3,1,.8,.3],ng),W)
    pt=lambda th,z,o: np.stack([c[0]+np.sin(th)*(rx*1.05+o),c[1]-np.cos(th)*(ry*1.05+o),c[2]+z+.018*np.cos(th)],-1); dn=lambda th: np.stack([np.sin(th),-np.cos(th),th*0],-1)
    relief(V,'tiger',lambda u,v: (pt(u*.40,-.030+v*.040+.006,.006),dn(u*.40)),130,.016,W)      # tran mu mat ho
    for sg in(1,-1): relief(V,'chest',lambda u,v,sg=sg: (pt(sg*.88+u*.21,-.052+v*.022,.004),dn(sg*.88+u*.21)),90,.008,W)
    nb=[(.16,.050),(.17,.060),(.10,.066),(.13,.075),(.20,.086),(.20,.098),(.12,.108),(.05,.112),(.04,.150),(.0,.153)]; b=np.linspace(0,2*math.pi,24,endpoint=False); V.add(np.concatenate([np.stack([c[0]+np.sin(b)*.10*r*1.1,c[1]-np.cos(b)*.10*r*1.1,b*0+c[2]+z],-1) for r,z in nb]),grid_faces(24,len(nb),True),.7,W)      # num mu
    for sg in(1,-1):      # che ma: tam cong, xoay oc
        nv,nu=26,14; t=np.linspace(0,1,nv); m=np.linspace(-1,1,nu); th0=1.52-.30*t; ha=.34-.13*t**1.5; Q=[]; 
        for tt,h0,w0 in zip(t,th0,ha): th=h0+m*w0; r=1.045-.10*tt; Q.append(np.stack([sg*np.sin(th)*rx*r,c[1]-np.cos(th)*ry*r*1.02,m*0+c[2]-.070-.105*tt-.006*(1-m*m)*(tt>.97)],-1))
        Q=np.array(Q); L.add(Q,grid_faces(nu,nv),np.clip(np.maximum(np.abs(np.broadcast_to(m,(nv,nu)))*1.1-.1,np.broadcast_to(t[:,None],(nv,nu))**9),.2,1),W); relief(V,'chest',lambda u,v,sg=sg: (lambda th,z,r: (np.stack([sg*np.sin(th)*(rx*r+.004),c[1]-np.cos(th)*(ry*r*1.02+.004),z],-1),np.stack([sg*np.sin(th),-np.cos(th),th*0],-1)))(1.44+u*.24,c[2]-.112+v*.027,1.01),90,.009,W)
    fg=lambda t,z: (lambda q: np.stack([c[0]+np.sin(t)*rx*q,c[1]-np.cos(t)*ry*q,z],-1))(1.05+np.clip(c[2]-.085-z,0,None)*3.2)
    for j in range(3): cc=15; ths=np.linspace(1.92,4.36,cc)+.04*(j%2); lamella_row(L,fg,ths,c[2]-.082-.040*j,.031+.003*j,.052,tw=lambda t,z: W); lacing(D,lambda t,z: fg(t,z)*[1.015,1.0,1.],ths,c[2]-.093-.040*j,w=lambda t,z: W)
    O=[V.build(.002),L.build(.0018),D.build()]; rg=random.Random(2); S=[]      # ngu do: chum long bay
    for _ in range(2600):
        a_=rg.random()*6.283; r=rg.random()**.5*.007; p=Vector((math.cos(a_)*r,c[1]+math.sin(a_)*r,c[2]+.150)); v=Vector((math.cos(a_)*.16,math.sin(a_)*.16+.10,1.)).normalized(); Q=[p]; LL=rg.uniform(.26,.44)
        for i in range(8): v=(v+Vector((rg.gauss(0,.035)+.05*math.sin(i*1.1+a_),.34+rg.gauss(0,.04),-.40+.07*i))).normalized(); p=p+v*(LL/8); Q.append(p.copy())
        S.append(Q)
    cv=bpy.data.hair_curves.new(n+'_ngu'); cv.add_curves([9]*len(S)); cv.attributes['position'].data.foreach_set('vector',np.array([q[:] for s_ in S for q in s_],'f4').ravel()); rr=cv.attributes.get('radius') or cv.attributes.new('radius','FLOAT','POINT'); rr.data.foreach_set('value',np.tile(.00042*(1-.6*np.linspace(0,1,9)),len(S)).astype('f4')); cv.materials.append(silk_material('ngu_do'+name,plume,.25)); o=bpy.data.objects.new(n+'_ngu',cv); bpy.context.collection.objects.link(o); people.bone_attach_rest(o,rig,'head'); O.append(o); return O
# ================= vai mo phong
def collider(rig,skin,swell=.030):      # vat can cho vai: than phong nhe, it mat, an khi render
    b=skin.b; keep=skin.body; me=bpy.data.meshes.new(rig.name+'_can'); idx=sorted(keep); mp={q:i for i,q in enumerate(idx)}; N=[b.data.vertices[i].normal for i in idx]; me.from_pydata([(skin.V[i]+n*swell)[:] for i,n in zip(idx,N)],[],[tuple(mp[i] for i in p.vertices) for p in skin.F]); o=bpy.data.objects.new(rig.name+'_can',me); bpy.context.collection.objects.link(o)
    for g in b.vertex_groups:
        if g.index in _bone_names(rig,b): vg=o.vertex_groups.new(name=g.name)
    dn=_bone_names(rig,b)
    for i in idx:
        for g in b.data.vertices[i].groups:
            if g.group in dn: o.vertex_groups[dn[g.group]].add([mp[i]],g.weight,'REPLACE')
    d=o.modifiers.new('giam','DECIMATE'); d.ratio=.22; m=o.modifiers.new('xuong','ARMATURE'); m.object=rig; c=o.modifiers.new('can','COLLISION'); o.collision.thickness_outer=.012; o.collision.damping=.6; o.collision.cloth_friction=8.; o.parent=rig; o.hide_render=True; o.display_type='WIRE'; return o
def _bone_names(rig,b): return {g.index:g.name for g in b.vertex_groups if g.name in rig.data.bones}
def cloth_sim(o,pins,f0,nf,mass=.28,stiffness=.6,q=6,friction=1.2):
    c=o.modifiers.new('vai','CLOTH'); s=c.settings; s.quality=q; s.mass=mass; s.tension_stiffness=s.compression_stiffness=18; s.shear_stiffness=8; s.bending_stiffness=stiffness; s.air_damping=friction; s.tension_damping=s.compression_damping=6; s.vertex_group_mass=pins; c.collision_settings.use_collision=True; c.collision_settings.collision_quality=3; c.collision_settings.distance_min=.008; c.point_cache.frame_start=f0; c.point_cache.frame_end=nf; return c
def cloak(rig,skin,k,color=(.34,.012,.012),length=1.28,width=.62,name='',f0=-30,nf=200,lining=None):
    nu,nv=46,64; V=[]; z0=k.shoulder_z+.052; 
    for j in range(nv):
        t=j/(nv-1)
        for i in range(nu): u=i/(nu-1)*2-1; w=.215+(width-.215)*t**.8; ph=u*1.62; x=math.sin(ph)*w if t<.02 else u*w*(1+.0*t); xx=.215*math.sin(ph)*(1-min(1,t*5))+u*w*min(1,t*5); y0=float(k.yc(k.shoulder_z))+.035+.095*math.cos(ph*.98)*(1); V.append((xx,y0+.045*min(1,t*6)+.10*t+.012*math.sin(u*22)*min(1,t*3),z0-.030*abs(u)**2*1.6-length*t-.004))
    F=grid_faces(nu,nv); me=bpy.data.meshes.new(rig.name+'_choang'); me.from_pydata(V,[],F); o=bpy.data.objects.new(rig.name+'_choang',me); bpy.context.collection.objects.link(o); a=me.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.array(V,'f4').ravel()); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.materials.append(silk_material('choang_'+name+rig.name,color,.38)); g=o.vertex_groups.new(name='ghim'); [g.add([j*nu+i],[1.,1.,.55,.12][j],'REPLACE') for j in range(4) for i in range(nu)]; ws=o.vertex_groups.new(name='spine_03'); ws.add(range(len(V)),1.,'REPLACE'); cl,cr=o.vertex_groups.new(name='clavicle_l'),o.vertex_groups.new(name='clavicle_r')
    for j in range(4):
        for i in range(nu): u=i/(nu-1)*2-1; (cl if u>0 else cr).add([j*nu+i],.55*abs(u),'REPLACE'); ws.add([j*nu+i],1-.55*abs(u),'REPLACE')
    m=o.modifiers.new('xuong','ARMATURE'); m.object=rig; cloth_sim(o,'ghim',f0,nf,.05,.25,7,1.); t=o.modifiers.new('sub','SUBSURF'); t.levels=t.render_levels=1; t=o.modifiers.new('day','SOLIDIFY'); t.thickness=.0022; o.parent=rig; return o
def wind(direction,strength,turbulence=.6,nf=300,seed=0):      # gio trong khong gian the gioi + nhieu
    e=[]
    for ty,st in(('WIND',strength*12),('TURBULENCE',strength*12*turbulence*.7)):      # 12: vai nhe 50 g moi dinh luoi, do bang thu nghiem
        o=bpy.data.objects.new('gio_'+ty,None); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o['ngoai']=True; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.forcefield_toggle(); o.field.type=ty; o.field.strength=st; o.rotation_euler=Vector(direction).to_track_quat('Z','Y').to_euler(); o.field.seed=seed+1
        if ty=='WIND': o.field.noise=2.5; [(setattr(o.field,'strength',st*(1+.38*math.sin(f/23+seed)+.22*math.sin(f/9.+seed*2))),o.field.keyframe_insert('strength',frame=f)) for f in range(-40,nf+20,8)]
        else: o.field.size=1.4; o.field.flow=.4
        e.append(o)
    return e
