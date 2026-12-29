"""Chon va tai pano doc tuyen -> data/melinh/corr/<id>.jpg, corr_sel.json"""
import json,urllib.request,concurrent.futures as cf
from mapillary import *; import numpy as np
from corridor_line import P,Q,pts
M=[i for i in json.load(open(OUT/'corr_meta.json')) if 'computed_geometry' in i and 'computed_rotation' in i and (i.get('quality_score') or 0)>.6 and i['captured_at']>1.695e12]
C=np.array([xy(i['computed_geometry']['coordinates']) for i in M]); sel=[]
for tag,L,st in(('t',P,42),('b',Q,55)):
    for n,p in enumerate(pts(L,st)):
        d=np.hypot(*(C-p).T)-np.array([(m['quality_score']-.8)*20+(m['captured_at']-1.695e12)/2e9*1 for m in M]); k=int(d.argmin())
        if M[k]['id'] not in [s['id'] for s in sel]: sel.append({**M[k],'tag':f'{tag}{n:02d}'})
D=OUT/'corr'; D.mkdir(exist_ok=True)
def g(i):
    f=D/(i['id']+'.jpg')
    if not f.exists(): f.write_bytes(urllib.request.urlopen(get(i['id'],fields='thumb_original_url')['thumb_original_url'],timeout=120).read())
    r=get(i['id'],fields='creator'); i['creator']=r.get('creator'); return i
with cf.ThreadPoolExecutor(5) as x: sel=list(x.map(g,sel))
json.dump(sel,open(OUT/'corr_sel.json','w'))
for s in sel: print(s['tag'],s['id'],[round(v,1) for v in xy(s['computed_geometry']['coordinates'])],round(s.get('computed_altitude',0),1))
