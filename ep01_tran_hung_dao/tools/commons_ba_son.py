import json,re,time,urllib.request,urllib.parse,urllib.error,pathlib
D=pathlib.Path(__file__).resolve().parents[1]/'data/melinh/bason'; D.mkdir(exist_ok=True); UA={'User-Agent':'film-research/1.0'}
def fetch(u):
    for k in range(6):
        try: time.sleep(3); return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=120).read()
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            time.sleep(int(e.headers.get('Retry-After') or 20*(k+1))+2)
    raise RuntimeError('rate limited')
P={}
def api(**q):
    return json.loads(fetch('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',prop='imageinfo',iiprop='url|size|extmetadata',iiurlwidth=1280,**q)))).get('query',{}).get('pages',{}).values()
for q in('Ba Son Bridge','cầu Ba Son','Thu Thiem 2 bridge','cầu Thủ Thiêm 2','Vinhomes Golden River','Tôn Đức Thắng street Ho Chi Minh','Bạch Đằng wharf Saigon','Saigon river skyline 2023','Le Meridien Saigon','Ba Son metro'):
    for p in api(generator='search',gsrsearch=q,gsrnamespace=6,gsrlimit=25): P[p['title']]=p
S={}
for t,p in P.items():
    if 'imageinfo' not in p or not re.search(r'\.(jpe?g|png)$',t,re.I): continue
    i=p['imageinfo'][0]; m=i['extmetadata']; g=lambda k:re.sub('<[^>]+>','',str(m.get(k,{}).get('value','')))
    S['c%d'%p['pageid']]=dict(title=t,by=g('Artist')[:100],lic=g('LicenseShortName'),date=g('DateTimeOriginal')[:20],page=i['descriptionurl'],url=i.get('thumburl') or i['url'])
json.dump(S,open(D/'sources.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
for k,v in S.items(): print(k,v['date'][:10],v['title'][5:95])
