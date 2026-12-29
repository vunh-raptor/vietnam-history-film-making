"""Anh 360 Mapillary moi (tu 6/2024) quanh Thu Thiem, Nguyen Huu Canh -> data/melinh/far_meta.json"""
import json,datetime,concurrent.futures as cf; from mapillary import *
def ll(x,y): return LO+(x-1.5)/(111320*math.cos(math.radians(LA))),LA+(y-2.5)/110574
J=[(x,y,x+110,y+110) for x in range(440,960,110) for y in range(60,560,110)]+[(x,y,x+130,y+130) for x in range(150,540,130) for y in range(880,1270,130)]
def one(b):
    a,c=ll(*b[:2]),ll(*b[2:])
    try: return get('images',fields=F,bbox=f'{a[0]},{a[1]},{c[0]},{c[1]}',is_pano='true',limit=1000)['data']
    except BaseException as e: return []
I={}
with cf.ThreadPoolExecutor(4) as x:
    for r in x.map(one,J):
        for i in r: I[i['id']]=i
json.dump(list(I.values()),open(OUT/'far_meta.json','w')); print(len(I)); S=collections.defaultdict(list)
for i in I.values(): S[i['sequence']].append(i)
for k,v in sorted(S.items(),key=lambda t:-max(i['captured_at'] for i in t[1]))[:25]:
    P=[xy(i['computed_geometry']['coordinates'] if i.get('computed_geometry') else i['geometry']['coordinates']) for i in v]; print(k[:8],datetime.date.fromtimestamp(v[0]['captured_at']/1000),len(v),[round(min(p[0] for p in P)),round(max(p[0] for p in P)),round(min(p[1] for p in P)),round(max(p[1] for p in P))],v[0]['width'])
