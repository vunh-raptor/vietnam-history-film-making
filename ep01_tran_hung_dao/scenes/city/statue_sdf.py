"""Tuong Tran Hung Dao, cong truong Me Linh. Nan bang truong khoang cach (SDF) theo moc 3D do tu anh (tools/statue_landmarks.py, statue_reference_views.py).
He truc: x = ben trai tuong, y = phia sau (nguc huong -y = phuong vi 65 do), z tu mat be; met that. blender -b --python scenes/city/statue_sdf.py [-- h=.016 views=1]"""
import sys,os,math,json,time; EP=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); sys.path.insert(0,os.path.join(EP,'..','lib'))
import bpy,numpy as np,openvdb,core,people
from mathutils import Matrix,Vector
T0=time.time(); tick=lambda n:print('%.0fs'%(time.time()-T0),n,flush=True); rs=np.random.RandomState(7); A=np.array; F4=np.float32
def nrm(v): v=A(v,float); return v/np.linalg.norm(v)
def noise3(shape,cell,seed):          # value noise, cell in voxels (3,)
    r=np.random.RandomState(seed); n=[int(s/c)+3 for s,c in zip(shape,cell)]; g=r.rand(*n).astype(F4)*2-1
    for ax in range(3):
        t=np.arange(shape[ax])/cell[ax]; i=t.astype(int); f=(t-i).astype(F4); f=f*f*(3-2*f); sh=[1,1,1]; sh[ax]=-1; g=np.take(g,i,ax)*(1-f.reshape(sh))+np.take(g,i+1,ax)*f.reshape(sh)
    return g
class Vol:
    def __init__(s,lo,hi,h): s.lo=A(lo,float); s.h=h; s.n=np.ceil((A(hi)-s.lo)/h).astype(int); s.d=np.full(s.n,.5,F4)
    def box(s,lo,hi):
        a=np.clip(np.floor((A(lo)-s.lo)/s.h).astype(int),0,s.n); b=np.clip(np.ceil((A(hi)-s.lo)/s.h).astype(int),0,s.n); sl=tuple(slice(i,j) for i,j in zip(a,b))
        return sl,[ (s.lo[k]+np.arange(a[k],b[k])*s.h).astype(F4).reshape([-1 if j==k else 1 for j in range(3)]) for k in range(3)]
    def add(s,f,lo,hi,k=.05):
        sl,p=s.box(lo,hi); 
        if min(x.size for x in p)==0: return
        i0=sl[0].start
        for c in range(0,p[0].size,24):      # tung lat mong de it ton RAM
            px=p[0][c:c+24]; b=np.broadcast_to(f(px,p[1],p[2]),[px.size,p[1].size,p[2].size]).astype(F4); sc=(slice(i0+c,i0+c+px.size),sl[1],sl[2]); a=s.d[sc]; q=np.maximum(k-np.abs(a-b),0)/k; s.d[sc]=np.minimum(a,b)-q*q*k*.25
    def cut(s,f,lo,hi,k=.02):
        sl,p=s.box(lo,hi); 
        if min(x.size for x in p)==0: return
        b=-f(*p).astype(F4); a=s.d[sl]; q=np.maximum(k-np.abs(a-b),0)/k; s.d[sl]=np.maximum(a,b)+q*q*k*.25
    def cap(s,a,b,ra,rb=None,k=.05,op='add'):      # round cone (approx)
        a,b=A(a,float),A(b,float); rb=ra if rb is None else rb; m=max(ra,rb)+k+.03; ba=b-a; L=ba@ba+1e-9
        def f(x,y,z): t=np.clip(((x-a[0])*ba[0]+(y-a[1])*ba[1]+(z-a[2])*ba[2])/L,0,1); return np.sqrt((x-a[0]-t*ba[0])**2+(y-a[1]-t*ba[1])**2+(z-a[2]-t*ba[2])**2)-(ra+(rb-ra)*t)
        getattr(s,op)(f,np.minimum(a,b)-m,np.maximum(a,b)+m,k)
    def tube(s,pts,r,k=.03,op='add',n=0):
        pts=[A(p,float) for p in pts]
        if n: pts=spl(pts,n)
        r=np.interp(np.linspace(0,1,len(pts)),np.linspace(0,1,len(r)),r) if hasattr(r,'__len__') else [r]*len(pts)
        for i in range(len(pts)-1): s.cap(pts[i],pts[i+1],r[i],r[i+1],k,op)
    def ell(s,c,r,R=None,k=.05,op='add'):
        c,r=A(c,float),A(r,float); R=np.eye(3) if R is None else A(R); m=max(r)+k+.03
        def f(x,y,z):
            q=[(x-c[0])*R[i][0]+(y-c[1])*R[i][1]+(z-c[2])*R[i][2] for i in range(3)]; e=np.sqrt(sum((q[i]/r[i])**2 for i in range(3))); g=np.sqrt(sum((q[i]/r[i]**2)**2 for i in range(3)))+1e-6; return e*(e-1)/g
        getattr(s,op)(f,c-m,c+m,k)
    def rbox(s,c,r,R=None,rd=.02,k=.03,op='add'):
        c,r=A(c,float),A(r,float); R=np.eye(3) if R is None else A(R); m=np.linalg.norm(r)+k+.03
        def f(x,y,z):
            q=[np.abs((x-c[0])*R[i][0]+(y-c[1])*R[i][1]+(z-c[2])*R[i][2])-r[i]+rd for i in range(3)]; return np.sqrt(sum(np.maximum(v,0)**2 for v in q))+np.minimum(np.maximum(np.maximum(q[0],q[1]),q[2]),0)-rd
        getattr(s,op)(f,c-m,c+m,k)
def spl(p,n):       # catmull-rom
    p=[2*p[0]-p[1]]+list(p)+[2*p[-1]-p[-2]]; o=[]
    for i in range(1,len(p)-2):
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*(2*p[i]+(p[i+1]-p[i-1])*t+(2*p[i-1]-5*p[i]+4*p[i+1]-p[i+2])*t*t+(3*p[i]-p[i-1]-3*p[i+1]+p[i+2])*t**3))
    return o+[p[-2]]
class Loft:     # radii at 8 angles (0 = left, 90 = back, 180 = right, 270 = front) per level
    def __init__(s,lv,hem=None):
        lv=sorted(lv,key=lambda l:l[0]); z=A([l[0] for l in lv]); s.z0,s.z1=z[0],z[-1]; s.nz=160; zz=np.linspace(z[0],z[-1],s.nz); sm=lambda v:np.convolve(np.pad(v,8,'edge'),np.hanning(17)/np.hanning(17).sum(),'valid')
        s.cx=sm(np.interp(zz,z,[l[1] for l in lv])); s.cy=sm(np.interp(zz,z,[l[2] for l in lv])); R=A([s.per(l[3]) for l in lv]); s.R=np.stack([sm(np.interp(zz,z,R[:,j])) for j in range(360)],1); s.zz=zz; s.hem=None if hem is None else s.per(hem)
    @staticmethod
    def per(v): v=A(v,float); n=len(v); t=np.arange(360)*n/360; i=t.astype(int); f=t-i; f=f*f*(3-2*f)*.6+f*.4; w=np.convolve(np.pad(v[i%n]*(1-f)+v[(i+1)%n]*f,20,'wrap'),np.hanning(41)/np.hanning(41).sum(),'valid'); return w
    def ev(s,x,y,z):
        zi=np.clip((z-s.z0)/(s.z1-s.z0)*(s.nz-1),0,s.nz-1); cx,cy=np.interp(zi,np.arange(s.nz),s.cx).astype(F4),np.interp(zi,np.arange(s.nz),s.cy).astype(F4); dx,dy=x-cx,y-cy; th=np.arctan2(dy,dx); rho=np.sqrt(dx*dx+dy*dy)
        t=(np.degrees(th)%360); i=t.astype(np.int32)%360; f=t-np.floor(t); zi=np.broadcast_to(np.round(zi).astype(np.int32),i.shape); return rho,th,s.R[zi,i]*(1-f)+s.R[zi,(i+1)%360]*f,i
    def f(s,fold=None,off=0,slope=.85):
        def g(x,y,z):
            rho,th,R,i=s.ev(x,y,z); R=R+off+(fold(th,z,rho) if fold else 0); d=(rho-R)*slope; bot=(s.hem[i] if s.hem is not None else s.z0)-z; return np.maximum(np.maximum(d,z-s.z1),bot)
        return g
    def bb(s,m=.3): r=s.R.max()+m; return (s.cx.min()-r,s.cy.min()-r,s.z0-.1),(s.cx.max()+r,s.cy.max()+r,s.z1+.05)
def rot(ax,deg): return A(Matrix.Rotation(math.radians(deg),3,ax))
sin,cos,pi=np.sin,np.cos,math.pi; H=float(core.argv('h','.016')); B=Vol((-2.0,-2.6,-.05),(2.2,1.9,6.95),H)
# ================= than
REF=json.load(open(EP+'/data/melinh/statue_ref.json'))['user']
class View:
    def __init__(s,nm): v=REF[nm]; s.R=A(v['R']); s.c=A(v['c']); s.f=v['f']; s.w,s.h=v['w'],v['h']
    def px(s,x,y,z): q=[s.R[i][0]*(x-s.c[0])+s.R[i][1]*(y-s.c[1])+s.R[i][2]*(z-s.c[2]) for i in range(3)]; return s.w/2+s.f*q[0]/q[2],s.h/2+s.f*q[1]/q[2]
    def ray(s,u,v): d=s.R.T@A([(u-s.w/2)/s.f,(v-s.h/2)/s.f,1.]); return d/np.linalg.norm(d)
    def cast(s,V,u,v,lift=0):          # diem dau tien tia nhin cham khoi V
        d=s.ray(u,v); t0=np.linalg.norm(s.c-A([0,0,3.5]))-3.2; t=np.arange(0,6.4,V.h*.5); P_=s.c+d*(t0+t)[:,None]; ix=((P_-V.lo)/V.h).round().astype(int); ok=((ix>=0)&(ix<V.n)).all(1); val=np.full(len(t),1.); val[ok]=V.d[ix[ok,0],ix[ok,1],ix[ok,2]]; k=np.argmax(val<0); return (P_[k]-d*lift) if val[k]<0 else None
    def draw(s,V,pts,r,k,op='add',lift=0,n=5,mz=.35):   # ve net theo pixel anh len be mat
        q=spl([A([*p,0.]) for p in pts],n); H_=[s.cast(V,a[0],a[1],lift) for a in q]; run=[]; runs=[]
        for h in H_:
            if h is None or (run and np.linalg.norm(h-run[-1])>mz):
                if len(run)>1: runs.append(run)
                run=[] if h is None else [h]
            else: run.append(h)
        if len(run)>1: runs.append(run)
        for a in runs:
            a=A(a); m_=len(a)
            if m_<5 or np.linalg.norm(a[0]-a[-1])<.07: continue
            if m_>4: a=A([a[max(0,i-min(6,i,m_-1-i)):i+min(6,i,m_-1-i)+1].mean(0) for i in range(m_)])
            V.tube(list(a),r,k,op)
    def poly(s,P2,ppm=137.):            # khoang cach co dau (m) toi da giac pixel, am = ben trong
        P2=A(P2,float)
        def g(x,y,z):
            u,v=np.broadcast_arrays(*s.px(x,y,z)); d=np.full(u.shape,1e9); ins=np.zeros(u.shape,bool)
            for a,b in zip(P2,np.roll(P2,-1,0)):
                e=b-a; t=np.clip(((u-a[0])*e[0]+(v-a[1])*e[1])/(e@e+1e-9),0,1); d=np.minimum(d,(u-a[0]-t*e[0])**2+(v-a[1]-t*e[1])**2); c_=((a[1]>v)!=(b[1]>v)); xx=(b[0]-a[0])*(v-a[1])/((b[1]-a[1]) or 1e-9)+a[0]; ins^=c_&(u<xx)
            return np.where(ins,-1,1)*np.sqrt(d)/ppm
        return g
N3=View('n3'); N4=View('n4'); C1=View('c1'); N1=View('n1'); S1,S2,S3=View('s1'),View('s2'),View('s3')
def tri(*o):          # giao hoi tia tu nhieu anh: (view,u,v)...
    r_=[(V_.c,V_.ray(u,v)) for V_,u,v in o]; M_=sum(np.eye(3)-np.outer(d,d) for c,d in r_); return np.linalg.solve(M_,sum((np.eye(3)-np.outer(d,d))@c for c,d in r_))
