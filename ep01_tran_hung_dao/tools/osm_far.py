"""OSM: Landmark 81, Vinhomes Central Park, Saigon Pearl, Golden River, Thu Thiem -> data/melinh/osm_far.json (toa do met cua canh)."""
import json,math,time,urllib.request,urllib.parse
LO,LA=106.70665,10.77546; SX,SY=1.5,2.5
Q='''[out:json][timeout:90];(way["building"](10.785,106.708,10.803,106.728);way["building:part"](10.785,106.708,10.803,106.728);relation["building"](10.785,106.708,10.803,106.728);way["building"](10.770,106.708,10.785,106.720);way["building:part"](10.770,106.708,10.785,106.720););out body geom;'''
for u in('https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter'):
    try: r=json.loads(urllib.request.urlopen(urllib.request.Request(u,data=urllib.parse.urlencode({'data':Q}).encode(),headers={'User-Agent':'film-research/1.0'}),timeout=150).read()); break
    except Exception as e: print(u,e); time.sleep(5)
o=[]
for e in r['elements']:
    g=e.get('geometry') or next((m['geometry'] for m in e.get('members',[]) if m.get('role')=='outer' and 'geometry' in m),None)
    if not g: continue
    q=[[round((p['lon']-LO)*111320*math.cos(math.radians(LA))+SX,2),round((p['lat']-LA)*110574+SY,2)] for p in g]; o.append(dict(id=e['id'],q=q[:-1] if q[0]==q[-1] else q,t=e.get('tags',{})))
json.dump(o,open('data/melinh/osm_far.json','w',encoding='utf8'),ensure_ascii=False); print(len(o))
import statistics as S
for b in sorted(o,key=lambda b:-float(''.join(c for c in b['t'].get('height','0') if c in '0123456789.') or 0)-3.4*float((b['t'].get('building:levels') or '0').split(';')[0] or 0)*('height' not in b['t']))[:110]:
    xs=[p[0] for p in b['q']]; ys=[p[1] for p in b['q']]; print(b['id'],round(S.mean(xs)),round(S.mean(ys)),f'{max(xs)-min(xs):.0f}x{max(ys)-min(ys):.0f}',len(b['q']),{k:v.encode('ascii','replace').decode() for k,v in b['t'].items() if k in('name','height','building:levels','min_height','building:min_level','building:part','roof:shape','start_date')})
