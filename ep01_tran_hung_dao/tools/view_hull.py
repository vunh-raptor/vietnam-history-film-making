import numpy as np,cv2; from mapillary import OUT
d=np.load(OUT/'hull.npz'); m=d['miss']; a,b,z=d['a'],d['b'],d['z']; W=[]
for zz in(.3,.7,1.2,1.7,2.2,2.7,3.2,3.6,4.0,4.4,4.8,5.2,5.6,6.0,6.4):
    k=int(zz/.04); s=m[:,:,k].T[::-1]; im=np.full((*s.shape,3),255,np.uint8); im[s==1]=(225,225,190); im[s==0]=(120,90,60); im=cv2.resize(im,None,fx=3,fy=3,interpolation=cv2.INTER_NEAREST)
    for t in range(-2,4): x=int((t-a[0])/.04*3); cv2.line(im,(x,0),(x,999),(0,0,255) if t==0 else (170,170,170),1)
    for t in range(-2,3): y=im.shape[0]-int((t-b[0])/.04*3); cv2.line(im,(0,y),(999,y),(0,0,255) if t==0 else (170,170,170),1)
    cv2.putText(im,f'z={zz} a-> b^',(5,18),0,.55,(0,0,200),1); W.append(cv2.copyMakeBorder(im,2,2,2,2,cv2.BORDER_CONSTANT))
cv2.imwrite(str(OUT/'s_slices.jpg'),np.vstack([np.hstack(W[k:k+5]) for k in(0,5,10)]))
