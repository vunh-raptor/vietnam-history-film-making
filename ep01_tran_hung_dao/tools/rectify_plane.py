"""Rectify a vertical plane given by two ground points (metres, photo frame). Best of several panoramas."""
from ground_ortho import *
def rect(a,b,H,name,top=1,s=None,merge=None,far=25):
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); t=(b-a)/L; nrm=np.array([t[1],-t[0]]); m=(a+b)/2; c=[]
    for kk in M:
        if not M[kk]['is_pano'] or M[kk]['merge_cc']!=M['636136145225989']['merge_cc'] or not (OUT/'img'/(kk+'.jpg')).exists(): continue
        v=C(M[kk])[:2]-m; d=np.linalg.norm(v); cs=v@nrm/d
        if cs>.3 and far<d<170: c.append((cs*(M[kk].get('quality_score') or .5)/d**.7,kk,d,cs))
    c=sorted(c,reverse=True)[:top]; s=s or max(L,H)/1400; W,Hh=int(L/s),int(H/s); u,v=np.meshgrid((np.arange(W)+.5)*s,H-(np.arange(Hh)+.5)*s); R_=[]
    for _,kk,d,cs in c:
        i=M[kk]; im=load(kk); cc=C(i); P=np.stack([a[0]+t[0]*u-cc[0],a[1]+t[1]*u-cc[1],v-cc[2]],-1)@R(i).T; nn=np.linalg.norm(P,axis=-1)
        o=cv2.remap(im,((np.arctan2(P[...,0],P[...,2])/(2*np.pi)+.5)*im.shape[1]).astype(np.float32),((.5+np.arcsin(P[...,1]/nn)/np.pi)*im.shape[0]).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
        for z in range(0,int(H),10): cv2.putText(o,str(z),(14,int((H-z)/s)+5),0,.5,(0,0,255),2); cv2.line(o,(0,int((H-z)/s)),(12,int((H-z)/s)),(0,0,255),2)
        for x in range(0,int(L),5): cv2.line(o,(int(x/s),Hh-1),(int(x/s),Hh-(20 if x%10 else 40)),(255,0,255),2)
        cv2.putText(o,'%s %.0fm c%.2f'%(kk[-5:],d,cs),(40,20),0,.6,(255,0,255),2); R_.append(o)
    r=np.hstack(R_); cv2.imwrite(str(OUT/'facade'/(name+'.jpg')),r); return r
if __name__=='__main__':
    S=1.5,2.5; f=lambda x,y:(x+S[0],y+S[1])
    V=[rect(f(-104,1.8),f(-91.4,27.3),215,'V_east',2),rect(f(-91.2,-57.3),f(-99,-21),165,'H_east',2),rect(f(-61.4,-92.5),f(-78.4,-77),95,'M_front',2),rect((-24.8,-94.5),(-44,-92),95,'R_front',2)]
    for v in V: print(v.shape)
    V=[cv2.resize(v,None,fx=1100/v.shape[0],fy=1100/v.shape[0]) for v in V]; cv2.imwrite(str(OUT/'facade'/'fronts.jpg'),np.hstack(V)); print(np.hstack(V).shape)
