"""OSM (data/melinh/osm3/all.json) -> data/melinh/city.json: song, mat duong, bo via, via he, co, vach ke, cho trong cay, nha. Met, x dong, y bac."""
from osm_area import *; import random
from shapely.geometry import Polygon,LineString,Point,MultiPolygon,box
from shapely.ops import unary_union,linemerge
from shapely import STRtree
RAD=1080; BOX=box(-RAD,-RAD,RAD,RAD); HOLE=box(-92,-112,46,112)      # vung quang truong do tay
def P(r):
    p=Polygon(r); return p if p.is_valid else p.buffer(0)
T=lambda e:e.get('tags',{})
def poly(e):
    o=[P(r) for r in outers(e)]
    if not o: return None
    g=unary_union(o); i=[P(r) for r in outers(e,'inner')] if e['type']=='relation' else []
    return g.difference(unary_union(i)) if i else g
def polys(g):
    if g is None or g.is_empty: return []
    return [p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>1]
def out(g,d=2): return [[[[round(x,d),round(y,d)] for x,y in r.coords[:-1]] for r in(p.exterior,*p.interiors)] for p in polys(g)]
wat=unary_union([poly(e) for e in E if (T(e).get('natural')=='water') and poly(e) is not None and poly(e).area>3000]).intersection(box(-4000,-4000,4000,4000))
W0={'motorway':3.5,'trunk':3.5,'primary':3.4,'secondary':3.4,'tertiary':3.3,'residential':3.0,'unclassified':3.0}
R=[]; WAYS=[]; DECK=[]
for e in E:
    t=T(e); h=t.get('highway')
    if e['type']!='way' or not h or 'geometry' not in e or len(e['geometry'])<2: continue
    if t.get('tunnel')in('yes','covered') or t.get('area')=='yes': continue
    b=h.replace('_link',''); q=[xy(p) for p in e['geometry']]; ln=LineString(q)
    if b in W0:
        n=num(t.get('lanes')) or (2 if b!='residential' else 2); w=num(t.get('width')) or n*W0[b]+(1.0 if b in('primary','secondary') else .6)
        if b=='residential' and not t.get('lanes'): w=6.4
        if t.get('bridge') and t.get('layer','1')!='0':
            if 'Ba Son' not in t.get('name','') and 'Nhánh N' not in t.get('name',''): DECK.append((q,w,n))
            continue
        R.append(ln.buffer(w/2,cap_style='round',join_style='round')); WAYS.append(dict(q=q,w=w,n=int(n),o=t.get('oneway')=='yes',c=b,id=e['id'],name=t.get('name','')))
    elif b in('service','living_street') and t.get('service')!='parking_aisle': R.append(ln.buffer(1.9 if t.get('service') else 2.4))
# quang truong: mep tay/dong Ton Duc Thang do tren anh truc giao
wx=lambda y:np.interp(y,[-110,-48,-6,18,32,62,110],[-13,-8.2,-5.2,-1.2,.8,3.5,14]); ex=lambda y:np.interp(y,[-110,-70,-34,32,62,110],[4.6,7,10.4,15,17.4,29]); ys=np.arange(-110,111,4)
R.append(P([(wx(y),y) for y in ys]+[(ex(y),y) for y in ys[::-1]]))
road=unary_union(R).buffer(3,join_style='round').buffer(-6,join_style='round').buffer(3,join_style='round')      # bo goc vuot nut giao
road=unary_union([road,*[r.buffer(-.01) for r in R]]).simplify(.08)
land=BOX.difference(wat); blocks=land.difference(road); blocks=unary_union([p for p in polys(blocks) if p.area>6])
main=unary_union([LineString(w['q']).buffer(w['w']/2+5.0) for w in WAYS if w['c'] in('primary','secondary','tertiary')]+[LineString(w['q']).buffer(w['w']/2+2.6) for w in WAYS if w['c'] not in('primary','secondary','tertiary')])
sq=[e for e in E if e['id']==193085674]; SQ=poly(sq[0]).buffer(.6) if sq else Point(0,0)
blocks=blocks.difference(SQ.buffer(1.5))
KB=[]
for p in polys(blocks):
    for r in(p.exterior,*p.interiors):
        c=[(round(x,2),round(y,2)) for x,y in r.simplify(.05).coords]; c=c if (sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(c,c[1:]))>0)==(r is p.exterior or r.equals(p.exterior)) else c[::-1]
        KB.append(c)
