"""Anh that | mo hinh, cung goc may, cho rieng khuon mat (c1, n3, n1) -> render/stills/cmp_face.jpg"""
import cv2,json,numpy as np; from pathlib import Path
E=Path(__file__).resolve().parents[1]; D=E/'data/melinh'; S=E/'render/stills'; U=json.load(open(D/'statue_ref.json'))['user']; out=[]
for k,fn,nm,cx,cy,sz in(('c1','commons/c17515645.jpg','zc1',1590,1200,1150),('n3','user/can-canh-cong-vien-tuong-_421646109414.jpg','zhead',935,270,260),('n1','user/95E8cf57869e4ac0138f.jpg','zn1',540,150,100),('n4','user/3E632cdc6515a94bf004.jpg','zn4',275,150,130)):
    v=U[k]; R=np.array(v['R']); f=v['f']; Kp=np.array([[f,0,v['w']/2],[0,f,v['h']/2],[0,0,1]]); fw=R.T@np.array([(cx-v['w']/2)/f,(cy-v['h']/2)/f,1]); fw/=np.linalg.norm(fw); rt=np.cross(fw,[0,0,1]); rt/=np.linalg.norm(rt); Rr=np.array([rt,-np.cross(rt,fw),fw]); N=900; F=N*f/sz; Kr=np.array([[F,0,N/2],[0,F,N/2],[0,0,1]])
    im=cv2.imread(str(D/fn)); a=cv2.warpPerspective(im,Kp@R@Rr.T@np.linalg.inv(Kr),(N,N),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP); r=cv2.imread(str(S/f'sv_{nm}.png'),-1); al=r[:,:,3:]/255.; b=(r[:,:,:3]*al+np.array([190,160,130])*(1-al)).astype(np.uint8); out+=[a,cv2.resize(b,(N,N))]
cv2.imwrite(str(S/'cmp_face.jpg'),np.vstack([np.hstack(out[:2]),np.hstack([cv2.resize(x,(300,300)) for x in out[2:]])]))
