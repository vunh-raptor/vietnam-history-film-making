import collections,subprocess,sys,zlib,urllib.request
from photo_pose import *
A=M['636136145225989']; cc=A['merge_cc']
near=lambda i,r:np.hypot(*(C(i)-[-5,0,0])[:2])<r
P=[i for i in M.values() if i['is_pano'] and near(i,75)]
print('panos',len(P),collections.Counter((i['merge_cc'],i['sequence'][:6]) for i in P).most_common(20))
same=[i['id'] for i in P if i['merge_cc']==cc]; print('same cluster panos',len(same))
# statue views: many sequences per 15 degree bin
T=np.array([-18.5,-16.9,15.]);b=collections.defaultdict(list)
for i in M.values():
    if i['is_pano']: continue
    p=project(i,T);q=project(i,(-18,-16.9,2.))
    if not p or not q or not(.12<p[0]<.88 and .08<p[1]<.95): continue
    d=math.hypot(*(C(i)-T)[:2]); 
    if 9<d<75: b[int(math.degrees(math.atan2(*(C(i)-T)[:2]))%360//15)].append((abs(p[1]-q[1])*i['height']*(i.get('quality_score') or .4),i))
sel=[]
for k,l in sorted(b.items()):
    s=set()
    for v,i in sorted(l,key=lambda x:-x[0]):
        if i['sequence'] in s: continue
        s.add(i['sequence']); sel.append((i['id'],k*15,v))
        if len(s)>=5: break
print('statue candidates',len(sel)); json.dump(sel,open(OUT/'statue_views.json','w'))
subprocess.run([sys.executable,'mapillary_download.py','thumb_original_url',*same],stdout=subprocess.DEVNULL)
subprocess.run([sys.executable,'mapillary_download.py','thumb_original_url',*[s[0] for s in sel]],stdout=subprocess.DEVNULL)
from mapillary import get
for k in('636136145225989','817456283232810'):
    r=get(k,fields='sfm_cluster,mesh'); 
    for n in('sfm_cluster','mesh'):
        if n in r and r[n].get('url'):
            raw=urllib.request.urlopen(r[n]['url'],timeout=120).read(); (OUT/f'{n}_{k}.bin').write_bytes(raw); print(n,k,r[n].get('id'),len(raw),raw[:4])
