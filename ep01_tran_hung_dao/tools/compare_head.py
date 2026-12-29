import cv2,numpy as np
from mapillary import OUT,EP
a=cv2.imread(str(OUT/'commons/c17515645.jpg')); a=cv2.resize(a[300:1900,900:2600],(956,900)); S=EP/'render/stills'; A=np.array([190,160,130])
f=lambda n:(lambda r:(r[:,:,:3]*(r[:,:,3:]/255.)+A*(1-r[:,:,3:]/255.)).astype(np.uint8))(cv2.imread(str(S/n),-1))
cv2.imwrite(str(S/'cmp_head.jpg'),np.hstack([a,f('sv_head_34.png'),f('sv_c5238529.png')]))
