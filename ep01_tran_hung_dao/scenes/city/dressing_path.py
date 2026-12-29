"""Duong bay cua CHIM LAC (mo dau tap 1): toan thuan, khong can Blender -> chay rieng de ve ban do: python dressing_path.py
Truc x,y met (dong, bac), goc = cong truong Me Linh. Nhip: LUOT -> TREO tren dinh tru cau -> LAO doc dan cap -> CHAM sat mat cau ->
VUT qua day nha kinh -> DUNG soi bong -> ROI xuong pho -> CHAM sat vach qua duong -> VUT -> VONG quanh tuong -> VOT len troi."""
import sys,os,site; sys.path.append(os.environ.get("SITEPKG",site.getusersitepackages()))
import numpy as np, math
from scipy.interpolate import PchipInterpolator as PC_, CubicSpline as CS_
FPS=24
# ---- cau Ba Son: d = quang duong doc tim cau (city_blocks.py CL), thap o d=731, ve phia Quan 1 thi d giam
_BRIDGE_LINE=np.array([(-191,898),(-175.5,881.5),(94.5,629),(111.5,615),(128,601.5),(145,589.5),(165,577),(185.5,564.5),(206,552.5),(501,390.5),(648,309),(668,298)],float); _ALONG=np.r_[0,np.cumsum(np.linalg.norm(np.diff(_BRIDGE_LINE,axis=0),axis=1))]
_DECK_PROFILE=np.array([(0,.25),(24,.8),(70,3.6),(115,6.0),(180,6.9),(395,7.6),(450,8.6),(528,11.2),(620,12.9),(735,13.3),(800,12.2),(866,9.6),(930,5.8),(1000,1.6),(1055,.15)])
deck_height=lambda d: float(np.interp(d,_DECK_PROFILE[:,0],_DECK_PROFILE[:,1]))
def on_bridge(x,side,z,above_deck=0):      # x = met tinh tu thap ve phia Quan 1; ngang >0 = ben phai khi bay ve Quan 1; so=1: z la cao tren mat cau
    d=731-x; p=np.array([np.interp(d,_ALONG,_BRIDGE_LINE[:,k]) for k in(0,1)]); q=np.array([np.interp(d-2,_ALONG,_BRIDGE_LINE[:,k]) for k in(0,1)]); t=q-np.array([np.interp(d+2,_ALONG,_BRIDGE_LINE[:,k]) for k in(0,1)]); t/=np.linalg.norm(t); n=np.array([t[1],-t[0]]); return (*(p+n*side),z+(deck_height(d) if above_deck else 0))
