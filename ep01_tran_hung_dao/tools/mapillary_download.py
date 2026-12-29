"""Download originals of given image ids (Mapillary, CC BY-SA) -> data/melinh/img/<id>.jpg + sources.json (creator, for credits)
   python tools/mapillary_download.py [thumb_2048_url|thumb_original_url|thumb_1024_url] id id ..."""
import sys,json,urllib.request,concurrent.futures as cf; from mapillary import get,OUT
f=sys.argv[1]; D=OUT/('img' if 'orig' in f else f.split('_')[1]); D.mkdir(exist_ok=True); S=OUT/'sources.json'
src=json.load(open(S)) if S.exists() else {}
def one(i):
    r=get(i,fields=f+',creator,captured_at,sequence'); p=D/(i+'.jpg')
    if not p.exists(): p.write_bytes(urllib.request.urlopen(r[f],timeout=120).read())
    return i,{'creator':r.get('creator',{}).get('username'),'captured_at':r['captured_at'],'sequence':r['sequence']},p.stat().st_size
with cf.ThreadPoolExecutor(4) as x:
    for i,s,n in x.map(one,sys.argv[2:]): src[i]=s; print(i,n)
json.dump(src,open(S,'w'),indent=1)