WB=wat.buffer(.6); FR=BOX.buffer(-1.5).exterior.buffer(2); KB2=[]
for c in KB:
    cur=[c[0]]
    for a,b in zip(c,c[1:]):
        m=Point((a[0]+b[0])/2,(a[1]+b[1])/2)
        if WB.contains(m) or FR.contains(m):
            if len(cur)>1: KB2.append(cur)
            cur=[b]
        else: cur.append(b)
    if len(cur)>1: KB2.append(cur)
walk=blocks.intersection(main).simplify(.05); yard=blocks.difference(main).simplify(.05)
green=unary_union([poly(e) for e in E if (T(e).get('landuse')in('grass','forest','meadow','village_green') or T(e).get('leisure')in('park','garden','pitch') or T(e).get('natural')in('wood','scrub','grassland')) and poly(e) is not None])
paths=unary_union([LineString([xy(p) for p in e['geometry']]).buffer(1.3) for e in E if e['type']=='way' and T(e).get('highway')in('footway','path','pedestrian','steps') and 'geometry' in e and len(e['geometry'])>1 and T(e).get('footway')not in('crossing','sidewalk')])
# dai co ven song dong Ton Duc Thang (anh t08,t09,t12): co 2,6 m sat bo via
strip=LineString([(16+0,40),(24,77),(33,112),(47,166),(58,214),(82,303)]); 
TD=[w for w in WAYS if w['id'] in(1046359810,1010817386)]; ed=unary_union([LineString(w['q']).buffer(w['w']/2+3.0,single_sided=False) for w in TD]); river_side=P([(16,118),(24,118),(82,305),(100,340),(165,570),(200,560),(140,330),(60,118)])
bld=[]; seen=[]
for e in E:
    t=T(e)
    if not('building' in t or 'building:part' in t) or t.get('building')=='no': continue
    g=poly(e)
    if g is None or g.area<14 or g.distance(Point(0,0))>RAD: continue
    for p in polys(g):
        ho=height(t); bld.append(dict(id=e['id'],q=[[round(x,2),round(y,2)] for x,y in p.exterior.coords[:-1]],h=ho,mh=num(t.get('min_height')) or 3.6*num(t.get('building:min_level')),part='building:part' in t and 'building' not in t,k=t.get('building','part'),name=t.get('name',''),a=round(p.area)))
BL=unary_union([P(b['q']) for b in bld])
gr=unary_union([green.difference(paths),ed.intersection(river_side)]).intersection(blocks).difference(BL.buffer(.4)).difference(HOLE.intersection(box(-92,-112,8,112))).buffer(-.12)
for w in [w for w in WAYS if 0]: pass
# vach ke: tim lan, mep; bo trong nut giao
tree=STRtree([LineString(w['q']) for w in WAYS]); LANE=[];EDGE=[];CENT=[];MID=[]
from collections import defaultdict
nd=defaultdict(int)
for w in WAYS:
    for p in(w['q'][0],w['q'][-1]): nd[(round(p[0]),round(p[1]))]+=1
def dirs(w,p): 
    a,b=(w['q'][0],w['q'][1]) if math.dist(w['q'][0],p)<math.dist(w['q'][-1],p) else (w['q'][-1],w['q'][-2]); d=np.subtract(b,a); return d/max(1e-6,np.linalg.norm(d))
