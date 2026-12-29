"""Silhouettes + solved cameras -> visual hull volume (local frame: a = az 110, b = az 20, z from plinth top). data/melinh/hull.npz"""
import cv2,sys; from statue_landmarks import *
from scipy.optimize import least_squares
Pt=c_; Z0=np.mean([Pt[k][2] for k in('cSW','cE','cN')]); A0=np.array([math.sin(math.radians(110)),math.cos(math.radians(110)),0]); B0=np.array([math.sin(math.radians(20)),math.cos(math.radians(20)),0]); ORG=np.array([*Pt['finial'][:2],Z0]); loc=lambda p:np.array([(p-ORG)@A0,(p-ORG)@B0,p[2]-Z0])
print({k:loc(p).round(2).tolist() for k,p in Pt.items()})
# close-up photo c5238529, pixels of the full photo
f=lambda x,y:(x/1.7+230,y/1.7+90)
Q=dict(finial=f(500,45),finger=f(78,597),elbow=f(922,750),cape=f(995,1143),toe=f(215,1372),cE=(222,942),flap=f(660,300),tasset=f(225,1030)); W,H=873,1264
def pc(z,P):   # z: rotvec, centre, log f
    p=rod(z[:3])@(P-z[3:6]); return np.array([W/2+math.exp(z[6])*p[0]/p[2],H/2+math.exp(z[6])*p[1]/p[2]])
best=None
for az in(50,60,70,80):
  for d in(12,20,30):
    ce=ORG+np.array([d*math.sin(math.radians(az)),d*math.cos(math.radians(az)),1.7-Z0]); fw=ORG+[0,0,3]-ce; fw/=np.linalg.norm(fw); rt=np.cross(fw,[0,0,1]); rt/=np.linalg.norm(rt); R0=np.array([rt,-np.cross(rt,fw),fw]); z0=np.r_[cv2.Rodrigues(R0)[0].ravel(),ce,math.log(2.0*H)]
    g=lambda z:np.r_[np.concatenate([(pc(z,Pt[k])-q)/6 for k,q in Q.items()]),(z[5]-1.7)/.5]
    try: r=least_squares(g,z0,loss='soft_l1',max_nfev=300)
    except Exception: continue
    if best is None or r.cost<best.cost: best=r
zc=best.x; print('closeup cost',best.cost,'cam',loc(zc[3:6]).round(2),'f',math.exp(zc[6]),{k:(pc(zc,Pt[k])-q).round(0).tolist() for k,q in Q.items()})
def proj(vi,X):   # X (n,3) world -> tile px (900)
    if vi=='c': p=(X-zc[3:6])@rod(zc[:3]).T; return W/2+math.exp(zc[6])*p[:,0]/p[:,2],H/2+math.exp(zc[6])*p[:,1]/p[:,2]
    i=I[vi]; cam=c[vi]; m=mp[V[vi]]; p=(X-C(i)-cam[3:6])@(rod(cam[:3])@R(i)).T; x,y=p[:,0]/p[:,2],p[:,1]/p[:,2]; ff,k1,k2=i['camera_parameters'][:3]; r=x*x+y*y; s=ff*(1+cam[6])*(1+k1*r+k2*r*r)*max(i['width'],i['height'])
    return (i['width']/2+x*s-m['x0'])*900/m['n'],(i['height']/2+y*s-m['y0'])*900/m['n']
def mask(vi):
    if vi=='c': im=cv2.imread(str(OUT/'commons/c5238529.jpg')); hh,ww=im.shape[:2]; roi=(270,100,560,900)
    else:
        m=mp[V[vi]]; im=cv2.imread(str(OUT/'img'/(m['id']+'.jpg'))); b=m['n']; im=cv2.copyMakeBorder(im,b,b,b,b,cv2.BORDER_REPLICATE)[m['y0']+b:m['y0']+2*b,m['x0']+b:m['x0']+2*b]; im=cv2.resize(im,(900,900),interpolation=cv2.INTER_CUBIC)
    hh,ww=im.shape[:2]; L=im.astype(np.float32); pts=np.array([proj(vi,np.array([Pt[k]])) for k in Pt])[:,:,0]; x0,y0=pts.min(0)-25; x1,y1=pts.max(0)+25
    yy,xx=np.mgrid[:hh,:ww]; X=np.stack([np.ones_like(xx),xx/900,yy/900,(xx/900)**2,(yy/900)**2,xx*yy/8.1e5],-1).astype(np.float32); D=0
    lum=L.mean(2); box=(xx>x0)&(xx<x1)&(yy>y0)&(yy<y1); skyish=box&(lum>np.percentile(lum[box],55))
    for _ in range(4): w_=np.linalg.lstsq(X[skyish][::7],L[skyish][::7],rcond=None)[0]; d=np.abs(L-X@w_).max(2); skyish=box&(d<22)
    g=np.full((hh,ww),cv2.GC_BGD,np.uint8); g[box]=cv2.GC_PR_FGD; g[box&(d<14)]=cv2.GC_PR_BGD; g[box&(d<7)]=cv2.GC_BGD; g[box&(d>55)]=cv2.GC_FGD
    tri_=np.array([proj(vi,np.array([Pt[k]])) for k in('cSW','cE','cN')])[:,:,0]; dn=np.vstack([tri_,tri_+[0,400]]).astype(np.float32); pl=np.zeros((hh,ww),np.uint8); cv2.fillConvexPoly(pl,cv2.convexHull(dn).astype(np.int32),1); g[pl>0]=cv2.GC_BGD
    cv2.grabCut(im,g,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); k=((g==1)|(g==3)).astype(np.uint8); n,lb,st,_=cv2.connectedComponentsWithStats(k); k=(lb==1+st[1:,4].argmax()).astype(np.uint8)
    return im,k,pl
if __name__=='__main__':
    ax=[np.arange(-2.6,3.4,.04),np.arange(-2.2,2.2,.04),np.arange(0,7.1,.04)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3); XW=ORG+G[:,:1]*A0+G[:,1:2]*B0+G[:,2:]*np.array([0,0,1]); miss=np.zeros(len(G),np.int8); S=[]; MK={}
    for vi in list(range(1,nv))+['c']:
        im,k,pl=mask(vi); hh,ww=k.shape; kk=cv2.dilate(k|0,np.ones((9,9)))|pl; x,y=proj(vi,XW); xi,yi=x.round().astype(int),y.round().astype(int); ok=(xi>=0)&(xi<ww)&(yi>=0)&(yi<hh); v=np.ones(len(G),bool); v[ok]=kk[yi[ok],xi[ok]]>0; miss+=~v; MK[str(vi)]=k
        o=im.copy(); cs,_=cv2.findContours(k,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); cv2.drawContours(o,cs,-1,(0,0,255),2); S.append(cv2.resize(o,(600,600) if vi!='c' else (415,600)))
    while len(S)<10: S.append(S[0]*0)
    cv2.imwrite(str(OUT/'s_masks.jpg'),np.vstack([np.hstack(S[:4]),np.hstack(S[4:8])])); cv2.imwrite(str(OUT/'s_maskc.jpg'),S[8])
    hull=(miss<=0).reshape(*map(len,ax)); print('hull m3',hull.sum()*.04**3,'<=1',(miss<=1).sum()*.04**3); np.savez_compressed(OUT/'hull.npz',miss=miss.reshape(hull.shape),a=ax[0],b=ax[1],z=ax[2],zc=zc,ORG=ORG,**{'m'+k:v for k,v in MK.items()})
