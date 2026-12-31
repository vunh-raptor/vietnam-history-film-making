import sys,glob,cv2,numpy as np
f=sorted(glob.glob(sys.argv[1]+'/f_*.jpg')); c=int(sys.argv[3]) if len(sys.argv)>3 else 2; k=float(sys.argv[4]) if len(sys.argv)>4 else .75
I=[]
for p in f:
    im=cv2.resize(cv2.imread(p),None,fx=k,fy=k,interpolation=cv2.INTER_AREA); cv2.putText(im,f"{(int(p[-8:-4])-1)/24:.1f}s",(8,im.shape[0]-10),0,.6,(255,255,255),1,cv2.LINE_AA); I.append(im)
while len(I)%c: I.append(I[0]*0)
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]),[1,88])