sys.path.insert(0,EP+'/scenes/city'); import image_sampling                                   # bong tuong tach tu anh s2, s3 (tools/mask_sides.py)
def carve(V,zmin,tol=.008,k=.04,skip=None):
    sl,q=V.box((-9,-9,zmin),(9,9,9))
    for nm,V_ in(('s2',S2),('s3',S3)):
        g=image_sampling.load(EP+f'/data/melinh/sm_{nm}.npy'); ppm=3*V_.f/np.linalg.norm(V_.c-A([0,0,3.5]))
        for c in range(0,q[0].size,16):
            X_=q[0][c:c+16]; u,v=np.broadcast_arrays(*V_.px(X_,q[1],q[2])); m_=image_sampling.look(g,u*3+1,v*3+1)/ppm-tol; m_=m_-np.clip((zmin+.25-q[2])/.25,0,1)*.6; m_=m_ if skip is None else m_-skip(X_,q[1],q[2]); sc=(slice(sl[0].start+c,sl[0].start+c+X_.size),sl[1],sl[2]); a=V.d[sc]; h_=np.maximum(k-np.abs(a-m_),0)/k; V.d[sc]=(np.maximum(a,m_)+h_*h_*k*.25).astype(F4)
def relief(V,nm,V_,amp,lo=(-9,-9,-9),hi=(9,9,9),cmin=.25,skip=None):      # cham van noi theo sang toi cua anh, chi o mat nhin thay
    g=image_sampling.load(EP+f'/data/melinh/rl_{nm}.npy'); gx=[np.gradient(V.d[:],V.h,axis=a).astype(F4) if 0 else None for a in range(3)]; sl,q=V.box(lo,hi); ix=np.argwhere(np.abs(V.d[sl])<V.h*3.2); ix+=A([x.start for x in sl]); i0=np.clip(ix,1,V.n-2); n_=np.stack([V.d[tuple((i0+e).T)]-V.d[tuple((i0-e).T)] for e in np.eye(3,dtype=int)],1); n_/=np.linalg.norm(n_,axis=1)[:,None]+1e-6
    P_=ix*V.h+V.lo; r_=P_-V_.c; dp=np.linalg.norm(r_,axis=1); cs=-(n_*r_).sum(1)/dp; u,v=V_.px(P_[:,0],P_[:,1],P_[:,2]); cell=V.h*V_.f/dp.mean()*1.6; a=((u-u.min())/cell).astype(int); b=((v-v.min())/cell).astype(int); key=a*(b.max()+1)+b; mn=np.full(key.max()+1,1e9); np.minimum.at(mn,key,dp); w=np.clip((cs-cmin)/.35,0,1)*(dp<mn[key]+.07)*((u>1)&(u<V_.w-2)&(v>1)&(v<V_.h-2))
    if skip is not None: w=w*skip(u,v)
    V.d[tuple(ix.T)]-=(amp*w*image_sampling.look(g,u,v)).astype(F4)
def slab(V,V_,P2,h_,dep=.16,fade=None,rnd=.010):      # dap them mot lop vai day h_ m trong da giac pixel, chi o mat nhin thay; do day duoc lam muot de khong ra bac voxel
    P2=A(P2,float); ix=np.argwhere(np.abs(V.d)<h_+V.h*6); P_=ix*V.h+V.lo; u,v=V_.px(P_[:,0],P_[:,1],P_[:,2]); m_=8
    ok=(u>P2[:,0].min()-m_)&(u<P2[:,0].max()+m_)&(v>P2[:,1].min()-m_)&(v<P2[:,1].max()+m_); ix=ix[ok]; P_=P_[ok]; u=u[ok]; v=v[ok]; r_=P_-V_.c; dp=np.linalg.norm(r_,axis=1); dd=V.d[tuple(ix.T)]
    cell=V.h*V_.f/dp.mean()*1.6; a=((u-u.min())/cell).astype(int); b=((v-v.min())/cell).astype(int); key=a*(b.max()+1)+b; mn=np.full(key.max()+1,1e9); sf=dd<V.h; np.minimum.at(mn,key[sf],dp[sf]); mn=mn[key]
    i0=np.clip(ix,2,V.n-3); n_=np.stack([V.d[tuple((i0+2*e).T)]-V.d[tuple((i0-2*e).T)] for e in np.eye(3,dtype=int)],1); n_/=np.linalg.norm(n_,axis=1)[:,None]+1e-6
    w=np.clip((-(n_*r_).sum(1)/dp-.10)/.35,0,1)*np.clip((mn+dep-dp)/.04,0,1)*np.clip((dp-mn+h_+.10)/.04,0,1)*np.clip(.5-V_.poly(P2,V_.f/dp.mean())(P_[:,0],P_[:,1],P_[:,2])/rnd,0,1)
    if fade: w=w*np.clip((v-fade[0])/(fade[1]-fade[0]),0,1)
    lo=np.maximum(ix.min(0)-3,0); hi=np.minimum(ix.max(0)+4,V.n); D=np.zeros(hi-lo,F4); D[tuple((ix-lo).T)]=h_*w
    for _ in range(2):
        for ax in range(3): D=(np.roll(D,1,ax)+2*D+np.roll(D,-1,ax))*.25
    V.d[tuple(slice(l,h) for l,h in zip(lo,hi))]-=D
def spiral(V,c,V_,R0,R1,turns,r,off,a0=pi,sg=1):      # vong xoan dung trong mat phang vuong goc huong nhin
    d_=V_.ray(*V_.px(*c)); e1=nrm(np.cross(d_,[0,0,1])); e2=np.cross(e1,d_); n=int(26*turns); o=[]
    for i in range(n+1): t=i/n; R_=R0 if t<.5 else R0+(R1-R0)*(t-.5)/.5; a=a0-sg*2*pi*turns*t; o.append(c+(e1*cos(a)+e2*sin(a))*R_-d_*off)
    V.tube(o,[r]*(n-3)+[r*.9,r*.8,r*.7,r*.6],.006)
SHR,SHL=A([-.68,-.02,4.53]),A([.76,.22,4.58])
torso=Loft([(3.45,.08,.03,[.57,.54,.50,.52,.55,.51,.46,.53]),(3.75,.08,.04,[.57,.54,.51,.52,.55,.51,.47,.53]),(4.3,.1,.04,[.74,.64,.56,.66,.76,.68,.62,.70]),(4.7,.05,.05,[.84,.70,.54,.74,.86,.70,.56,.70]),(4.98,.02,.08,[.70,.56,.46,.60,.74,.56,.44,.54]),(5.14,0,.04,[.36]*8)])
def tfold(th,z,rho):      # khan phu sau lung: nep chu U tre xuong
    bk_=np.clip(sin(th)*1.25,0,1); x=rho*cos(th); q=z-.62*(x-.02)**2*(1+.0*x); w=bk_*np.clip((z-3.72)/.25,0,1)*np.clip((5.15-z)/.2,0,1); a=q*2*pi/.235+1.1*sin(x*2.4+1)+.7*sin(q*7); return w*.007*(1-np.abs(sin(a*.5)))*2
B.add(torso.f(tfold),*torso.bb())
# ================= vat ao dai: phu cheo tu that lung xuong, xoe ra sau-trai
skirt=Loft([(3.68,.08,.03,[.64,.60,.57,.60,.61,.56,.51,.58]),(3.2,.1,.08,[.80,.80,.72,.72,.76,.72,.66,.72]),(2.6,.15,.1,[.90,.86,.70,.68,.80,.80,.74,.82]),(2.1,.2,.13,[1.20,1.06,.72,.68,.82,.82,.76,.92]),(1.1,.28,.18,[1.74,1.62,.82,.66,.68,.74,.76,1.02])],hem=[1.36,1.47,1.40,1.42,1.66,1.74,1.16,1.02])
def folds(th,z,rho):
    k=np.clip((3.75-z)/2.0,0,1.2); front=np.clip(-sin(th),0,1); sh=th-(3.75-z)*(.42*front+.06)   # nep phia truoc quet cheo sang trai
    a=sh*9+1.3*sin(sh*2.3+1); r1=1-np.abs(sin(a*.5)); r2=1-np.abs(sin(a*1.05+1.7+z)); return k*(.115*r1**1.15+.05*r2**1.4-.06+.04*sin(th*3+1.2))+.015*sin(z*5+th*3)*k
ROBE=[(700,480),(1130,480),(1210,700),(1185,835),(1150,872),(1112,800),(1094,768),(1066,795),(1040,816),(1005,843),(985,846),(950,835),(938,826),(985,775),(968,800),(938,826),(915,800),(905,765),(893,735),(882,705),(700,720)]
rp=N3.poly(ROBE); fs=skirt.f(lambda th,z,rho:folds(th,z,rho)*np.clip(sin(th)*3+1.2,0.05,1))
def robe(x,y,z): fr=np.clip((-(y-.05)-.12*(x-.2))/.20,-1,1); return np.maximum(fs(x,y,z),np.where(fr>0,rp(x,y,z)*.9,-1))
B.add(robe,*skirt.bb(),k=.04)
inner=Loft([(2.3,.15,.1,[.2]*8),(1.9,.2,.13,[1.00,.95,.54,.46,.56,.58,.54,.70]),(1.0,.28,.18,[1.50,1.44,.66,.50,.52,.58,.60,.86])]); B.cut(lambda x,y,z:np.maximum(inner.f()(x,y,z),np.where(z<2.25,.35-y-1.2*np.maximum(x-.75,0),1.)),*inner.bb(),k=.05); B.ell((.06,-.02,1.92),(.74,.60,.72),k=.03)          # quan phong / vat trong ben duoi vat ao
B.ell((-.10,.12,1.60),(.50,.46,.45),k=.10)
for pts,r in((((866,572),(880,620),(889,680),(905,738),(926,790),(940,820)),[.02,.04,.05,.055,.05,.03]),(((886,570),(899,625),(913,680),(936,725),(960,755),(982,775)),[.02,.045,.065,.075,.07,.045]),(((906,546),(932,570),(957,602),(986,650),(1012,690),(1042,724),(1070,745),(1092,764)),[.02,.035,.055,.07,.075,.07,.06,.04]),(((925,665),(965,705),(1000,745),(1030,775),(1054,796)),[.02,.045,.055,.05,.035]),(((962,560),(990,592),(1012,640),(1037,682),(1066,720),(1094,754)),[.015,.035,.045,.05,.05,.04]),(((985,775),(964,800),(938,826)),.030),(((938,826),(960,838),(987,845),(1015,839),(1040,819),(1066,796),(1095,769)),.028)): N3.draw(B,pts,r,.12,lift=-.022)
for pts,r in((((877,590),(890,660),(903,725),(925,770),(945,800)),.026),(((897,585),(908,640),(928,682),(962,722),(1002,762),(1035,795)),.032),(((916,560),(946,592),(975,640),(1001,682),(1031,717),(1078,756)),.034),(((985,570),(1003,612),(1026,655),(1058,698)),.020)): N3.draw(B,pts,r,.09,'cut',lift=.008)
B.tube([A(q) for q in((1.00,-.12,2.40),(1.38,.02,2.03),(1.68,.19,1.70),(1.64,.45,1.50),(1.55,.75,1.50))],[.03,.05,.065,.065,.04],.12,n=5)
B.ell((.72,.10,1.80),(.42,.40,.46),k=.08)     # bung vai long phong sau chan trai
for pts,r in((((262,292),(258,325),(240,360),(213,390)),[.03,.05,.06,.05]),(((272,292),(268,330),(252,365),(228,402)),[.03,.055,.06,.05]),(((255,300),(245,335),(228,362),(209,384)),[.02,.04,.045,.04]),(((283,330),(278,360),(262,390),(256,404)),[.03,.05,.05,.03]),(((298,330),(296,355),(285,380),(280,398)),[.03,.045,.04,.03]),(((283,385),(300,382),(314,370),(322,350)),[.02,.05,.05,.03]),(((322,325),(326,345),(329,368)),[.03,.045,.03])): N4.draw(B,pts,r,.07,lift=-.012)
for pts in(((267,295),(263,328),(247,362),(221,396)),((258,297),(251,332),(234,361),(211,388)),((278,320),(272,360),(255,392)),((291,332),(288,362),(273,392)),((308,332),(306,355),(292,376))): N4.draw(B,pts,.028,.05,'cut',lift=.006)
h1,h2=tri((S2,660,580),(S3,211,574),(S1,183,506)),tri((S2,634,606),(S3,228,581)); print('gau ao',h1.round(2),h2.round(2)); B.tube([h1+A([-.12,-.05,.75]),h1+A([-.05,-.02,.30]),h1*.97+A([0,0,.05]),h2+A([0,0,.06])],[.05,.07,.075,.06],.14,n=5)
tick('robe')
# ================= chan, quan phong, ung
def leg(hip,knee,ank,rk,seed):
    B.cap(hip,knee,.44,rk,.08); dn=nrm(A(ank)-A(knee)); cuff=A(knee)+dn*.42; B.cap(knee,cuff,rk,rk*.90,.06); B.cap(cuff,A(knee)+dn*.60,rk*.9,.24,.03)
    f=nrm([-.55,-.84,0]) if seed else nrm([-.10,-1,0]); s_=np.cross(dn,f)
    for j in range(5):      # nep quan
        c=A(knee)+dn*(-.15+.13*j); ph=j*1.9+seed; pts=[c+(f*cos(t+ph*.3)+s_*sin(t+ph*.3))*(rk*(.99-.02*abs(j-3)))-dn*(.07*sin(t*2+ph)) for t in np.linspace(-1.9,1.9,13)]; B.tube(pts,[.015,.045,.04,.015],.10)
    return f,s_,dn
