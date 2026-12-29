"""Sinh cay do thi Sai Gon -> models/trees.blend.  blender -b --python scenes/city/trees.py -- [only=me] [view=1]
Loai: dau (dau rai/sao den), me, viet, bang (bang Dai Loan), si, young (cay moi trong), palm (co dau), cau (cau vua), tue (van tue), hedge*, co.
Khung canh: space colonization trong khoi tan; la: tung la la luoi that dung co that (anh Mapillary t08-t16, b03-b04)."""
import sys,os,math; EP=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); sys.path.insert(0,os.path.join(EP,'..','lib'))
import bpy,core,numpy as np
from mathutils.kdtree import KDTree
s=core.reset(); only=core.argv('only')
def nrm(v): return v/np.maximum(1e-9,np.linalg.norm(v,axis=-1,keepdims=True))
def leafmat(name,col,back,rough=.38,hue=.02,yellow=.03):
    m=bpy.data.materials.new(name); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; b=N['Principled BSDF']; out=next(n for n in N if n.type=='OUTPUT_MATERIAL')
    g=N.new('ShaderNodeNewGeometry'); o=N.new('ShaderNodeObjectInfo'); r=N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='LINEAR'; e=r.color_ramp.elements
    e[0].position=0; e[0].color=(*[c*.55 for c in col],1); e[1].position=1; e[1].color=(.30,.24,.04,1); a=e.new(.5); a.color=(*col,1); a=e.new(1-yellow-.10); a.color=(*[min(1,c*k) for c,k in zip(col,(1.9,1.55,1.3))],1); a=e.new(1-yellow); a.color=(*[min(1,c*k) for c,k in zip(col,(2.3,1.6,1.2))],1)
    L.new(g.outputs['Random Per Island'],r.inputs[0]); h=N.new('ShaderNodeHueSaturation'); L.new(r.outputs[0],h.inputs['Color'])
    mr=N.new('ShaderNodeMapRange'); mr.inputs[3].default_value=.5-hue; mr.inputs[4].default_value=.5+hue; L.new(o.outputs['Random'],mr.inputs[0]); L.new(mr.outputs[0],h.inputs['Hue']); mv=N.new('ShaderNodeMapRange'); mv.inputs[3].default_value=.78; mv.inputs[4].default_value=1.22; ml=N.new('ShaderNodeMath'); ml.operation='FRACT'; mm=N.new('ShaderNodeMath'); mm.operation='MULTIPLY'; mm.inputs[1].default_value=17.3; L.new(o.outputs['Random'],mm.inputs[0]); L.new(mm.outputs[0],ml.inputs[0]); L.new(ml.outputs[0],mv.inputs[0]); L.new(mv.outputs[0],h.inputs['Value'])
    L.new(h.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=.45
    t=N.new('ShaderNodeBsdfTranslucent'); x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=(*back,1); L.new(h.outputs[0],x.inputs[6]); L.new(x.outputs[2],t.inputs[0]); mx=N.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.38; L.new(b.outputs[0],mx.inputs[1]); L.new(t.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],out.inputs[0]); return m
def barkmat(name,tint,sc=1.4): return core.pbr(name,'bark_brown_02',sc,tint,bump=2.2)
LM=dict(dau=leafmat('l_dau',(.034,.078,.016),(2.2,2.4,.9)),me=leafmat('l_me',(.052,.105,.020),(2.0,2.2,.8),.5),viet=leafmat('l_viet',(.021,.056,.014),(2.2,2.5,1.0),.30),bang=leafmat('l_bang',(.070,.130,.022),(2.0,2.1,.7),.4),si=leafmat('l_si',(.024,.062,.015),(2.1,2.4,.9),.32),young=leafmat('l_young',(.062,.130,.022),(2,2.1,.7),.4,yellow=.05),palm=leafmat('l_palm',(.040,.085,.022),(1.8,2,.8),.42,yellow=.01),tue=leafmat('l_tue',(.022,.055,.014),(1.6,1.8,.8),.35,yellow=.01),
 hedge=leafmat('l_hedge',(.036,.085,.018),(2,2.2,.8),.4),hedgey=leafmat('l_hedgey',(.18,.25,.025),(1.6,1.6,.6),.45),hedger=leafmat('l_hedger',(.11,.040,.022),(1.8,1.2,1.0),.4),hedgeg=leafmat('l_hedgeg',(.050,.080,.034),(1.7,1.9,1.1),.55),grass=leafmat('l_grass',(.062,.115,.022),(1.8,1.8,.7),.5,yellow=.06))