# ---- mat kinh: The Riverbank (cong, kinh xanh la) va Riverfront Financial Centre (phang, kinh xanh dam)
RIVERBANK_GLASS=np.array([(98.08,519.79),(96.1,510.34),(94.45,505.14),(93.11,500.92),(90.58,494.2),(87.,485.11),(84.66,479.8),(82.25,474.34),(76.04,462.79)])
RIVERFRONT_A,RIVERFRONT_B=np.array([64.05,401.24]),np.array([74.03,440.22]); RIVERFRONT_ALONG=(RIVERFRONT_B-RIVERFRONT_A)/np.linalg.norm(RIVERFRONT_B-RIVERFRONT_A); RIVERFRONT_OUT=np.array([RIVERFRONT_ALONG[1],-RIVERFRONT_ALONG[0]])      # RFN: phap tuyen huong ra song
def by_riverbank(k,out,z): d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(RIVERBANK_GLASS,axis=0),axis=1))]; f=lambda s:np.array([np.interp(s,d,RIVERBANK_GLASS[:,j]) for j in(0,1)]); s=k*d[-1]; t=f(min(d[-1],s+4))-f(max(0,s-4)); t/=np.linalg.norm(t); return (*(f(s)+np.array([-t[1],t[0]])*out),z)
def by_riverfront(u,out,z): return (*(RIVERFRONT_A+RIVERFRONT_ALONG*u+RIVERFRONT_OUT*out),z)
MIRROR_PANE=dict(u=20.1,z=26.55)      # tam o kinh sach (giua hai nep dung, giua tang) noi chim dung soi
# ---- tuong: tam + phuong vi
STATUE=np.array([-18.8,-17.])      # ghi de bang vi tri that khi chay trong Blender
def around_statue(az,r,z): a=math.radians(az); return (STATUE[0]+r*math.sin(a),STATUE[1]+r*math.cos(a),z)
def build_path(C0_=None):
    global STATUE
    if C0_ is not None: STATUE=np.array(C0_,float)
    # (giay hoac None, diem)
    K=[(0,on_bridge(-104,-34,133)),(None,on_bridge(-84,-25,130.5)),(None,on_bridge(-62,-13,127)),(None,on_bridge(-44,-4,123.8)),(5.0,on_bridge(-31,-.6,121.6)),(5.75,on_bridge(-24,0,120.6)),(None,on_bridge(-13,.2,117.4)),(None,on_bridge(3,.4,107)),(None,on_bridge(22,.6,90)),(None,on_bridge(46,.9,68)),(None,on_bridge(74,1.5,45)),(8.05,on_bridge(104,2.8,27)),(None,on_bridge(128,4.1,18.2)),(None,on_bridge(147,5.0,2.6,1)),(9.0,on_bridge(162,5.2,.95,1)),(9.7,on_bridge(171.5,5.2,.50,1)),(11.9,on_bridge(175.2,5.2,.40,1)),(None,on_bridge(180,5.2,.45,1)),(None,on_bridge(186,5.1,.75,1)),(12.95,on_bridge(197,4.6,2.0,1)),(None,on_bridge(208,2.4,4.6,1)),(None,on_bridge(222,-3,8.4,1)),(None,on_bridge(238,-13,12.6,1)),(14.55,(141,542,26.6)),
       (None,(119,528,28.4)),(None,by_riverbank(.12,7.2,28.6)),(15.75,by_riverbank(.38,5.6,28.0)),(None,by_riverbank(.68,4.9,27.3)),(16.75,by_riverbank(.97,5.6,26.9)),(None,by_riverfront(37,5.6,26.8)),(17.9,by_riverfront(29,6.0,26.7)),(19.2,by_riverfront(22.4,5.3,26.6)),(21.4,by_riverfront(MIRROR_PANE['u']+.2,4.2,26.55)),(23.1,by_riverfront(MIRROR_PANE['u']-.35,2.95,26.6)),(23.75,by_riverfront(16.6,4.2,27.2)),(None,by_riverfront(9,7.0,25.4)),(None,by_riverfront(-3,9.6,18.4)),(25.0,(77.5,379,10.2)),(None,(74.8,357,4.4)),(None,(71.0,336,1.7)),(26.0,(65.6,310,.95)),(None,(59.0,284,.7)),(26.95,(51.0,254,.62)),(None,(41.3,217,.55)),(27.75,(35.6,196,.50)),(28.45,(32.2,183,.46)),(30.2,(30.6,177.4,.42)),(None,(28.6,170,.46)),(31.0,(25.6,159,.75)),(None,(19.8,138,1.5)),(None,(13.8,113,2.6)),(31.95,(9.4,86,3.9)),(None,(6.6,58,5.4)),(32.8,(4.0,30,7.4)),
       (None,around_statue(60,26,10.2)),(33.75,around_statue(84,16.4,13.0)),(None,around_statue(103,13.0,14.6)),(35.2,around_statue(120,12.2,15.6)),(37.5,around_statue(163,12.0,17.1)),(39.9,around_statue(204,11.8,18.4)),(41.5,around_statue(222,11.6,19.0)),(None,(STATUE[0]-5.0,STATUE[1]-7.9,19.5)),(None,(STATUE[0]+4,STATUE[1]-5.2,20.9)),(42.6,(STATUE[0]+16,STATUE[1]-1.0,24.8)),(None,(STATUE[0]+34,STATUE[1]+5.5,36)),(43.6,(STATUE[0]+56,STATUE[1]+13.5,58))]
    P=np.array([p for _,p in K],float); T=[t for t,_ in K]
    n=60; u=np.arange(len(P)); uu=np.linspace(0,len(P)-1,(len(P)-1)*n+1)
    d0=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)**.5)]      # centripetal: khong bi that nut khi diem thua / day khong deu
    c=np.stack([CS_(d0,P[:,j])(np.interp(uu,u,d0)) for j in range(3)],1); c=np.stack([PC_(d0,P[:,j])(np.interp(uu,u,d0)) for j in range(3)],1)*.35+c*.65
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; sk=s[::n]; tt=[(t,sk[i]) for i,t in enumerate(T) if t is not None]; TE=tt[-1][0]; NF=int(round(TE*FPS))
    f=PC_([a for a,_ in tt],[b for _,b in tt]); t=np.arange(NF)/FPS; q=f(t); q=gaussian_smooth(q[:,None],4)[:,0]; q=np.maximum.accumulate(q)
    R=np.stack([np.interp(q,s,c[:,j]) for j in range(3)],1); return gaussian_smooth(R,2),NF
def gaussian_smooth(a,sg):
    k=np.exp(-.5*(np.arange(-3*sg,3*sg+1)/sg)**2); k/=k.sum(); n=3*sg; d0,d1=a[0]-a[1],a[-1]-a[-2]; e=np.concatenate([a[:1]+d0*np.arange(n,0,-1)[:,None],a,a[-1:]+d1*np.arange(1,n+1)[:,None]]); return np.stack([np.convolve(e[:,j],k,'valid') for j in range(a.shape[1])],1)