RK,RA=A([-.95,-.70,1.78]),A([-.90,-.48,.52]); LK,LA=A([.36,.15,1.62]),A([.47,.31,.26])
for sd,(hip,kn,an) in enumerate((((.42,.12,3.0),LK,LA),((-.40,-.10,3.0),RK,RA))):
    f,s_,dn=leg(hip,kn,an,.36 if sd else .35,sd); bt=A(kn)+dn*.55
    B.cap(bt,A(an)-dn*.1,.285,.225,.02); B.tube([bt+(f*cos(t)+s_*sin(t))*.285 for t in np.linspace(0,2*pi,25)],.035,.015)
    z0=.24 if sd else 0; toe=A([an[0],an[1],0])+f*(.92 if sd else .60); heel=A([an[0],an[1],0])-f*.16      # ung mui cong
    B.cap(heel+[0,0,z0+.17],A([an[0],an[1],z0+.30]),.17,.22,.06); B.cap(A([an[0],an[1],z0+.24])+f*.1,toe-f*.24+[0,0,z0+.16],.22,.15,.08); B.tube([toe-f*.26+[0,0,z0+.15],toe-f*.08+[0,0,z0+.22],toe+[0,0,z0+.40]],[.15,.12,.07],.05)
    B.cut(lambda x,y,z:(z-z0)*1.0+0*x+0*y,heel-[.35,.35,.3],toe+[.35,.35,z0],.01)
    R_=A([f,s_,[0,0,1]]); B.rbox((heel+toe)/2-f*.04+[0,0,z0+.03],(.47,.19,.035),R_,.03,.01); B.ell(toe+f*.02+[0,0,z0+.35],(.05,.14,.15),A([nrm(f+[0,0,.35]),s_,np.cross(nrm(f+[0,0,.35]),s_)]),.06)
rk=np.random.RandomState(3); dr_=nrm([-.55,-.84,0]); sr_=A([-dr_[1],dr_[0],0]); [B.ell(A([-.90,-.48,.10])+dr_*t,(.27,.21,.17),k=.05) for t in(-.1,.12,.34,.56)]
for j in range(26):      # tang da go ghe duoi chan phai
    a_,b__=rk.uniform(-.62,.85),rk.uniform(-.30,.34); k_=1-.45*abs(a_)/.85; B.ell(A([-.98,-.66,0])+dr_*a_+sr_*b__*k_+[0,0,.04+.07*rk.rand()],(.30*k_+.08,.17,.13*k_+.03),rot('Z',math.degrees(math.atan2(dr_[1],dr_[0]))+rk.uniform(-25,25)).T,.03)

for pts,r in((((775,705),(780,760),(776,805)),.04),(((790,705),(792,760),(780,815)),.045),(((805,700),(832,742),(858,785)),.045),(((820,702),(850,742),(866,775)),.04),(((785,825),(820,812),(862,825)),.04),(((800,790),(830,812),(862,812)),.035),(((780,745),(810,790),(845,800)),.035)): N3.draw(B,pts,r,.08,lift=-.01)
for pts in(((797,712),(800,765),(785,812)),((815,715),(840,760),(858,800)),((783,720),(784,770),(778,800))): N3.draw(B,pts,.026,.06,'cut',lift=.006)
tick('legs')
# ================= giap dui phai: tam cong co vien khung va 2 go ngang
hip=A([-.36,-.20,3.32]); kn=A([-.86,-.76,1.98]); ax=nrm(kn-hip); out=nrm(nrm([-.80,-.60,.0])-ax*(nrm([-.80,-.60,0])@ax)); sd=np.cross(ax,out)
_b=spl([A(q) for q in((-.55,-.95,2.08),(-.94,-1.19,2.13),(-1.31,-1.02,2.20),(-1.30,-.52,2.32))],12); _t=spl([A(q) for q in((-.50,-.66,2.90),(-.78,-.78,2.96),(-1.02,-.60,3.00),(-1.02,-.22,3.02))],12)
def tas(u,v,o=0): k=(1-u)/2*(len(_b)-1); i_=min(int(k),len(_b)-2); f_=k-i_; b_=_b[i_]*(1-f_)+_b[i_+1]*f_; t_=_t[i_]*(1-f_)+_t[i_+1]*f_; q=t_+(b_-t_)*v; w=nrm([q[0]+.72,q[1]+.40,0]); return q+w*(o+.05*sin(v*pi))
def plate(g,nu,nv,r,k):
    for i in range(nu):
        for j in range(nv-1): B.cap(g(-1+2*i/(nu-1),j/(nv-1)),g(-1+2*i/(nu-1),(j+1)/(nv-1)),r,None,k)
B.cap((-.55,-.30,3.0),(-.86,-.66,2.30),.37,.40,.14)
plate(tas,27,10,.050,.03)
for v,r in((1,.042),(.90,.036),(.53,.022),(.41,.022),(.02,.034)): B.tube([tas(u,v,.040) for u in np.linspace(-1,1,25)],r,.012)
for u in(-1,1): B.tube([tas(u,v,.035) for v in np.linspace(.15,1,8)],.045,.012)
B.tube([tas(.0,v,.04) for v in np.linspace(.58,1,4)],.022,.012) if 0 else None
for v0,v1,u0,u1 in((.455,.485,.86,-.86),): U_=np.linspace(u0,u1,14); B.tube([tas(u,v0,.052) for u in U_]+[tas(u,v1,.052) for u in U_[::-1]]+[tas(u0,v0,.052)],.019,.008,'cut')
PEP=[(272,268),(326,268),(334,290),(359,313),(345,317),(326,316),(322,325),(309,323),(303,326),(279,327),(271,300)]     # vat xep quanh hong, theo anh chup tu phia sau
pe=N4.poly(PEP,54.); sl,q_=B.box((-1.35,-.9,2.5),(.75,1.0,3.75)); dd=B.d[sl]; B.d[sl]=np.minimum(dd,np.maximum(dd-.055,np.where(.49*q_[1]-.87*q_[0]>.02,pe(*q_),1.)).astype(F4))
for pts,r in((((290,275),(284,300),(281,325)),.035),(((300,275),(297,300),(296,324)),.035),(((312,273),(312,298),(306,322)),.04),(((322,273),(328,295),(324,317)),.04),(((327,280),(340,300),(352,314)),.035),(((281,327),(303,325),(309,322),(322,324)),.022)): N4.draw(B,pts,r,.05,lift=-.008)
for pts in(((295,276),(291,300),(289,322)),((306,275),(305,300),(301,323)),((317,274),(320,297),(315,320))): N4.draw(B,pts,.022,.04,'cut',lift=.004)
# ================= that lung + khoa
wz=3.635; ring=lambda t,o=0:A([.08+(.565+o)*cos(t),.03+(.50+o)*sin(t),wz+.02*cos(t)])
bk=math.radians(249); nb=nrm([cos(bk),sin(bk),0]); tb=A([-nb[1],nb[0],0]); RB=A([tb,nb,[0,0,1]])
def belt(gr=0):
    if gr: [B.tube([ring(t,.050)+[0,0,dz] for t in np.linspace(0,2*pi,49)],.024,.012,'cut') for dz in(-.092,.092)]
    for dz in(-.026,0,.026): B.tube([ring(t,.045)+[0,0,dz] for t in np.linspace(0,2*pi,49)],.032,.006)
    q=ring(bk)+nb*.088; B.rbox(q,(.115,.040,.070),RB,.012,.006); B.cut(lambda x,y,z:np.maximum(np.maximum(np.abs((x-q[0])*tb[0]+(y-q[1])*tb[1])-.085,np.abs(z-q[2])-.042),-((x-q[0])*nb[0]+(y-q[1])*nb[1])+.018),q-.3,q+.3,.006); B.rbox(q+nb*.012,(.060,.024,.022),RB,.008,.006)
belt(); tick('belt')
# ================= tay phai: ong tay ao day, ban tay chi
RE,RW=A([-1.08,-.88,4.03]),A([-1.39,-1.60,3.79]); TIP=A([-1.60,-2.27,3.74]); B.cap(SHR,RE,.31,.25,.12); B.cap(RE,RW,.25,.165,.05)
def ringon(c,ax_,r,rr,k=.02,wob=0,n=17,t0=0,t1=2*pi):
    ax_=nrm(ax_); e=nrm(np.cross(ax_,[.3,.2,1])); g=np.cross(ax_,e); B.tube([c+(e*cos(t)+g*sin(t))*r+ax_*wob*sin(2*t+c[2]*9) for t in np.linspace(t0,t1,n)],rr,k)
for j,t in enumerate((.05,.24)): ringon(RE+(RW-RE)*t,RW-RE,.222-.08*t,.016,.07,.06,t0=.4+j,t1=3.6+j)
ringon(RW,RW-RE,.150,.045,.02); ringon(RW-(RW-RE)*.10,RW-RE,.165,.030,.02)
hd=nrm(TIP-RW); up=nrm(A([0,0,1])-hd*hd[2]); lt=np.cross(up,hd); hw=lambda f,l,u:RW+hd*f+lt*l+up*u      # lt = phia trai cua ban tay
B.cap(RW,hw(.12,0,0),.115,.12,.04); B.rbox(hw(.22,0,-.02),(.12,.125,.085),A([hd,lt,up]),.05,.05)
B.tube([hw(.28,.085,.045),hw(.48,.08,.04),hw(.71,.05,.0)],[.062,.055,.040],.02)                    # ngon tro
for j in range(3): l=.025-.075*j; B.tube([hw(.29,l,.035),hw(.385,l,-.02),hw(.35,l,-.115),hw(.24,l,-.115)],[.055,.055,.050,.045],.012)
B.tube([hw(.10,.12,.0),hw(.24,.15,-.05),hw(.36,.09,-.075)],[.055,.05,.042],.02); tick('right arm')
# giap vai phai: 3 lop
def lames(S,E,r0,n,step,wid,th,tilt,start=.10):
    ax_=nrm(E-S); o=nrm(tilt-ax_*(tilt@ax_)); g=np.cross(ax_,o)
    for j in range(n):
        for v,rr in((0,.030),(.35,.030),(.7,.032),(1,.036)):
            c=S+ax_*(start+step*(j+v*.92)); r=r0-.02*j+.035*v; B.tube([c+(o*cos(a)+g*sin(a))*r-ax_*.04*(1-cos(a)) for a in np.linspace(-wid,wid,15)],rr*th,.012 if v else .03)
def panel(P4,nm,r=.030,bow=.05):      # tam 4 goc: P4 = tren-truoc, tren-sau, duoi-sau, duoi-truoc
    a,b,c,d=[A(q) for q in P4]; g=lambda u,v:(a*(1-u)+b*u)*(1-v)+(d*(1-u)+c*u)*v+A(nm)*bow*sin(u*pi)
    for u in np.linspace(0,1,17): B.tube([g(u,v) for v in np.linspace(0,1,6)],r,.02)
    o=A(nm)*r*.9
    for v in(0,1): B.tube([g(u,v)+o for u in np.linspace(0,1,9)],r*.95,.008)
    for u in(0,1): B.tube([g(u,v)+o for v in np.linspace(0,1,5)],r*.95,.008)
    for v in(.38,.56): B.tube([g(u,v)+o*.7 for u in np.linspace(.08,.92,9)],r*.62,.008)
