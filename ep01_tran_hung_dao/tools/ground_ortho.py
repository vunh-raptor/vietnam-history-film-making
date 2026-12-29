"""Project the panoramas onto the ground plane -> true-scale top view (data/melinh/ortho.jpg), 5 cm/pixel. For measuring only."""
import cv2,sys; from photo_pose import *
RES=.05; X0,X1,Y0,Y1=-60,60,-60,80      # metres
def load(k):
    for d in('commons','img'):
        p=OUT/d/(k+'.jpg')
        if p.exists(): return cv2.imread(str(p))
def ortho(keys,rmax=17,res=RES,box=(X0,X1,Y0,Y1),mode='near'):
    x0,x1,y0,y1=box; W,H=int((x1-x0)/res),int((y1-y0)/res); X,Y=np.meshgrid(x0+(np.arange(W)+.5)*res,y1-(np.arange(H)+.5)*res)
    best=np.full((H,W),1e9,np.float32); out=np.zeros((H,W,3),np.uint8); acc=[]
    for k in keys:
        i=M[k]; im=load(k)
        if im is None: continue
        c=C(i); h=HC.get(k,1.9); d=np.stack([X-c[0],Y-c[1],np.full_like(X,-h)],-1); r=np.hypot(d[...,0],d[...,1]); m=(r<rmax)&(r>2.6)
        p=d[m]@R(i).T; n=np.linalg.norm(p,axis=1); u=(np.arctan2(p[:,0],p[:,2])/(2*np.pi)+.5)*im.shape[1]; v=(.5+np.arcsin(p[:,1]/n)/np.pi)*im.shape[0]
        px=cv2.remap(im,u.astype(np.float32).reshape(-1,1)[:32000*0+len(u)].reshape(-1,1) if len(u)<32000 else np.resize(u,(-(-len(u)//4096),4096)).astype(np.float32),v.astype(np.float32).reshape(-1,1) if len(u)<32000 else np.resize(v,(-(-len(v)//4096),4096)).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP).reshape(-1,3)[:len(u)]
        # the rider hides what is right below/behind: skip steep downward pixels
        if mode=='median': t=np.zeros((H,W,3),np.uint8); t[m]=px; acc.append((t,m))
        w=r[m]; b=best[m]; g=w<b; o=out[m]; o[g]=px[g]; out[m]=o; b[g]=w[g]; best[m]=b
    if mode=='median' and acc:
        out=np.zeros((H,W,3),np.uint8)
        for y in range(0,H,100):
            s=np.stack([a[0][y:y+100] for a in acc]).astype(np.float32); mm=np.stack([a[1][y:y+100] for a in acc]); s[~mm]=np.nan
            with np.errstate(all='ignore'):
                import warnings; warnings.simplefilter('ignore'); out[y:y+100]=np.nan_to_num(np.nanmedian(s,0)).astype(np.uint8)
    return out
HC={}
if __name__=='__main__':
    keys=[i for i in M if M[i]['is_pano'] and load(i) is not None and np.hypot(*(C(M[i])-[0,10,0])[:2])<90]
    print(len(keys)); o=ortho(keys)
    for k in keys:
        c=C(M[k]); cv2.circle(o,(int((c[0]-X0)/RES),int((Y1-c[1])/RES)),6,(0,0,255),-1)
    cv2.circle(o,(int((-18.5-X0)/RES),int((Y1+16.9)/RES)),12,(255,0,255),-1)
    cv2.imwrite(str(OUT/'ortho.jpg'),o); cv2.imwrite(str(OUT/'ortho_s.jpg'),cv2.resize(o,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
