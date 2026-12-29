"""Rectified reference views (virtual pinhole aimed at the statue) + masks + extra landmarks in chest frame (x=left, y=-forward(az65), z)."""
from statue_hull import *
XL=-A0*.70710678+B0*.70710678; FW=A0*.70710678+B0*.70710678
def tw(q): return ORG+q[...,0:1]*XL-q[...,1:2]*FW+q[...,2:3]*np.array([0,0,1.])
def tl(p): return np.array([(p-ORG)@XL,-(p-ORG)@FW,(p-ORG)[2]])
def camC(vi): return zc[3:6] if vi=='c' else C(I[vi])+c[vi][3:6]
def s2(q): return 'c' if q=='c' else V.index(q)
EX=dict(pommel={'c':(620,545),'122948':(496,408)},guard={'c':(680,672),'122948':(466,440)},relbow={'c':(290,570),'992942':(498,385),'433194':(581,370)},lpad={'c':(885,640),'992942':(205,362),'433194':(258,368),'285459':(596,355)},hole={'c':(740,690),'992942':(273,397),'433194':(326,392),'546494':(325,392)},
 waistR={'c':(405,715),'992942':(458,415),'433194':(491,390)},scab={'c':(840,1005),'285459':(545,540)},hemR={'c':(430,1200),'992942':(470,620),'433194':(510,590)},hemL={'c':(640,1340),'992942':(290,665),'433194':(350,625)},rbootTop={'c':(350,1280),'992942':(500,668),'433194':(560,635),'122948':(455,640)},lheel={'285459':(530,775),'433194':(345,765),'122948':(310,735)},hoodback={'122948':(357,190),'285459':(545,150)})
E_={}
for k,o in EX.items():
    ob=[(s2(v),(x*1.0481,y*1.0481) if v!='c' else f(x,y)) for v,(x,y) in o.items()]
    r=least_squares(lambda p:np.concatenate([(np.array(proj(vi,p[None]))[:,0]-uv)/(1 if vi!='c' else 2) for vi,uv in ob]),ORG+[0,0,3.5]); E_[k]=tl(r.x).round(2).tolist(); print(k,E_[k],'res',np.abs(r.fun).max().round(1))
L={k:tl(p).round(2).tolist() for k,p in Pt.items()}; print(L)
TG=np.array([0,-.2,3.35]); N=900; VW={}
for vi in ['c']+list(range(nv)):
    nm='c5238529' if vi=='c' else V[vi]; ce=tl(camC(vi)); fw=TG-ce; d=np.linalg.norm(fw); fw/=d; rt=np.cross(fw,[0,0,1]); rt/=np.linalg.norm(rt); up=np.cross(rt,fw); hw=4.0; F=N/2*d/hw
    yy,xx=np.mgrid[:N,:N]; D=fw+((xx+.5-N/2)/F)[...,None]*rt-((yy+.5-N/2)/F)[...,None]*up; X=tw((ce+D*d).reshape(-1,3)); u,v=proj(vi,X); u=u.reshape(N,N).astype(np.float32); v=v.reshape(N,N).astype(np.float32)
    if vi=='c': im,k,pl=mask(vi); src=im
    else:
        im,k,pl=mask(vi); m=mp[V[vi]]; src=im
    a=cv2.remap(src,u,v,cv2.INTER_CUBIC,borderValue=0); kk=cv2.remap(k*255,u,v,cv2.INTER_LINEAR); pp=cv2.remap(pl*255,u,v,cv2.INTER_NEAREST); cv2.imwrite(str(OUT/f'v_{nm}.png'),a); cv2.imwrite(str(OUT/f'vm_{nm}.png'),kk); cv2.imwrite(str(OUT/f'vp_{nm}.png'),pp); VW[nm]=dict(eye=ce.tolist(),target=TG.tolist(),fov=2*math.atan(hw/d))
json.dump(dict(views=VW,points={**L,**E_},org=ORG.tolist(),xl=XL.tolist(),fw=FW.tolist()),open(OUT/'statue_ref.json','w'),indent=1)
W=[cv2.imread(str(OUT/f'v_{k}.png')) for k in('c5238529','544054','122948','992942','433194','285459')]; cv2.imwrite(str(OUT/'s_rect.jpg'),np.vstack([np.hstack(W[:3]),np.hstack(W[3:])]))
