"""Tight statue crops with pixel grid + mapping back to the original photo -> s_c1..3.jpg, s_map.json"""
import cv2; from photo_pose import *
c0={'544054':(240,295),'122948':(97,210),'992942':(99,385),'546494':(236,260),'433194':(305,302),'461026':(82,182),'683255':(276,342),'285459':(182,259),'023713':(164,254)}
mp={};W=[]
for k,(cx_,cy_) in c0.items():
    id=next(i for i in M if i.endswith(k) and (OUT/'img'/(i+'.jpg')).exists()); i=M[id]; im=cv2.imread(str(OUT/'img'/(id+'.jpg'))); h,w=im.shape[:2]
    p=project(i,(-18.4,-17,18.3)); q=project(i,(-18.4,-17,10)); s=abs(q[1]-p[1])*h; ox,oy=(p[0]+q[0])/2*w-s+cx_/553*2*s,(p[1]+q[1])/2*h-s+cy_/553*2*s; r=s*2*150/553
    b=int(r)+5; im=cv2.copyMakeBorder(im,b,b,b,b,cv2.BORDER_CONSTANT); x0,y0=int(ox-r),int(oy-r); n=int(2*r); c=cv2.resize(im[y0+b:y0+b+n,x0+b:x0+b+n],(900,900),interpolation=cv2.INTER_CUBIC); c=(255*(c/255.)**.55).astype(np.uint8)
    for g in range(100,900,100): cv2.line(c,(g,0),(g,900),(0,200,255) if g==500 else (190,190,190),1); cv2.line(c,(0,g),(900,g),(0,200,255) if g==500 else (190,190,190),1)
    cv2.putText(c,k,(5,28),0,.9,(0,0,255),2); mp[k]=dict(id=id,x0=x0,y0=y0,n=n,w=w,h=h); W.append(c); print(k,n,w,h)
json.dump(mp,open(OUT/'s_map.json','w'))
for j in range(3): cv2.imwrite(str(OUT/f's_c{j+1}.jpg'),np.hstack(W[j*3:j*3+3]))
