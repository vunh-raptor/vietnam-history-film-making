"""Ham dung chung: ban do log-polar quanh goc. ngang = phuong vi (0 = bac, theo chieu kim dong ho), doc = log khoang cach 20 m -> 10.000 km."""
import numpy as np,cv2,os,math,json
H=os.path.dirname(os.path.abspath(__file__)); PL=json.load(open(H+'/place.json')); LA,LO=PL['lat'],PL['lon']; R=6371000.; D0,D1=20.,1e7; NW,NH=8192,16384; PX=2*math.pi/NW; RES0=156543.034
def dist(j,n=NH): return D0*(D1/D0)**((np.asarray(j)+.5)/n)
def row(d,n=NH): return np.log(np.asarray(d)/D0)/math.log(D1/D0)*n-.5
def az(i,n=NW): return 2*math.pi*(np.asarray(i)+.5)/n
def ll(d,a):      # khoang cach mat dat (m), phuong vi (rad) -> vi do, kinh do (do)
    de=d/R; p=math.radians(LA); sl=np.sin(p)*np.cos(de)+np.cos(p)*np.sin(de)*np.cos(a); return np.degrees(np.arcsin(np.clip(sl,-1,1))),(LO+np.degrees(np.arctan2(np.sin(a)*np.sin(de)*np.cos(p),np.cos(de)-np.sin(p)*sl))+180)%360-180
def enu(lat,lon):      # vi/kinh do -> x dong, y bac (m, phang theo khoang cach that)
    p1,p2=math.radians(LA),np.radians(lat); dl=np.radians(np.asarray(lon)-LO); c=np.sin(p1)*np.sin(p2)+np.cos(p1)*np.cos(p2)*np.cos(dl); q=2*np.arcsin(np.sqrt(np.clip(np.sin((p2-p1)/2)**2+np.cos(p1)*np.cos(p2)*np.sin(dl/2)**2,0,1))); a=np.arctan2(np.sin(dl)*np.cos(p2),np.cos(p1)*np.sin(p2)-np.sin(p1)*np.cos(p2)*np.cos(dl)); return R*q*np.sin(a),R*q*np.cos(a)
def merc(lat,lon,z): n=2**z*256; lat=np.clip(lat,-85.05,85.05); return (lon+180)/360*n-.5,(1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n-.5
class Tiles:
    def __init__(s,name,dem=False): s.n=name; s.d=f'{H}/tiles/{name}'; s.dem=dem; s.zs=sorted(int(z) for z in os.listdir(s.d)); s.c={}
    def rd(s,z,x,y):
        for e in('jpg','png'):
            p=f'{s.d}/{z}/{x}_{y}.{e}'
            if os.path.exists(p) and os.path.getsize(p):
                a=cv2.imread(p)
                if a is None: return None
                return (a[...,2].astype('f4')*256+a[...,1]+a[...,0]/256.-32768) if s.dem else a
    def at(s,lat,lon,z):
        """lay mau 2 chieu; manh thieu thi lui ve bac phong nho hon."""
        z=min(max(z,s.zs[0]),s.zs[-1]); X,Y=merc(lat,lon,z); n=2**z; x0,x1=int(np.floor(X.min()/256)),int(np.floor((X.max()+1)/256)); y0,y1=max(0,int(np.floor(Y.min()/256))),min(n-1,int(np.floor((Y.max()+1)/256)))
        if (x1-x0+1)*(y1-y0+1)>1200: x0,x1,y0,y1=0,n-1,0,n-1
        k=(z,x0,x1,y0,y1)
        if k not in s.c:
            s.c.clear(); M=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256)+(() if s.dem else(3,)),'f4' if s.dem else 'u1'); miss=0
            for y in range(y0,y1+1):
                for x in range(x0,x1+1):
                    t=s.rd(z,x%n,y); zz=z
                    while t is None and zz>s.zs[0]:
                        zz-=1; f=2**(z-zz); q=s.rd(zz,(x%n)//f,y//f)
                        if q is not None: w=256//f if f<=256 else 1; ox,oy=((x%n)%f)*w,(y%f)*w; t=cv2.resize(q[oy:oy+w,ox:ox+w],(256,256),interpolation=cv2.INTER_LINEAR); miss+=1
                    if t is not None: M[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=t
            s.c[k]=M
        M=s.c[k]; return cv2.remap(M,(X-x0*256).astype('f4'),(Y-y0*256).astype('f4'),cv2.INTER_LINEAR if s.dem else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    def lp(s,j0,j1,bias=0.,nw=NW,nh=NH):      # cac hang j0..j1 cua ban do log-polar, tu chon bac phong
        d=dist(np.arange(j0,j1),nh); a=az(np.arange(nw),nw); A,DD=np.meshgrid(a,d); lat,lon=ll(DD,A); z=int(round(math.log2(RES0*math.cos(math.radians(LA))/(2*math.pi/nw*d.mean()))+bias)); return s.at(lat,lon,z)
def sst(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
