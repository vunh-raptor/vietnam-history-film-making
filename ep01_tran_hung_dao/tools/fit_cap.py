"""Mu (chom + vanh dung) va tam vai che gay: khop duong vien o 4 anh c1,n3,n1,n4 -> data/melinh/cap_fit.json"""
import json,numpy as np; from pathlib import Path; from scipy.optimize import least_squares
D=Path(__file__).resolve().parents[1]/'data/melinh'; U=json.load(open(D/'statue_ref.json'))['user']; SG=dict(c1=10,n3=1.,n1=1.,n4=1.2)
def pj(k,X): v=U[k]; p=(np.atleast_2d(X)-np.array(v['c']))@np.array(v['R']).T; return np.stack([v['w']/2+v['f']*p[:,0]/p[:,2],v['h']/2+v['f']*p[:,1]/p[:,2]],1)
for k in U: 
    if k in SG: print(k,'px/m',round(U[k]['f']/np.linalg.norm(np.array(U[k]['c'])-[-.1,0,5.9]),1))
def tri(o,x0=(0,0,5.7)):
    r=least_squares(lambda X:np.r_[tuple((pj(k,X)[0]-q)/SG[k] for k,q in o.items())],x0); return r.x,{k:(pj(k,r.x)[0]-q).round(1).tolist() for k,q in o.items()}
P=dict(F=dict(c1=(2470,1510),n3=(1020,322),n1=(590,154)),G=dict(c1=(2350,1768),n3=(1002,361),n1=(588,177)),J=dict(c1=(2068,1250),n3=(985,293),n1=(578,151)),E=dict(c1=(1905,1250),n3=(957,300),n1=(556,158)),N=dict(c1=(1930,1560),n3=(960,345),n1=(558,175)),Rt=dict(c1=(1250,1415),n3=(886,292)),Rb=dict(c1=(1218,1620),n3=(880,350)),Lt=dict(c1=(2050,1190),n3=(976,278),n1=(566,147)))
T={}
for k,o in P.items(): X,e=tri(o); T[k]=X.tolist(); print(k,X.round(3),e,'-> n4',pj('n4',X)[0].round(0))
# vanh: hai duong cong khong gian O (mep ngoai), I (mep trong)
def seg(P_,L):
    L=np.array(L,float); d=np.full(len(P_),1e9)
    for a,b in zip(L[:-1],L[1:]): e=b-a; t=np.clip(((P_-a)@e)/(e@e),0,1); d=np.minimum(d,np.hypot(*(P_-a-t[:,None]*e).T))
    return d
OUT=dict(c1=[(1250,1415),(1205,1380),(1175,1290),(1160,1190),(1162,1090),(1175,980),(1205,880),(1250,800),(1310,745),(1390,690),(1480,650),(1570,635),(1660,648),(1750,690),(1830,745),(1900,820),(1960,900),(2005,1000),(2035,1100),(2050,1190)],n3=[(886,292),(878,285),(874,268),(876,250),(881,235),(890,222),(901,213),(915,208),(930,209),(943,217),(953,227),(961,238),(967,252),(972,266),(976,278)],n1=[(514,164),(511,158),(509,147),(510,135),(515,122),(520,115),(530,116),(540,119),(547,124),(552,132),(560,142),(566,147)])
INN=dict(c1=[(1300,1395),(1245,1310),(1232,1200),(1235,1050),(1250,950),(1280,880),(1330,835),(1395,803),(1480,800),(1600,795),(1700,785),(1780,800),(1850,855),(1900,920),(1950,1000),(1980,1080),(1992,1150)],n3=[(888,291),(884,275),(883,260),(886,247),(893,236),(902,231),(917,231),(935,229),(947,234),(955,245),(960,257),(964,270),(968,278)])
def curve(S,x0,ends):
    n=len(x0)
    def f(q):
        X=q.reshape(-1,3); r=[]
        for k,L in S.items(): r.append(seg(pj(k,X),L)/SG[k])
        for i,e in ends:
            for k,p in e.items(): r.append((pj(k,X[i])[0]-p)/SG[k])
        d2=X[2:]-2*X[1:-1]+X[:-2]; d1=np.linalg.norm(np.diff(X,axis=0),axis=1); r+=[(np.diff(d2,axis=0)/.03).ravel(),(d1-d1.mean())/.03]; return np.concatenate(r)
    r=least_squares(f,x0.ravel(),max_nfev=400); X=r.x.reshape(-1,3); print('curve cost',round(r.cost,2),{k:(seg(pj(k,X),L).max().round(1)) for k,L in S.items()}); return X
H=json.load(open(D/'hood_fit.json')); rim=np.array(H['rim']); t=np.linspace(0,8,13); x0=np.stack([np.interp(t,range(9),rim[:,i]) for i in range(3)],1)
O=curve(OUT,x0,[(0,{k:OUT[k][0] for k in('c1','n3')}),(-1,{k:OUT[k][-1] for k in OUT}),(6,dict(c1=(1545,640),n3=(918,208),n1=(520,115)))]); I=curve(INN,x0,[(0,{k:INN[k][0] for k in INN}),(-1,{k:INN[k][-1] for k in INN}),(6,dict(c1=(1590,800),n3=(919,231),n1=(523,129)))]); print('O\n',O.round(3),'\nI\n',I.round(3))
# chom: ellipsoid tiep xuc cac tia vien
C=dict(c1=[(1900,795),(1945,860),(2030,965),(2040,1080),(2060,1200)],n3=[(967,220),(973,228),(977,237),(979,255),(982,270),(984,288)],n1=[(561,118),(567,126),(572,136),(575,145),(578,151)],n4=[(270,114),(265,119),(262,128),(259,140),(291,114),(296,118),(302,124),(277,112.5),(286,112)])
def rays(k,Q): v=U[k]; Q=np.array(Q,float); d=np.stack([(Q[:,0]-v['w']/2)/v['f'],(Q[:,1]-v['h']/2)/v['f'],np.ones(len(Q))],1)@np.array(v['R']); return np.array(v['c']),d/np.linalg.norm(d,axis=1)[:,None]
def tang(p,k,Q):
    a=p[6]; R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]); c,d=rays(k,Q); o=(c-p[:3])@R.T/p[3:6]; e=d@R.T/p[3:6]; s=-(e@o)/(e*e).sum(1); m=np.linalg.norm(o+s[:,None]*e,axis=1); return (m-1)*.4
p0=np.array([-.08,.12,6.0,.38,.42,.46,.30]); W=dict(c1=.012,n3=.012,n1=.015,n4=.02)
def fe(p,q): R=np.array([[np.cos(p[6]),-np.sin(p[6]),0],[np.sin(p[6]),np.cos(p[6]),0],[0,0,1]]); return (np.linalg.norm((np.atleast_2d(q)-p[:3])@R.T/p[3:6],axis=1)-1)*.4
r=least_squares(lambda p:np.concatenate([tang(p,k,Q)/W[k] for k,Q in C.items()]+[(fe(p,O[1:-1])+.01)/.03,(p-p0)/[.15,.15,.1,.08,.12,.08,.10]]),p0); print('O so voi chom(cm)',(fe(r.x,O)*100).round(1)); print('chom',r.x.round(3),{k:(tang(r.x,k,Q)*100).round(1).tolist() for k,Q in C.items()})
json.dump(dict(T=T,O=O.tolist(),I=I.tolist(),dome=r.x.tolist()),open(D/'cap_fit.json','w'),indent=1)
