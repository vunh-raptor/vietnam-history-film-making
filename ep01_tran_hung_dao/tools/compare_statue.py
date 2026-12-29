"""Statue: photo (top) against render (bottom) at the same camera -> render/stills/cmp_statue.jpg"""
import sys; from photo_pose import *; import cv2
W=[]
for k in sys.argv[1:]:
    f=[x for x in M if x.endswith(k) and (OUT/'img'/(x+'.jpg')).exists()][0]; i=M[f]; a=cv2.imread(str(OUT/'img'/(f+'.jpg'))); b=cv2.imread(str(EP/'render'/'stills'/f'ml_p_{k}.jpg')); a=cv2.resize(a,(1200,int(1200*a.shape[0]/a.shape[1]))); h,w=a.shape[:2]
    p=project(i,(-18.4,-17,18.6)); q=project(i,(-18.4,-17,5)); s=max(120,abs(q[1]-p[1])*h*.62); cx,cy=(p[0]+q[0])/2*w,(p[1]+q[1])/2*h; o=[]
    for im in(a,b):
        im=cv2.copyMakeBorder(im,600,600,600,600,cv2.BORDER_CONSTANT); c=im[int(cy-s)+600:int(cy+s)+600,int(cx-s)+600:int(cx+s)+600]; o.append(cv2.resize(c,(480,480),interpolation=cv2.INTER_CUBIC))
    W.append(np.vstack(o))
cv2.imwrite(str(EP/'render/stills/cmp_statue.jpg'),np.hstack(W))
