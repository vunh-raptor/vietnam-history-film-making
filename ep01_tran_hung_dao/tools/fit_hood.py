"""Vanh mu, hoa van, chop: giao hoi tu c1 + n3 (+ n1)"""
import json,numpy as np; from pathlib import Path; from scipy.optimize import least_squares
D=Path(__file__).resolve().parents[1]/'data/melinh'; U=json.load(open(D/'statue_ref.json'))['user']
def pj(v,X): p=np.array(v['R'])@(X-np.array(v['c'])); return np.array([v['w']/2+v['f']*p[0]/p[2],v['h']/2+v['f']*p[1]/p[2]])
s=4.011; P=dict(emblem=((381*s,187*s),(917,223),(521.5,126)),rimC=((1590,828),(919,235),(524,131)),tip=((400*s,131*s),(932,163),None),topR=((335*s,195*s),(897,226),None),R1=((310*s,230*s),(884,243),None),R2=((300*s,280*s),(878,262),None),R3=((308*s,335*s),(881,286),None),topL=((430*s,182*s),(937,221),(533,120)),L1=((465*s,205*s),(951,234),(543,125)),L2=((490*s,245*s),(963,255),(554,133)),Ltip=((512*s,298*s),(976,277),(564.5,141)),bunR=((377*s,155*s),(922,182),None),bunL=((467*s,162*s),(961,180),(549,103)),knot=((1610,1590),(919,354),(530,186)))
o={}
for k,(a,b,c) in P.items():
    f=lambda X:np.r_[(pj(U['c1'],X)-a)/10,(pj(U['n3'],X)-b)/1.,(pj(U['n1'],X)-c)/1. if c else [],(X[0]+.1)/2]
    r=least_squares(f,[-.1,-.2,6.1]); o[k]=r.x.tolist(); print('%-7s'%k,r.x.round(3),'c1',(r.fun[:2]*10).round(0),'n3',r.fun[2:4].round(1),'n1',r.fun[4:6].round(1) if c else '')
json.dump(o,open(D/'hood_fit.json','w'),indent=1)
# vom mu = ellipsoid di qua vanh do duoc + dinh + gay (gay lay tu bong cac anh ben)
rim=np.array([o[k] for k in('R3','R2','R1','topR','emblem','topL','L1','L2','Ltip')]); th=np.radians(30); RH=np.array([[np.cos(th),-np.sin(th),0],[np.sin(th),np.cos(th),0],[0,0,1]]); back=np.array([0,.44,0])@RH+[-.04,0,5.98]; crown=np.array([-.03,.07,6.47])
def F(p,X):
    c,r,a=p[:3],p[3:6],p[6]; R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]); q=(np.atleast_2d(X)-c)@R.T; z=q[:,2]; return (np.sqrt((q[:,0]/r[0])**2+(q[:,1]/r[1])**2+np.where(z>0,z/r[2],z/1.3)**2)-1)*.36
p0=np.array([-.04,.07,5.98,.36,.36,.49,.33]); r=least_squares(lambda p:np.r_[F(p,rim)/.02,F(p,back)/.02,F(p,crown)/.01,(p-p0)/[.1,.1,.1,.06,.08,.08,.12]],p0); print('mu',r.x.round(3),'lech vanh(cm)',(F(r.x,rim)*100).round(1),(F(r.x,back)*100).round(1))
json.dump(dict(pts=o,rim=rim.tolist(),hood=r.x.tolist()),open(D/'hood_fit.json','w'),indent=1)
