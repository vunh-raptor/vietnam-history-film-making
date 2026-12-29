"""Cameras of the user's three side photos (s1,s2,s3) -> statue_ref.json['user']; run after statue_camera_drone.py"""
import cv2,json,math,numpy as np; from scipy.optimize import least_squares; from mapillary import OUT
rod=lambda r:cv2.Rodrigues(np.asarray(r,float))[0]
ref=json.load(open(OUT/'statue_ref.json')); PT={k:np.array(v) for k,v in ref['points'].items()}; PT['tail']=np.array([.654,.504,5.351])
QS=dict(
 s1=dict(finial=(280,109),finger=(499,325),elbow=(177,355),cape=(182,505),tail=(230,228),tasset=(415,432),toe=(433,539),cSW=(190,567),cE=(583,597)),
 s2=dict(finial=(488,29),finger=(205,372),elbow=(652,340),cape=(660,566),tail=(568,174),tasset=(334,522),toe=(325,688),pommel=(425,297),cN=(634,712),cE=(120,767),scab=(645,545)),
 s3=dict(finial=(303,110),finger=(498,339),elbow=(231,393),cape=(208,570),tail=(259,233),tasset=(406,476),toe=(407,596),pommel=(388,344),cSW=(66,654),cE=(574,651)))
WT=dict(cape=.4,tasset=.5,cN=.5,scab=.3,cSW=.6,cE=.6,tail=.8)
for nm,Q in QS.items():
    im=cv2.imread(str(OUT/f'user/{nm}.png')); hh,ww=im.shape[:2]; sols=[]
    def pj(z,q): p=(np.asarray(q)-z[3:6])@rod(z[:3]).T; return np.stack([ww/2+math.exp(z[6])*p[...,0]/p[...,2],hh/2+math.exp(z[6])*p[...,1]/p[...,2]],-1)
    for az in range(0,360,30):
      for d in(15,30):
       for up_ in(-6,0):
        ce=np.array([d*math.sin(math.radians(az)),-d*math.cos(math.radians(az)),up_]); fw=np.array([0,0,3.])-ce; fw/=np.linalg.norm(fw); rt=np.cross(fw,[0,0,1]); rt/=np.linalg.norm(rt); z0=np.r_[cv2.Rodrigues(np.array([rt,-np.cross(rt,fw),fw]))[0].ravel(),ce,math.log(75*d)]
        g=lambda z:np.r_[np.concatenate([(pj(z,PT[k])-q)*WT.get(k,1)/2 for k,q in Q.items()]),(z[6]-math.log(1700))/.8]
        try: r=least_squares(g,z0,loss='soft_l1',max_nfev=400)
        except Exception: continue
        if ((PT['finial']-r.x[3:6])@rod(r.x[:3])[2])>0: sols.append(r)
    sols.sort(key=lambda r:r.cost); z=sols[0].x; print(nm,'cost',[round(r.cost,1) for r in sols[:6]],'cam',z[3:6].round(1),'f',round(math.exp(z[6])),{k:(pj(z,PT[k])-q).round(1).tolist() for k,q in Q.items()})
    N=900; ce=z[3:6]; TG=np.array([0,0,3.35]); fw=TG-ce; d=np.linalg.norm(fw); fw/=d; rt=np.cross(fw,[0,0,1]); rt/=np.linalg.norm(rt); up=np.cross(rt,fw); hw=4.2; F=N/2*d/hw; yy,xx=np.mgrid[:N,:N]; X=ce+d*(fw+((xx+.5-N/2)/F)[...,None]*rt-((yy+.5-N/2)/F)[...,None]*up); uv=pj(z,X).astype(np.float32); cv2.imwrite(str(OUT/f'v_{nm}.png'),cv2.remap(im,uv[...,0],uv[...,1],cv2.INTER_CUBIC))
    ref['user'][nm]=dict(eye=ce.tolist(),target=TG.tolist(),fov=2*math.atan(hw/d),R=rod(z[:3]).tolist(),c=ce.tolist(),f=math.exp(z[6]),w=ww,h=hh)
json.dump(ref,open(OUT/'statue_ref.json','w'),indent=1)
