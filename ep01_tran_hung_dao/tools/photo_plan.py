from photo_pose import *; import cv2
S=5; X0,Y1=-150,130; im=np.full((1250,1100,3),25,np.uint8); pt=lambda x,y:(int((x-X0)*S),int((Y1-y)*S))
E=json.load(open(OUT/'osm.json',encoding='utf8'))['elements']; T={}
for e in E:
    t=e.get('tags',{}); g=e.get('geometry') or [p for m in e.get('members',[]) for p in(m.get('geometry') or [])]
    if not g: continue
    q=[xy((p['lon'],p['lat'])) for p in g]; a=np.array([pt(*p) for p in q])
    b='building' in t or 'building:part' in t
    col=(0,170,255) if b else (170,90,40) if 'highway' in t else (60,130,60) if t.get('landuse')=='grass' or t.get('leisure') or t.get('natural') else (110,110,110)
    cv2.polylines(im,[a],False,col,2 if b else 1)
    c=np.mean(q,0)
    if b and np.hypot(c[0]+18,c[1]+17)<190:
        cv2.putText(im,str(e['id'])[-5:],pt(*c),0,.45,(255,255,255),1); print(e['id'],c.round(),len(q),{k:v for k,v in t.items() if k in('name','building:levels','height','building','min_height','building:part')},[tuple(np.round(p,1)) for p in q][:9])
    elif t.get('highway') in('primary','secondary','tertiary','residential','unclassified') or t.get('place') or t.get('leisure'): 
        if min(np.hypot(p[0]+18,p[1]+17) for p in q)<90: print('  ',e['id'],{k:t[k] for k in t if k in('name','highway','lanes','oneway','leisure','place')},[tuple(np.round(p)) for p in q][:12])
z=np.load(OUT/'cloud.npz'); P=z['P']
for x,y,h in P:
    if h>6:
        u,v=pt(x,y)
        if 0<=u<1100 and 0<=v<1250: im[v,u]=(90,255,90) if h<30 else (255,120,255)
cv2.circle(im,pt(-18.3,-16.9),7,(0,0,255),-1); cv2.imwrite(str(OUT/'plan.png'),im)