BK=dict(dark=barkmat('b_dark',(.42,.38,.35)),grey=barkmat('b_grey',(.80,.76,.70),1.0),palm=barkmat('b_palm',(.75,.68,.58),2.5),pole=barkmat('b_pole',(1.1,.85,.55),3))
def mesh(name,parts):
    """parts=[(V,F,mat)] F: mang (n,k). Gop thanh mot luoi, goi foreach_set cho nhanh."""
    me=bpy.data.meshes.new(name); V=np.vstack([p[0] for p in parts]).astype('f'); n0=0; loops=[];tot=[];mi=[];sm=[]
    for k,(v,f,m) in enumerate(parts): f=np.asarray(f); loops.append((f+n0).ravel()); tot.append(np.full(len(f),f.shape[1])); mi.append(np.full(len(f),k)); sm.append(np.full(len(f),True)); n0+=len(v); me.materials.append(m)
    loops=np.concatenate(loops).astype('i'); tot=np.concatenate(tot).astype('i'); st=np.r_[0,np.cumsum(tot)[:-1]].astype('i')
    me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(len(loops)); me.loops.foreach_set('vertex_index',loops); me.polygons.add(len(tot)); me.polygons.foreach_set('loop_start',st); me.polygons.foreach_set('material_index',np.concatenate(mi).astype('i')); me.polygons.foreach_set('use_smooth',np.concatenate(sm)); me.update(calc_edges=True); me.validate(); me.use_fake_user=True; print('MESH',name,len(tot),V.min(0).round(1),V.max(0).round(1),flush=True); return me
# ---------- la don: 7 dinh, 6 tam giac, gap nhe theo gan giua, cong dau la
LV=np.array([(0,0,0),(.5,0,-.03),(1,0,-.16),(.24,.42,.07),(.66,.40,.03),(.24,-.42,.07),(.66,-.40,.03)]); LF=np.array([(0,1,3),(1,4,3),(1,2,4),(0,5,1),(1,5,6),(1,6,2)])
def leaves(p,d,n,L,W,rng):
    """p goc cuong, d huong la, n phap tuyen."""
    k=len(p); d=nrm(d); n=nrm(n-d*(n*d).sum(1)[:,None]); b=np.cross(n,d); sc=rng.uniform(.65,1.2,(k,1,1))*L
    V=p[:,None]+(LV[None,:,0:1]*d[:,None]+LV[None,:,1:2]*b[:,None]*(W/L)*1.0+LV[None,:,2:3]*n[:,None])*sc
    return V.reshape(-1,3),(LF[None]+7*np.arange(k)[:,None,None]).reshape(-1,3)
def pinnate(p,d,n,L,pairs,lw,ll,rng,fold=.25):
    """La kep: 2 day la chet; moi la chet 1 tu giac nhon."""
    k=len(p); d=nrm(d); n=nrm(n-d*(n*d).sum(1)[:,None]); b=np.cross(n,d); t=np.linspace(.12,1,pairs); Vs=[]
    for sg in(-1,1):
        q=p[:,None]+d[:,None]*(t[None,:,None]*L)-np.array([0,0,1])*(t**2)[None,:,None]*L*.22; o=b[:,None]*sg+d[:,None]*.35+n[:,None]*fold; o=nrm(o+rng.normal(size=(k,pairs,3))*.12); l=ll*(1-.45*np.abs(t-.5)*2)[None,:,None]; w=nrm(d)[:,None]*lw
        Vs.append(np.stack([q,q+o*l*.5+w*.5,q+o*l,q+o*l*.5-w*.5],2))
    V=np.stack(Vs,1).reshape(-1,3); return V,np.arange(len(V)).reshape(-1,4)
