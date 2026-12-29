"""Do moc mat trong 3D tu 3 anh (c1 = Commons c17515645, n3, n1) + luoi dau goc lam tien nghiem -> data/melinh/face_fit.json. Chay sau statue_cameras_user.py."""
import json,math,numpy as np,cv2; from pathlib import Path; from scipy.optimize import least_squares
D=Path(__file__).resolve().parents[1]/'data/melinh'; ref=json.load(open(D/'statue_ref.json')); U=ref['user']; PT={k:np.array(v) for k,v in ref['points'].items()}
m=np.load(D/'head_mesh.npz'); V=m['loc']; rod=lambda r:cv2.Rodrigues(np.asarray(r,float))[0]
def fy(x,z): q=(np.abs(V[:,0]-x)<.022)&(np.abs(V[:,2]-z)<.022)&(V[:,1]<.05); return np.sort(V[q][:,1])[:3].mean() if q.any() else np.nan
# ten: (x,z luoi), c1, n3, n1
L=dict(nose=((0,-.60),(1557,1075),(915,280),(521,151)),alarR=((-.078,-.63),(1478,1118),(906,284),None),alarL=((.078,-.63),(1650,1115),(926,283),(530,153)),nasion=((0,-.455),(1548,1003),(915,265),None),
 einR=((-.085,-.468),(1487,1092),(909,274),None),eoutR=((-.215,-.457),(1315,1132),(891,274),None),lupR=((-.145,-.437),(1402,1058),(899,269.5),None),lloR=((-.145,-.473),(1400,1125),(899,277),None),
 einL=((.085,-.468),(1622,1070),(925,272),None),eoutL=((.215,-.457),(1832,1068),(945,269.5),(540,141)),lupL=((.145,-.437),(1715,1012),(934,266.5),(533,141.5)),lloL=((.145,-.473),(1715,1078),(934,274),(533,146)),
 binR=((-.055,-.385),(1490,945),(911,261),None),bpkR=((-.17,-.365),(1405,965),(900,259),None),binL=((.055,-.385),(1585,945),(922,260),None),bpkL=((.17,-.365),(1740,902),(938,255),(535,133)),boutL=((.225,-.39),(1797,927),(947,259),None),
 lipU=((0,-.71),(1580,1152),(916,291),(526,157)),mouth=((0,-.755),(1600,1210),(917,297.5),(527,161)),lipD=((0,-.80),(1590,1285),(916,305),(528,167)),corR=((-.10,-.757),(1465,1268),(903,302),None),corL=((.10,-.757),(1685,1238),(930,298.5),(537,160)))
K=list(L); M=np.array([[L[k][0][0],fy(*L[k][0]),L[k][0][1]] for k in K]); print('y luoi',dict(zip(K,M[:,1].round(3))))
def pjv(v,X): p=(X-np.array(v['c']))@np.array(v['R']).T; return np.stack([v['w']/2+v['f']*p[:,0]/p[:,2],v['h']/2+v['f']*p[:,1]/p[:,2]],1)
W,H=2848,4288
def pjc(z,X): p=(X-z[3:6])@rod(z[:3]).T; f=math.exp(z[6]); return np.stack([W/2+f*p[:,0]/p[:,2],H/2+f*p[:,1]/p[:,2]],1)
B=dict(finger=(249,722),buckle=(1745,2728),pommel=(2655,1966),flapF=(2475,1524)); BP=np.array([PT[k] for k in B]); BQ=np.array(list(B.values()),float)
HY=math.radians(30); RH=np.array([[math.cos(HY),-math.sin(HY),0],[math.sin(HY),math.cos(HY),0],[0,0,1]]); C0=np.array([-.04,0,6.22])
c1=np.array([L[k][1] for k in K],float); n3=np.array([L[k][2] for k in K],float); i1=[i for i,k in enumerate(K) if L[k][3]]; n1=np.array([L[K[i]][3] for i in i1],float)
def sim(s): return (M*s[6:9]-[0,0,-.6])@rod(s[:3]).T@RH+s[3:6]
def res(q,full=False):
    z,s,X=q[:7],q[7:16],q[16:].reshape(-1,3); r=dict(c1=(pjc(z,X)-c1)/8,n3=(pjv(U['n3'],X)-n3)/.9,n1=(pjv(U['n1'],X[i1])-n1)/1.,body=(pjc(z,BP)-BQ)/60,prior=(X-sim(s))/.022,sc=(s[6:9]-1)/.12,rot=s[:3]/.35)
    return r if full else np.concatenate([a.ravel() for a in r.values()])
best=None
for az in(-25,-5,15):
  for d in(9,13,20):
    ce=np.array([d*math.sin(math.radians(az)),-d*math.cos(math.radians(az)),-8.]); fw=np.array([-.1,-.3,5.])-ce; fw/=np.linalg.norm(fw); rt=np.cross(fw,[0,0,1]); rt/=np.linalg.norm(rt); R0=np.array([rt,-np.cross(rt,fw),fw])
    s0=np.r_[0,0,0,C0+[0,0,-.6],1,1,1]; q0=np.r_[cv2.Rodrigues(R0)[0].ravel(),ce,math.log(900*np.linalg.norm(fw)*d/.6),s0,sim(s0).ravel()]
    r=least_squares(res,q0,loss='soft_l1',max_nfev=300,x_scale='jac')
    print(az,d,round(r.cost,1),r.x[3:6].round(1))
    if best is None or r.cost<best.cost: best=r
q=best.x; r=res(q,True); z,s,X=q[:7],q[7:16],q[16:].reshape(-1,3)
print('cost',best.cost,'cam',z[3:6].round(2),'f',math.exp(z[6]),'| dau xoay (do)',np.degrees(s[:3]).round(1),'tam',s[3:6].round(3),'ti le',s[6:9].round(3))
print('body px',(r['body']*60).round(0).tolist())
for i,k in enumerate(K): print('%-7s X %s  c1 %s n3 %s  lech luoi(cm) %s'%(k,X[i].round(3),(r['c1'][i]*8).round(0),(r['n3'][i]*.9).round(1),(r['prior'][i]*2.2).round(1)))
json.dump(dict(names=K,mesh=M.tolist(),X=X.tolist(),sim=s.tolist()),open(D/'face_fit.json','w'),indent=1)
ce=z[3:6]; ref['user']['c1']=dict(eye=ce.tolist(),target=[0,-.2,3.35],fov=.5,R=rod(z[:3]).tolist(),c=ce.tolist(),f=math.exp(z[6]),w=W,h=H); json.dump(ref,open(D/'statue_ref.json','w'),indent=1)
