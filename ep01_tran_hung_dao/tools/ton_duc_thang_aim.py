"""python ton_duc_thang_aim.py out.jpg ten:z:fov:goc_nhin(phuong vi may so voi nha):cach ... : anh phoi canh huong vao toa nha, uu tien pano moi"""
import sys,math,cv2,numpy as np,datetime
from ton_duc_thang_rectify import *
X=dict(marina=(1151026866,188),marina2=(1595534714,188)); 
def aim(n,z,fov,az,dist,w=760,h=900):
    k=(T.get(n) or X[n])[0]; c=np.array(B[k]['q']).mean(0); d=PC-c; r=np.hypot(*d.T); a=np.degrees(np.arctan2(d[:,0],d[:,1])); da=np.abs((a-az+180)%360-180); s=da/15+np.abs(np.log(r/dist))*3-np.array([(m['captured_at']-1.62e12)/4e10+m['quality_score'] for m in M])
    for j in np.argsort(s)[:60]:
        ln=LineString([tuple(PC[j]),tuple(c)])
        if any(kk!=k and p.intersects(ln) for kk,p in TALL): continue
        i=M[j]; dl(i); im=cv2.imread(str(D/'pano'/(i['id']+'.jpg'))); break
    else: return np.zeros((h,w,3),'u1')
    v=np.array([*(c-PC[j]),z-2.]); y=math.atan2(v[0],v[1]); p=math.atan2(v[2],math.hypot(v[0],v[1])); F=np.array([math.sin(y)*math.cos(p),math.cos(y)*math.cos(p),math.sin(p)]); Rr=np.array([math.cos(y),-math.sin(y),0]); U=np.cross(Rr,F); f=w/2/math.tan(math.radians(fov/2)); u,vv=np.meshgrid(np.arange(w)-w/2,np.arange(h)-h/2); q=(F*f+u[...,None]*Rr-vv[...,None]*U)@R(i).T; nn=np.linalg.norm(q,axis=-1)
    o=cv2.remap(im,((np.arctan2(q[...,0],q[...,2])/(2*np.pi)+.5)*im.shape[1]).astype('f'),((.5+np.arcsin(q[...,1]/nn)/np.pi)*im.shape[0]).astype('f'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); cv2.putText(o,f"{n} {r[j]:.0f}m az{a[j]:.0f} {datetime.datetime.fromtimestamp(i['captured_at']/1e3):%Y-%m}",(6,h-10),0,.75,(0,255,0),2); return o
if __name__=='__main__':
    V=[]
    for a in sys.argv[2:]: n,*v=a.split(':'); V.append(aim(n,*map(float,v)))
    while len(V)%4: V.append(np.zeros_like(V[0]))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(V[k:k+4]) for k in range(0,len(V),4)]),[1,88])
