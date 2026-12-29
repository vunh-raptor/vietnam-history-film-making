"""Nan phang mat tien cac toa nha Ton Duc Thang tu pano Mapillary -> data/melinh/tdt/<ten>_<canh>_<k>.jpg (luoi 10 m; mep trai = goc trai khi nhin tu ngoai vao).
python ton_duc_thang_rectify.py            : chon + tai + nan tat ca"""
import json,math,sys,cv2,numpy as np,urllib.request,concurrent.futures as cf
from shapely.geometry import Polygon,LineString
from photo_pose import R,C
from mapillary import OUT,get
D=OUT/'tdt'; D.mkdir(exist_ok=True); (D/'pano').mkdir(exist_ok=True); PX=14
B={}
for b in json.load(open(OUT/'city.json'))['bld']: B.setdefault(b['id'],b)
T=dict(vang5=(741094459,24),thap=(1151188380,14),landmark=(165887817,72),exim=(1151169399,60),riverside=(165887836,60),lotte=(1101627942,80),rfc=(1116582923,115),nexus=(1116582924,160),riverbank=(820801081,110),kross=(1435251318,160),waterfront=(409004246,130),lim=(193085711,150),cj=(193141998,100),ifc=(1432358258,260))
M=[i for i in json.load(open(OUT/'corr_meta.json')) if i.get('computed_geometry') and i.get('computed_rotation') and i['is_pano'] and (i.get('quality_score') or 0)>.5 and i['captured_at']>1.62e12]
PC=np.array([C(i)[:2] for i in M]); TALL=[(k,Polygon(b['q']).buffer(0)) for k,b in B.items() if (b['h'] or 15)>25 or k in [v[0] for v in T.values()]]
def edges(q):
    q=[np.array(p,float) for p in q]; a=sum(p[0]*r[1]-r[0]*p[1] for p,r in zip(q,q[1:]+q[:1])); q=q if a>0 else q[::-1]; o=[]
    for i,p in enumerate(q):
        a_,b_=q[i-1],q[(i+1)%len(q)]; u,v=p-a_,b_-p
        if abs(u[0]*v[1]-u[1]*v[0])/max(1e-6,np.linalg.norm(u)*np.linalg.norm(v))>.10: o.append(p)
    return list(zip(o,o[1:]+o[:1]))
def rect(i,im,a,b,H,z0=-1,zc=None):
    L=np.linalg.norm(b-a); t=(b-a)/L; u=np.arange(0,L,1/PX); z=np.arange(H,z0,-1/PX); c=C(i).copy(); c[2]=2.0 if zc is None else zc
    X=np.stack([a[0]+t[0]*u[None]+0*z[:,None],a[1]+t[1]*u[None]+0*z[:,None],z[:,None]+0*u[None]],-1)-c; p=X@R(i).T; n=np.linalg.norm(p,axis=-1)
    o=cv2.remap(im,((np.arctan2(p[...,0],p[...,2])/(2*np.pi)+.5)*im.shape[1]).astype('f'),((.5+np.arcsin(p[...,1]/n)/np.pi)*im.shape[0]).astype('f'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    for h in range(0,int(H),10): y=int((H-h)*PX); cv2.line(o,(0,y),(o.shape[1],y),(0,0,255),1); cv2.putText(o,str(h),(3,y-4),0,.7,(0,255,255),2)
    for x in range(10,int(L),10): cv2.line(o,(x*PX,0),(x*PX,o.shape[0]),(255,120,0),1)
    return o
def dl(i):
    f=D/'pano'/(i['id']+'.jpg')
    if not f.exists(): f.write_bytes(urllib.request.urlopen(get(i['id'],fields='thumb_original_url')['thumb_original_url'],timeout=180).read())
if __name__=='__main__':
    J=[]
    for n,(k,H) in T.items():
        if k not in B: print('khong co',n); continue
        for e,(a,b) in enumerate(edges(B[k]['q'])):
            L=np.linalg.norm(b-a)
            if L<8: continue
            t=(b-a)/L; N=np.array([t[1],-t[0]]); m=(a+b)/2; d=PC-m; r=np.hypot(*d.T); cosi=(d@N)/r; ideal=max(30,H*.62); s=np.abs(np.log(r/ideal))+1.6*(1-cosi)-.8*np.array([x['quality_score'] for x in M]); s[(cosi<.42)|(r>190)|(r<18)]=9
            got=[]
            for j in np.argsort(s)[:400]:
                if s[j]>8 or len(got)==2: break
                if any(np.hypot(*(PC[j]-PC[g]))<18 for g in got): continue
                ln=LineString([tuple(PC[j]),tuple(m+N*.5)])
                if any(kk!=k and p.intersects(ln) for kk,p in TALL): continue
                got.append(j)
            for g,j in enumerate(got): J.append((n,e,g,a.tolist(),b.tolist(),H,M[j]))
    U={j[6]['id']:j[6] for j in J}; print(len(J),'mat',len(U),'pano',flush=True)
    def sf(i):
        try: dl(i)
        except Exception as x: print('loi',i['id'],type(x).__name__)
    with cf.ThreadPoolExecutor(5) as x: list(x.map(sf,U.values()))
    from collections import defaultdict
    by=defaultdict(list); [by[j[6]['id']].append(j) for j in J]; out=[]
    for id_,L_ in by.items():
        im=cv2.imread(str(D/'pano'/(id_+'.jpg')))
        if im is None: continue
        for n,e,g,a,b,H,i in L_:
            a,b=np.array(a),np.array(b); f=f'{n}_{e}_{g}.jpg'; cv2.imwrite(str(D/f),rect(i,im,a,b,H),[1,90]); r=np.hypot(*(C(i)[:2]-(a+b)/2)); out.append(dict(f=f,a=a.tolist(),b=b.tolist(),H=H,id=id_,r=round(float(r)),w=im.shape[1],t=i['captured_at'],creator=i.get('creator')))
    json.dump(out,open(D/'index.json','w'))
    for o in sorted(out,key=lambda o:o['f']): print(o['f'],'L',round(math.dist(o['a'],o['b']),1),'r',o['r'],'pano',o['w'],[round(v) for v in o['a']+o['b']])
