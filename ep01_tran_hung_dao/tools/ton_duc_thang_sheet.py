"""python ton_duc_thang_sheet.py out.jpg cao_px ten.jpg ... : ghep mat tien cung chieu cao"""
import sys,cv2,numpy as np
from mapillary import OUT
I=[]
for f in sys.argv[3:]:
    n,*c=f.split('@'); im=cv2.imread(str(OUT/'tdt'/n))
    if c: z0,z1=map(float,c[0].split('-')); H=im.shape[0]/14-1; im=im[int((H-z1)*14):int((H-z0)*14)]
    h=int(sys.argv[2]); im=cv2.resize(im,(int(im.shape[1]*h/im.shape[0]),h),interpolation=cv2.INTER_AREA); cv2.putText(im,f[:22],(4,h-8),0,.6,(0,255,0),2); I+=[im,np.zeros((h,8,3),'u1')]
cv2.imwrite(sys.argv[1],np.hstack(I),[1,90])