ax_=nrm(RE-SHR); o=nrm(A([-.45,.10,.9])-ax_*(A([-.45,.10,.9])@ax_)); g_=np.cross(ax_,o); pq=lambda t,a,r_:SHR+ax_*t+(o*cos(a)+g_*sin(a))*r_
for v in np.linspace(.42,.86,12): B.tube([pq(v,a,.283+.0*(v-.42)) for a in np.linspace(-1.15,1.15,17)],.032,.02)
for v,r in((.42,.026),(.60,.018),(.67,.018),(.86,.034)): B.tube([pq(v,a,.308+.0*(v-.42)) for a in np.linspace(-1.15,1.15,17)],r,.008)
for a in(-1.15,1.15): B.tube([pq(v,a,.306) for v in np.linspace(.42,.86,6)],.030,.008)
# ================= tay trai: gap khuyu, nam kiem truoc bung
LE,LW=A([1.25,.70,3.74]),A([.90,-.22,3.42]); B.cap(SHL,LE,.30,.285,.12); B.cap(LE,LW,.285,.175,.06)
for t in(.12,.34): ringon(LE+(LW-LE)*t,LW-LE,.256-.09*t,.015,.07,.05,t0=1.,t1=4.4)
ringon(LW,LW-LE,.165,.045,.02)
PT_=json.load(open(EP+'/data/melinh/statue_ref.json'))['points']; ax_=nrm(LE-SHL); o=nrm(A([.80,.30,.5])-ax_*(A([.80,.30,.5])@ax_))
o=nrm([.86,-.10,.5]); pc=[tri((N3,1065,465),(S2,544,250)),None,None,tri((N3,1100,545),(S2,577,302))]; _c=(pc[0]+pc[3])/2; onp=lambda u,v:S2.c+S2.ray(u,v)*(((_c-S2.c)@o)/(S2.ray(u,v)@o)); pc=[q+o*.05 for q in(onp(544,250),onp(594,233),onp(628,285),onp(577,302))]; print('giap vai trai',A(pc).round(2).tolist()); panel(pc,o)
# kiem: chuoi, dau chuoi, chan kiem, bao kiem
PM=tri((N3,1019,449),(S2,425,297),(S3,387,342)); _q=tri((N3,1081,731),(S2,565,455)); _d=nrm(_q-PM); _r=S2.ray(645,543); _M=A([_d,-_r]).T; SC=PM+_d*np.linalg.lstsq(_M,S2.c-PM,rcond=None)[0][0]; FS=PM+_d*.90; print('kiem',PM.round(2),SC.round(2)); da=nrm(FS-PM); GD=PM+da*.55
B.tube([PM,GD],[.056,.062],.01)
for j in range(9): ringon(PM+da*(.10+.045*j),da,.050,.020,.006)
B.ell(PM-da*.02,(.085,.085,.10),k=.03); B.ell(PM+[-.02,-.03,.10],(.055,.06,.06),k=.03)
ga=nrm(np.cross(da,[.6,.8,0])); gb=np.cross(da,ga); B.rbox(GD,(.045,.21,.07),A([da,ga,gb]),.03,.02); [B.ell(GD+ga*s_*.21,(.06,.06,.06),k=.03) for s_ in(-1,1)]
so=nrm([.9,-.44,.1]); B.tube([PM+_d*1.15+so*.15,SC+so*.15+_d*.05],[.10,.19],.08,'cut'); B.tube([GD+da*.05,SC],[.080,.070],.02); B.ell(SC,(.085,.085,.085),k=.02)
bk_=nrm(LW-FS); bk_=nrm(bk_-da*(bk_@da)); sd_=np.cross(da,bk_); B.cap(LW,FS+bk_*.16,.13,.13,.05); B.rbox(FS+bk_*.12,(.17,.10,.13),A([da,bk_,sd_]),.06,.05)
for j in range(4): c=FS+da*(-.135+.09*j); B.tube([c+bk_*.13+sd_*.12,c+bk_*.0+sd_*.155,c-bk_*.115+sd_*.06,c-bk_*.105-sd_*.07],[.052,.052,.048,.042],.010)
B.tube([FS+bk_*.14-sd_*.11-da*.1,FS-sd_*.13-da*.17,FS-bk_*.10-sd_*.05-da*.19],[.055,.052,.045],.015); tick('left arm')
# ================= khan choang vai: vong co xep nep, dau khan truoc nguc, nep chu U sau lung
sc_=B.d.copy(); SH=[(916,345),(880,346),(850,350),(828,370),(806,388),(798,398),(822,401),(845,403),(858,413),(890,412),(903,398),(925,384),(918,362),(935,362),(965,374),(985,386),(992,408),(1002,423),(1030,431),(1045,440),(1060,447),(1082,460),(1085,440),(1070,400),(1040,375),(1010,350),(960,340)]
SB=[(243,200),(262,188),(290,178),(312,190),(334,215),(343,238),(332,243),(318,236),(305,222),(300,238),(284,253),(277,238),(262,257),(251,246),(246,226),(233,224)]
sp=N3.poly(SH); sbk=N4.poly(SB,54.); sl,q_=B.box((-1.45,-1.3,3.9),(1.55,1.1,5.45)); dd=B.d[sl]; fr=np.broadcast_to(-(q_[1]-.10)-.12*q_[0],dd.shape); rr=np.sqrt((q_[0]-.02)**2+(q_[1]-.05)**2); back=sbk(*q_)
B.d[sl]=np.minimum(dd,np.maximum(dd-.055,np.where(fr>0,sp(*q_),back)).astype(F4)); del sc_
def ov(a,k,z): return A([.02+(.38+.44*k)*cos(a),.04+(.36+.31*k)*sin(a),z])
for j,(k,z,r) in enumerate(((.0,5.08,.060),(.12,5.02,.055))): B.tube([ov(a,k+.04*sin(a*4+j),z+.03*sin(a*3+j*2)+.12*max(0,sin(a))) for a in np.linspace(0,2*pi,41)],r,.05)





ou=A([(900,1700),(962,1664),(1223,1632),(1400,1612),(1500,1600),(1600,1590),(1720,1592),(1765,1630),(2005,1656),(2246,1728),(2567,1928),(2800,2090)],float)
sl,q_=B.box((-1.0,-1.2,4.55),(1.6,1.2,5.6)); u_,v_=C1.px(*q_); B.d[sl]=np.where((u_>960)&(u_<2840),np.maximum(B.d[sl],(np.interp(u_,ou[:,0],ou[:,1])-v_)/1240),B.d[sl]).astype(F4)
kn_=A(json.load(open(EP+'/data/melinh/hood_fit.json'))['pts']['knot'])
if kn_ is not None:
    B.ell(kn_+[0,.03,-.01],(.105,.05,.055),k=.03); kf=A([-.28,-.96,0]); kp=lambda u,v,b=0:C1.c+C1.ray(u,v)*(((kn_-C1.c)@kf)/(C1.ray(u,v)@kf))+kf*b
    for pts,r,b in((((1492,1592),(1518,1556),(1560,1543),(1596,1558),(1615,1582)),.017,.004),(((1598,1556),(1650,1546),(1692,1562),(1716,1602)),.017,.0),(((1498,1600),(1560,1590),(1640,1596),(1722,1612)),.020,.010),(((1505,1622),(1555,1648),(1625,1655),(1690,1640)),.018,.012)): B.tube([kp(a[0],a[1],b) for a in spl([A([*q,0.]) for q in pts],5)],[.007,r,r,.007],.010)
for pts in(((868,470),(872,500),(866,530)),((890,480),(893,505),(890,525))): N3.draw(B,pts,[.006,.022,.018,.004],.09,lift=-.016)
tick('shawl')
carve(B,.95); tick('carve')
S1.draw(B,[(307,215),(294,231),(283,248),(278,272),(276,300),(273,332),(266,362)],[.03,.055,.06,.06,.06,.055,.03],.05,lift=-.030)
for pts,r in((((306,212),(292,227),(280,243),(274,262),(272,287),(270,326)),.022),(((308,219),(296,236),(287,252),(282,280),(280,316)),.022),(((300,208),(287,222),(275,238)),.032),(((272,243),(266,265),(262,288)),.020),(((262,262),(257,277),(252,287),(243,282),(236,262)),.018),(((291,317),(301,304),(307,298)),.014)): S1.draw(B,pts,r,.035,lift=-.006)
S1.draw(B,[(304,214),(292,226),(279,238)],.018,.03,'cut',lift=.004)
for pts,r in((((335,395),(326,440),(300,470)),[.02,.045,.03]),(((343,400),(342,445),(326,480)),[.02,.045,.03]),(((290,385),(286,430),(280,460)),[.02,.04,.03]),(((312,345),(303,388)),[.03,.035]),(((331,345),(318,388)),[.03,.035]),(((275,385),(262,430),(240,465)),[.02,.045,.03])): S1.draw(B,pts,r,.06,lift=-.014)
for pts in(((328,398),(316,440),(292,464)),((340,405),(334,447),(314,476)),((281,390),(272,440),(262,470)),((322,345),(311,390))): S1.draw(B,pts,.022,.05,'cut',lift=.004)
S2.draw(B,[(545,480),(585,470),(600,510),(612,548)],[.02,.04,.045,.03],.06,lift=-.012)






kh=float(core.argv('kh','.0065')); KV=Vol((-1.25,-1.05,4.15),(1.35,1.05,5.35),kh); d_=B.d
for ax in range(3): t_=(KV.lo[ax]+np.arange(KV.n[ax])*kh-B.lo[ax])/B.h; i_=np.clip(t_.astype(int),0,B.n[ax]-2); f_=np.clip(t_-i_,0,1).astype(F4).reshape([-1 if j==ax else 1 for j in range(3)]); d_=np.take(d_,i_,ax)*(1-f_)+np.take(d_,i_+1,ax)*f_
KV.d=d_.astype(F4); del d_
def RG(V_,L,k=.014,lift=-.004):
    for pts,r in L: V_.draw(KV,pts,[r*.45]+[r]*3+[r*.45],k,lift=lift,mz=.25)
def GR(V_,L,k=.010):
    for pts,r in L: V_.draw(KV,pts,[r*.4]+[r]*3+[r*.4],k,'cut',lift=.002,mz=.25)
