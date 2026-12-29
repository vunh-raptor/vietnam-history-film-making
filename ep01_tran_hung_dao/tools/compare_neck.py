"""Photo (top) | model (bottom), neck and cap close-ups -> render/stills/cmp_neck.jpg"""
import cv2,numpy as np; from mapillary import OUT,EP
S=EP/'render/stills'; W=[]
for k,fn,u,v,sz in(('n3','can-canh-cong-vien-tuong-_421646109414.jpg',935,345,310),('n4','3E632cdc6515a94bf004.jpg',290,170,125),('s2','s2.png',520,170,215),('s3','s3.png',310,205,200)):
    im=cv2.imread(str(OUT/'user'/fn)); h=sz/2; M=np.float32([[700/sz,0,-(u-h)*700/sz],[0,700/sz,-(v-h)*700/sz]]); p=cv2.warpAffine(im,M,(700,700),flags=cv2.INTER_CUBIC); p=(255*(p/255.)**.7).astype(np.uint8); r=cv2.imread(str(S/f'nk_{k}.png'),-1); a=r[:,:,3:]/255.; W.append(np.vstack([p,((255*(r[:,:,:3]/255.)**.7)*a+np.array([215,200,185])*(1-a)).astype(np.uint8)]))
cv2.imwrite(str(S/'cmp_neck.jpg'),np.hstack(W))
