"""python compare_skyline.py ra.jpg [tag:yaw:pitch:fov | c1175] ... : tren anh that, duoi ban dung cung goc (ml_t_<...>.jpg / ml_eye.jpg)"""
import sys,cv2,numpy as np
from corridor_view import view
V=[]
for a in sys.argv[2:]:
    if a=='c1175': im=cv2.imread('../data/melinh/lm81/c117574726_big.jpg'); im=im[40:1240]; r=cv2.imread('../render/stills/ml_eye_c1175.jpg'); sz=(1240,775)
    else: p=a.split(':'); im=view(p[0],*map(float,p[1:]),1600,1240); r=cv2.imread('../render/stills/ml_t_'+a.replace(':','_')+'.jpg'); sz=(1000,775)
    V.append(np.vstack([cv2.resize(im,sz,interpolation=3),cv2.resize(r,sz,interpolation=3)]))
cv2.imwrite(sys.argv[1],np.hstack(V),[1,90])