RG(N4,[(((300,183),(291,180),(283,180),(276,183),(272,187)),0.058),(((302,187),(288,188),(274,197),(262,208)),0.055),(((304,191),(292,195),(280,204),(268,215),(262,225)),0.055),(((303,196),(290,206),(278,218),(270,232)),0.051),(((304,189),(318,197),(332,210)),0.055),(((244,218),(250,235),(257,250),(262,257),(268,245),(271,230)),0.043)],lift=.010)
GR(N4,[(((295,184),(280,187),(268,196),(258,206)),0.040),(((298,191),(284,198),(270,209)),0.040),(((300,200),(286,211),(274,225)),0.040),(((303,195),(318,204),(332,216)),0.037),(((248,219),(254,234),(261,248)),0.032)])
RG(S3,[(((276,228),(290,226),(305,232),(320,242),(335,256)),0.042),(((280,236),(296,236),(312,243),(328,255),(338,264)),0.031),(((290,232),(278,243),(268,256),(262,268)),0.031),(((300,268),(312,280),(322,295),(330,308)),0.024),(((310,262),(325,275),(338,292)),0.024)],lift=.010)
GR(S3,[(((295,243),(308,246),(318,252),(330,262)),0.034),(((282,232),(300,232),(316,240),(330,252)),0.024),(((284,236),(273,250),(264,262)),0.029)])
RG(N3,[(((898,350),(872,352),(852,357),(838,361)),.030),(((903,360),(885,364),(862,363),(845,362)),.020),(((836,366),(822,376),(808,384)),.030),(((835,388),(815,390),(800,395)),.018),(((842,374),(848,390),(862,403)),.026),(((858,374),(868,389),(880,403)),.024),(((876,372),(883,386),(895,401)),.020),(((838,398),(850,406),(866,410),(885,411),(896,405),(906,396),(920,388)),.018)])
GR(N3,[(((900,365),(880,371),(858,370),(838,365)),.017),(((838,394),(818,394),(802,399)),.012),(((850,376),(857,390),(869,404)),.013),(((867,374),(876,389),(888,404)),.013),(((840,403),(852,411),(868,415),(888,416),(900,409)),.014)])
RG(N3,[(((938,352),(965,358),(990,366),(1012,375)),.024),(((945,362),(975,370),(1005,380),(1030,392)),.020),(((978,353),(1000,364),(1024,379)),.020),(((985,381),(990,396),(997,409),(1002,422)),.018),(((1002,423),(1013,421),(1028,428),(1042,437),(1060,446),(1078,457)),.020)]+[(q,.017) for q in(((1000,386),(1012,406),(1023,427)),((1013,386),(1029,409),(1042,437)),((1029,393),(1046,419),(1058,446)),((1046,403),(1059,426),(1070,452)))])
GR(N3,[(((940,357),(970,364),(1000,373),(1026,386)),.013),(((960,368),(985,376),(1010,386)),.010),(((1003,428),(1015,426),(1030,434),(1044,443),(1060,451)),.014)]+[(q,.013) for q in(((1007,386),(1021,407),(1033,433)),((1021,389),(1038,414),(1050,442)),((1038,398),(1053,422),(1064,449)))])
# hai dai khan buoc o co
slab(KV,N3,[(912,358),(902,364),(896,374),(898,386),(906,392),(923,389),(922,383),(912,381),(907,374),(913,367),(918,362)],.045); slab(KV,N3,[(919,360),(927,359),(938,365),(952,367),(962,364),(969,372),(964,380),(950,382),(936,379),(926,372)],.050); GR(N3,[(((909,364),(902,374),(903,385)),.010),(((927,364),(939,371),(955,374)),.010),(((893,372),(894,383),(902,394)),.014),(((921,373),(935,382),(952,386)),.014)],.006)
# diem khan ben trai: cuon co + xep nep khong deu
sh=lambda L,o=4:[(tuple((x,y+o) for x,y in q),r) for q,r in L]
slab(KV,S2,[(x,y+4) for x,y in((459,216),(480,215),(510,212),(530,206),(545,205),(549,216),(546,238),(530,252),(519,254),(512,252),(496,257),(488,253),(479,257),(471,254),(463,262),(457,258))],.050)
RG(S2,sh([(((470,204),(490,203),(508,197),(526,191)),.026),(((478,213),(500,210),(518,204),(535,199),(550,196)),.024)],1)); GR(S2,sh([(((474,210),(495,207),(512,200),(530,193)),.022),(((468,219),(502,215),(520,210),(540,203)),.018)],1))
RG(S2,sh([(((466,222),(467,240),(465,257)),.026),(((476,220),(475,236),(478,254)),.028),(((490,220),(489,236),(494,254)),.018),(((508,219),(509,231),(507,242)),.022),(((512,243),(520,248),(529,243)),.032),(((495,254),(503,251),(511,251)),.016),(((530,212),(541,208),(546,216)),.020),(((541,234),(545,238),(543,243)),.022)]),.010,lift=.0)
GR(S2,sh([(((471,222),(471.5,238),(472,254)),.022),(((483,221),(484,237),(486,253)),.026),(((497,225),(501,237),(504,247)),.034),(((516,221),(519,232),(526,238)),.024),(((533,220),(536,230),(537,240)),.022)]),.008)
sk_=lambda u,v:1; relief(KV,'n3',N3,.008,cmin=.35); relief(KV,'s2',S2,.006,cmin=.4); relief(KV,'n4',N4,.008,cmin=.35)
# chuyen tiep: khan chim o ria, than chim o giua
KV.d+=(.0028*noise3(KV.n,(.035/kh,)*3,21)).astype(F4); tick('khan')
KF,TF=tri((S1,468,314),(S3,464,325),(S2,248,353)),tri((S1,495,325),(S3,494,338),(S2,211,368)); print('ngon tro',KF.round(2),TF.round(2)); B.tube([KF-(TF-KF)*.15,KF,(KF+TF)/2,TF],[.070,.068,.061,.052],.02)
hv_=lambda u,v:1; soft=lambda u,v:1-.72*np.clip((535-v)/25,0,1); relief(B,'n3',N3,.0115,(-2,-2.6,.6),skip=soft); relief(B,'s2',S2,.0065,(-2,-2.6,.9)); relief(B,'n4',N4,.012,(-2,-2.6,1.0)); belt(1)
g_=lambda u,v:tuple((A([544,250])*(1-u)+A([594,234])*u)*(1-v)+(A([577,302])*(1-u)+A([626,286])*u)*v)
for v,r,o_ in((.03,.022,'add'),(.36,.017,'add'),(.45,.014,'cut'),(.54,.017,'add'),(.97,.026,'add')): S2.draw(B,[g_(u,v) for u in(.04,.3,.6,.93)],r,.010,o_,lift=.004 if o_=='add' else .002)
for u in(.04,): S2.draw(B,[g_(u,v) for v in(.03,.35,.65,.97)],.022,.010,lift=.004)
tick('cham van')
# be mat dat nan / dong
sl,q_=B.box((-2,-2,4.95),(2,2,6.95)); B.d[sl]=np.maximum(B.d[sl],q_[2]-5.18).astype(F4)      # bo manh thua tren vai
n1=noise3(B.n,(.16/H,.16/H,.24/H),1); n2=noise3(B.n,(.055/H,.055/H,.08/H),2); n3=noise3(B.n,(.028/H,)*3,3); B.d+=.005*n1+.004*np.abs(n2)+.004*n3; del n1,n2,n3; d_=B.d
for ax in range(3): t_=(KV.lo[ax]+np.arange(KV.n[ax])*kh-B.lo[ax])/B.h; i_=np.clip(t_.astype(int),0,B.n[ax]-2); f_=np.clip(t_-i_,0,1).astype(F4).reshape([-1 if j==ax else 1 for j in range(3)]); d_=np.take(d_,i_,ax)*(1-f_)+np.take(d_,i_+1,ax)*f_
def ramp(q):
    w=1.
    for a in range(3): w=np.minimum(w,np.clip((np.minimum(q[a]-KV.lo[a],KV.lo[a]+KV.n[a]*kh-q[a])-.012)/.20,0,1))
    return (w*w*(3-2*w)).astype(F4)
w=ramp([(KV.lo[a]+np.arange(KV.n[a])*kh).reshape([-1 if j==a else 1 for j in range(3)]) for a in range(3)]); KV.d=(d_*(1-w)+KV.d*w+.05*np.clip(1-w/.07,0,1)).astype(F4); del d_
sl,q=B.box(KV.lo,KV.lo+KV.n*kh); B.d[sl]+=.06*np.clip((ramp(q)-.12)/.25,0,1); tick('texture')
# ================= DAU: khung mat MPFB + net nan them
HY=30; HC=A([-.04,.0,0]); hh=float(core.argv('hh','.0075')); HV=Vol((-.75,-.78,5.0),(1.0,.85,6.95),hh); RH=A([[cos(math.radians(HY)),-sin(math.radians(HY)),0],[sin(math.radians(HY)),cos(math.radians(HY)),0],[0,0,1]])   # hang = truc x',y',z cua dau
s=core.reset(); Tm=people.person('THD',age=.60,skin='middleage_asian_male',muscle=.75,weight=.62,height=.5,outfit='soldier',beard=0,headgear='none',pose_spec={},detail=False); bpy.context.view_layer.update()
bd=next(o for o in Tm.children if o.name.endswith('_body')); e=bd.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=e.to_mesh(); me.calc_loop_triangles(); VV=A([bd.matrix_world@v.co for v in me.vertices]); TR=A([t.vertices[:] for t in me.loop_triangles],np.int32); e.to_mesh_clear()
top=VV[:,2].max(); hm=VV[VV[:,2]>top-.22]; cx=(hm[:,0].min()+hm[:,0].max())/2; cy=(hm[:,1].min()+hm[:,1].max())/2; print('head box',hm.min(0),hm.max(0)); S=float(core.argv('hs','4.25')); 
pt=(VV-[cx,cy,top])*S*[1.08,1.0,.98]; loc=pt.copy(); FF=json.load(open(EP+'/data/melinh/face_fit.json')); sm_=A(FF['sim']); _a=np.linalg.norm(sm_[:3]); RS=A(Matrix.Rotation(_a,3,Vector(sm_[:3]/_a)))
simf=lambda P_:(A(P_)*sm_[6:9]-[0,0,-.6])@RS.T@RH+sm_[3:6]          # luoi goc -> vi tri dau do tu anh (tools/fit_face.py)
wp=simf(loc); MS=simf(FF['mesh']); DX=A(FF['X'])-MS; DX[[i_ for i_,n_ in enumerate(FF['names']) if n_[0]=='b'],1]*=.45; ker=lambda a,b:np.exp(-((a[:,None]-b[None])**2).sum(-1)/.13**2); WT=np.linalg.solve(ker(MS,MS)+.12*np.eye(len(MS)),DX); wp=wp+ker(wp,MS)@WT; FW=nrm(simf([0,-1,0])-simf([0,0,0])); print('huong mat',FW)
tr=openvdb.createLinearTransform(hh); vg=openvdb.FloatGrid.createLevelSetFromPolygons(((wp-HV.lo)/hh*hh).astype(F4),triangles=TR.astype(np.uint32),transform=tr,halfWidth=8); arr=np.full(HV.n,8*hh,F4); vg.copyToArray(arr); _,q=HV.box((-9,-9,-9),(9,9,9)); arr=np.maximum(arr,np.minimum(np.sqrt((q[0]+.06)**2+(q[1]-.08)**2)-.23,np.maximum(5.36-q[2],np.sqrt(q[0]**2+q[1]**2)-.40)).astype(F4)); arr=np.maximum(arr,5.12-q[2]); HV.d=arr; tick('head mesh %s'%(arr<0).sum())
W=lambda x,y,z:A([x,y,0])@RH+HC+[0,0,6.22+z]         # toa do dau: x trai, y sau, z tu dinh so (met)
# ---- net mat: toa do pixel tren anh Commons c17515645 (camera C1), 1 px ~ 0,8 mm
def on(pts,n=5,lift=0): q=spl([A([*p,0.]) for p in pts],n); h=[C1.cast(HV,a[0],a[1],lift) for a in q]; return [v for v in h if v is not None]
def fd(pts,r,k=.012,op='add',lift=0,n=5):
    h=on(pts,n,lift)
    if len(h)>1: HV.tube(h,r,k,op)
def press(P2,dep,soft=.010):          # an lom (dep>0) / day loi (dep<0) mot vung
    g=C1.poly(P2,1240.); c=A([v for v in (C1.cast(HV,*q) for q in P2) if v is not None]); sl,q=HV.box(c.min(0)-.06,c.max(0)+.06); t=np.clip(-g(*q)/soft,0,1); HV.d[sl]+=(dep*t*t*(3-2*t)).astype(F4)
EYR=[(1328,1128),(1338,1100),(1352,1080),(1368,1066),(1395,1059),(1430,1061),(1452,1073),(1468,1088),(1452,1097),(1440,1104),(1410,1116),(1380,1125),(1352,1126)]
EYL=[(1622,1070),(1635,1047),(1655,1027),(1680,1015),(1715,1010),(1750,1016),(1780,1032),(1805,1050),(1832,1068),(1805,1080),(1770,1081),(1735,1078),(1690,1076),(1660,1072),(1640,1066)]
XF=dict(zip(FF['names'],A(FF['X']))); lt0=nrm(np.cross(FW,[0,0,1])); fr_=A([lt0,FW,np.cross(lt0,FW)])
HV.ell(XF['mouth']-FW*.105+A([0,0,.01]),(.200,.095,.150),fr_,.08); HV.ell(XF['lipD']-FW*.085-A([0,0,.085]),(.205,.095,.105),fr_,.10)
HV.ell(A([-.195,-.290,5.920])-FW*.20,(.235,.200,.160),fr_,.05); HV.ell(XF['nose']-FW*.040+A([0,0,.010]),(.040,.048,.040),fr_,.025); HV.ell(XF['alarR']*.72+XF['nose']*.28-FW*.022+A([0,0,.008]),(.020,.030,.022),fr_,.018); HV.ell(XF['alarL']-FW*.018+A([0,0,.008]),(.020,.030,.022),fr_,.018); HV.tube([XF['nasion']-FW*.030,XF['nose']-FW*.040+A([0,0,.03])],[.022,.032],.05)
for q in('alarR','alarL'): g_=XF['nose']*.55+XF[q]*.45; HV.ell(g_-FW*.012-A([0,0,.030]),(.016,.020,.018),fr_,.008,'cut')
for a_,b_ in(('lupL','bpkL'),('lupR','bpkR')): HV.ell((XF[a_]+XF[b_])/2-FW*.066,(.115,.074,.060),fr_,.09)
# may
fd(((1325,990),(1370,980),(1410,973),(1450,965),(1485,945),(1508,922)),[.003,.006,.007,.007,.006,.003],.045,lift=-.007)
fd(((1572,945),(1610,936),(1650,932),(1690,918),(1730,904),(1762,905),(1792,922),(1812,950)),[.003,.006,.007,.008,.008,.006,.003],.045,lift=-.007)
fd(((1340,1040),(1385,1022),(1440,1028),(1485,1050)),[.003,.005,.005,.003],.03,'cut'); fd(((1608,1045),(1638,1006),(1678,980),(1722,970),(1775,982),(1820,1015)),[.003,.005,.006,.005,.003],.03,'cut')
# mat: ho mat an lom, nhan cau, mong mat khac, dom sang noi
IR,IL=(1388,1098),(1706,1045)
for E_,I_,rr in((EYR,IR,24),(EYL,IL,34)):
    press(E_,.017); c=C1.cast(HV,*A(E_).mean(0)); HV.ell(c-FW*.044,(.064,.064,.058),k=.004)
    fd([(I_[0]+rr*cos(t),I_[1]+rr*.95*sin(t)) for t in np.linspace(0,2*pi,11)],.0060,.004,'cut',n=3); press([(I_[0]+rr*.75*cos(t),I_[1]+rr*.75*sin(t)) for t in np.linspace(0,2*pi,12,endpoint=False)],.009,.006); q=C1.cast(HV,I_[0]+4,I_[1]-6); HV.ell(q+FW*.010,(.021,.021,.021),k=.004)
