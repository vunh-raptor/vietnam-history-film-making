"""python corridor_view.py out.jpg tag:yaw:pitch:fov ...  -> luoi anh phoi canh tu pano"""
import json,sys,cv2,math,numpy as np
from photo_pose import R,OUT
S={i['tag']:i for i in json.load(open(OUT/'corr_sel.json'))}
def view(t,yaw,pitch,fov,w=800,h=620):
    i=S[t]; im=cv2.imread(str(OUT/'corr'/(i['id']+'.jpg'))); y,p=math.radians(yaw),math.radians(pitch); F=np.array([math.sin(y)*math.cos(p),math.cos(y)*math.cos(p),math.sin(p)]); Rr=np.array([math.cos(y),-math.sin(y),0]); U=np.cross(Rr,F); f=w/2/math.tan(math.radians(fov/2))
    u,v=np.meshgrid(np.arange(w)-w/2,np.arange(h)-h/2); d=(F*f+u[...,None]*Rr-v[...,None]*U)@R(i).T; n=np.linalg.norm(d,axis=-1)
    o=cv2.remap(im,((np.arctan2(d[...,0],d[...,2])/(2*np.pi)+.5)*im.shape[1]).astype(np.float32),((.5+np.arcsin(d[...,1]/n)/np.pi)*im.shape[0]).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); cv2.putText(o,f'{t} {yaw:g} {pitch:g}',(6,h-10),0,.7,(0,255,255),2); return o
if __name__=='__main__':
    V=[view(a.split(':')[0],*[float(x) for x in a.split(':')[1:]]) for a in sys.argv[2:]]; c=3
    while len(V)%c: V.append(np.zeros_like(V[0]))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(V[k:k+c]) for k in range(0,len(V),c)]),[1,88])
