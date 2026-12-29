"""Small bundle adjustment: statue + plinth landmarks from 9 Mapillary photos -> data/melinh/statue_pts.json"""
from photo_pose import *
try: from scipy.optimize import least_squares
except ImportError: print('no scipy'); raise
K=['finial','finger','elbow','cape','flap','tasset','toe','cSW','cE','cN']; mp=json.load(open(OUT/'s_map.json'))
O={'544054':dict(finial=(430,120),finger=(237,308),elbow=(593,460),cE=(186,662),cN=(763,775)),
'122948':dict(finial=(408,118),finger=(648,402),elbow=(277,450),cape=(226,652),flap=(341,245),toe=(499,695),tasset=(509,548),cSW=(21,710),cE=(713,778)),
'992942':dict(finial=(388,92),finger=(691,458),elbow=(177,400),cape=(176,610),flap=(288,240),tasset=(570,577),toe=(588,737),cSW=(323,728)),
'546494':dict(finial=(395,97),finger=(630,403),elbow=(248,412),cape=(255,607),flap=(328,245),tasset=(581,520),toe=(612,683),cSW=(580,697),cN=(153,813),cE=(715,762)),
'433194':dict(finial=(414,90),finger=(654,412),elbow=(238,413),cape=(236,608),flap=(333,245),tasset=(591,540),toe=(611,700),cSW=(569,710),cN=(119,818)),
'461026':dict(finial=(410,105),finger=(624,428),elbow=(265,418),cape=(268,612),flap=(343,250),tasset=(574,550),toe=(601,705),cSW=(568,717),cN=(170,815),cE=(694,787)),
'683255':dict(finial=(466,117),finger=(255,434),elbow=(574,380),cape=(598,600),flap=(518,238),toe=(358,703),cN=(490,710),cE=(189,778),cSW=(705,766)),
'285459':dict(finial=(516,90),finger=(178,387),elbow=(615,400),cape=(617,630),flap=(565,238),toe=(276,712),cN=(463,750)),
'023713':dict(finial=(528,122),finger=(238,385),elbow=(626,400),cape=(632,608),flap=(578,258),toe=(333,678),cN=(505,715),cE=(116,722),cSW=(728,796))}
V=list(O); obs=[(vi,K.index(k),(m['x0']+x*1.0481/900*m['n'])/m['w'],(m['y0']+y*1.0481/900*m['n'])/m['h']) for vi,v in enumerate(V) for m in [mp[v]] for k,(x,y) in O[v].items()]
I=[M[mp[v]['id']] for v in V]
def rod(r):
    a=np.linalg.norm(r)+1e-12; k=r/a; Q=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+math.sin(a)*Q+(1-math.cos(a))*Q@Q
def pr(vi,cam,P):
    i=I[vi]; p=rod(cam[:3])@R(i)@(P-C(i)-cam[3:6]); x,y=p[0]/p[2],p[1]/p[2]; f,k1,k2=i['camera_parameters'][:3]; r=x*x+y*y; s=f*(1+cam[6])*(1+k1*r+k2*r*r); m=max(i['width'],i['height']); return np.array([.5+x*s*m/i['width'],.5+y*s*m/i['height']])
nv=len(V)
SG=np.array([.03,.03,.03,1.5,1.5,1.5,.02])
def res(z):
    c=z[:7*nv].reshape(nv,7); P=z[7*nv:].reshape(-1,3); o=[]
    for vi,k,u,v in obs: q=pr(vi,c[vi],P[k]); i=I[vi]; o+=[(q[0]-u)*i['width']/3,(q[1]-v)*i['height']/3]
    return np.r_[np.array(o),(c/SG).ravel()]
z=np.r_[np.zeros(7*nv),np.tile([-18.4,-17,14.],len(K))]; r=least_squares(res,z,loss='soft_l1',x_scale='jac',max_nfev=400); c=r.x[:7*nv].reshape(nv,7); P=r.x[7*nv:].reshape(-1,3)
e=res(r.x)[:2*len(obs)].reshape(-1,2)*3; print('cost',r.cost,'rms px',math.sqrt((e**2).sum(1).mean()))
for (vi,k,_,_),q in zip(obs,e):
    if np.hypot(*q)>6: print('  big',V[vi],K[k],q.round(1))
for k,p in zip(K,P): print(k,p.round(2))
for v,x in zip(V,c): print(v,x.round(3), np.round(np.hypot(*(C(M[mp[v]['id']])+x[3:6]-P[0])[:2]),1))
c_=dict(zip(K,P)); print('sides',[round(float(np.linalg.norm(c_[a]-c_[b])),2) for a,b in(('cSW','cE'),('cE','cN'),('cN','cSW'))])
json.dump(dict(points={k:list(p) for k,p in zip(K,P)},cams={mp[v]['id']:list(x) for v,x in zip(V,c)}),open(OUT/'statue_pts.json','w'))
