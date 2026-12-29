"""Download Commons photos: (1) every geotagged file within 120 m of the statue, (2) named statue photos -> data/melinh/commons/"""
import json,re,time,urllib.request,urllib.error,urllib.parse,cv2,numpy as np
from photo_pose import *
D=OUT/'commons'; D.mkdir(exist_ok=True); UA={'User-Agent':'film-research/1.0'}
def fetch(u):
    for k in range(6):
        try: time.sleep(6); return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=120).read()
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            w=int(e.headers.get('Retry-After') or 20*(k+1)); print('429, wait',w,flush=True); time.sleep(w+2)
    raise RuntimeError('still rate limited')
def api(**q):
    return json.loads(fetch('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',prop='imageinfo',iiprop='url|size|extmetadata',iiurlwidth=1600,**q)))).get('query',{}).get('pages',{}).values()
P={}
geo=json.loads(fetch('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',list='geosearch',gscoord='10.77531|106.70648',gsradius=170,gslimit=500,gsnamespace=6))))['query']['geosearch']
print('geo files',len(geo),flush=True)
ids=[str(g['pageid']) for g in geo]
for k in range(0,len(ids),50):
    for p in api(pageids='|'.join(ids[k:k+50])): P[p['title']]=p
for q in('intitle:"Hung Dao" Saigon','intitle:"Hung Dao" "Ho Chi Minh"','intitle:"Hưng Đạo" "Mê Linh"','"Me Linh" square statue Saigon','Bến Nghé panoramio tượng','insource:"Mê Linh" Trần Hưng Đạo tượng'):
    for p in api(generator='search',gsrsearch=q,gsrnamespace=6,gsrlimit=50): P[p['title']]=p
for p in api(titles='File:Statue of Tran Hung Dao, Ho Chi Minh City, Vietnam.jpg|File:Bến Nghé, District 1, Ho Chi Minh, Vietnam - panoramio (24).jpg'): P[p['title']]=p
S={}
json.dump(list(P.values()),open(OUT/'commons_meta.json','w',encoding='utf8'),ensure_ascii=False)
def prio(t):
    if 'Mapillary' not in t: return (0 if re.search('H[uư]ng [DĐ][aạ]o',t,re.I) else 2,0)
    g=re.search(r'\((\d+),',t); i=M.get(g.group(1)) if g else None
    return (3,999) if i is None else (1,float(np.hypot(*(C(i)-[0,10,0])[:2])))
todo=sorted(P.items(),key=lambda x:prio(x[0])); todo=[x for x in todo if prio(x[0])[0] in(0,2)]; print('to get',len(todo),flush=True)
for t,p in todo:
    if 'imageinfo' not in p or not re.search(r'\.jpe?g$',t,re.I) or re.search('Westminster|California|Giác Hải|Vĩnh Nghiêm|Nam Định|Nha Trang',t): continue
    i=p['imageinfo'][0]; m=i['extmetadata']; g=lambda k:re.sub('<[^>]+>','',str(m.get(k,{}).get('value','')))
    pano='Mapillary' in t; mid=re.search(r'\((\d+),',t); fn=(mid.group(1) if pano and mid else 'c%d'%p['pageid'])+'.jpg'; f=D/fn
    try:
        if not f.exists(): f.write_bytes(fetch(i['url'] if pano or i['width']<4200 else i.get('thumburl',i['url'])))
    except Exception as e: print('ERR',t[:50],e); continue
    print(fn,t[:70],flush=True); S[fn]=dict(title=t,by=g('Artist')[:120],lic=g('LicenseShortName'),date=g('DateTimeOriginal')[:20],page=i['descriptionurl'],pano=pano)
json.dump(S,open(D/'sources.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
print('panos',sum(s['pano'] for s in S.values()),'others',sum(not s['pano'] for s in S.values()))
W=[]
for n,s in S.items():
    if s['pano']: continue
    im=cv2.imread(str(D/n)); 
    if im is None: continue
    h,w=im.shape[:2]; k=280/max(h,w); im=cv2.resize(im,(int(w*k),int(h*k))); c=np.zeros((280,280,3),np.uint8); c[:im.shape[0],:im.shape[1]]=im; cv2.putText(c,n[:-4],(4,272),0,.5,(0,255,255),1); W.append(c)
while len(W)%9: W.append(np.zeros((280,280,3),np.uint8))
cv2.imwrite(str(OUT/'commons_sheet.jpg'),np.vstack([np.hstack(W[k:k+9]) for k in range(0,len(W),9)]))
