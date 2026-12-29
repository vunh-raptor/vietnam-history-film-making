"""Nha pho lap cho trong + cay ven song phia Binh Thanh / An Khanh -> data/melinh/bt_fill.json. OSM thieu nha o day; mat do theo anh c176704507 (nhin tu Landmark 81). VI TRI TUNG CAN LA NGAU NHIEN."""
import json,math,random,numpy as np
from shapely.geometry import Polygon,Point,box
from shapely.ops import unary_union
from shapely.prepared import prep
c=json.load(open('../data/melinh/city_nat.json',encoding='utf8')); F=json.load(open('../data/melinh/osm_far.json',encoding='utf8'))
water=unary_union([Polygon(g[0],g[1:]).buffer(0) for g in c['water']]); B=unary_union([Polygon(b['q']).buffer(5) for b in F if len(b['q'])>2]); R=box(120,1090,2300,3050); land=R-water; r=random.Random(9)
P_=sorted(getattr(land,'geoms',[land]),key=lambda g:-g.area); print([(round(g.area),[round(v) for v in g.bounds]) for g in P_[:5]])
W=unary_union([g for g in P_ if g.area>1e6]); E=[g for g in P_ if 5e4<g.area<1e6]
free=prep((W-water.buffer(38)-B-box(120,1090,700,1330)).buffer(-1)); a=math.radians(36.9); U,V=np.array([math.cos(a),math.sin(a)]),np.array([-math.sin(a),math.cos(a)]); H=[]
for i in range(-40,120):
    for side in(0,1):
        v=i*27.0+side*11.4; u=-600.
        while u<3600:
            w=r.uniform(4.2,8.5); d=r.uniform(8.5,11); o=np.array([300.,1100.])+U*u+V*(v+(11.0-d if side==0 else 0)); q=[tuple(o+U*x+V*y) for x,y in((0,0),(w,0),(w,d),(0,d))]; u+=w+.05 if r.random()>.03 else w+r.uniform(5,16)
            if r.random()<.07 or not(120<o[0]<2300 and 1090<o[1]<3050) or not free.contains(Polygon(q)): continue
            H.append([[[round(x,1),round(y,1)] for x,y in q],round(3.5*r.choice((2,3,3,3,4,4,5))+.6,1)])
T=[]
def scat(G,n,dm,k0,k1):
    x0,y0,x1,y1=G.bounds; g=prep(G); S=[]; m=0; cell={}
    while m<n*60 and len(S)<n:
        m+=1; p=(r.uniform(x0,x1),r.uniform(y0,y1)); k=(int(p[0]//dm),int(p[1]//dm))
        if k in cell or not g.contains(Point(p)): continue
        cell[k]=1; S.append((round(p[0],1),round(p[1],1),round(r.uniform(k0,k1),2)))
    return S
T+=scat((W&water.buffer(36))-water.buffer(2)-B,420,7,.6,1.15)
for g in E: T+=scat((g&water.buffer(60))-water.buffer(2)-B,260,8,.6,1.2); T+=scat(g-B-water.buffer(60),260,14,.7,1.2)
print('nha',len(H),'cay',len(T)); json.dump(dict(houses=H,trees=T),open('../data/melinh/bt_fill.json','w'))
