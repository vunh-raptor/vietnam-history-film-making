"""Metadata pano Mapillary doc Ton Duc Thang -> cau Ba Son: data/melinh/corr_meta.json (luu dan)."""
import json,concurrent.futures as cf,datetime,collections,numpy as np,threading
from mapillary import *
P=[(8,-200),(5,-100),(8,0),(20,100),(45,220),(75,340),(100,450),(130,560),(100,640),(30,700),(-60,780),(-150,860)]; Q=[(110,620),(205,555),(300,500),(400,445),(500,390),(600,330)]
def pts(L,st=30):
    r=[]
    for a,b in zip(L,L[1:]):
        n=max(1,int(np.hypot(b[0]-a[0],b[1]-a[1])/st)); r+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)]
    return r+[L[-1]]
ims={}; lk=threading.Lock()
def one(p):
    lo=LO+p[0]/(111320*math.cos(math.radians(LA))); la=LA+p[1]/110574; d=.00016
    try: r=get('images',fields=F,bbox=f'{lo-d:.7f},{la-d:.7f},{lo+d:.7f},{la+d:.7f}',limit=500,is_pano='true')['data']
    except BaseException as e: print('ERR',p,str(e)[:100],flush=True); return
    with lk: [ims.__setitem__(i['id'],i) for i in r]
    print(tuple(round(v) for v in p),len(r),flush=True)
with cf.ThreadPoolExecutor(6) as x: list(x.map(one,pts(P)+pts(Q)))
json.dump(list(ims.values()),open(OUT/'corr_meta.json','w'))
S=collections.defaultdict(list)
for i in ims.values(): S[i['sequence']].append(i)
print(len(ims))
for s,l in sorted(S.items(),key=lambda x:-len(x[1]))[:40]:
    p=[xy(j.get('computed_geometry',j['geometry'])['coordinates']) for j in l]; i=l[0]
    print(s,len(l),datetime.date.fromtimestamp(i['captured_at']/1000),i['width'],'x',round(min(a for a,b in p)),round(max(a for a,b in p)),'y',round(min(b for a,b in p)),round(max(b for a,b in p)),i.get('quality_score'))
