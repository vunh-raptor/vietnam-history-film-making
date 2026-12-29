"""Complete metadata: split a cell in four whenever the API may have cut it off."""
import json,concurrent.futures as cf
from mapillary import *
ims={}
def cell(w,s,e,n,k=0):
    r=get('images',fields=F,bbox=f'{w:.7f},{s:.7f},{e:.7f},{n:.7f}',limit=2000)['data']
    for i in r: ims[i['id']]=i
    if len(r)>=900 and k<6:
        a,b=(w+e)/2,(s+n)/2
        for c in((w,s,a,b),(a,s,e,b),(w,b,a,n),(a,b,e,n)): cell(*c,k+1)
d=.0002; J=[(LO+x*d,LA+y*d,LO+(x+1)*d,LA+(y+1)*d) for x in range(-6,6) for y in range(-6,6)]
with cf.ThreadPoolExecutor(6) as x: list(x.map(lambda c:cell(*c),J))
for k in('636136145225989','817456283232810'): print(k, k in ims); ims.setdefault(k,get(k,fields=F))
json.dump(list(ims.values()),open(OUT/'mly_meta.json','w'))
P=[i for i in ims.values() if i['is_pano']]
print('total',len(ims),'panos',len(P),'no computed',sum('computed_geometry' not in i for i in ims.values()))
