from photo_pose import *; import cv2,sys
sel=json.load(open(OUT/'statue_views.json')); W=[]
for id,az,px in sel:
    i=M[id]; im=cv2.imread(str(OUT/'img'/(id+'.jpg'))); h,w=im.shape[:2]; p=project(i,(-18.5,-16.9,18.5));q=project(i,(-18,-16.9,1)); y0,y1=p[1]*h,q[1]*h; s=(y1-y0)*.62; cx=(p[0]+q[0])/2*w; cy=(y0+y1)/2
    a,b,c,d=[int(v) for v in(cx-s,cx+s,cy-s,cy+s)]
    if i['is_pano']: im=np.roll(im,w//2-int(cx),1); a,b=int(w/2-s),int(w/2+s)
    im=im[max(0,c):d,max(0,a):b]
    if im.size==0: continue
    im=cv2.resize(im,(330,330)); cv2.putText(im,f'{id[-6:]} {az:.0f}',(5,20),0,.55,(0,0,255),2); W.append(im)
while len(W)%8: W.append(np.zeros((330,330,3),np.uint8))
cv2.imwrite(str(OUT/'statue_sheet.jpg'),np.vstack([np.hstack(W[k:k+8]) for k in range(0,len(W),8)]))
