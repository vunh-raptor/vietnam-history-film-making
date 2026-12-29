"""Ve mat bang OSM cua tung toa (kich thuoc canh, thu tu dinh) -> render/stills/_fp.jpg"""
import json,sys,numpy as np,cv2
F={b['id']:b for b in json.load(open('../data/melinh/osm_far.json',encoding='utf8'))}
S=420;V=[]
for i in map(int,sys.argv[1].split(',')):
    q=np.array(F[i]['q']); a=np.dot(q[:,0],np.roll(q[:,1],-1))-np.dot(q[:,1],np.roll(q[:,0],-1)); q=q if a>0 else q[::-1]
    im=np.full((S,S,3),255,np.uint8); m=(q.max(0)+q.min(0))/2; k=(S-70)/max(np.ptp(q,0)); p=((q-m)*k*[1,-1]+S/2).astype(int); cv2.polylines(im,[p],True,(0,0,0),1,16)
    for j,(u,w) in enumerate(zip(p,np.roll(p,-1,0))):
        cv2.circle(im,tuple(map(int,u)),2,(0,0,255),-1); cv2.putText(im,str(j),tuple(map(int,u+3)),0,.36,(0,0,255),1,16); L=np.linalg.norm(q[(j+1)%len(q)]-q[j]); L>3 and cv2.putText(im,f'{L:.0f}',tuple(map(int,(u+w)/2)),0,.36,(200,80,0),1,16)
    cv2.putText(im,str(i),(4,14),0,.45,(0,0,0),1,16); V.append(im)
n=int(sys.argv[2]) if len(sys.argv)>2 else 5
while len(V)%n: V.append(np.full((S,S,3),255,np.uint8))
cv2.imwrite('../render/stills/_fp.jpg',np.vstack([np.hstack(V[k:k+n]) for k in range(0,len(V),n)]),[1,92])
