"""Band-passed luminance of the photos (dark = hollow, bright = raised) -> data/melinh/rl_*.npy, used by relief() in statue_sdf.py. c1b = coarser band of c1 for the coarser body grid"""
import cv2,numpy as np; from mapillary import OUT
for k,fn,a,b,c in(('c1','commons/c17515645.jpg',4,26,90),('c1b','commons/c17515645.jpg',10,45,160),('n3','user/can-canh-cong-vien-tuong-_421646109414.jpg',.8,6,18),('s2','user/s2.png',.8,5,16),('n4','user/3E632cdc6515a94bf004.jpg',.6,3.2,10)):
    g=cv2.cvtColor(cv2.imread(str(OUT/fn)),cv2.COLOR_BGR2GRAY).astype(np.float32); G=lambda s:cv2.GaussianBlur(g,(0,0),s); d=G(a)-G(b); sd=np.sqrt(cv2.GaussianBlur(d*d,(0,0),c))+4; r=np.clip(d/sd/2,-1,1)
    np.save(OUT/f'rl_{k}.npy',r.astype(np.float32)); print(k,g.shape)