fd(((1322,1122),(1350,1080),(1376,1059),(1402,1051),(1430,1053),(1454,1066),(1471,1084)),[.005,.010,.0115,.010,.006],.007,lift=.0); fd(((1616,1070),(1636,1041),(1660,1019),(1690,1004),(1718,999),(1750,1006),(1785,1022),(1815,1046),(1845,1074)),[.005,.010,.0115,.011,.006],.007,lift=.0)
fd(((1332,1143),(1375,1139),(1415,1127),(1445,1112),(1466,1098)),[.005,.008,.008,.005],.010); fd(((1622,1076),(1660,1084),(1710,1088),(1760,1091),(1810,1088),(1842,1078)),[.005,.008,.008,.005],.010)
# mui, ma
fd(((1512,985),(1545,994),(1578,985)),.006,.02,'cut'); fd(((1655,1140),(1692,1165),(1725,1185)),[.005,.009,.004],.02,'cut'); fd(((1456,1165),(1444,1184),(1424,1206)),[.005,.009,.004],.02,'cut'); fd(((1400,872),(1480,880),(1560,886),(1650,872)),.003,.015,'cut'); HV.ell(XF['nasion']-FW*.040+A([0,0,.075]),(.085,.050,.060),fr_,.07)
# mieng: khe toi duoi ria, moi duoi day, ranh cam
fd(((1470,1238),(1500,1212),(1550,1200),(1600,1200),(1650,1208),(1688,1232)),[.006,.012,.013,.012,.006],.010,'cut')
fd(((1474,1262),(1520,1244),(1570,1236),(1620,1234),(1660,1243),(1686,1246)),[.006,.018,.022,.018,.006],.012,lift=-.006)
fd(((1485,1294),(1550,1296),(1610,1292),(1672,1286)),[.006,.014,.014,.006],.025,'cut')
# ria: song day, hai duoi quap xuong; duoi trai chay doc ma
MU=((1436,1236),(1458,1195),(1490,1168),(1522,1152),(1562,1152),(1602,1150),(1632,1165),(1665,1177),(1696,1196)); fd(MU,[.006,.011,.013,.013,.013,.011],.016,lift=-.007)
fd(((1690,1190),(1718,1222),(1728,1262),(1735,1300),(1762,1335),(1792,1365),(1808,1405)),[.010,.012,.014,.014,.012,.005],.016,lift=-.008)
for j in range(9): t=j/8; x=1478+t*210; y=1160-26*sin(t*pi)+t*18; dx=(t-.45)*46; fd(((x,y),(x+dx*.6,y+16),(x+dx,y+36)),[.003,.0045,.003],.004,'cut' if j%2 else 'add',n=3)
for j in range(6): fd(((1705+j*4,1215+j*24),(1728+j*7,1232+j*24),(1748+j*9,1262+j*23)),[.004,.006,.003],.005,'add' if j%2 else 'cut',n=3)
# chom rau xoan: mat phang truoc cam, cac lon theo anh
q0_,q1_=A([-.200,-.275,5.50]),A([-.185,-.290,5.15]); lt_=nrm(np.cross(FW,[0,0,1])); pn=nrm(np.cross(lt_,q1_-q0_)); pn=pn if pn@FW>0 else -pn
def bp(u,v,b=0): d=C1.ray(u,v); return C1.c+d*(((q0_-C1.c)@pn)/(d@pn))-pn*b
HV.tube([bp(1590,1325,.050),bp(1592,1390,.062),bp(1605,1460,.068),bp(1615,1530,.064),bp(1625,1590,.05)],[.062,.082,.088,.080,.050],.05); HV.tube([bp(1655,1400,.055),bp(1688,1470,.050),bp(1698,1540,.050)],[.045,.048,.040],.04); HV.tube([bp(1515,1400,.045),bp(1515,1470,.045),bp(1545,1530,.05)],[.030,.036,.034],.03)
for pts,r,b in((((1530,1335),(1560,1362),(1605,1382),(1655,1397),(1700,1425),(1724,1460),(1738,1500),(1738,1540),(1728,1575)),[.010,.018,.020,.019,.016,.008],.004),(((1518,1310),(1497,1350),(1485,1400),(1478,1450),(1485,1495),(1515,1535),(1560,1548)),[.010,.015,.017,.015,.010],.012),(((1548,1362),(1530,1400),(1545,1432),(1582,1447),(1602,1470)),[.012,.015,.014,.008],.0),(((1480,1425),(1510,1455),(1560,1466),(1605,1462),(1650,1480),(1700,1505)),[.010,.015,.015,.012,.008],.004),(((1484,1490),(1530,1500),(1580,1492),(1612,1475)),[.010,.014,.012,.006],.006),(((1540,1522),(1590,1524),(1640,1505),(1682,1522),(1702,1560)),[.010,.013,.012,.007],.010),(((1590,1395),(1632,1420),(1672,1450),(1692,1490),(1702,1535)),[.010,.013,.012,.007],.006)):
    HV.tube([bp(a[0],a[1],b+.010) for a in spl([A([*q,0.]) for q in pts],5)],r,.008)
for pts in(((1610,1428),(1650,1442),(1695,1468)),((1500,1432),(1540,1452),(1590,1455)),((1500,1475),(1550,1484),(1600,1478)),((1520,1512),(1580,1508),(1640,1490))): fd(pts,[.005,.009,.005],.008,'cut')
for pts,r in((((1405,1300),(1440,1303),(1482,1300)),.006),(((1472,1310),(1490,1350),(1476,1395)),.008),(((1410,1362),(1435,1350),(1462,1346)),.007),(((1395,1400),(1440,1422),(1405,1455)),.007),(((1620,1338),(1660,1345),(1705,1350),(1755,1352)),.010),(((1640,1318),(1670,1325),(1700,1330)),.007)): fd(pts,r,.014,lift=-.002)
for j in range(34):      # rau ngan lom chom hai ben cam
    u,v=(rs.uniform(1335,1455),rs.uniform(1180,1420)) if j%2 else (rs.uniform(1640,1790),rs.uniform(1300,1375)); fd(((u,v),(u+rs.uniform(-8,8),v+14),(u+rs.uniform(-10,10),v+28)),[.003,.006,.003],.008,n=2)
