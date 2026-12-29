"""Mapillary API: metadata of every image around Me Linh Square -> data/melinh/mly_meta.json. Token is read from .env, never printed."""
import json,math,pathlib,re,urllib.request,urllib.parse,urllib.error,collections
EP=pathlib.Path(__file__).resolve().parents[1]; OUT=EP/'data'/'melinh'; OUT.mkdir(parents=True,exist_ok=True)
def token():
    t=(EP.parent/'.env').read_text(encoding='utf-8-sig')
    m=re.search(r'MLY\|\d+\|\w+',t)
    if m: return m.group(0)
    for l in t.splitlines():
        if 'mapillary' in l.lower() and '=' in l: return l.split('=',1)[1].strip().strip('"\'')
    raise SystemExit('no Mapillary token found in .env')
def get(path,**q):
    r=urllib.request.Request('https://graph.mapillary.com/'+path+'?'+urllib.parse.urlencode(q),headers={'Authorization':'OAuth '+token()})
    try: return json.load(urllib.request.urlopen(r,timeout=90))
    except urllib.error.HTTPError as e: raise SystemExit(f'HTTP {e.code}: '+e.read().decode()[:300])
F='id,sequence,captured_at,camera_type,is_pano,width,height,geometry,computed_geometry,computed_compass_angle,compass_angle,computed_rotation,computed_altitude,camera_parameters,make,model,creator,merge_cc,quality_score'
LA,LO=10.77546,106.70665
def xy(g): return (g[0]-LO)*111320*math.cos(math.radians(LA)),(g[1]-LA)*110574
if __name__=='__main__':
    A=get('636136145225989',fields=F); B=get('817456283232810',fields=F)
    for n,i in(('A',A),('B',B)): print(n,{k:v for k,v in i.items() if k not in('creator',)})
    ims={}; d=.00065
    for a in(-1,0,1):
        for b in(-1,0,1):
            la,lo=LA+a*2*d/2,LO+b*2*d/2
            r=get('images',fields=F,bbox=f'{lo-d/2},{la-d/2},{lo+d/2},{la+d/2}',limit=2000)['data']
            for i in r: ims[i['id']]=i
    json.dump(list(ims.values()),open(OUT/'mly_meta.json','w'))
    print('images',len(ims)); S=collections.defaultdict(list)
    for i in ims.values(): S[i['sequence']].append(i)
    import datetime
    for s,l in sorted(S.items(),key=lambda x:-len(x[1])):
        i=l[0]; rr=min(math.hypot(*xy(j.get('computed_geometry',j['geometry'])['coordinates'])) for j in l)
        print(s,len(l),datetime.date.fromtimestamp(i['captured_at']/1000),'PANO' if i['is_pano'] else 'flat',i['width'],i['height'],i.get('model'),'min',round(rr),'m','<<A/B' if s in(A['sequence'],B['sequence']) else '')
