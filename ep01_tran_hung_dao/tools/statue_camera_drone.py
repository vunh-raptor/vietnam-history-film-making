"""Camera of the user's drone photo (n4, from behind) -> statue_ref.json['user']; run after statue_cameras_user.py"""
import cv2,json,math,numpy as np; from scipy.optimize import least_squares; from mapillary import OUT
rod=lambda r:cv2.Rodrigues(np.asarray(r,float))[0]
ref=json.load(open(OUT/'statue_ref.json')); PT={k:np.array(v) for k,v in ref['points'].items()}; im=cv2.imread(str(OUT/'user/3E632cdc6515a94bf004.jpg')); hh,ww=im.shape[:2]
Q=dict(finial=(282,94),finger=(439,272),elbow=(206,270),cape=(208,388),toe=(388,436),cSW=(197,530),cE=(478,458),cN=(232,438),tasset=(377,352)); wt=dict(cape=.4,tasset=.4,cN=.7)
def pj(z,q): p=(np.asarray(q)-z[3:6])@rod(z[:3]).T; return np.stack([ww/2+math.exp(z[6])*p[...,0]/p[...,2],hh/2+math.exp(z[6])*p[...,1]/p[...,2]],-1)
best=None
for az in range(0,360,20):
  for d in(6,9,13):
   for up_ in(4,7):
    ce=np.array([d*math.sin(math.radians(az)),-d*math.cos(math.radians(az)),up_]); fw=np.array([-1.,-2,3.])-ce; fw/=np.linalg.norm(fw); rt=np.cross(fw,[0,0,1]); rt/=np.linalg.norm(rt); z0=np.r_[cv2.Rodrigues(np.array([rt,-np.cross(rt,fw),fw]))[0].ravel(),ce,math.log(700)]
    g=lambda z:np.r_[np.concatenate([(pj(z,PT[k])-q)*wt.get(k,1)/2 for k,q in Q.items()]),(z[6]-math.log(700))/.25]
    try: r=least_squares(g,z0,loss='soft_l1',max_nfev=300)
    except Exception: continue
    if ((PT['finial']-r.x[3:6])@rod(r.x[:3])[2])>0 and (best is None or r.cost<best.cost): best=r
z=best.x; print('cost',best.cost,'cam',z[3:6].round(2),'f',math.exp(z[6]),{k:(pj(z,PT[k])-q).round(1).tolist() for k,q in Q.items()})
N=900; ce=z[3:6]; TG=np.array([0,0,3.35]); fw=TG-ce; d=np.linalg.norm(fw); fw/=d; rt=np.cross(fw,[0,0,1]); rt/=np.linalg.norm(rt); up=np.cross(rt,fw); hw=4.2; F=N/2*d/hw; yy,xx=np.mgrid[:N,:N]; X=ce+d*(fw+((xx+.5-N/2)/F)[...,None]*rt-((yy+.5-N/2)/F)[...,None]*up); uv=pj(z,X).astype(np.float32); cv2.imwrite(str(OUT/'v_n4.png'),cv2.remap(im,uv[...,0],uv[...,1],cv2.INTER_CUBIC))
ref['user']['n4']=dict(eye=ce.tolist(),target=TG.tolist(),fov=2*math.atan(hw/d),R=rod(z[:3]).tolist(),c=ce.tolist(),f=math.exp(z[6]),w=ww,h=hh); json.dump(ref,open(OUT/'statue_ref.json','w'),indent=1)