tick('face')
# mu: chom tron + vanh dung ban rong mep sac + hai tai bo; tam vai day che gay xoe sang trai (tools/fit_cap.py)
CF=json.load(open(EP+'/data/melinh/cap_fit.json')); dp=CF['dome']; OO,II=A(CF['O']),A(CF['I']); fv=nrm([-.28,-.96,0]); lv=A([-fv[1],fv[0],0]); lv=lv if lv[0]>0 else -lv; c0=A([-.077,.03,0])
DR=A([[cos(dp[6]),-sin(dp[6]),0],[sin(dp[6]),cos(dp[6]),0],[0,0,1]]); L_=lambda x,y:(x-c0[0])*lv[0]+(y-c0[1])*lv[1]; F_=lambda x,y:(x-c0[0])*fv[0]+(y-c0[1])*fv[1]
def dome(x,y,z,o=0): q=[(x-dp[0])*DR[i][0]+(y-dp[1])*DR[i][1]+(z-dp[2])*DR[i][2] for i in range(3)]; return (np.sqrt(sum((q[i]/(dp[3+i]+o))**2 for i in range(3)))-1)*.38
def smax(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.maximum(a,b)+h*h*k*.25
KN=N3.poly([(880,310),(874,268),(876,250),(881,235),(890,222),(901,213),(912,207),(920,202),(945,202),(960,212),(967,220),(973,228),(977,238),(980,255),(983,272),(986,310)],136.)
KC=C1.poly([(1200,1500),(1160,1190),(1162,1090),(1175,980),(1205,880),(1250,800),(1310,745),(1390,690),(1480,650),(1570,630),(1690,630),(1800,680),(1890,752),(1903,795),(1945,860),(2032,965),(2045,1100),(2068,1220),(2075,1500)],1221.)
MK=N4.poly([(271,112.5),(262,122),(261,129),(270,131),(279,126),(278,135),(280,143),(284,148),(289,150.5),(294,149),(299,144),(304,135),(304,126),(300,120),(292,113),(284,111.5)],53.)
def lobe(x,y,z): mir=2*np.maximum(L_(x,y),0); return MK(x-lv[0]*mir,y-lv[1]*mir,z)
# --- tam vai: giao cua cac bong nhin tu 4 anh, mat truoc phang
VC=[C1.poly([(1218,1640),(1228,1560),(1242,1480),(1252,1415),(1262,1300),(1300,900),(1900,800),(1960,900),(2020,1080),(2050,1200),(2068,1250),(2100,1280),(2190,1335),(2290,1400),(2390,1480),(2458,1495),(2477,1520),(2468,1570),(2440,1590),(2372,1715),(2350,1770),(2350,3200),(1200,3200)],1221.),
    N3.poly([(880,360),(881,330),(887,292),(890,240),(960,225),(975,240),(979,270),(985,293),(1003,308),(1012,317),(1021,322),(1019,331),(1011,343),(1006,352),(1003,366),(1003,520),(880,520)],136.),
    N1.poly([(505,200),(505,125),(560,121),(570,136),(575,146),(579,151),(590,154),(589,165),(588,176),(588,270),(505,270)],78.),
    N4.poly([(272,116),(264,124),(260,137),(257,150),(253,162),(249,172),(243,181),(248,189),(254,196),(262,260),(312,260),(312,116)],53.)]
# duong vien dau tu 6 anh Mapillary hai ben + sau lung; do lech theo chop mu (px cua khung 900) nen khong dinh sai so vi tri may
class Look(View):
    def __init__(s,v,N=900): e,t=A(v['eye']),A(v['target']); fw=t-e; d=np.linalg.norm(fw); fw=fw/d; rt=nrm(np.cross(fw,[0,0,1])); s.R=A([rt,-np.cross(rt,fw),fw]); s.c=e; s.f=N/2/math.tan(v['fov']/2); s.w=s.h=N; s.ppm=s.f/d
RV=json.load(open(EP+'/data/melinh/statue_ref.json'))['views']; TIP3=tri((N3,937,174),(N1,546,100),(N4,282,94),(S1,280,109),(S2,489,29),(S3,303,110)); print('chop mu',TIP3.round(3)); VM=[]
for k_,t_,P_ in(('285459',(542,32),[(518,98),(490,118),(480,140),(480,180),(476,240),(478,420),(622,420),(622,335),(630,310),(641,288),(632,262),(624,235),(615,190),(607,145),(598,105),(575,85),(535,85)]),
  ('683255',(163,40),[(140,98),(108,125),(100,180),(90,245),(95,420),(250,420),(250,320),(264,290),(245,250),(235,215),(225,170),(218,130),(208,100),(185,88),(150,88)]),
  ('992942',(1660,38),[(1640,90),(1605,115),(1590,145),(1580,190),(1565,235),(1545,270),(1503,315),(1520,345),(1535,420),(1740,420),(1735,290),(1738,150),(1725,125),(1690,95)]),
  ('546494',(2023,42),[(2005,95),(1965,125),(1948,160),(1938,210),(1925,250),(1905,285),(1878,303),(1890,330),(1890,420),(2100,420),(2095,300),(2097,215),(2104,170),(2080,135),(2035,95)]),
  ('433194',(2395,48),[(2375,100),(2335,130),(2318,170),(2310,215),(2290,260),(2270,295),(2247,305),(2255,340),(2255,420),(2470,420),(2465,240),(2480,185),(2455,142),(2412,98)]),
  ('122948',(1318,50),[(1300,95),(1270,112),(1255,150),(1250,200),(1250,245),(1238,275),(1224,300),(1236,330),(1236,420),(1420,420),(1420,150),(1375,118),(1340,95)])):
    v_=Look(RV[k_]); u0=A(v_.px(*TIP3)); VM.append(v_.poly((A(P_,float)-t_)*.598+u0,v_.ppm))
def around(x,y,z,k=.03,tol=.012):
    d=VM[0](x,y,z)-tol
    for g in VM[1:]: d=smax(d,g(x,y,z)-tol,k)
    return d
def cloth(x,y,z):
    x,y,z=np.broadcast_arrays(x,y,z); d=smax(smax(VC[0](x,y,z),VC[1](x,y,z),.02),VC[2](x,y,z),.02); d=smax(d,VC[3](x,y,z)-.01,.05); d=smax(d,around(x,y,z)-.09*np.clip((.22-y)/.15,0,1),.05); la=L_(x,y)
    fr=np.where(la>.0,(-.17+.20*(x-.1)-.05*sin(np.clip((x-.12)/.42,0,1)*pi)*-1)-y,.15-y); d=smax(d,fr*.97,.03); t=np.clip((lobe(x,y,z)-.005)/.03,0,1); return smax(d,np.maximum(dome(x,y,z,-.035)*(1-t)+(dome(x,y,z,.020)-np.maximum(6.02-z,0)*1.6)*t,z-6.33),.02)
def bblur(d,n):
    for ax in range(3): c=np.cumsum(np.pad(d,[(n+1,n) if i==ax else (0,0) for i in range(3)],'edge'),ax,dtype=np.float64); a=[slice(None)]*3; b=[slice(None)]*3; a[ax]=slice(2*n+1,None); b[ax]=slice(0,-2*n-1); d=((c[tuple(a)]-c[tuple(b)])/(2*n+1)).astype(F4)
    return d
CV=Vol(HV.lo,HV.lo+HV.n*hh*.999,hh); CV.d[:]=.3; CV.add(cloth,(-.75,-.35,5.0),(1.0,.85,6.35),1e-6); sl,q=HV.box((-.75,-.35,5.0),(1.0,.85,6.35)); c=np.clip(CV.d[sl],-.12,.12); nb=max(1,int(round(.020/hh))); c=bblur(bblur(c,nb),nb); a=HV.d[sl]; h_=np.maximum(.02-np.abs(a-c),0)/.02; HV.d[sl]=np.minimum(a,c)-h_*h_*.005; del CV,c,a,h_
rs3=[]
for k_,t_,p_ in(('992942',(1660,38),(1503,315)),('546494',(2023,42),(1878,303)),('433194',(2395,48),(2247,305))): v_=Look(RV[k_]); rs3.append((v_.c,v_.ray(*((A(p_,float)-t_)*.598+A(v_.px(*TIP3))))))
rs3.append((N4.c,N4.ray(243,181))); rs3.append((S2.c,S2.ray(568,174))); M_=sum(np.eye(3)-np.outer(d,d) for c,d in rs3); TL=A([.575,.53,5.36]); _tl=np.linalg.solve(M_,sum((np.eye(3)-np.outer(d,d))@c for c,d in rs3)); print('duoi vai',TL,[float(np.linalg.norm(np.cross(TL-c,d))) for c,d in rs3])
print('duoi vai tren anh c1,n3,n1',[A(V_.px(*TL)).round(0).tolist() for V_ in(C1,N3,N1)]); TE=TL+A([-.015,-.02,.0])
HV.tube([TL+A([-.13,-.10,.30]),TL+A([-.07,-.05,.12]),TE],[.03,.026,.010],.10,n=6); LB=TL+A([-.11,-.09,-.25]); print('mep duoi vai',LB.round(2))
for t in np.linspace(0,1,32): q=TL*(1-t)+LB*t; HV.cap(q,A([.26,.26,q[2]+.03]),.016,.040,.02)
FT,GT=A(CF['T']['F']),A(CF['T']['G']); HV.tube([FT+A([-.20,.07,.16]),FT+A([-.08,.03,.06]),FT],[.03,.026,.008],.05,n=6); HV.tube([FT,FT*.5+GT*.5+A([-.015,.01,0]),GT],[.008,.018,.026],.045,n=6); HV.tube([FT,FT*.5+TL*.5+A([-.03,0,.0]),TL],[.008,.018,.010],.06,n=6)
UT=A([.22,.34,5.86]); LT=A([.30,.34,5.20])       # than vai dac noi 3 goc
for t in np.linspace(0,1,9): HV.cap(FT*(1-t)+GT*t+A([-.03,.03,0]),TL,.034,.014,.03); HV.cap(UT*(1-t)+(FT+A([-.03,.03,0]))*t,TL,.040,.014,.03); HV.cap(LT*(1-t)+GT*t,TL,.040,.014,.03)
HV.tube([A([-.10,.09,5.05]),A([-.11,.09,5.55])],[.27,.25],.05)      # co
# --- chom + hai tai
_f=np.polyfit(OO[:,2],F_(OO[:,0],OO[:,1]),2); pl2=np.stack([L_(II[:,0],II[:,1]),II[:,2]],1); pl2=np.vstack([pl2,[[pl2[-1,0],5.0],[pl2[0,0],5.0]]])
def cap_(x,y,z):
    x,y,z=np.broadcast_arrays(x,y,z); la=L_(x,y); mir=2*np.maximum(la,0); m_=MK(x-lv[0]*mir,y-lv[1]*mir,z); d=smax(dome(x,y,z),m_,.05); d=smax(smax(d,KN(x,y,z),.04),KC(x,y,z),.04); d=smax(d,around(x,y,z),.03); f=F_(x,y); fo=np.polyval(_f,np.clip(z,5.78,6.27)); d=smax(d,f-fo,.015)
    g=np.full(x.shape,1e9); ins=np.zeros(x.shape,bool)
    for a,b in zip(pl2,np.roll(pl2,-1,0)):
        e=b-a; t=np.clip(((la-a[0])*e[0]+(z-a[1])*e[1])/(e@e),0,1); g=np.minimum(g,(la-a[0]-t*e[0])**2+(z-a[1]-t*e[1])**2); ins^=((a[1]>z)!=(b[1]>z))&(la<(b[0]-a[0])*(z-a[1])/((b[1]-a[1]) or 1e-9)+a[0])
    op=np.maximum(np.where(ins,-1,1)*np.sqrt(g),fo-.14-f); return np.maximum(d,-op)
HV.add(cap_,(-.75,-.6,5.6),(.8,.85,6.75),.025)
# --- vanh: mat bang tu mep trong I ra mep ngoai O, day, mep sac
os_,is_=[A(spl(list(q),8)) for q in(OO,II)]
for i in range(len(os_)):
    if i%2==0: HV.cap(is_[i],os_[i],.017,.017,.012); HV.cap(os_[i],os_[i]-fv*.13-(os_[i]-A([-.1,.05,5.95]))*.05,.017,.017,.012)
HV.tube(list(os_),.019,.006); HV.tube(list(is_+fv*.004),.012,.006)
# --- dai vien trong co soi, lui sau vanh
fc=A([-.17,-.12,5.80]); HV.tube([q+(fc-q)*.02-fv*.085 for q in is_],.055,.02); HV.tube([q+(fc-q)*.12-fv*.045 for q in is_],.042,.02); HV.tube([q+(fc-q)*.07-fv*.040 for q in is_],.036,.02); HV.tube([q+(fc-q)*.24-fv*.055 for q in is_],.040,.03); HV.tube([q+(fc-q)*.05-fv*.002 for q in is_],.006,.006,'cut')
for a_,b_ in((((1250,1250),(1242,1100),(1260,960),(1292,888),(1345,846)),((1296,1250),(1298,1100),(1306,980),(1326,915),(1385,862))),(((1735,790),(1800,812),(1862,875),(1912,955),(1952,1050),(1968,1130)),((1745,832),(1795,868),(1836,935),(1868,1005),(1895,1080),(1908,1140)))):
    a_,b_=[spl([A([*q,0.]) for q in w],7) for w in(a_,b_)]
    for q,w in zip(a_,b_): fd((q[:2],(q[:2]+w[:2])/2+[0,-3],w[:2]),[.004,.0055,.004],.004,'cut',n=3)
# --- hoa van tran (toa do anh c1)
arc=lambda cx,cy,rx,ry,a,b,n=13:[(cx+rx*cos(t),cy+ry*sin(t)) for t in np.linspace(a,b,n)]
def fdc(pts,r,op='add'): h=on(pts,3,.003); len(h)>1 and HV.tube(h,r,.006,op)
press([(1410,772),(1440,762),(1470,772),(1458,790),(1440,804),(1416,798)],.022); press([(1606,728),(1640,722),(1672,742),(1668,764),(1640,774),(1606,756)],.022)
fdc(arc(1537,749,36,33,0,2*pi),.013); fdc(arc(1531,738,19,18,0,2*pi),.010); press(arc(1531,738,9,9,0,2*pi)[:-1],.014,.006)
fdc([(1478,766),(1456,749),(1426,753),(1405,775),(1401,796),(1413,815),(1440,822),(1470,812),(1488,796),(1476,783),(1462,791)],.013); fdc([(1600,724),(1625,708),(1656,712),(1680,735),(1687,760),(1674,781),(1645,794),(1616,789),(1606,773),(1621,763)],.013)
fdc([(1453,733),(1473,704),(1510,690),(1560,690),(1600,703)],.010); fdc([(1462,738),(1482,714),(1515,702),(1560,701),(1592,712)],.008,'cut')
fdc([(1435,845),(1470,832),(1520,818),(1562,809),(1590,821),(1622,812),(1680,816),(1740,829),(1772,846)],.013); fdc([(1440,834),(1480,820),(1530,806),(1590,808),(1650,803),(1720,814)],.008,'cut')
# --- vong xoan, nep o tai mu
for V_,pts,r,o_ in((N4,[(281,133),(281,141),(286,146),(291,146),(293,142),(290,139),(286,140)],.020,'add'),(N4,[(288,123),(294,128),(301,132)],.012,'cut'),(N4,[(289,127),(294,135),(298,141)],.012,'cut'),(N4,[(285,130),(287,136),(289,142)],.012,'cut')): V_.draw(HV,pts,r,.012,o_,lift=.002 if o_=='add' else .0)
N4.draw(HV,[(278,128),(278.5,136),(280,143.5),(284,149),(289,152),(293,151)],.020,.012,'cut',lift=.004); N4.draw(HV,[(280.5,129),(281,136),(282.5,142),(285.5,146.5),(289,148.5),(294,147)],.016,.012,lift=.0)

def mirL(pts,r,k,op='add'):          # lap lai net tai phai sang tai trai qua mat doi xung cua mu
    o_=[]
    for a in spl([A([*q,0.]) for q in pts],5):
        h=N4.cast(HV,a[0],a[1])
        if h is None or L_(h[0],h[1])>-.1: continue
        m_=h-lv*2*L_(h[0],h[1]); t=np.arange(.30,-.30,-.004); P_=m_+lv*t[:,None]; ix=((P_-HV.lo)/HV.h).round().astype(int); ok=((ix>=0)&(ix<HV.n)).all(1); v=np.full(len(t),1.); v[ok]=HV.d[ix[ok,0],ix[ok,1],ix[ok,2]]; k_=np.argmax(v<0)
        if v[k_]<0: o_.append(P_[k_])
    if len(o_)>4: o_=[A(o_[max(0,i-2):i+3]).mean(0) for i in range(len(o_))]; HV.tube(o_,r,k,op)
# --- bui toc: chop lech phai, khoi khan nhon sang trai, that o goc
tp,bl=TIP3-[0,0,.01],A([.147,.054,6.68]); HV.tube([A([-.01,.08,6.36]),A([.0,.07,6.55])],[.135,.115],.02)
BP=[N3.poly([(915,200),(917,193),(921,184),(926,176),(937,174),(948,176),(955,181),(961,188),(957,194),(950,200),(956,203),(958,216),(914,216)],136.),N1.poly([(529,114),(531,107),(535,103),(540,101),(546,100),(550.5,103),(549.5,109),(547,113),(549,120),(530,120)],78.),C1.poly([(1495,660),(1500,610),(1540,590),(1600,565),(1700,553),(1780,580),(1850,620),(1880,655),(1862,682),(1892,740),(1897,800),(1600,800)],1221.),N4.poly([(274,108),(279,102.5),(285,102.5),(290.5,109),(289,115),(275,115)],53.)]
def bun(x,y,z):
    x,y,z=np.broadcast_arrays(x,y,z); e=(np.sqrt(((x-.035)/.235)**2+((y-.075)/.135)**2+((z-6.60)/.20)**2)-1)*.15; d=smax(BP[0](x,y,z)-.010,e,.03)
    return smax(d,6.42-z,.02)
HV.add(bun,(-.45,-.35,6.3),(.45,.5,6.85),.012); HV.tube([tp-[-.012,-.0,.21],tp-[-.004,0,.12],tp-[0,0,.02]],[.072,.064,.020],.015)
for pts in(((917,194),(928,190),(942,192),(956,193)),((920,187),(932,181),(946,184),(958,189)),((916,199),(930,201),(948,200)),((925,186),(936,190),(950,186)),((916,206),(932,208),(952,207))): N3.draw(HV,pts,.011,.012,'cut',lift=.002)
kc=lambda pts,r,b,o_='add',k=.006: HV.tube([kp(a[0],a[1],b) for a in spl([A([*q,0.]) for q in pts],5)],r,k,o_)
print('nut khan z',kn_); HV.ell(kn_+kf*.005,(.115,.05,.055),k=.02)
for pts,r,b in((((1488,1590),(1498,1565),(1528,1548),(1556,1546),(1572,1560),(1562,1580),(1540,1584)),[.008,.015,.017,.015,.013,.012,.008],.050),(((1572,1562),(1600,1547),(1630,1558),(1642,1590)),[.010,.015,.015,.010],.052),(((1648,1552),(1690,1557),(1712,1582)),[.010,.016,.010],.044),(((1484,1592),(1540,1586),(1600,1592),(1660,1602),(1706,1592)),[.010,.016,.017,.016,.010],.054),(((1498,1604),(1530,1632),(1590,1652),(1650,1640),(1695,1612)),[.010,.017,.019,.017,.010],.046)): kc(pts,r,b)
for u,v in((1548,1566),(1606,1574)): HV.ell(kp(u,v,.066),(.014,.022,.012),k=.006,op='cut')
carve(HV,5.0,.006,.03,lambda x,y,z:np.clip((F_(x,y)-.06)/.10,0,1)*.6*(z<6.45))
# dai vai ben tai trai + vong xoan (anh s2)
slab(HV,S2,[(483,127),(497,130),(509,150),(507,170),(506,190),(502,190),(494,168),(487,148)],.040)
for pts,r in((((504,118),(506,140),(514,158),(527,170)),.028),(((514,98),(517,128),(525,152),(536,170)),.024),(((523,90),(529,122),(538,150),(544,182)),.024),(((486,152),(493,170),(500,190)),.018)): S2.draw(HV,pts,[r*.4,r,r,r*.4],.012,'cut',lift=.004)
c=S2.cast(HV,491,113); rs_=S2.ray(491,113); HV.ell(c+rs_*.030,(.112,.040,.112),A([nrm(np.cross([0,0,1],rs_)),rs_,[0,0,1]]),.012); spiral(HV,c,S2,.096,.030,1.75,.017,.012)
for pts,r in((((968,285),(978,310),(990,335),(1000,355)),.022),(((960,290),(968,315),(982,342)),.018)): N3.draw(HV,pts,[r*.5,r,r,r*.5],.008,'cut',lift=.002)

# --- ranh vai chay tu duoi tai mu xuong (anh c1)
for pts,r in((((1945,1185),(1980,1240),(2035,1340),(2085,1440),(2155,1530)),.012),(((1945,1260),(1990,1335),(2030,1430),(2105,1535),(2200,1615)),.013),(((1938,1390),(1975,1470),(2040,1560),(2120,1650)),.012),(((1935,1490),(1970,1560),(2045,1640)),.010),(((2005,1210),(2075,1330),(2150,1450),(2225,1570)),.010)): fd(pts,[.004,r,r,.004],.014,'cut',n=7)
for pts in(((1965,1230),(2015,1330),(2060,1430),(2130,1530)),((1950,1330),(2005,1440),(2075,1550),(2160,1640)),((2060,1270),(2150,1420),(2250,1580),(2310,1700))): fd(pts,[.004,.010,.010,.004],.016,n=7)
EC=C1.poly([(1215,1640),(1228,1560),(1242,1480),(1252,1415),(1205,1380),(1175,1290),(1160,1190),(1162,1090),(1175,980),(1205,880),(1250,800),(1310,745),(1390,690),(1480,650),(1570,630),(4000,630),(4000,4000),(1200,4000)],1221.); EN=N3.poly([(880,360),(881,330),(886,293),(878,285),(874,268),(876,250),(881,235),(890,222),(901,213),(915,207),(2000,207),(2000,2000),(880,2000)],136.)
sl,q=HV.box((-.75,-.78,5.2),(-.18,.85,6.4))
for c in range(0,q[0].size,24): X_=q[0][c:c+24]; sc=(slice(sl[0].start+c,sl[0].start+c+X_.size),sl[1],sl[2]); HV.d[sc]=smax(HV.d[sc],np.maximum(EC(X_,q[1],q[2]),EN(X_,q[1],q[2]))-.006,.012).astype(F4)
slab(HV,N4,[(281,127),(275,130.5),(269,133),(261,131),(262,108),(292,108),(292,127)],.030,.3,(110,127))
slab(HV,N4,[(268,118),(261,140),(255,162),(244,181),(250,190),(258,176),(266,158),(270,137),(272,125)],.034,.16,(120,138))
for pts,r in((((280,152),(279,163),(275,175)),.040),(((291,154),(291.5,165),(288,176)),.026),(((271,137),(268.5,150),(265.5,161),(260,169)),.028)): N4.draw(HV,pts,[r*.5,r,r,r*.5],.02,'cut',lift=.0)
slab(HV,N4,[(285,150),(288,151),(288,163),(284.5,172),(281,179.5),(277.5,179),(280.5,170),(283.5,162)],.040)
slab(HV,N4,[(280,125),(279,136),(281,144),(285,149.5),(290,151),(296,148),(302,140),(304,130),(303,122),(296,116),(287,116)],.028,.30,(114,126))
for pts,r in((((282.5,130),(282,137),(284.5,144),(289,146.8),(295,143.5),(300,136.5)),.013),(((291,123),(296,127.5),(301,131)),.016),(((288,124),(293,132),(297.5,138)),.016),(((285,127),(288,134),(290,141)),.016)): N4.draw(HV,pts,[r*.5,r,r,r*.6],.008,'cut',lift=.0)
c=N4.cast(HV,287,142); print('xoan sau tai',c); spiral(HV,c,N4,.070,.024,1.5,.015,.008)
sl,q=HV.box((-.75,-.78,5.2),(-.18,.85,6.4))
for c in range(0,q[0].size,24): X_=q[0][c:c+24]; sc=(slice(sl[0].start+c,sl[0].start+c+X_.size),sl[1],sl[2]); HV.d[sc]=smax(HV.d[sc],np.maximum(EC(X_,q[1],q[2]),EN(X_,q[1],q[2]))-.006,.012).astype(F4)
m1=noise3(HV.n,(.075/hh,)*3,11); m2=noise3(HV.n,(.025/hh,)*3,12); m3=noise3(HV.n,(.030/hh,.030/hh,.012/hh),13); m4=noise3(HV.n,(.05/hh,)*3,14); nn=.0040*np.abs(m1)+.0022*m2+.0028*np.abs(m3)*np.clip(m4*1.5+.4,0,1)
for a_,b_ in(('einL','eoutL'),('einR','eoutR')):      # chua vung mat, khong lam nham
    c=(XF[a_]+XF[b_])/2; sl,q=HV.box(c-.16,c+.16); nn[sl]*=np.clip((np.sqrt(sum((q[i]-c[i])**2 for i in range(3)))-.09)/.05,0,1)
relief(HV,'c1',C1,.0075,cmin=.38,skip=lambda u,v:(1+.9*np.clip(1-np.hypot((u-1600)/230,(v-1430)/190)**4,0,1))*(1-.75*np.clip(1-((v-960)/75)**4,0,1)*(np.abs(u-1580)<300))); relief(HV,'s2',S2,.005,(.20,-.1,5.1),cmin=.4); relief(HV,'n4',N4,.007,(-.75,-.05,5.1),cmin=.35); HV.d+=nn*.55; tick('head')
# ================= ra luoi + do loi (canh mon mau dong)
def blur(d,n):
    for ax in range(3): c=np.cumsum(np.pad(d,[(n+1,n) if i==ax else (0,0) for i in range(3)],'edge'),ax,dtype=np.float64); a=[slice(None)]*3; b=[slice(None)]*3; a[ax]=slice(2*n+1,None); b[ax]=slice(0,-2*n-1); d=((c[tuple(a)]-c[tuple(b)])/(2*n+1)).astype(F4)
    return d
def mesh(V,name,ad):
    g=openvdb.FloatGrid(4*V.h); g.copyFromArray(np.clip(V.d,-4*V.h,4*V.h)); g.gridClass=openvdb.GridClass.LEVEL_SET; g.transform=openvdb.createLinearTransform(V.h); p,t,q=g.convertToPolygons(0,ad); p=p.astype(np.float64); cv=blur(np.clip(V.d,-.12,.12),max(2,int(.020/V.h))); ix=np.clip((p/V.h).round().astype(int),0,V.n-1); e=cv[ix[:,0],ix[:,1],ix[:,2]]
    me=bpy.data.meshes.new(name); me.from_pydata((p+V.lo).tolist(),[],[x[::-1] for x in t.tolist()]+[x[::-1] for x in q.tolist()]); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); a=me.attributes.new('loi','FLOAT','POINT'); a.data.foreach_set('value',(np.clip(e/.013,-1,1)).astype(F4)); o=bpy.data.objects.new(name,me); print(name,len(me.polygons)); return o