def tube(path,r,sides=8):
    path=np.asarray(path); m=len(path); t=nrm(np.gradient(path,axis=0)); up=np.where(abs(t[:,2:3])>.9,[[1.,0,0]],[[0,0,1.]]); 
    a=nrm(np.cross(t,np.array([.31,.95,.05]))); b=np.cross(t,a); th=np.arange(sides)*math.tau/sides; V=(path[:,None]+(a[:,None]*np.cos(th)[None,:,None]+b[:,None]*np.sin(th)[None,:,None])*np.asarray(r)[:,None,None]).reshape(-1,3)
    i,j=np.meshgrid(np.arange(m-1),np.arange(sides),indexing='ij'); F=np.stack([i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j],-1).reshape(-1,4); return V,F
def cat(L):
    V,F,n=[],[],0
    for v,f in L: V.append(v); F.append(f+n); n+=len(v)
    return np.vstack(V),np.vstack(F)
# ---------- khung canh
def skeleton(rng,trunk,att,step=.32,infl=2.6,kill=.55,trop=.06,maxit=170):
    """trunk: list diem than (di len). att: diem hut trong tan."""
    N=[np.array(p,float) for p in trunk]; par=[i-1 for i in range(len(N))]; att=att.copy(); start=0
    for it in range(maxit):
        if len(att)<8: break
        kd=KDTree(len(N)); [kd.insert(p,i) for i,p in enumerate(N)]; kd.balance(); D={}; alive=np.ones(len(att),bool)
        for ai,a in enumerate(att):
            _,i,d=kd.find(a)
            if d<kill: alive[ai]=False; continue
            if d<infl or it<4: D.setdefault(i,[]).append(nrm(a-N[i]))
        att=att[alive]
        if not D: infl*=1.35; continue
        n0=len(N)
        for i,v in D.items():
            dv=nrm(np.sum(v,0)+rng.normal(size=3)*.28+np.array([0,0,trop*len(v)])); q=N[i]+dv*step
            _,_,d=kd.find(q)
            if d<step*.45: continue
            N.append(q); par.append(i)
        if len(N)==n0: break
        if len(N)>9000: break
    return np.array(N),np.array(par)
def wood(N,par,r_tip,r_base,expo=2.35,droop=0):
    n=len(N); ch=[[] for _ in range(n)]
    for i,p in enumerate(par):
        if p>=0: ch[p].append(i)
    A=np.zeros(n)
    for i in range(n-1,-1,-1): A[i]=r_tip**expo if not ch[i] else sum(A[c] for c in ch[i])
    r=A**(1/expo); k=math.log(r_base/r_tip)/math.log(max(1.01,r[0]/r_tip)); r=r_tip*(r/r_tip)**k; big=[0]*n
    P=N.copy()
    for i in range(1,n):      # lam min duong canh
        if ch[i] and par[i]>=0: c=max(ch[i],key=lambda c:r[c]); P[i]=.5*N[i]+.25*N[par[i]]+.25*N[c]
    parts=[]; st=[(0,None)]
    while st:
        i,p=st.pop(); path=[P[p]] if p is not None else []; rr=[min(r[p],r[i]*1.25)] if p is not None else []; j=i
        while True:
            path.append(P[j]); rr.append(r[j])
            if not ch[j]: break
            c=max(ch[j],key=lambda c:r[c]); st+=[(x,j) for x in ch[j] if x!=c]; j=c
        if len(path)>1: parts.append(tube(path,rr,14 if rr[0]>.10 else 7 if rr[0]>.03 else 4))
    V,F=cat(parts); return V,F,P,r,ch
