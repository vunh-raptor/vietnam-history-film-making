"""Daytime Mapillary photos where the statue (z 11..18.3) is largest, 6 per 20 degrees, judged on 1024 px thumbnails first. -> data/melinh/statue_best.json + contact sheet"""
import collections,datetime,subprocess,sys,cv2; from photo_pose import *
b=collections.defaultdict(list)
for i in M.values():
    if i['is_pano']: continue
    p=project(i,(-18.4,-17,18.3)); q=project(i,(-18.4,-17,11.1))
    if not p or not q or not(.06<p[0]<.94 and .02<p[1] and q[1]<.98): continue
    h=(datetime.datetime.fromtimestamp(i['captured_at']/1000,datetime.UTC).hour+7)%24
    if not 6<=h<=17: continue
    d=math.hypot(*(C(i)[:2]-[-18.4,-17])); az=math.degrees(math.atan2(*(C(i)[:2]-np.array([-18.4,-17]))))%360
    b[int(az//20)].append((abs(p[1]-q[1])*i['height'],i['id'],az,d,i['sequence']))
sel=[]
for k in sorted(b):
    s=collections.Counter(); n=0; l=sorted(b[k],reverse=True)
    for x in l:
        if s[x[4]]>=2: continue
        s[x[4]]+=1; n+=1; sel.append(x)
        if n>=9: break
    print(k*20,len(l),[(round(x[0]),round(x[3])) for x in l[:5]])
print(len(sel)); subprocess.run([sys.executable,'mapillary_download.py','thumb_1024_url',*[x[1] for x in sel]],stdout=subprocess.DEVNULL)
json.dump(sel,open(OUT/'statue_best.json','w')); W=[]
for px,id,az,d,_ in sel:
    im=cv2.imread(str(OUT/'1024'/(id+'.jpg'))); i=M[id]
    if im is None: continue
    h,w=im.shape[:2]; p=project(i,(-18.4,-17,18.3)); q=project(i,(-18.4,-17,9)); s=max(40,abs(q[1]-p[1])*h*.8); cx,cy=(p[0]+q[0])/2*w,(p[1]+q[1])/2*h; im=cv2.copyMakeBorder(im,500,500,500,500,cv2.BORDER_CONSTANT)
    if s>480: continue
    y0,x0=max(0,int(cy-s)+500),max(0,int(cx-s)+500); r=im[y0:int(cy+s)+500,x0:int(cx+s)+500]
    if r.size==0: continue
    c=cv2.resize(r,(230,230)) if 1 else cv2.resize(im[int(cy-s)+500:int(cy+s)+500,int(cx-s)+500:int(cx+s)+500],(230,230)); cv2.putText(c,f'{id[-6:]} {az:.0f} {px:.0f}',(3,14),0,.42,(0,0,255),1); W.append(c)
while len(W)%11: W.append(np.zeros((230,230,3),np.uint8))
cv2.imwrite(str(OUT/'statue_best.jpg'),np.vstack([np.hstack(W[k:k+11]) for k in range(0,len(W),11)]))
