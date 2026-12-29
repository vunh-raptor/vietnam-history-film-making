"""Anh tham khao Landmark 81, Golden River, Grand Marina tu Commons -> data/melinh/lm81 (chi de do/doi chieu)."""
import json,re,time,urllib.request,urllib.parse,urllib.error,pathlib
D=pathlib.Path(__file__).resolve().parents[1]/'data/melinh/lm81'; UA={'User-Agent':'film-research/1.0'}
def fetch(u):
    for k in range(5):
        try: time.sleep(1.5); return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            time.sleep(min(60,int(e.headers.get('Retry-After') or 15*(k+1)))+1)
    raise RuntimeError('rate limited')
P={}
for q in('Landmark 81','Landmark 81 tower Ho Chi Minh City','Vinhomes Golden River','Grand Marina Saigon','Saigon Marina IFC','Vinhomes Central Park'):
    u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',prop='imageinfo',iiprop='url|size|extmetadata',iiurlwidth=1280,generator='search',gsrsearch=q,gsrnamespace=6,gsrlimit=30))
    for p in json.loads(fetch(u)).get('query',{}).get('pages',{}).values(): P[p['title']]=p
S={}
for t,p in P.items():
    if 'imageinfo' not in p or not re.search(r'\.(jpe?g|png)$',t,re.I): continue
    i=p['imageinfo'][0]; m=i['extmetadata']; g=lambda k:re.sub('<[^>]+>','',str(m.get(k,{}).get('value','')))
    S['c%d'%p['pageid']]=dict(title=t,by=g('Artist')[:100],lic=g('LicenseShortName'),date=g('DateTimeOriginal')[:20],page=i['descriptionurl'],url=i.get('thumburl') or i['url'])
json.dump(S,open(D/'sources.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
for k,v in S.items(): print(k,v['date'][:10],v['title'][5:85].encode('ascii','replace').decode())