def twigs(P,par,r,ch,rng,rmax,per,L,nl,cen,up=.35,per_target=0):
    """Canh nho mang la: tra ve (goc la, huong la, phap tuyen) + tube canh nho."""
    I=np.array([i for i in range(1,len(P)) if r[i]<rmax]); per=max(per,int(math.ceil(per_target/(len(I)*nl)))); I=np.repeat(I,per); k=len(I); base=P[I]+(P[par[I]]-P[I])*rng.uniform(0,1,(k,1)); d0=nrm(P[I]-P[par[I]]); outw=nrm(P[I]-cen); d=nrm(d0*.5+outw*.65+rng.normal(size=(k,3))*.62+np.array([0,0,up])); l=L*rng.uniform(.55,1.25,(k,1))
    t=(np.arange(nl)+1)/nl; sag=np.array([0,0,-1.]); Q=base[:,None]+d[:,None]*(t[None,:,None]*l[:,None])+sag*(t**2)[None,:,None]*l[:,None]*.35
    a=nrm(np.cross(d,[0,0,1.])); sg=np.where(np.arange(nl)%2,1.,-1.)[None,:,None]; ld=nrm(a[:,None]*sg+d[:,None]*.75+rng.normal(size=(k,nl,3))*.35+np.array([0,0,-.18])); nn=np.array([0,0,1.])+rng.normal(size=(k,nl,3))*.42+outw[:,None]*.35
    w=.0035; o=a*w; tw=np.stack([base-o,base+o,Q[:,-1]+o*.4,Q[:,-1]-o*.4],1).reshape(-1,3)
    return Q.reshape(-1,3),ld.reshape(-1,3),nn.reshape(-1,3),(tw,np.arange(len(tw)).reshape(-1,4))
def crown(rng,n,f,box):
    lo,hi=np.array(box[0]),np.array(box[1]); p=rng.uniform(lo,hi,(n*14,3)); m=f(p); return p[m][:n]
def lumps(rng,k,R,z0,z1,rl):      # tan gom nhieu bui: hop cua cac cau
    a=rng.uniform(0,math.tau,k); u=np.sqrt(rng.uniform(.05,1,k)); z=rng.uniform(0,1,k); prof=np.sin(np.clip(.18+.80*z,0,1)*math.pi)**.6; c=np.c_[np.cos(a)*u*R*prof,np.sin(a)*u*R*prof,z0+(z1-z0)*z]; rr=rl*rng.uniform(.7,1.25,k); return c,rr
def inside(c,rr): return lambda p: ((np.linalg.norm(p[:,None]-c[None],axis=2)/rr[None])<1).any(1)
def trunkline(rng,h,lean=.05,wob=.05,step=.35):
    n=max(3,int(h/step)); z=np.linspace(0,h,n); dx,dy=rng.normal(size=2)*lean; ph=rng.uniform(0,6,2); return np.c_[dx*z+wob*np.sin(z*.8+ph[0])*np.minimum(1,z),dy*z+wob*np.sin(z*.7+ph[1])*np.minimum(1,z),z]
def flare(V,rb,h=.5):      # re banh o goc
    z=V[:,2]; m=z<h; a=np.arctan2(V[:,1],V[:,0]); k=1+(.55+.35*np.cos(a*5+1))*((h-z)/h)**2; V=V.copy(); V[m,:2]*=k[m,None]; return V
def broad(name,seed,H,clear,R,nl,rb,leaf,L,W,bark,natt=1500,per=3,tw=.42,tl=11,rl=None,k=16,compound=None,rmax=.012,lean=.04,rt=.006,step=.34,trop=.06,layers=None,lead=.05):
    rng=np.random.default_rng(seed); z0=clear+.4; rl=rl or R*.42
    if layers:
        zz=np.linspace(z0,H,layers); c=[];
        for i,z in enumerate(zz): rr_=R*(1-.62*(i/(layers-1))**1.3); m=9 if i<layers-1 else 3; a=rng.uniform(0,6.28)+np.arange(m)*math.tau/m+rng.normal(size=m)*.25; c+=[(np.cos(t)*rr_*u,np.sin(t)*rr_*u,z+rng.normal()*.28+u*.35) for t in a for u in(.4*rng.uniform(.6,1.2),.85*rng.uniform(.7,1.15))]
        c=np.array(c); att=c[rng.integers(len(c),size=natt)]+rng.normal(size=(natt,3))*np.array([R*.16,R*.16,.10])
    else: c,rr=lumps(rng,k,R*.70,z0+rl*.5,H-rl*.85,rl); f=inside(c,rr); att=crown(rng,natt,lambda p:f(p)&(p[:,2]>z0),((-R*1.3,-R*1.3,clear),(R*1.3,R*1.3,H)))
    T=trunkline(rng,clear+(H-clear)*(lead if not layers else .92),lean); N,par=skeleton(rng,T,att,step,kill=min(.46,max(.32,R*.085)),trop=trop); wv,wf,P,r,ch=wood(N,par,rt,rb); wv=flare(wv,rb,.55 if rb>.12 else .25); cen=np.array([0,0,clear+(H-clear)*.42])
    p,d,n,twg=twigs(P,par,r,ch,rng,rmax,per,tw,tl,cen,per_target=nl)
    if len(p)>nl: K=len(p)//tl; keep=np.sort(rng.permutation(K)[:nl//tl]); ix=(keep[:,None]*tl+np.arange(tl)).ravel(); p,d,n=p[ix],d[ix],n[ix]; twg=(twg[0].reshape(-1,4,3)[keep].reshape(-1,3),np.arange(len(keep)*4).reshape(-1,4))
    lv,lf=pinnate(p,d,n,L,*compound,rng) if compound else leaves(p,d,n,L,W,rng); return mesh(name,[(lv,lf,LM[leaf]),(wv,wf,BK[bark]),(*twg,BK[bark])])
