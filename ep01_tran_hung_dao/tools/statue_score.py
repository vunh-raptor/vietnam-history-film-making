"""Reference photo | render | silhouette difference (red = photo only, blue = model only) + IoU"""
import cv2,sys,json,numpy as np; from mapillary import OUT,EP
W=[];T=[]
for k in json.load(open(OUT/'statue_ref.json'))['views']:
    r=cv2.imread(str(EP/f'render/stills/sv_{k}.png'),-1); p=cv2.imread(str(OUT/f'v_{k}.png')); a=r[:,:,3:]/255.; pl=cv2.imread(str(OUT/f'vp_{k}.png'),0)>127; m=(cv2.imread(str(OUT/f'vm_{k}.png'),0)>127)&~pl; q=(a[:,:,0]>.5)&~pl
    if k=='433194': m[620:,560:]=0; q[620:,560:]=0
    if k=='c5238529': lum=p.max(2)>165; m&=~cv2.erode(lum.astype(np.uint8),np.ones((5,5))).astype(bool)
    if k!='544054': u=(m|q).sum(); i=(m&q).sum()/u; T.append(i); print(k,'IoU %.3f photo-only %.3f model-only %.3f'%(i,(m&~q).sum()/u,(q&~m).sum()/u))
    bg=cv2.GaussianBlur(p,(0,0),25)*0+200; c=(r[:,:,:3]*a+bg*(1-a)).astype(np.uint8); d=np.full_like(p,255); d[m&q]=(190,190,190); d[m&~q]=(40,40,230); d[q&~m]=(230,120,40); W.append(np.vstack([p,c,d])[:, :])
print('mean IoU %.3f'%np.mean(T)); sel=[0,1,2,3,5,8] if len(sys.argv)<2 else list(map(int,sys.argv[1:])); cv2.imwrite(str(EP/'render/stills/cmp_statue2.jpg'),cv2.resize(np.hstack([W[i] for i in sel]),None,fx=.48,fy=.48,interpolation=cv2.INTER_AREA))
