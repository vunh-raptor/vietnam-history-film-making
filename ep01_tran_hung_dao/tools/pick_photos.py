from photo_pose import *
import collections,datetime
T=np.array([-18.5,-16.9,15.]);B=np.array([-18,-16.9,2.])
c=[]
for i in M.values():
    p=project(i,T);q=project(i,B)
    if not p or not q: continue
    if not i['is_pano'] and not(.03<p[0]<.97 and .02<p[1]<.98 and -.1<q[1]<1.1): continue
    d=math.hypot(*(C(i)-T)[:2])
    if d<7 or d>60: continue
    px=abs(p[1]-q[1])*i['height']      # pixels spanned by 13 m
    az=math.degrees(math.atan2(*(C(i)-T)[:2]))%360
    c.append((az,px,d,i))
print('views',len(c),'flat',sum(not x[3]['is_pano'] for x in c))
b=collections.defaultdict(list)
for x in c: b[int(x[0]//15)].append(x)
sel=[]
for k in range(24):
    l=sorted(b[k],key=lambda x:-x[1]*(x[3].get('quality_score') or .5)); print(k*15,len(l),[(round(x[1]),round(x[2]),'P' if x[3]['is_pano'] else 'f',datetime.date.fromtimestamp(x[3]['captured_at']/1000).year) for x in l[:4]])
    s=set()
    for x in l:
        if x[3]['sequence'] in s: continue
        s.add(x[3]['sequence']); sel.append(x)
        if len(s)==2: break
json.dump([(x[3]['id'],x[0],x[1]) for x in sel],open(OUT/'statue_views.json','w'))