def palm(name,seed,H,nf,Lf,rb,leaf='palm',lw=.035,ll=.55,pairs=52,up=(-.5,1.35),crownshaft=False,arch=.9,stubs=True):
    rng=np.random.default_rng(seed); parts=[]; T=trunkline(rng,H,.03,.06,.12 if H>1 else .08); z=T[:,2]; r=rb*(1+.55*np.exp(-z*2.2))*(1-.25*z/max(H,.1))*(1+.05*np.sin(z*26)+(.10*rng.uniform(-1,1,len(z)) if stubs else 0)); tv,tf=tube(T,r,16); top=T[-1]; Lv=[];St=[]
    if crownshaft: g=np.linspace(0,1.3,8); cs=tube(top+np.c_[g*0,g*0,g],rb*.62*(1.15-.55*g/1.3),12); top=top+np.array([0,0,1.2])
    for i in range(nf):
        a=i*2.39996+rng.normal()*.12; e=up[0]+(up[1]-up[0])*((i+.5)/nf)**.8+rng.normal()*.07; m=16; t=np.linspace(0,1,m); L=Lf*rng.uniform(.85,1.1); ang=e-arch*t**1.5*(1.25-.45*(e>.9)); x=np.r_[0,np.cumsum(np.cos(ang))[:-1]]*L/m; zz=np.r_[0,np.cumsum(np.sin(ang))[:-1]]*L/m; h=np.array([math.cos(a),math.sin(a),0]); path=top+h*x[:,None]+np.array([0,0,1.])*zz[:,None]; St.append(tube(path,.032*(1-t*.85)*(Lf/3.2),5))
        tt=np.linspace(.12,.995,pairs); Q=np.stack([np.interp(tt,t,path[:,j]) for j in range(3)],1); tg=nrm(np.stack([np.interp(tt,t,np.gradient(path[:,j])) for j in range(3)],1)); sd=np.array([-math.sin(a),math.cos(a),0]); nn=np.cross(tg,sd); nn*=np.sign(nn[:,2:3]+1e-6)
        for sg in(-1,1):
            l=ll*(Lf/3.2)*np.sin(np.clip(.18+tt*.86,0,1)*math.pi)[:,None]**.55*rng.uniform(.85,1.1,(pairs,1)); o=nrm(sd*sg+tg*.55+nn*rng.uniform(.10,.45,(pairs,1))+rng.normal(size=(pairs,3))*.07); mid=Q+o*l*.55; tip=Q+o*l*.96-np.array([0,0,1.])*l*rng.uniform(.18,.42,(pairs,1)); w=tg*lw*.5
            Lv.append(np.stack([Q-w*.5,Q+w*.5,mid+w,mid-w],1)); Lv.append(np.stack([mid-w,mid+w,tip+w*.12,tip-w*.12],1))
    lv=np.concatenate(Lv).reshape(-1,3); sv,sf=cat(St); P=[(lv,np.arange(len(lv)).reshape(-1,4),LM[leaf]),(tv,tf,BK['palm']),(sv,sf,LM[leaf])]
    if crownshaft: P.append((*cs,LM[leaf]))
    return mesh(name,P)
