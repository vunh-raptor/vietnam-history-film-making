"""Side photos | model, model outline (red) over the photo -> cmp_sides.jpg, cmp_sides_line.jpg"""
import cv2,numpy as np; from mapillary import OUT,EP
S=EP/'render/stills'; W=[];L=[]
for k in('s1','s2','s3'):
    p=cv2.resize(cv2.imread(str(OUT/f'v_{k}.png')),(1350,1350),interpolation=cv2.INTER_CUBIC); r=cv2.imread(str(S/f'sv_{k}.png'),-1); a=r[:,:,3:]/255.; m=(r[:,:,:3]*a+np.array([215,200,185])*(1-a)).astype(np.uint8); g=(255*(p/255.)**.6).astype(np.uint8)
    c,_=cv2.findContours((r[:,:,3]>127).astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); l=g.copy(); cv2.drawContours(l,c,-1,(0,0,255),2); q=slice(90,1270),slice(230,1120); W+=[g[q],m[q]]; L.append(l[q])
cv2.imwrite(str(S/'cmp_sides.jpg'),np.hstack(W)); cv2.imwrite(str(S/'cmp_sides_line.jpg'),np.hstack(L))
