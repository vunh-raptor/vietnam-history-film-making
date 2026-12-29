"""User photos beside the model from the same solved camera -> render/stills/cmp_user.jpg"""
import cv2,numpy as np
from mapillary import OUT,EP
S=EP/'render/stills'; W=[]
for k in('n3','n1','n4'):
    r=cv2.imread(str(S/f'sv_{k}.png'),-1); a=r[:,:,3:]/255.; W+=[cv2.imread(str(OUT/f'v_{k}.png'))[60:860,150:750],(r[:,:,:3]*a+np.array([215,200,185])*(1-a)).astype(np.uint8)[60:860,150:750]]
cv2.imwrite(str(S/'cmp_user.jpg'),np.hstack(W))

im=cv2.imread(str(OUT/'user/can-canh-cong-vien-tuong-_421646109414.jpg')); W=[]
for k,x,y,s in(('zhead',935,270,260),('zmid',960,520,420)):
    r=cv2.resize(cv2.imread(str(S/f'sv_{k}.png'),-1),(800,800)); a=r[:,:,3:]/255.; h=s//2; W+=[cv2.resize(im[y-h:y+h,x-h:x+h],(800,800),interpolation=cv2.INTER_CUBIC),(r[:,:,:3]*a+np.array([215,200,185])*(1-a)).astype(np.uint8)]
cv2.imwrite(str(S/'cmp_zoom.jpg'),np.hstack(W))