def bush(name,seed,shape,n,L,W,leaf,**k):
    rng=np.random.default_rng(seed); p,nr=shape(rng,n); d=nrm(rng.normal(size=(len(p),3))+nr*.7); lv,lf=leaves(p,d,nr+rng.normal(size=(len(p),3))*.55,L,W,rng); return mesh(name,[(lv,lf,LM[leaf])])
def ball(r,sq=1): 
    def f(rng,n): u=nrm(rng.normal(size=(n,3))); u[:,2]=np.abs(u[:,2])*1.0; q=rng.uniform(.80,1.03,(n,1))*(1+.07*np.sin(u[:,:1]*7+u[:,1:2]*5)); return u*q*np.array([r,r,r*sq])+np.array([0,0,.05]),u
    return f
def conef(h,r):
    def f(rng,n): t=rng.uniform(size=n)**.62; z=h*(1-t); rr=r*np.sin(np.clip(t*1.12,0,1)*math.pi*.60)*rng.uniform(.84,1.03,n); a=rng.uniform(0,math.tau,n); return np.c_[rr*np.cos(a),rr*np.sin(a),z+.1],nrm(np.c_[np.cos(a),np.sin(a),np.full(n,.45)])
    return f
def slab(h):      # o hang rao 1x1 m, cao h: mat tren + 4 canh day
    def f(rng,n):
        m=int(n*.62); top=np.c_[rng.uniform(-.5,.5,(m,2)),h+rng.normal(size=m)*.030]; a=n-m; b=np.c_[rng.uniform(-.5,.5,(a,2)),h*rng.uniform(.35,1,a)]; return np.r_[top,b],np.r_[np.tile([0,0,1.],(m,1)),nrm(rng.normal(size=(a,3)))]
    return f
def grass(name,seed,n,h,leaf='grass'):
    rng=np.random.default_rng(seed); p=np.c_[rng.uniform(-.5,.5,(n,2)),np.zeros(n)]; a=rng.uniform(0,math.tau,n); d=np.c_[np.cos(a),np.sin(a),np.zeros(n)]; b=np.c_[-np.sin(a),np.cos(a),np.zeros(n)]; H=h*rng.uniform(.5,1.25,(n,1)); w=.0032; ln=rng.uniform(.15,.75,(n,1)); m=p+np.array([0,0,1.])*H*.6+d*H*ln*.3; t=p+np.array([0,0,1.])*H*(1-.25*ln)+d*H*ln
    V=np.stack([p-b*w,p+b*w,m+b*w*.8,m-b*w*.8],1); V2=np.stack([m-b*w*.8,m+b*w*.8,t,t-b*w*.05],1); V=np.concatenate([V,V2]).reshape(-1,3); return mesh(name,[(V,np.arange(len(V)).reshape(-1,4),LM[leaf])])