ease=lambda x:x*x*x*(x*(6*x-15)+10)
def direction(az,pt): a,p=math.radians(az),math.radians(pt); return np.array([math.sin(a)*math.cos(p),math.cos(a)*math.cos(p),math.sin(p)])
def look_directions(R,NF):
    """Huong nhin tung khung. Khoa (giay, kieu, ...): A = phuong vi/do cao co dinh; T = nhin theo duong bay (truoc bao nhieu giay, ngang +-do, cao +-do); D = nhin diem; G = nhin vao kinh (lech doc mat kinh m, lech cao m)."""
    KN=[(0,'A',16,-4.5),(1.0,'A',12,-5),(4.1,'A',-46,-12),(5.0,'A',-60,-21),(5.75,'A',-61.2,-34),(6.45,'T',.45,0,3),(8.1,'T',.5,0,3),(9.0,'A',-61.2,-9),(9.7,'A',-61.2,-24),(10.4,'A',-63,-27),(11.1,'A',-62,-13),(11.9,'A',-61.2,-1),(12.7,'T',.5,0,4),(14.3,'T',.55,4,-3),(15.35,'T',.5,56,-1),(16.5,'T',.5,70,0),(17.5,'G',-3.4,.05),(18.7,'G',-.55,.0),(20.6,'G',.35,.02),(22.9,'G',.15,.0),(23.55,'T',.6,18,-6),(24.4,'T',.5,0,2),(25.8,'T',.5,0,3),(27.0,'T',.5,0,-3),(27.8,'A',195,-17),(28.7,'A',194,-21),(29.5,'A',195,-8),(30.4,'A',195.6,1),(31.2,'T',.6,0,4),(32.4,'D',(STATUE[0],STATUE[1],14.6)),(34,'D',(STATUE[0],STATUE[1],15.6)),(36.6,'D',(STATUE[0],STATUE[1],16.2)),(40.9,'D',(STATUE[0]+15*math.sin(math.radians(70)),STATUE[1]+15*math.cos(math.radians(70)),17.2)),(41.7,'A',66,5),(42.4,'A',70,16),(43.6,'A',71,47)]
    def h(k,i):
        t,ty,*a=k
        if ty=='A': return direction(*a)
        if ty=='D': v=np.array(a[0])-R[i]; return v/np.linalg.norm(v)
        if ty=='G':      # diem tren kinh: chan duong vuong goc + lech
            p=R[i][:2]; u=(p-RIVERFRONT_A)@RIVERFRONT_ALONG; g=np.array([*(RIVERFRONT_A+RIVERFRONT_ALONG*(u+a[0]*1.)),R[i][2]+a[1]]); v=g-R[i]; return v/np.linalg.norm(v)
        j=min(NF-1,i+max(1,int(a[0]*FPS))); j0=max(0,j-int(a[0]*FPS)*2) if j-i<2 else i; v=R[j]-R[j0]; L=np.linalg.norm(v)
        if L<.05: v=R[min(NF-1,i+36)]-R[max(0,i-1)]
        v=v/np.linalg.norm(v); az=math.degrees(math.atan2(v[0],v[1])); pt=math.degrees(math.asin(v[2])); return direction(az+a[1],pt+a[2])
    D=np.zeros((NF,3))
    for i in range(NF):
        t=i/FPS; k=max(j for j,q in enumerate(KN) if q[0]<=t+1e-9); a=h(KN[k],i)
        if k+1<len(KN): w=ease((t-KN[k][0])/(KN[k+1][0]-KN[k][0])); a=a*(1-w)+h(KN[k+1],i)*w
        D[i]=a/np.linalg.norm(a)
    D=gaussian_smooth(D,4); return D/np.linalg.norm(D,axis=1)[:,None]
def spline(K,NF): return PC_([k for k,_ in K],[v for _,v in K])(np.clip(np.arange(NF)/FPS,K[0][0],K[-1][0]))
def wing_beat(NF):      # nhip vo canh: tan so (Hz) va bien do; pha tich phan de doi nhip khong giat
    fr=spline([(0,.5),(1.5,1.0),(4,.9),(5,.5),(5.8,.2),(8.6,.2),(9.6,.8),(12,1.2),(13,2.2),(14.5,1.6),(16.5,.7),(18,1.35),(23,1.35),(23.8,.6),(26,.3),(30.2,.9),(31.2,2.0),(33,1.2),(38,.9),(41.5,1.6),(43.6,2.2)],NF)
    am=spline([(0,.35),(1.5,.8),(4.6,.5),(5.6,.05),(8.8,.05),(10,.25),(12,.5),(13,1.),(15,.6),(16.5,.25),(18.3,.9),(23,1.),(23.8,.1),(27,.08),(30.2,.35),(31.2,1.),(33,.6),(38,.5),(41.5,.9),(43.6,1.)],NF); return 2*np.pi*np.cumsum(fr)/FPS,am
