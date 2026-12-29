import cv2,subprocess,sys; from photo_pose import *
sel=json.load(open(OUT/'statue_best.json')); want=['544054','122948','159100','992942','546494','433194','461026','631520','683255','549234','285459','023713','583622','072843','562020','566457']
ids=[x[1] for k in want for x in sel if x[1].endswith(k)]; print(len(ids),[k for k in want if not any(i.endswith(k) for i in ids)])
subprocess.run([sys.executable,'mapillary_download.py','thumb_original_url',*ids],stdout=subprocess.DEVNULL)
W=[]
for id in ids[:12]:
    im=cv2.imread(str(OUT/'img'/(id+'.jpg'))); i=M[id]
    if im is None: print('no',id); continue
    h,w=im.shape[:2]; p=project(i,(-18.4,-17,18.3)); q=project(i,(-18.4,-17,10)); s=abs(q[1]-p[1])*h*1.0; cx,cy=(p[0]+q[0])/2*w,(p[1]+q[1])/2*h; b=int(s)+10; im=cv2.copyMakeBorder(im,b,b,b,b,cv2.BORDER_CONSTANT)
    c=im[int(cy-s)+b:int(cy+s)+b,int(cx-s)+b:int(cx+s)+b]; c=cv2.resize(c,(620,620),interpolation=cv2.INTER_CUBIC); az=math.degrees(math.atan2(*(C(i)[:2]-np.array([-18.4,-17]))))%360; c=(255*(c/255.)**.65).astype(np.uint8); cv2.putText(c,f'{id[-6:]} az{az:.0f}',(5,22),0,.7,(0,0,255),2); W.append(c)
while len(W)%4: W.append(W[0]*0)
cv2.imwrite(str(OUT/'s_views.jpg'),np.vstack([np.hstack(W[k:k+4]) for k in range(0,len(W),4)]))
