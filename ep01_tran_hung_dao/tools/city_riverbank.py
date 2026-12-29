"""city.json -> city_nat.json: keo bo song Ton Duc Thang (y 118-498) ve sat lan can that (bo via + 4,2 m), do tren pano t07, t09. OSM ve bo cach 10-13 m."""
import json,numpy as np
from shapely.geometry import Polygon,LineString,Point
P='../data/melinh/city.json'; d=json.load(open(P))
def cr(L,y): return sorted(a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]) for q in L for a,b in zip(q,q[1:]) if (a[1]>y)!=(b[1]>y))
K=[];S=[]
for y in range(118,499,4):
    s=[x for x in cr(d['shore'],y) if abs(x-(38.3+(y-110)*.281))<5]
    if not s: continue
    k=[x for x in cr(d['kerb'],y) if s[0]-15<x<s[0]-6]
    if k: K.append((y,max(k))); S.append((y,s[0]))
y=[a for a,_ in K]; k=np.array([b for _,b in K]); m=np.array([np.median(k[max(0,i-2):i+3]-np.interp(np.array(y[max(0,i-2):i+3]),y,np.poly1d(np.polyfit(y,k,3))(y))) for i in range(len(k))])+np.poly1d(np.polyfit(y,k,3))(y); print('lech bo via',abs(m-k).max().round(2)); W=4.2
R=[(a+W,b) for a,b in zip(k,y)]; cut=Polygon(R+[(b+3,a) for a,b in S][::-1]).buffer(0)
def polys(g): return [g] if g.geom_type=='Polygon' else [p for p in getattr(g,'geoms',[]) if p.geom_type=='Polygon']
for n in('far','walk','yard','grass'):
    o=[]
    for r in d[n]:
        g=Polygon(r[0],[h for h in r[1:] if len(h)>2]).buffer(0)
        if not g.intersects(cut): o.append(r); continue
        for p in polys(g.difference(cut)):
            if p.area>.3: o.append([list(map(list,p.exterior.coords[:-1]))]+[list(map(list,h.coords[:-1])) for h in p.interiors])
    d[n]=o
big=cut.buffer(1.5); sh=[]
for q in d['shore']:
    g=LineString(q).difference(big)
    for p in ([g] if g.geom_type=='LineString' else getattr(g,'geoms',[])):
        if p.length>1: sh.append(list(map(list,p.coords)))
sh.append([[S[0][1],S[0][0]]]+[list(p) for p in R]+[[S[-1][1],S[-1][0]]]); d['shore']=sh
d['trees']=[t for t in d['trees'] if not cut.contains(Point(t[0],t[1]))]; d['lamps']=[t for t in d['lamps'] if not cut.contains(Point(t[0],t[1]))]
d['tdt']=[[b,float(a)] for a,b in zip(k,y)]; json.dump(d,open('../data/melinh/city_nat.json','w')); print('cat',round(cut.area),'m2',len(K))
