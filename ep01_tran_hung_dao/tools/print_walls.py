"""In so do tung mat tuong cua cac toa nha chinh (he toa do canh, da bu lech)."""
import json,math,sys; sys.stdout.reconfigure(encoding='utf8')
LA,LO=10.77546,106.70665
O=json.load(open('data/melinh/osm.json',encoding='utf8'))['elements']; W={e['id']:e for e in O if e['type']=='way'}
off={193142021:(0,3),193142016:(-3,1.5),741094458:(-1,0)}
for k in(193142021,193142016,741084351,402859385,1151203205,1151203210,193142025,165491082):
    q=[((p['lon']-LO)*111320*math.cos(math.radians(LA))+1.5+off.get(k,(0,0))[0],(p['lat']-LA)*110574+2.5+off.get(k,(0,0))[1]) for p in W[k]['geometry']][:-1]
    if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(q,q[1:]+q[:1]))<0:q=q[::-1]
    print(k,{t:v for t,v in W[k].get('tags',{}).items() if t in('name','height','building:levels')})
    for i,(a,b) in enumerate(zip(q,q[1:]+q[:1])):
        L=math.dist(a,b); print('  %d (%.1f,%.1f) L=%.1f n=(%.2f,%.2f)'%(i,*a,L,(b[1]-a[1])/L,-(b[0]-a[0])/L))
