import json,cv2,numpy as np,sys
from osm_area import *
S=float(sys.argv[1]) if len(sys.argv)>1 else 1; X0,X1,Y0,Y1=[float(v) for v in (sys.argv[2:6] or (-1050,1050,-1050,1050))]
im=np.full((int((Y1-Y0)*S),int((X1-X0)*S),3),235,np.uint8); px=lambda q:np.round((np.asarray(q)-[X0,0])*[S,-S]+[0,Y1*S]).astype(np.int32)
for e in E:
    t=e.get('tags',{})
    if t.get('natural')=='water' or t.get('waterway')=='riverbank':
        for r in outers(e): cv2.fillPoly(im,[px(r)],(230,190,140))
for e in E:
    t=e.get('tags',{})
    if t.get('landuse')=='grass' or t.get('leisure') in('park','garden') or t.get('natural')in('wood','scrub'):
        for r in outers(e): cv2.fillPoly(im,[px(r)],(170,215,170))
W={'primary':12,'secondary':12,'tertiary':9,'residential':6,'service':4,'footway':1}
for e in E:
    t=e.get('tags',{})
    if 'highway' in t and 'geometry' in e and e['type']=='way': cv2.polylines(im,[px([xy(p) for p in e['geometry']])],False,(60,60,200) if t.get('bridge') else (150,150,150),max(1,int(W.get(t['highway'],5)*S)))
for e in E:
    t=e.get('tags',{})
    if 'building' in t or 'building:part' in t:
        for r in outers(e): h=height(t); cv2.fillPoly(im,[px(r)],(90,120,160) if h else (190,200,215)); cv2.polylines(im,[px(r)],True,(0,0,0),1); 
        if h and h>30 and S>=.9: cv2.putText(im,str(int(h)),tuple(px(np.mean(outers(e)[0],0)[None])[0]),0,.4,(0,0,255),1)
        elif S>=1.8 and outers(e): cv2.putText(im,str(e['id'])[-5:],tuple(int(v) for v in px(np.mean(outers(e)[0],0)[None])[0]),0,.32,(0,0,0),1)
    if t.get('natural')=='tree' and e['type']=='node': cv2.circle(im,tuple(int(v) for v in px([xy(e)])[0]),2,(0,130,0),-1)
cv2.imwrite(str(D/'osm3/map.png'),im); print(im.shape)
