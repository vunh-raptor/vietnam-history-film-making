"""Tim vi tri may anh cua anh Commons c117574726 (1920x1280) tu cac moc da biet -> in from/to/lens cho me_linh_square.py"""
import json,math,numpy as np
from scipy.optimize import least_squares
F={b['id']:np.array(b['q']) for b in json.load(open('../data/melinh/osm_far.json',encoding='utf8'))}
c=np.array([1659.,2159.]); a=math.radians(36.9); U,V=np.array([math.cos(a),math.sin(a)]),np.array([-math.sin(a),math.cos(a)]); tip=c+U*-.7+V*9.8
def pr(p,P):
    x,y,z,yw,pt,f=p; d=np.array(P)-[x,y,z]; Fw=np.array([math.sin(yw)*math.cos(pt),math.cos(yw)*math.cos(pt),math.sin(pt)]); R=np.array([math.cos(yw),-math.sin(yw),0]); Up=np.cross(R,Fw); w=d@Fw; return np.array([960+f*(d@R)/w,640-f*(d@Up)/w])
def ext(p,i,h,s): e=[pr(p,(*q,h)) for q in F[i]]; return (max if s>0 else min)(e,key=lambda t:t[0])
def res(p):
    r=[pr(p,(*tip,461))-[1606,298],pr(p,(385,456,0))-[1181,1082],pr(p,(409,442.5,111))-[1352,345]]
    for i,h,s,px in((700018338,127,1,(606,655)),(1595757581,148,1,(431,578)),(1595757582,175,1,(269,480)),(875450342,162,1,(1880,None))):
        e=ext(p,i,h,s); r.append([e[0]-px[0],(e[1]-px[1]) if px[1] else 0])
    return np.concatenate(r)
B=None
for x0 in(-100,0,100,200):
    for y0 in(-200,0,150):
        o=least_squares(res,[x0,y0,5,math.radians(20),.1,2000],loss='soft_l1',f_scale=10); 
        if B is None or o.cost<B.cost: B=o
x,y,z,yw,pt,f=B.x; print('cost',B.cost,res(B.x).round(1)); print('cam',B.x[:3].round(1),'yaw',math.degrees(yw),'pitch',math.degrees(pt),'f',f,'lens',f/1920*36)
d=100; print(f"from=({x:.1f},{y:.1f},{z:.1f}) to=({x+d*math.sin(yw)*math.cos(pt):.2f},{y+d*math.cos(yw)*math.cos(pt):.2f},{z+d*math.sin(pt):.2f}) lens={f/1920*36:.2f}")
