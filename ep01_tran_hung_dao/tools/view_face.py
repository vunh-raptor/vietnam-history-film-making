import numpy as np,cv2; from pathlib import Path
D=Path(__file__).resolve().parents[1]/'data/melinh'
def raster(V,T,ax,k,x0,z0,w,h):          # to bong theo phap tuyen; ax=0 chinh dien, 1 = nhin tu ben trai
    u,v,dp=(V[:,0],-V[:,2],V[:,1]) if ax==0 else (V[:,1],-V[:,2],-V[:,0]); P=np.stack([(u-x0)*k,(v-z0)*k],1); n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
    im=np.full((h,w),60,np.uint8); L=np.array([-.5,-.5,.7] if ax==0 else [.6,-.6,.6]); L=L/np.linalg.norm(L); sh=np.clip(60+185*np.clip(n@L,0,1),0,255)
    for i in np.argsort(-dp[T].mean(1)): cv2.fillConvexPoly(im,np.round(P[T[i]]*8).astype(np.int32),int(sh[i]),cv2.LINE_AA,3)
    return cv2.cvtColor(im,cv2.COLOR_GRAY2BGR)
def grid(im,k,x0,z0,st=.05):
    h,w=im.shape[:2]
    for v in np.arange(np.ceil(x0/st)*st,x0+w/k,st): X=int((v-x0)*k); cv2.line(im,(X,0),(X,h),(255,255,0),1); cv2.putText(im,f'{v:.2f}',(X+2,11),0,.4,(0,0,255),1)
    for v in np.arange(np.ceil(z0/st)*st,z0+h/k,st): Y=int((v-z0)*k); cv2.line(im,(0,Y),(w,Y),(255,255,0),1); cv2.putText(im,f'{-v:.2f}',(2,Y+12),0,.4,(0,0,255),1)
    return im
if __name__=='__main__':
    m=np.load(D/'head_mesh.npz'); V,T=m['loc'],m['tr']; T=T[(V[T][:,:,2]>-1.25).all(1)]; print(V[V[:,2]>-1.2].min(0),V[V[:,2]>-1.2].max(0))
    cv2.imwrite(str(D/'../../render/stills/hm.png'),np.hstack([grid(raster(V,T,0,1000,-.42,.1,840,1000),1000,-.42,.1),grid(raster(V,T,1,1000,-.5,.1,840,1000),1000,-.5,.1)]))
