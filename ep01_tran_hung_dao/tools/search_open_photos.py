"""Search openly licensed photos of the statue (Wikimedia Commons, Openverse = Flickr CC and others) -> data/melinh/web_found.json"""
import json,time,urllib.request,urllib.parse
from mapillary import OUT
def j(u,**q):
    for k in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u+'?'+urllib.parse.urlencode(q),headers={'User-Agent':'film-research/1.0'}),timeout=60))
        except Exception as e: print('ERR',u[8:30],e); time.sleep(8)
    return {}
R={}
def commons(src,**q):
    d=j('https://commons.wikimedia.org/w/api.php',action='query',format='json',prop='imageinfo',iiprop='url|size|extmetadata',iiurlwidth=400,**q)
    for p in d.get('query',{}).get('pages',{}).values():
        if 'imageinfo' not in p: continue
        i=p['imageinfo'][0]; m=i.get('extmetadata',{}); g=lambda k:str(m.get(k,{}).get('value',''))
        R[i['url']]=dict(src=src,title=p['title'],w=i['width'],h=i['height'],lic=g('LicenseShortName'),by=g('Artist')[:200],date=g('DateTimeOriginal')[:20],thumb=i.get('thumburl'),page=i['descriptionurl'])
for q in ['Tran Hung Dao statue Ho Chi Minh City','Tran Hung Dao statue Saigon','Tran Hung Dao monument','Me Linh Square','Tượng Trần Hưng Đạo','Công trường Mê Linh']:
    commons('commons',generator='search',gsrsearch=q,gsrnamespace=6,gsrlimit=40)
    d=j('https://api.openverse.org/v1/images/',q=q,page_size=20)
    for i in d.get('results',[]): R.setdefault(i['url'],dict(src=i['source'],title=i['title'],w=i.get('width'),h=i.get('height'),lic=i['license']+' '+str(i['license_version']),by=i.get('creator'),date='',thumb=i['thumbnail'],page=i['foreign_landing_url']))
    time.sleep(3)
commons('commons-geo',generator='geosearch',ggscoord='10.77531|106.70648',ggsradius=250,ggslimit=100,ggsnamespace=6)
L=[dict(url=u,**v) for u,v in R.items()]; json.dump(L,open(OUT/'web_found.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
for n,x in enumerate(L): print(n,x['src'],x['w'],x['h'],x['lic'],'|',(x['title'] or '')[:80])