J=[]
allv=defaultdict(list)
for k,w in enumerate(WAYS):
    for p in w['q']: allv[(round(p[0],1),round(p[1],1))].append(k)
for p,ks in allv.items():
    if len(ks)<2: continue
    DR=[]
    for k in set(ks):
        q=WAYS[k]['q']; i=min(range(len(q)),key=lambda i:math.dist(q[i],p))
        for j in(i-1,i+1):
            if 0<=j<len(q): d=np.subtract(q[j],q[i]); DR.append(d/max(1e-6,np.linalg.norm(d)))
    if any(abs(a[0]*b[1]-a[1]*b[0])>.5 for a in DR for b in DR): J.append(Point(p).buffer(max(WAYS[k]['w'] for k in ks)/2+5))
JU=unary_union(J)
def sub(l):
    l=l.difference(JU).difference(HOLE); return [g for g in getattr(l,'geoms',[l]) if g.geom_type=='LineString' and g.length>5]
for w in WAYS:
    l=LineString(w['q']); 
    if w['c']=='residential' and w['w']<7: continue
    n=max(1,w['n']); lw=(w['w']-.8)/n
    if w['c'] in('primary','secondary','tertiary'):
        for i in range(n):
            g=l.offset_curve(w['w']/2-.4-lw*(i+.5))
            for x in getattr(g,'geoms',[g]):
                x=x.difference(HOLE)
                for x in getattr(x,'geoms',[x]):
                    if x.length>8: MID.append([[round(a,2),round(b,2)] for a,b in x.simplify(.1).coords])
    for i in range(1,n):
        o=-w['w']/2+.4+lw*i; g=l.offset_curve(-o)
        for x in sub(g): (CENT if (not w['o'] and i*2==n) else LANE).append([[round(a,2),round(b,2)] for a,b in x.coords])
    if w['c'] in('primary','secondary'):
        for sgn in(-1,1):
            for x in sub(l.offset_curve(sgn*(w['w']/2-.35))):
                m=x.interpolate(.5,normalized=True)
                if road.buffer(-1.2).contains(m): continue      # hai chieu ghep sat: bo vach mep giua
                EDGE.append([[round(a,2),round(b,2)] for a,b in x.coords])
ZE=[]
for e in E:
    if T(e).get('footway')=='crossing' and 'geometry' in e and len(e['geometry'])>1:
        l=LineString([xy(p) for p in e['geometry']]).intersection(road.buffer(-.4))
        for g in getattr(l,'geoms',[l]):
            if g.geom_type=='LineString' and 4<g.length<40 and not g.intersects(HOLE): ZE.append([[round(a,2),round(b,2)] for a,b in(g.coords[0],g.coords[-1])])
# cho trong cay: cay OSM + hang cay deu tren via he cac duong (khoang 9 m), tranh nha, nut giao
rng=random.Random(4); TREE=[[*[round(v,2) for v in xy(e)],'osm'] for e in E if T(e).get('natural')=='tree' and e['type']=='node']; clear=BL.buffer(1.6); wb=walk.buffer(-.55); pts=[(a,b) for a,b,_ in TREE]
def add(x,y,k,dm):
    if min((abs(x-a)+abs(y-b) for a,b in pts if abs(x-a)<dm and abs(y-b)<dm),default=99)<dm: return
    pts.append((x,y)); TREE.append([round(x,2),round(y,2),k])
for w in WAYS:
    l=LineString(w['q'])
    if w['c'] not in('primary','secondary','tertiary','residential'): continue
    for sgn in(-1,1):
        g=l.offset_curve(sgn*(w['w']/2+1.15)); 
        for x in getattr(g,'geoms',[g]):
            s_=rng.uniform(2,8)
            while s_<x.length:
                p=x.interpolate(s_); s_+=rng.uniform(8.0,11.5)
                if HOLE.contains(p) or JU.contains(p) or not wb.contains(p) or clear.contains(p) or (w['c']=='residential' and rng.random()<.45): continue
                add(p.x,p.y,'street' if p.x<230 else 'young',6.0)
