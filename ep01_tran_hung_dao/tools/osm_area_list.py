import json,math,collections,pathlib,numpy as np
D=pathlib.Path(__file__).resolve().parents[1]/'data'/'melinh'
E=json.load(open(D/'osm3/all.json',encoding='utf8'))['elements']
def xy(p): return ((p['lon']-106.70665)*111320*math.cos(math.radians(10.77546))+1.5,(p['lat']-10.77546)*110574+2.5)
c=collections.Counter()
for e in E:
    t=e.get('tags',{}); c[next((k+('='+t[k] if k in('natural','highway','leisure','landuse','man_made') else '') for k in('building','building:part','highway','natural','leisure','landuse','man_made','bridge','waterway','barrier') if k in t),'?')]+=1
print(c)
for e in E:
    t=e.get('tags',{}); g=e.get('geometry') or [p for m in e.get('members',[]) for p in m.get('geometry',[])]
    if not g: continue
    q=np.array([xy(p) for p in g if p]); m=q.mean(0); s=np.ptp(q,axis=0)
    if ('building' in t or 'building:part' in t) and ('name' in t or float((t.get('building:levels') or '0').split(';')[0] or 0)>14 or 'height' in t): print('B',e['type'][0],e['id'],m.round().astype(int),s.round().astype(int),{k:t[k] for k in('name','height','min_height','building:levels','building:part','roof:shape','building:colour','building:material') if k in t})
    elif 'bridge' in t or 'man_made' in t or t.get('natural')=='water' : print('X',e['id'],m.round().astype(int),s.round().astype(int),{k:v for k,v in list(t.items())[:9]})
