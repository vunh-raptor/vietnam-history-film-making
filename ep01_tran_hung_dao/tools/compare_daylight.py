"""python compare_daylight.py <tag:yaw:pitch:fov> : anh that | truoc | sau (+ hau ky), do mau trung binh theo vung. Ra render/stills/cmp_nat.jpg, ml_nat_final.jpg"""
import sys,cv2,numpy as np
from corridor_view import view
def finish(im,seed=0):
    """Hau ky may anh: loa vung sang, toi goc, hat phim."""
    f=(im.astype(np.float32)/255)**2.2; h,w=f.shape[:2]; hi=np.clip(f-.72,0,None); bl=sum(cv2.GaussianBlur(hi,(0,0),w*k) for k in(.004,.014,.04))/3; f=f+bl*np.array([.30,.36,.45]); y,x=np.mgrid[:h,:w]; r=np.hypot((x-w/2)/w,(y-h/2)/w); f*=(1-.38*r**2)[...,None]; o=np.clip(f,0,1)**(1/2.2)
    L=o.mean(2,keepdims=True); o=np.clip(L+(o-L)*1.10,0,1); L=o.mean(2,keepdims=True); g=cv2.GaussianBlur(np.random.default_rng(seed).normal(size=(h,w,1)).astype(np.float32),(0,0),.7)[...,None]*.022; return (np.clip(o+g*(1-abs(2*L-1))**.6,0,1)*255).astype(np.uint8)
if __name__=='__main__':
    a=sys.argv[1]; p=a.split(':'); R='../render/stills/'; n='ml_t_'+a.replace(':','_'); I=[view(p[0],*map(float,p[1:]),1600,1240),cv2.imread(R+n+'_old.jpg'),cv2.imread(R+n+'_nat.jpg')]; I[2]=finish(I[2]); cv2.imwrite(R+'ml_nat_final.jpg',I[2],[1,95])
    cv2.imwrite(R+'cmp_nat.jpg',np.hstack([cv2.resize(i,(1000,775),interpolation=cv2.INTER_AREA) for i in I]),[1,92])
