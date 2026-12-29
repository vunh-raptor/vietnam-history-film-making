"""python dream_maps.py : hai ban do cho lop "mo ruc ro", 4096 x 8192 log-polar, sau bake_maps.py.
cloud2.png R = may day bao nhieu, G = nep may (do sang anh VIIRS, da trai rong) ; shore.png = dai bien nong sat bo (sang dan vao bo)."""
from logpolar import *
import time; t0=time.time(); nw,nh=4096,8192; Tv=Tiles('vii_'+PL['cloud_day']); Tb=Tiles('bm')
O=np.zeros((nh,nw,3),'u1'); B=512
for j in range(nh*2//5//B*B,nh,B):
    v=Tv.lp(j,j+B,0,nw,nh).astype('f4'); b=Tb.lp(j,j+B,-1,nw,nh).astype('f4'); mn=v.min(-1); sat=(v.max(-1)-mn)/(v.max(-1)+1); a=sst(mn-np.minimum(b.min(-1)*.55,70),45,205)*(1-sst(sat,.22,.5)); L=v.mean(-1); base=cv2.GaussianBlur(L,(0,0),60); sd=np.sqrt(cv2.GaussianBlur((L-base)**2,(0,0),60))+6; f=np.clip(.5+(L-base)/sd*.22,0,1)*.6+np.clip((L-60)/195,0,1)*.4; O[j:j+B,:,2]=a*255; O[j:j+B,:,1]=f*255
cv2.imwrite(H+'/maps/cloud2.png',O[::-1]); print('may2',O[...,2].mean(),round(time.time()-t0),flush=True)
x=cv2.imread(H+'/maps/aux.png')[::-1][...,2]; w=cv2.resize(x,(nw,nh),interpolation=cv2.INTER_AREA).astype('f4')/255; land=np.clip(1-w,0,1); land=cv2.morphologyEx(land,cv2.MORPH_OPEN,np.ones((3,3),'u1')); P=np.hstack([land[:,-200:],land,land[:,:200]]); s=sum(k*cv2.GaussianBlur(P,(0,0),q) for q,k in((3,.45),(9,.35),(26,.35)))[:,200:-200]; s=np.clip(s*1.7,0,1); s*=sst(dist(np.arange(nh),nh),2.5e3,7e3)[:,None]; cv2.imwrite(H+'/maps/shore.png',(s*255).astype('u1')[::-1]); print('bo',s.mean(),round(time.time()-t0),flush=True)
