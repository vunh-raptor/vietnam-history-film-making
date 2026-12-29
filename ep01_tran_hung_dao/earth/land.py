"""Dat quanh bai coc: luoi phang (song OSM, bien, do cao) + ham dia hinh bai trieu nam 1288. Moi ham nhan toa do met (x dong, y bac)."""
from logpolar import *
TIDE=-1.40      # muc nuoc luc trieu gan kiet, m (docs/04, muc 10)
def rings(ms):      # noi cac doan cua quan he OSM thanh vong kin
    S=[list(map(tuple,np.round(m,7))) for m in ms if len(m)>1]; O=[]
    while S:
        r=S.pop()
        while r[0]!=r[-1]:
            for i,q in enumerate(S):
                if q[0]==r[-1]: r+=q[1:]; S.pop(i); break
                if q[-1]==r[-1]: r+=q[::-1][1:]; S.pop(i); break
            else: break
        if len(r)>3: O.append(np.array(r))
    return O
def is_river(t): n=t.get('name',''); return t.get('water') in('river','stream') or t.get('waterway')=='riverbank' or n.startswith('Sông') or n.startswith('Lạch')
def grid(S,px,z):      # S: nua canh (m), px: m/diem anh -> dict E do cao, sd khoang cach co dau toi mep nuoc (duong = trong nuoc)
    f=H+f'/maps/grid_{int(S)}_{px}.npz'
    if os.path.exists(f): q=np.load(f); return dict(S=S,px=px,**{k:q[k] for k in q.files})
    n=int(2*S/px); c=(np.arange(n)+.5)*px-S; X,Y=np.meshgrid(c,-c); lat,lon=ll(np.hypot(X,Y),np.arctan2(X,Y)); E=Tiles('dem',True).at(lat,lon,z); W=np.zeros((n,n),'u1')
    def pp(g): x,y=enu(g[:,0],g[:,1]); return np.c_[(x+S)/px*16,(S-y)/px*16].round().astype('i4')
    for e in json.load(open(H+'/data/osm_water.json',encoding='utf8'))['elements']:
        t=e.get('tags',{})
        if t.get('natural')=='coastline' or not is_river(t): continue
        geo=lambda g: np.array([(p['lat'],p['lon']) for p in g])
        if e['type']=='way': cv2.fillPoly(W,[pp(geo(e['geometry']))],1,shift=4)
        else:
            o=rings([geo(m['geometry']) for m in e['members'] if m.get('geometry') and m['role']!='inner']); i=rings([geo(m['geometry']) for m in e['members'] if m.get('geometry') and m['role']=='inner']); M=np.zeros_like(W); [cv2.fillPoly(M,[pp(r)],1,shift=4) for r in o]; [cv2.fillPoly(M,[pp(r)],0,shift=4) for r in i]; W|=M
    sea=(cv2.GaussianBlur(E,(0,0),max(1,40/px))<=.05).astype('u1'); k=max(3,int(120/px)|1); sea=cv2.morphologyEx(sea,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))); nl,lb,st,_=cv2.connectedComponentsWithStats(sea); sea=np.isin(lb,[i for i in range(1,nl) if st[i,4]*px*px>4e6]).astype('u1'); W|=sea
    sd=(cv2.distanceTransform(W,cv2.DIST_L2,5)-cv2.distanceTransform(1-W,cv2.DIST_L2,5))*px; np.savez(f,E=E.astype('f4'),sd=sd.astype('f4'),sea=sea); return dict(S=S,px=px,E=E,sd=sd,sea=sea)
def pick(g,k,x,y): return cv2.remap(g[k] if g[k].dtype!='u1' else g[k].astype('f4'),((x+g['S'])/g['px']-.5).astype('f4'),((g['S']-y)/g['px']-.5).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
_r=np.random.default_rng(1288)
def _nz(beta,n=1024,lo=0):      # nhieu tuan hoan pho 1/f^beta, chuan hoa do lech chuan 1
    fx=np.fft.fftfreq(n)[:,None]; fy=np.fft.rfftfreq(n)[None]; f=np.hypot(fx,fy); f[0,0]=1; a=f**-beta; a[f<lo]=0; a[0,0]=0; z=np.fft.irfft2(np.fft.rfft2(_r.normal(size=(n,n)))*a,(n,n)); return ((z-z.mean())/z.std()).astype('f4')
NZ=[_nz(1.6,lo=3/1024),_nz(1.25,lo=4/1024),_nz(.9,lo=8/1024)]
def noise(k,x,y,per,ox=0,oy=0):      # per: chu ky lap (m)
    c=1024/per; return cv2.remap(NZ[k],(((x+ox)*c)%1024).astype('f4'),(((y+oy)*c)%1024).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
G={}
def fields(x,y):
    if not G: G[1]=grid(6400.,2.,13); G[2]=grid(48000.,12.,12)
    m=np.maximum(abs(x),abs(y)); w=1-sst(m,5000,6200); a=pick(G[2],'E',x,y),pick(G[2],'sd',x,y)
    if (w>0).any(): b=pick(G[1],'E',x,y),pick(G[1],'sd',x,y); a=a[0]*(1-w)+b[0]*w,a[1]*(1-w)+b[1]*w
    return a
STK=dict(L=118.,W=20.,az=math.radians(285))      # bai coc Yen Giang: 118 x 20 m (docs/04); huong truc dai la GIA DINH
def flat(x,y,sd,d):
    """Do cao bai trieu (m) tu khoang cach toi mep song; tu s=0 (mep rung ngap man) thoai xuong long song."""
    s=sd+300*np.exp(-(x*x+(y+20)**2)/(2*700.**2))+(noise(0,x,y,5200)*26+noise(1,x,y,900,77)*7)*sst(d,60,500); g=np.interp(s,[-900,-250,-40,0,60,130,165,230,380,700],[1.35,1.25,1.25,1.1,-.35,-1.12,-1.42,-2.0,-3.2,-5.2]).astype('f4')
    r=1-abs(noise(0,x,y,2600,911,40)); r2=1-abs(noise(1,x,y,700,13,370)); dry=1-sst(s,-30,40); ck=sst(r,.90,.985)*2.9+sst(r2,.93,.99)*1.1      # lach trieu phan nhanh
    g=g-ck*dry*sst(d,150,420)-ck*.35*(1-dry)*sst(d,150,420)*sst(g,-1.6,-.6); g=g+noise(1,x,y,120,5,9)*.055+noise(2,x,y,14)*.022+noise(2,x,y,2.6,3)*.010; return g,s
def forest(x,y,g,s,d):      # rung ngap man: day tren bai cao, thua dan ra mep, chua lai khoang trong quanh bai coc
    n=noise(1,x,y,1500,310,90)*.5+noise(2,x,y,160,31)*.35; return sst(g,.15,.75)*sst(n,-.95,-.25)*sst(d,130,330)