JOB={
 **{f'dau_{i}':(lambda i=i:broad(f'dau_{i}',10+i,(19,22,17)[i],(8,9.5,7)[i],(3.9,4.3,3.6)[i],62000,(.30,.36,.27)[i],'dau',.15,.070,'grey',2600,3,.6,9,rl=1.55,k=20,lead=.45,rmax=.017,step=.40)) for i in range(3)},
 **{f'me_{i}':(lambda i=i:broad(f'me_{i}',20+i,(9.8,11.5,8.6)[i],(2.8,3.3,2.5)[i],(5.0,5.9,4.3)[i],(30000,36000,25000)[i],(.27,.32,.22)[i],'me',.125,0,'dark',2600,3,.55,9,rl=1.75,k=22,compound=(8,.027,.044),rmax=.016,step=.38)) for i in range(3)},
 **{f'viet_{i}':(lambda i=i:broad(f'viet_{i}',30+i,(7.2,6.2,8.4)[i],(2.2,1.9,2.5)[i],(2.7,2.4,3.1)[i],58000,(.12,.10,.15)[i],'viet',.10,.046,'dark',2200,3,.38,11,rl=1.25,k=16,rmax=.014,step=.25)) for i in range(3)},
 **{f'bang_{i}':(lambda i=i:broad(f'bang_{i}',40+i,(9.5,8)[i],(2.4,2.1)[i],(3.6,3.0)[i],80000,(.13,.11)[i],'bang',.070,.036,'grey',2600,3,.34,12,rmax=.014,step=.28,trop=0,layers=(6,5)[i])) for i in range(2)},
 **{f'si_{i}':(lambda i=i:broad(f'si_{i}',50+i,(14,12)[i],(2.4,2.2)[i],(6.8,5.8)[i],130000,(.55,.42)[i],'si',.12,.060,'grey',4200,4,.42,11,rl=2.1,k=34,rmax=.016,step=.40)) for i in range(2)},
 **{f'young_{i}':(lambda i=i:broad(f'young_{i}',60+i,(5.6,4.6,6.4)[i],(2.3,2.0,2.8)[i],(1.55,1.25,1.8)[i],6500,(.05,.042,.06)[i],'young',.13,.055,'grey',520,2,.36,9,rl=.85,k=8,rmax=.010,rt=.005,step=.24)) for i in range(3)},
 'palm_0':lambda:palm('palm_0',70,4.6,34,3.6,.26),'palm_1':lambda:palm('palm_1',71,3.4,30,3.3,.27),'cau_0':lambda:palm('cau_0',72,7.5,17,2.7,.17,crownshaft=True,stubs=False,up=(-.35,1.3)),'cau_1':lambda:palm('cau_1',73,6.2,16,2.5,.16,crownshaft=True,stubs=False,up=(-.35,1.3)),
 'tue_0':lambda:palm('tue_0',74,.55,58,1.15,.17,'tue',.012,.30,58,(-.15,1.35),arch=.75),'tue_1':lambda:palm('tue_1',75,.95,64,1.25,.19,'tue',.012,.30,58,(-.2,1.35),arch=.8),
 'ball_0':lambda:bush('ball_0',80,ball(.55),9000,.045,.024,'hedge'),'ball_1':lambda:bush('ball_1',81,ball(.8,.9),16000,.045,.022,'viet'),'ball_r':lambda:bush('ball_r',82,ball(.45),7000,.045,.022,'hedger'),
 'cone_0':lambda:bush('cone_0',83,conef(2.0,.75),24000,.045,.022,'viet'),'cone_1':lambda:bush('cone_1',84,conef(1.8,.72),21000,.045,.022,'hedger'),
 **{f'hedge_{a}{h}':(lambda a=a,h=h,m=m,j=j:bush(f'hedge_{a}{h}',90+j,slab(h/100),4600 if h<60 else 6400,.050,.026,m)) for j,(a,m) in enumerate((('a','hedge'),('y','hedgey'),('r','hedger'),('g','hedgeg'))) for h in(45,90)},
 **{f'grass_{i}':(lambda i=i:grass(f'grass_{i}',100+i,5200,.055)) for i in range(3)},
}
for k,f in JOB.items():
    if not only or any(k.startswith(o) for o in only.split(',')): f()
if not only: bpy.ops.wm.save_as_mainfile(filepath=EP+'/models/trees.blend',compress=True)
if core.argv('view'):
    x=0; bpy.ops.mesh.primitive_plane_add(size=900); bpy.context.object.data.materials.append(core.pbr('g','aerial_grass_rock',.5))
    for me in sorted(bpy.data.meshes,key=lambda m:m.name):
        if me.name in('Plane',) or me.name.startswith(('hedge','grass','ball','cone')) and not only: continue
        o=bpy.data.objects.new(me.name,me); s.collection.objects.link(o); w=o.dimensions.x; o.location=(x+w/2,0,0); x+=w*.86+.5
    core.hdri(s,'kloofendal_48d_partly_cloudy_puresky',1.0,sun=60); core.sun((50,0,25),3.2,(1,.95,.87),.6); s.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices(); [setattr(d,'use',d.type=='OPTIX') for d in p.devices]; s.cycles.device='GPU'; s.cycles.samples=96; s.cycles.use_denoising=True; s.cycles.denoiser='OPTIX'; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    s.render.resolution_x,s.render.resolution_y=2400,900; hh=float(core.argv('hh','9')); core.camera(s,[(1,(x/2,-x*1.02,1.8),(x/2,0,hh*.45))],lens=36); s.render.image_settings.file_format='JPEG'; s.render.filepath=EP+'/render/stills/trees.jpg'; bpy.ops.render.render(write_still=True)
print('DONE trees')
