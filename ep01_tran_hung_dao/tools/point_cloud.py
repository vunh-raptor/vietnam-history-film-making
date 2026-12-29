import zlib; from photo_pose import *; import cv2
d=json.loads(zlib.decompress((OUT/'sfm_cluster_636136145225989.bin').read_bytes()))[0]
print(d.keys(),d.get('reference_lla'),len(d['shots']),len(d['points']))
rl=d['reference_lla']; ox,oy=xy((rl['longitude'],rl['latitude'])); 
P=np.array([p['coordinates'] for p in d['points'].values()])+[ox,oy,0]; K=np.array([p.get('color',[200]*3) for p in d['points'].values()])
s=d['shots'].get('636136145225989'); print('ref',ox,oy,'z',np.percentile(P[:,2],[1,10,50,90,99]))
if s:
    i=dict(computed_rotation=s['rotation']); print('shot centre',-R(i).T@np.array(s['translation'])+[ox,oy,0],'vs api',C(M['636136145225989']))
np.savez(OUT/'cloud.npz',P=P,K=K)
im=np.zeros((1200,1200,3),np.uint8); s=2.0
for (x,y,z),k in zip(P,K):
    u,v=int(600+(x+18)*s),int(600-(y+17)*s)
    if 0<=u<1200 and 0<=v<1200 and z>4: im[v,u]=np.clip([60+z*2,255-abs(z-40)*3,60+z*3],0,255)
cv2.circle(im,(600,600),4,(255,0,255),-1); cv2.imwrite(str(OUT/'cloud.png'),im)