def bank_angles(R,NF):
    v=np.gradient(R,axis=0)*FPS; vh=np.linalg.norm(v[:,:2],axis=1); a=np.unwrap(np.arctan2(v[:,1],v[:,0])); w=np.gradient(a)*FPS; r=np.arctan(np.clip(gaussian_smooth((vh*w)[:,None],5)[:,0]/9.8,-3,3))*.62*np.clip(vh/6,0,1)
    x=spline([(0,0),(4.6,0),(5.35,-.10),(5.95,.62),(6.7,.10),(7.3,-.16),(8.3,0),(9.6,.0),(10.5,.10),(11.6,0),(18.2,0),(19.4,.05),(21.4,-.05),(23.1,.03),(23.7,.38),(24.6,.10),(26,0),(28.8,.07),(30.2,0),(41.5,0),(42.3,-.24),(43.6,0)],NF); return np.clip(gaussian_smooth(np.clip(r,-.62,.62)[:,None],6)[:,0]+x,-.85,.85)
def build(C0_=None):
    R,NF=build_path(C0_); D=look_directions(R,NF); ph,am=wing_beat(NF); RO=bank_angles(R,NF); sp=np.linalg.norm(np.gradient(R,axis=0),axis=1)*FPS; lo=np.clip(1-sp/60,.25,1)
    R0z=R[:,2].copy(); T0=np.array(on_bridge(0,0,0)[:2]); e_=np.array(on_bridge(100,0,0)[:2])-T0; e_/=np.linalg.norm(e_); Xc=(R[:,:2]-T0)@e_; R=R.copy(); R[:,2]+=.085*am*np.sin(ph)*lo*np.where((np.arange(NF)/FPS>8.8)&(np.arange(NF)/FPS<12.4)|(np.arange(NF)/FPS>25.8)&(np.arange(NF)/FPS<30.8),.35,1)
    L=spline([(0,25),(4.4,24),(5.7,18.5),(6.6,17),(8.4,17),(9.6,25),(10.6,31),(11.9,27),(12.9,19),(15,20),(17,22),(18.6,27),(21,31),(23.1,34),(23.8,20),(24.6,17),(26.6,18),(28.4,29),(29.6,28),(30.9,18),(32.6,19),(34.2,27),(36,33),(40.2,28),(41.6,25),(42.5,18),(43.6,17)],NF)
    kg=(R[:,:2]-RIVERFRONT_A)@RIVERFRONT_OUT      # cach mat kinh
    F=np.exp(spline([(k,math.log(v)) for k,v in((0,150),(5.4,110),(7.5,50),(9.0,7),(9.8,1.7),(10.5,.95),(11.3,1.5),(11.9,6),(13,40),(15,24),(17.4,14),(18.4,9),(19,7.4),(23.2,5.6),(23.9,25),(26.4,30),(27.7,4),(28.6,1.6),(29.4,3),(30.3,22),(33,16),(35.2,12),(38,12.5),(40.6,16),(41.8,60),(43.6,300))],NF)); t=np.arange(NF)/FPS; w=np.clip((t-18.2)/.6,0,1)*np.clip((23.5-t)/.4,0,1); F=F*(1-w)+w*2.02*kg; pt_=np.arcsin(np.clip(-D[:,2],0,1)); h_=np.where(t<20,R0z-np.array([deck_height(731-x) for x in Xc]),R0z); w=np.clip((t-9.0)/.5,0,1)*np.clip((11.9-t)/.5,0,1)+np.clip((t-27.3)/.4,0,1)*np.clip((30.1-t)/.5,0,1); F=F*(1-w)+w*np.clip(h_/np.sin(np.maximum(pt_,.13)),.5,3.2)
    return dict(R=R,D=D,NF=NF,ph=ph,am=am,roll=RO,lens=L,foc=F,sp=sp,kg=kg)
if __name__=='__main__':
    o=build(); print('NF',o['NF'],round(o['NF']/FPS,2),'s')
    for i in range(0,o['NF'],12): az=math.degrees(math.atan2(o['D'][i][0],o['D'][i][1])); print(f"{i/FPS:5.1f}s f{i+1:4d} pos {o['R'][i].round(1)} v {o['sp'][i]:5.1f} nhin {az:6.0f} {math.degrees(math.asin(o['D'][i][2])):5.0f} roll {math.degrees(o['roll'][i]):5.0f} lens {o['lens'][i]:.0f} foc {o['foc'][i]:.1f}")
