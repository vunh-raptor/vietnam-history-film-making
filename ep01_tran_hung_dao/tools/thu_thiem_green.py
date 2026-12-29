"""Co, dat trong va dai cay bo song phia Thu Thiem -> data/melinh/tt_green.json. Can cu: pano b05 (yaw 60), b06 (20, 190), f0-f3 (2023-12): bo bac cau la bai co + dai cay ram sat song; bo nam la dat trong, quang truong lat da."""
import json,numpy as np,random
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
c=json.load(open('../data/melinh/city_nat.json',encoding='utf8')); pg=lambda g:Polygon(g[0],g[1:]).buffer(0)
F={b['id']:b for b in json.load(open('../data/melinh/osm_far.json',encoding='utf8'))}
yard=unary_union([pg(g) for g in c['yard']]); gr=unary_union([pg(g) for g in c['grass']]); water=unary_union([pg(g) for g in c['water']]); bld=unary_union([Polygon(b['q']).buffer(0) for b in c['bld'] if len(b['q'])>2 and max(p[0] for p in b['q'])>330])
east=Polygon([(330,-600),(1080,-600),(1080,1080),(700,1080),(380,640),(385,560),(395,470),(340,300)])
comp=unary_union([Polygon(F[i]['q']).buffer(0) for i in(1159237476,1159237477,1159237478,1082491359,1347034687,1347034688,1518796652,1518796655,1518796657,1518796658)]).buffer(16).buffer(20).buffer(-20)
rd=unary_union([LineString(q).buffer(9) for q in c['cent'] if len(q)>1]+[LineString(b).buffer(3) for b in c['edge'] if len(b)>1])
land=(yard|gr).intersection(east)-water.buffer(1.0)-bld.buffer(2.5)-comp-rd
plaza=Polygon([(400,300),(640,300),(640,205),(560,190),(405,232)]); south=box(330,-600,1080,206)
grass=(land-plaza-south); soil=(land&south)-gr; grs=land&south&gr
shore=water.buffer(48)&grass&Polygon([(395,470),(1080,800),(1080,1080),(380,1080)]); r=random.Random(4); T=[]
def scat(P,n,dm,k0,k1):
    x0,y0,x1,y1=P.bounds; m=0
    while m<n*40 and len(S_)<n:
        m+=1; p=(r.uniform(x0,x1),r.uniform(y0,y1))
        if not P.contains(Point(p)) or any((p[0]-a)**2+(p[1]-b)**2<dm*dm for a,b,_ in S_): continue
        S_.append((round(p[0],1),round(p[1],1),round(r.uniform(k0,k1),2)))
S_=[]; scat(shore.buffer(-3),520,6.0,.55,1.05); T+=S_
S_=[]; scat((grass-water.buffer(48)).buffer(-6)&box(380,470,1080,1080),170,16,.7,1.15); T+=S_
S_=[]; scat((grass&box(400,250,650,500)).buffer(-5),70,9,.45,.8); T+=S_
S_=[]; scat(soil.buffer(-8)&box(330,-250,1000,206),60,22,.5,.9); T+=S_
deck=LineString([(206,552.5),(501,390.5),(648,309),(668,298)]).buffer(17); T=[t for t in T if not deck.contains(Point(t[:2]))]
def out(P): return [[list(map(lambda p:[round(p[0],2),round(p[1],2)],g.exterior.coords[:-1]))]+[[[round(a,2),round(b,2)] for a,b in h.coords[:-1]] for h in g.interiors] for g in getattr(P,'geoms',[P]) if g.area>25]
D=dict(grass=out((grass|grs).simplify(.3)),soil=out(soil.simplify(.3)),trees=T); json.dump(D,open('../data/melinh/tt_green.json','w')); print(len(D['grass']),len(D['soil']),len(T),grass.area,soil.area)