for g in polys(green.intersection(blocks)):
    if g.area<150: continue
    a,b,c,d=g.bounds
    for _ in range(int(min(90,g.area/(110 if g.centroid.x<150 else 260)))):
        p=Point(rng.uniform(a,c),rng.uniform(b,d))
        if g.buffer(-1).contains(p) and not HOLE.contains(p) and not clear.contains(p) and not paths.contains(p): add(p.x,p.y,'park',6.5)
LAMP=[[round(v,2) for v in xy(e)] for e in E if T(e).get('highway')=='street_lamp']
for w in WAYS:
    if w['c'] not in('primary','secondary','tertiary'): continue
    l=LineString(w['q']); g=l.offset_curve(-(w['w']/2+.55)); 
    for x in getattr(g,'geoms',[g]):
        s_=12
        while s_<x.length:
            p=x.interpolate(s_); p2=l.interpolate(l.project(p)); s_+=32
            if HOLE.contains(p) or not walk.contains(p) or JU.contains(p): continue
            if min((math.dist((p.x,p.y),q[:2]) for q in LAMP),default=99)>18: LAMP.append([round(p.x,2),round(p.y,2),round(math.degrees(math.atan2(p2.y-p.y,p2.x-p.x)),1)])
shore=[]; b=wat.boundary.intersection(BOX.buffer(-5))
for g in getattr(b,'geoms',[b]):
    if g.geom_type=='LineString' and g.length>15: shore.append([[round(x,2),round(y,2)] for x,y in g.simplify(.3).coords])
piers=[[[round(x,2),round(y,2)] for x,y in r] for e in E if T(e).get('man_made')=='pier' for r in outers(e) if abs(np.mean(r,0)[0])<900]
FAR=box(-4000,-4000,4000,4000).difference(wat).simplify(.2)
json.dump(dict(water=out(wat),far=out(FAR),kerb=KB2,mid=MID,walk=out(walk),yard=out(yard),grass=out(gr),lane=LANE,cent=CENT,edge=EDGE,zebra=ZE,trees=TREE,lamps=LAMP,bld=bld,shore=shore,piers=piers,deck=[dict(q=[[round(a,2),round(b,2)] for a,b in q],w=w,n=n) for q,w,n in DECK]),open(D/'city.json','w'))
print('nha',len(bld),'cay',len(TREE),'den',len(LAMP),'lan',len(LANE),'zebra',len(ZE),'walk',len(polys(walk)),'grass',len(polys(gr)),'deck',len(DECK))
if __name__=='__main__':
    import cv2; S=1.1; im=np.full((int(2*RAD*S),)*2+(3,),70,np.uint8); px=lambda r:np.round((np.asarray(r)-[-RAD,0])*[S,-S]+[0,RAD*S]).astype(np.int32)
    J_=json.load(open(D/'city.json'))
    for k,c in(('water',(190,150,90)),('yard',(170,175,180)),('walk',(200,210,225)),('grass',(110,190,110))): 
        for p in J_[k]: cv2.fillPoly(im,[px(r) for r in p],c)
    for b in bld: cv2.fillPoly(im,[px(b['q'])],(120,130,170))
    for k,c in(('lane',(255,255,255)),('edge',(230,230,230)),('cent',(0,220,255)),('zebra',(255,0,255))): [cv2.polylines(im,[px(l)],False,c,1) for l in J_[k]]
    for x,y,k in TREE: cv2.circle(im,tuple(int(v) for v in px([[x,y]])[0]),3,(20,110,20),-1)
    for l in LAMP: cv2.circle(im,tuple(int(v) for v in px([l[:2]])[0]),1,(0,0,255),-1)
    cv2.imwrite(str(D/'osm3/city.png'),im)
