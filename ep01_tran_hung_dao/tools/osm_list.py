import json,math,collections,pathlib
D=pathlib.Path(__file__).resolve().parents[1]/'data'/'melinh'
la0,lo0=10.77546,106.70665
def xy(p): return round((p['lon']-lo0)*111320*math.cos(math.radians(la0))),round((p['lat']-la0)*110574)
if (D/'osm.json').read_bytes()[:1]==b'{':
  for e in json.load(open(D/'osm.json',encoding='utf8'))['elements']:
    t=e.get('tags',{})
    if e['type']=='node':
        if any(k in t for k in('historic','tourism','memorial','man_made')): print('N',xy(e),dict(list(t.items())[:6]))
        continue
    if not t: continue
    g=e.get('geometry') or [p for m in e['members'] for p in m.get('geometry',[])]
    q=[xy(p) for p in g]; r=min(math.hypot(*p) for p in q)
    k=('name','building','building:levels','height','highway','lanes','leisure','natural','historic','tourism','landuse','place')
    if ('building' in t and (r<130 or 'name' in t)) or ('building' not in t and r<90): print(e['id'],round(r),q[:7],{a:t[a] for a in k if a in t})
im=json.load(open(D/'mly_meta.json'))
print('no computed pose:',sum('computed_geometry' not in i for i in im),'of',len(im)); print('clusters',collections.Counter(i.get('merge_cc') for i in im).most_common(5))
