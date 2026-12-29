"""python fetch_tiles.py [dem|img|bm|osm|vii:YYYY-MM-DD ...] : tai manh ban do quanh vi tri (goc) theo tung bac phong, chi du cho ban do log-polar. Manh da co khong tai lai."""
import sys,os,math,json,time,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); LA,LO=20.9362,106.7805      # goc tam (bai coc Yen Giang, xem place.json neu da chinh)
if os.path.exists(H+'/place.json'): _p=json.load(open(H+'/place.json')); LA,LO=_p['lat'],_p['lon']
RES0=156543.034*math.cos(math.radians(LA)); PX=2*math.pi/8192; UA={'User-Agent':'vn-history-film/0.1'}
SRC=dict(dem=('https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png','png',range(3,14)),
 img=('https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg','jpg',range(6,15)),
 bm=('https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_NextGeneration/default/2004-04/GoogleMapsCompatible_Level8/{z}/{y}/{x}.jpeg','jpg',range(3,9)))
def tx(lat,lon,z): n=2**z; return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
def need(z,zmin,zmax):      # o vuong bao vong tron ban kinh ma o do 1 diem anh tile = 1 diem anh log-polar
    n=2**z; d=RES0/2**z/PX*1.05
    if z==zmin or d>9e6: return [(x,y) for x in range(n) for y in range(n)] if z<=5 else None
    k=d/(RES0/2**z*256); cx,cy=tx(LA,LO,z); return [(x%n,y) for x in range(int(cx-k),int(cx+k)+1) for y in range(max(0,int(cy-k*1.6)),min(n,int(cy+k*1.6)+1))]
def get(a):
    u,p=a
    if os.path.exists(p) and os.path.getsize(p)>0: return 1
    os.makedirs(os.path.dirname(p),exist_ok=True)
    for t in range(4):
        try:
            b=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read(); open(p,'wb').write(b); return 1
        except urllib.error.HTTPError as e:
            if e.code in(404,400): return 0
            time.sleep(2+3*t)
        except Exception: time.sleep(2+3*t)
    return 0
def pull(name,url,ext,zs):
    J=[]
    for z in zs:
        q=need(z,min(zs) if name!='img' else -1,max(zs)) or []; J+=[(url.format(z=z,x=x,y=y),f'{H}/tiles/{name}/{z}/{x}_{y}.{ext}') for x,y in q]
    with ThreadPoolExecutor(8) as ex: r=list(ex.map(get,J))
    print(name,'manh',len(J),'co',sum(r),flush=True)
for a in sys.argv[1:]:
    if a in SRC: pull(a,*SRC[a])
    elif a.startswith('vii:'): d=a[4:]; pull('vii_'+d,'https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_SNPP_CorrectedReflectance_TrueColor/default/'+d+'/GoogleMapsCompatible_Level9/{z}/{y}/{x}.jpg','jpg',range(3,10))
    elif a=='osm':
        for nm,q in(('water','(way["natural"="water"](20.70,106.45,21.12,107.15);relation["natural"="water"](20.70,106.45,21.12,107.15);way["waterway"="riverbank"](20.70,106.45,21.12,107.15);way["natural"="coastline"](20.5,106.3,21.3,107.6););out geom;'),('river','(way["waterway"~"river|canal"](20.70,106.2,21.25,107.15););out geom;'),('place','(node["place"](20.80,106.65,21.05,106.95););out;')):
            for h in('overpass-api.de','overpass.kumi.systems','overpass.private.coffee'):
                try:
                    b=urllib.request.urlopen(urllib.request.Request(f'https://{h}/api/interpreter',data=urllib.parse.urlencode({'data':'[out:json][timeout:170];'+q}).encode(),headers=UA),timeout=200).read(); j=json.loads(b); open(f'{H}/data/osm_{nm}.json','wb').write(b); print('osm',nm,len(j['elements']),flush=True); break
                except Exception as e: print(h,str(e)[:80],flush=True)