for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
O=mesh(B,'tuong',float(core.argv('ad','.25'))); O2=mesh(HV,'dau',float(core.argv('ad','.25'))); O3=mesh(KV,'khan',float(core.argv('ad','.25'))); s=bpy.context.scene; [s.collection.objects.link(o) for o in(O,O2,O3)]; O.select_set(True); O2.select_set(True); O3.select_set(True); bpy.context.view_layer.objects.active=O; bpy.ops.object.join(); tick('mesh')
m=bpy.data.materials.new('bronze_ml'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; bs=next(n for n in N if n.type=='BSDF_PRINCIPLED'); at=N.new('ShaderNodeAttribute'); at.attribute_name='loi'; tc=N.new('ShaderNodeTexCoord')
def nz_(sc,det=6): n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=det; L.new(tc.outputs['Object'],n.inputs['Vector']); return n
na,nb_=nz_(1.6),nz_(9); ad_=N.new('ShaderNodeMath'); ad_.operation='MULTIPLY_ADD'; L.new(at.outputs['Fac'],ad_.inputs[0]); ad_.inputs[1].default_value=.62; mx=N.new('ShaderNodeMath'); mx.operation='MULTIPLY_ADD'; L.new(na.outputs['Fac'],mx.inputs[0]); mx.inputs[1].default_value=.22; nbm=N.new('ShaderNodeMath'); nbm.operation='MULTIPLY_ADD'; nbm.inputs[1].default_value=.45; nbm.inputs[2].default_value=.46; L.new(nb_.outputs['Fac'],nbm.inputs[0]); L.new(nbm.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],ad_.inputs[2])
cr=N.new('ShaderNodeValToRGB'); L.new(ad_.outputs[0],cr.inputs[0]); cr.color_ramp.elements[0].position=.55; cr.color_ramp.elements[0].color=(.040,.036,.029,1); cr.color_ramp.elements[1].position=1.45/1.0 if 0 else 1.0; cr.color_ramp.elements[1].color=(.125,.105,.070,1); el=cr.color_ramp.elements.new(.80); el.color=(.075,.065,.047,1)
hot=N.new('ShaderNodeMapRange'); L.new(ad_.outputs[0],hot.inputs[0]); hot.inputs[1].default_value=.86; hot.inputs[2].default_value=1.38; mi=N.new('ShaderNodeMix'); mi.data_type='RGBA'; L.new(hot.outputs[0],mi.inputs[0]); L.new(cr.outputs[0],mi.inputs[6]); mi.inputs[7].default_value=(.30,.180,.060,1); L.new(mi.outputs[2],bs.inputs['Base Color'])
bs.inputs['Metallic'].default_value=.35; bs.inputs['Roughness'].default_value=.66; bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.85; bp.inputs['Distance'].default_value=.02; nf=nz_(22,8); L.new(nf.outputs['Fac'],bp.inputs['Height']); L.new(bp.outputs[0],bs.inputs['Normal'])
O.data.materials.clear(); O.data.materials.append(m)
if core.argv('views','all')!='face': bpy.data.libraries.write(EP+'/models/statue.blend',{O},fake_user=True); tick('saved')      # xem nhanh mặt thì thân tượng thô, không được đè lên mô hình chính
# ================= anh doi chieu
ref=json.load(open(EP+'/data/melinh/statue_ref.json')); import bpy_extras
core.hdri(s,'kloofendal_48d_partly_cloudy_puresky',1.0); core.quality(s,900,900,16); core.sun((48,0,-25),2.6); s.view_settings.look='AgX - Medium High Contrast'; s.render.film_transparent=True; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'
def shoot(eye,tgt,fov,fn,res=900):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); s.collection.objects.link(o); o.location=eye; o.rotation_euler=(Vector(tgt)-Vector(eye)).to_track_quat('-Z','Y').to_euler(); c.angle=fov; c.clip_end=500; s.camera=o; s.render.resolution_x=s.render.resolution_y=res; s.render.filepath=fn; bpy.ops.render.render(write_still=True)
if core.argv('views','all')=='face': ref['views']={}; ref['user']={}
for k,v in {**ref['views'],**ref['user']}.items(): shoot(v['eye'],v['target'],v['fov'],f'{EP}/render/stills/sv_{k}.png')
for o_ in bpy.data.objects:
    if o_.type=='LIGHT' and o_.data.type=='SUN': o_.rotation_euler=(Vector((.75,.75,-.12))).to_track_quat('-Z','Y').to_euler(); o_.data.energy=3.2
for nme,V_,cx_,cy_,sz in(('zc1',C1,1590,1200,1150),('zn1',N1,540,150,100),('zn4',N4,275,150,130),('zhead',N3,935,270,260),('zmid',N3,960,520,420)):      # phong to dung goc may anh bao Phu Nu
    d=V_.ray(cx_,cy_); shoot(V_.c.tolist(),(V_.c+d*30).tolist(),2*math.atan(sz/2/V_.f),f'{EP}/render/stills/sv_{nme}.png')
f=A([-sin(math.radians(HY)),-cos(math.radians(HY)),0]); r_=A([f[1],-f[0],0]); hc_=A([0,-.05,5.9])
for nme,d in(('head_front',f*6+[0,0,-1.2]),('head_34',nrm(f*.95-r_*.32)*6+[0,0,-3.4])): shoot((hc_+d).tolist(),hc_.tolist(),.32,f'{EP}/render/stills/sv_{nme}.png')
tick('DONE')
