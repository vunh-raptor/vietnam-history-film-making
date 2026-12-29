"""Named statue photos from Commons -> data/melinh/commons (honours Retry-After)."""
import json,re,time,urllib.request,urllib.parse,urllib.error
from mapillary import OUT
D=OUT/'commons'; UA={'User-Agent':'film-research/1.0'}; S=json.load(open(D/'sources.json',encoding='utf8')) if (D/'sources.json').exists() else {}
def fetch(u):
    for k in range(4):
        try: time.sleep(5); return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=120).read()
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            w=int(e.headers.get('Retry-After') or 60); print('wait',w,flush=True); time.sleep(w+2)
T=['General Tran Hung Dao Statue, Ho Chi Minh City (or Saigon).jpg','Statue of Tran Hung Dao, Ho Chi Minh City, Vietnam.jpg','Tranhungdaosta.jpg','Tranhungdaostatem.jpg','Tuong tran hung Dao saigon , duong Ton Duc Thang-Bến Nghé, Quận 1, TPHCM, Vietnam - panoramio.jpg','VAS037761 Monument to Vietnamese hero Trang Hung Dao, downtown Saigon.jpg','Vietnam & Cambodia (3337571764).jpg','Bến Nghé, District 1, Ho Chi Minh, Vietnam - panoramio (24).jpg','Bến Nghé, District 1, Ho Chi Minh, Vietnam - panoramio (4).jpg','Bến Nghé, District 1, Ho Chi Minh, Vietnam - panoramio (18).jpg']
f=OUT/'web_found.json'
if f.exists(): T+=[x['title'][5:] for x in json.load(open(f,encoding='utf8')) if re.search(r'Tuong|Tượng đài Trần|Cong truong Me Linh|Công trường Mê',x['title']) and not re.search('Westminster|California|San Jos',x['title'])]
T=list(dict.fromkeys(T)); d=json.loads(fetch('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',prop='imageinfo',iiprop='url|size|extmetadata',titles='|'.join('File:'+t for t in T[:50])))))
for p in d['query']['pages'].values():
    if 'imageinfo' not in p: print('missing',p['title']); continue
    i=p['imageinfo'][0]; m=i['extmetadata']; g=lambda k:re.sub('<[^>]+>','',str(m.get(k,{}).get('value',''))); fn='c%d.jpg'%p['pageid']
    if not (D/fn).exists(): b=fetch(i['url']); (D/fn).write_bytes(b) if b else print('FAILED',fn)
    S[fn]=dict(title=p['title'],by=g('Artist')[:120],lic=g('LicenseShortName'),date=g('DateTimeOriginal')[:20],page=i['descriptionurl'],pano=False); print(fn,i['width'],i['height'],p['title'][:70],flush=True); json.dump(S,open(D/'sources.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
