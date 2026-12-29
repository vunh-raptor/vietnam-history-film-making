"""Tim + tai anh Commons theo tu khoa / toa do -> data/melinh/lm81; bang anh sheet.jpg"""
import json,re,urllib.parse,sys,importlib.util,pathlib,cv2,numpy as np
D=pathlib.Path('data/melinh/lm81'); src=open('tools/commons_landmark81.py',encoding='utf8').read().split('P={}')[0].replace('__file__',"'"+str(pathlib.Path('tools/x.py').resolve()).replace('\\','/')+"'"); exec(src); D=pathlib.Path('data/melinh/lm81')
S=json.load(open(D/'sources.json',encoding='utf8')) if (D/'sources.json').exists() else {}; P={}
B=dict(action='query',format='json',prop='imageinfo',iiprop='url|size|extmetadata',iiurlwidth=1280)
J=[dict(B,generator='search',gsrsearch=q,gsrnamespace=6,gsrlimit=30) for q in('intitle:"Landmark 81"','Landmark 81 skyscraper Saigon river','Thu Thiem skyline','The Metropole Thu Thiem','Empire City Thu Thiem','Saigon skyline from Thu Thiem 2024','Ho Chi Minh City skyline river 2023 bridge Ba Son')]
J+=[dict(B,generator='categorymembers',gcmtitle=c,gcmtype='file',gcmlimit=60) for c in('Category:Landmark 81','Category:Vinhomes Golden River','Category:Ba Son Bridge','Category:Thủ Thiêm Bridge 2','Category:Thủ Thiêm')]
J+=[dict(B,generator='geosearch',ggscoord=f'{a}|{o}',ggsradius=r,ggsnamespace=6,ggslimit=60) for a,o,r in((10.795,106.7218,500),(10.7785,106.7125,500),(10.782,106.7085,350))]
for q in J:
    try:
        for p in json.loads(fetch('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(q))).get('query',{}).get('pages',{}).values(): P[p['title']]=p
    except Exception as e: print('loi',e)
new=[]
for t,p in P.items():
    if 'imageinfo' not in p or not re.search(r'\.(jpe?g|png)$',t,re.I): continue
    i=p['imageinfo'][0]; m=i['extmetadata']; g=lambda k:re.sub('<[^>]+>','',str(m.get(k,{}).get('value',''))); k='c%d'%p['pageid']; S[k]=dict(title=t,by=g('Artist')[:100],lic=g('LicenseShortName'),date=g('DateTimeOriginal')[:20],page=i['descriptionurl'],url=i.get('thumburl') or i['url']); new.append(k)
json.dump(S,open(D/'sources.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
for k in new: print(k,S[k]['date'][:10],S[k]['title'][5:95].encode('ascii','replace').decode())
