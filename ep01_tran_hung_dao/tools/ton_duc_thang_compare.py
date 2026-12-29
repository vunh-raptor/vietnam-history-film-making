"""python ton_duc_thang_compare.py out.jpg tag:yaw:pitch:fov ... : anh that | ban dung (ml_t_..._nat.jpg), moi goc mot hang"""
import sys,cv2,numpy as np
from corridor_view import view
R='../render/stills/'; V=[]
for a in sys.argv[2:]:
    p=a.split(':'); r=cv2.imread(R+'ml_t_'+a.replace(':','_')+'_nat.jpg'); h,w=r.shape[:2]; V.append(np.hstack([cv2.resize(i,(1000,1000*h//w),interpolation=cv2.INTER_AREA) for i in(view(p[0],*map(float,p[1:]),w,h),r)]))
cv2.imwrite(sys.argv[1],np.vstack(V),[1,92])
