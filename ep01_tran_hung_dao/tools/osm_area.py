import json,math,pathlib,numpy as np
D=pathlib.Path(__file__).resolve().parents[1]/'data'/'melinh'
E=json.load(open(D/'osm3/all.json',encoding='utf8'))['elements']
def xy(p): return ((p['lon']-106.70665)*111320*math.cos(math.radians(10.77546))+1.5,(p['lat']-10.77546)*110574+2.5)
def outers(e,role='outer'):
    if e['type']=='way':
        g=e.get('geometry') or []; return [[xy(p) for p in g]] if len(g)>3 and g[0]==g[-1] else []
    segs=[[(p['lon'],p['lat']) for p in m['geometry'] if p] for m in e.get('members',[]) if m['type']=='way' and m.get('role') in(role,'' if role=='outer' else role) and 'geometry' in m]; R=[]
    while segs:
        r=segs.pop(0)
        while r[0]!=r[-1]:
            for i,s in enumerate(segs):
                if s[0]==r[-1]: r=r+s[1:]; break
                if s[-1]==r[-1]: r=r+s[::-1][1:]; break
            else: break
            segs.pop(i)
        if len(r)>3: R.append([xy({'lon':a,'lat':b}) for a,b in r])
    return R
def num(v):
    try: return float(str(v).split()[0].split(';')[0].replace(',','.'))
    except Exception: return 0
def height(t): return num(t.get('height')) or 3.6*num(t.get('building:levels'))
