"""Solve cameras of the user's close-up photos -> adds views n3 (Phu Nu), n1 to statue_ref.json, with full projection matrices in the chest frame."""
from statue_reference_views import *
ref=json.load(open(OUT/'statue_ref.json')); PT={k:np.array(v) for k,v in ref['points'].items()}; M3=np.stack([XL,-FW,[0,0,1.]],1)
U={'n3':('can-canh-cong-vien-tuong-_421646109414.jpg',dict(finial=(932,163),finger=(752,405),elbow=(1125,605),toe=(755,885),tasset=(760,695),cE=(690,893),cN=(1365,1072),flap=(1020,325),pommel=(1018,447),lpad=(1113,540),waistR=(855,540),cape=(1165,830)),(935,560)),
   'n1':('95E8cf57869e4ac0138f.jpg',dict(finial=(540,100),finger=(363,222),elbow=(703,292),tasset=(443,375),cE=(318,476),cN=(872,486),flap=(590,155),pommel=(572,207),lpad=(683,252),cape=(733,398)),(560,300))}
wt=dict(finial=1,finger=1,elbow=1,toe=1,cE=1.5,cN=1.5)
for nm,(fn,Q,ct) in U.items():
    im=cv2.imread(str(OUT/'user'/fn)); hh,ww=im.shape[:2]
    def pj(z,q): p=(np.asarray(q)-z[3:6])@rod(z[:3]).T; return np.stack([ww/2+math.exp(z[6])*p[...,0]/p[...,2],hh/2+math.exp(z[6])*p[...,1]/p[...,2]],-1)
    best=None
    for az in range(-60,61,15):          # quanh huong nguc
      for d in(12,18,28,45):
        ce=np.array([d*math.sin(math.radians(az)),-d*math.cos(math.radians(az)),-9.3]); fw=np.array([0,0,3.])-ce; fw/=np.linalg.norm(fw); rt=np.cross(fw,[0,0,1]); rt/=np.linalg.norm(rt); R0=np.array([rt,-np.cross(rt,fw),fw]); z0=np.r_[cv2.Rodrigues(R0)[0].ravel(),ce,math.log(d*hh/9)]
        g=lambda z:np.r_[np.concatenate([(pj(z,PT[k])-q)*wt.get(k,.4)/(hh/300) for k,q in Q.items()]),(z[5]+9.3)/.6]
        try: r=least_squares(g,z0,loss='soft_l1',max_nfev=400)
        except Exception: continue
        if best is None or r.cost<best.cost: best=r
    z=best.x; print(nm,'cost',best.cost,'cam',z[3:6].round(2),'f/h',math.exp(z[6])/hh,{k:(pj(z,PT[k])-q).round(0).tolist() for k,q in Q.items()})
    ce=z[3:6]; TG=np.array([0,-.2,3.35]); fw=TG-ce; d=np.linalg.norm(fw); fw/=d; rt=np.cross(fw,[0,0,1]); rt/=np.linalg.norm(rt); up=np.cross(rt,fw); hw=4.0; F=N/2*d/hw; yy,xx=np.mgrid[:N,:N]; X=ce+d*(fw+((xx+.5-N/2)/F)[...,None]*rt-((yy+.5-N/2)/F)[...,None]*up); uv=pj(z,X).astype(np.float32)
    cv2.imwrite(str(OUT/f'v_{nm}.png'),cv2.remap(im,uv[...,0],uv[...,1],cv2.INTER_CUBIC))
    ref.setdefault('user',{})[nm]=dict(eye=ce.tolist(),target=TG.tolist(),fov=2*math.atan(hw/d),R=rod(z[:3]).tolist(),c=ce.tolist(),f=math.exp(z[6]),w=ww,h=hh)
json.dump(ref,open(OUT/'statue_ref.json','w'),indent=1)
u=ref['user']
def P(nm,q): v=u[nm]; p=np.array(v['R'])@(q-np.array(v['c'])); return np.array([v['w']/2+v['f']*p[0]/p[2],v['h']/2+v['f']*p[1]/p[2]])
for k,a,b,cc in(('flapF',(1020,325),(590,155),f(660,300)),('capeF',(1165,830),(733,398),f(995,1143)),('buckle',(918,531),(537,273),f(505,705))):
    r=least_squares(lambda q:np.r_[P('n3',q)-a,(P('n1',q)-b)*2,(np.array(proj('c',tw(q)[None]))[:,0]-cc)],np.array([.5,0,4.])); print('n1x',k,r.x.round(2).tolist(),r.fun.round(0)); ref['points'][k]=r.x.tolist()
json.dump(ref,open(OUT/'statue_ref.json','w'),indent=1)
