"""python bake_maps.py [main] [xa] [lo] [near] [cloud] : nuong moi ban do log-polar 8192 x 16384 (mau, phu tro, do cao/noi, may) + 2 bac mo cho luc nhin tu xa + o gan 48 m."""
import sys; from land import *
Tb,Ts,Td=Tiles('bm'),Tiles('img'),Tiles('dem',True); Tv=Tiles('vii_'+PL['cloud_day'])
mud=[cv2.imread(f'{H}/../../assets/tex/{n}_diff.jpg').astype('f4') for n in('brown_mud_03','aerial_grass_rock')]
def tile_tex(t,x,y,per): n=t.shape[0]; return cv2.remap(t,((x*n/per)%n).astype('f4'),((y*n/per)%n).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
C3=lambda *c: np.array(c[::-1],'f4')      # RGB -> BGR
def lowland(x,y,d):      # mau (BGR sRGB), do cao, nuoc, uot, rung cho vung bai trieu 1288
    E,sd=fields(x,y); g,s=flat(x,y,sd,d); fo=forest(x,y,g,s,d); hill=sst(E+noise(1,x,y,1800,5)*1.2,6.5,11.)*(1-sst(sd,-30,10)); m=noise(1,x,y,340,55)*.5+noise(2,x,y,22,8)*.4
    c=C3(112,96,78)*(1-.0*m[...,None])+m[...,None]*C3(9,8,7); wet=1-sst(g,-1.35,.35); c=c*(1-.42*wet[...,None]); w3=(1-sst(d,250,900))[...,None]
    if w3.max()>0: t=tile_tex(mud[0],x,y,3.1)*.6+tile_tex(mud[0],x+7,y+3,11.7)*.4; c=c*(1-w3)+w3*c*(t/t.reshape(-1,3).mean(0))**.9
    leaf=C3(44,62,30)+(noise(2,x,y,60,4)*9+noise(1,x,y,900,3)*5)[...,None]*C3(.8,1.1,.5); sg=sst(g,-.25,.35)*(1-fo); c=c*(1-.35*sg[...,None])+C3(96,98,52)*(.35*sg[...,None]); c=c*(1-fo[...,None])+leaf*fo[...,None]
    wa=sst(TIDE-g,-.012,.012)*(1-hill); dp=np.clip(TIDE-g,0,8); wc=C3(78,80,68)*np.exp(-dp/2.2)[...,None]+C3(40,62,64)*(1-np.exp(-dp/2.2))[...,None]; c=c*(1-wa[...,None])+wc*wa[...,None]
    pud=sst(-(noise(2,x,y,26,17)*.6+noise(1,x,y,75,2)*.7),.55,1.0)*wet*(1-fo)*(1-hill); c=c*(1-.38*(pud*(1-wa))[...,None]); h=np.maximum(g,TIDE)*(1-hill)+np.maximum(E,1)*hill+fo*(1-hill)*sst(d,900,2500)*(4+1.2*noise(2,x,y,38,6)); return c,h,wa,np.clip(np.maximum(wet*.75,pud),0,1)*(1-hill)*(1-fo),fo*(1-hill),hill,g
def world(d0,A,DD,j0,j1,nw,nh,bias):
    """anh that: Sentinel-2 cloudless gan, Blue Marble tu ~150-320 km tro ra (Sentinel vung Hoa Nam con vet quet dinh may); do cao + bien tu DEM."""
    E=Td.lp(j0,j1,min(0,bias),nw,nh); b=Tb.lp(j0,j1,bias,nw,nh).astype('f4'); w=(1-sst(DD,1.5e5,3.2e5))[...,None]; c=b*1.12+4; t=((1-.5*sst(DD,7e5,2.5e6))*(1-.8*sst(c.mean(-1),85,165)))[...,None]; c=c*(1-t)+np.clip(c*C3(1.40,1.45,2.0)+C3(-11,-11,20),0,255)*t      # keo Blue Marble ve tong xanh ngoc cua Sentinel (do o vanh 60-260 km)
    if w.max()>0:
        q=np.clip(Ts.lp(j0,j1,bias,nw,nh).astype('f4')*1.22,0,255); mx,mn=q.max(-1),q.min(-1); u=np.maximum(sst(mx,112,165)*(1-sst((mx-mn)/(mx+1),.22,.36)),sst(mx,175,215))*(DD<6e5); u=cv2.GaussianBlur(cv2.dilate(u,np.ones((3,3))),(0,0),1.2); k=1-np.clip(u*1.6,0,1); bg=cv2.GaussianBlur(q*k[...,None],(0,0),22)/(cv2.GaussianBlur(k,(0,0),22)[...,None]+.02); q=q*k[...,None]+bg*(1-k)[...,None]; c=c*(1-w)+q*w
    return c,E
def sea(E,x,y,DD):
    dp=np.clip(-E,0,7000); lv=[0,6,25,70,200,1500,6000]; cs=np.array([(74,100,90),(56,98,98),(32,82,100),(20,64,94),(12,44,78),(8,27,58),(6,18,44)],'f4')[:,::-1]; return np.stack([np.interp(dp,lv,cs[:,k]) for k in range(3)],-1).astype('f4')
def block(j0,j1,nw=NW,nh=NH,bias=0.):
    d=dist(np.arange(j0,j1),nh).astype('f8'); A,DD=np.meshgrid(az(np.arange(nw),nw),d); x,y=DD*np.sin(A),DD*np.cos(A); N_=(j1-j0,nw)
    if d[0]>700: c,E=world(d,A,DD,j0,j1,nw,nh,bias); sw=(E<=0).astype('f4')
    else: c=np.zeros(N_+(3,),'f4'); E=sw=np.zeros(N_,'f4')
    if d[0]<46000 and d[-1]>1500:      # gan: bien lay theo luoi da loc
        in_=sst(pick(G[2],'sea',x,y) if G else (fields(x[:1],y[:1]),pick(G[2],'sea',x,y))[1],.3,.7); sw=np.where(DD<46000,in_,sw)
    sc=sea(E,x,y,DD); hz=sst(-E,-1.,-.1)*sw if d[0]>46000 else sw; c=c*(1-hz[...,None])+sc*hz[...,None]; h=np.where(hz>.5,0,E).astype('f4'); wat=hz.astype('f4'); wt=np.zeros(N_,'f4'); fo=np.zeros(N_,'f4')
    if d[0]<26000:
        cl,hl,wa,we,f_,hill,g=lowland(x,y,DD); wz=1-sst(DD,13000,25000); wz=wz*(1-hz*sst(DD,4000,9000)); wl=(wz*(1-hill))
        hc=c*np.array([.80,.92,.80],'f4')+C3(4,10,3); lum=noise(2,x,y,120,9)*7*(1-sst(DD,4000,12000)); c=np.where(wz[...,None]>0,c*(1-wz[...,None])+(hc+lum[...,None])*wz[...,None],c); c=c*(1-wl[...,None])+cl*wl[...,None]; h=h*(1-wz)+hl*wz; wat=wat*(1-wl)+wa*wl; wt=we*wl; fo=f_*wl+hill*wz*.8
    if d[0]<48000:      # song ngoai vung 25 km
        sd=pick(G[2],'sd',x,y); rv=sst(sd,-8,8)*(1-hz)*sst(DD,13000,25000)*(1-sst(DD,40000,47000)); c=c*(1-rv[...,None])+C3(82,92,80)*rv[...,None]; wat=np.maximum(wat,rv); h=h*(1-rv)
    c=c+(cv2.GaussianBlur(np.random.default_rng(j0).normal(size=N_).astype('f4'),(0,0),.8)*3.0)[...,None]*(1-wat[...,None]); return np.clip(c,0,255).astype('u1'),h.astype('f4'),np.stack([fo,wt,wat],-1)      # BGR: R=nuoc G=uot B=rung
if __name__=='__main__':
    import time; t0=time.time(); fields(np.zeros((1,1),'f4'),np.zeros((1,1),'f4')); print('luoi',round(time.time()-t0),flush=True); what=sys.argv[1:] or ['main','lo','near','cloud']
    if 'main' in what:
        CO=np.zeros((NH,NW,3),'u1'); AX=np.zeros((NH,NW,3),'u1'); HT=np.lib.format.open_memmap(H+'/maps/height.npy','w+','f4',(NH,NW)); B=512
        for j in range(0,NH,B): c,h,a=block(j,j+B); CO[j:j+B]=c; HT[j:j+B]=h; AX[j:j+B]=np.clip(a*255,0,255).astype('u1'); print(j,f'{dist(j):.0f} m',round(time.time()-t0),flush=True) if j%2048==0 else 0
        cv2.imwrite(H+'/maps/color.jpg',CO[::-1],[1,96]); cv2.imwrite(H+'/maps/aux.png',AX[::-1],[cv2.IMWRITE_PNG_COMPRESSION,3]); del CO,AX; HT.flush()
        # noi: do cao tru di phan luoi 2048 x 1024 da co, chia cho khoang cach (do doc), 16 bit
        lo=cv2.resize(cv2.resize(np.array(HT),(1024,2048),interpolation=cv2.INTER_AREA),(NW,NH),interpolation=cv2.INTER_CUBIC); r=(np.array(HT)-lo)/dist(np.arange(NH))[:,None].astype('f4'); del lo; print('noi',np.percentile(r,[.1,5,50,95,99.9]),flush=True); r=np.clip(r/.03*.5+.5,0,1); cv2.imwrite(H+'/maps/relief.png',(cv2.resize(r,(NW//2,NH//2),interpolation=cv2.INTER_AREA)[::-1]*65535).astype('u2')); del r; print('xong chinh',round(time.time()-t0),flush=True)
    if 'xa' in what:      # chi nuong lai mau tu 90 km tro ra, giu nguyen phan gan
        CO=cv2.imread(H+'/maps/color.jpg')[::-1].copy(); B=512
        for j in range(int(row(9e4))//B*B,NH,B): CO[j:j+B]=block(j,j+B)[0]
        cv2.imwrite(H+'/maps/color.jpg',CO[::-1],[1,97]); del CO; print('xong mau xa',round(time.time()-t0),flush=True)
    if 'lo' in what:      # ban mo de nhin tu xa khong nhap nhay: 1 px ~1,2 km va ~9 km
        for nm,rad in(('mid',1200.),('far',9000.)):
            nw,nh=2048,4096; a=cv2.imread(H+'/maps/color.jpg')[::-1]; x_=cv2.imread(H+'/maps/aux.png')[::-1]; q=np.dstack([cv2.resize(a,(nw,nh),interpolation=cv2.INTER_AREA),cv2.resize(x_,(nw,nh),interpolation=cv2.INTER_AREA)[...,2]]).astype('f4'); del a,x_; d=dist(np.arange(nh),nh); O=q.copy(); L=math.log(D1/D0)/nh
            for j in range(nh):      # lam mo ban kinh co dinh theo met: sg diem anh giam dan khi ra xa
                sg=rad/d[j]/(2*math.pi/nw)
                if sg<.6: continue
                if d[j]<rad*1.2: O[j]=np.nan; continue
                k=int(min(3*sg/ (L/(2*math.pi/nw)),700)); j0,j1=max(0,j-k),min(nh,j+k+1); w=np.exp(-.5*((np.arange(j0,j1)-j)*L/(rad/d[j]))**2)*d[j0:j1]**2; r=(q[j0:j1]*w[:,None,None]).sum(0)/w.sum(); O[j]=cv2.GaussianBlur(np.tile(r[None],(1,3,1)),(0,0),sigmaX=min(sg,600),sigmaY=1e-3)[0,nw:2*nw]
            bad=np.isnan(O[:,0,0]); i=np.nonzero(~bad)[0][0]; m=O[i].mean(0); O[bad]=m; cv2.imwrite(H+f'/maps/color_{nm}.png',np.clip(O[::-1],0,255).astype('u1')); print(nm,i,dist(i,nh),flush=True)
    if 'near' in what:      # o vuong 48 m quanh goc, 4096 diem anh (1,2 cm)
        n=4096; c_=(np.arange(n)+.5)/n*48-24; x,y=np.meshgrid(c_,-c_); d=np.hypot(x,y); C=np.zeros((n,n,3),'u1'); A_=C.copy(); HH=np.zeros((n,n),'f4')
        for j in range(0,n,512): c,h,wa,we,fo,hl,g=lowland(x[j:j+512],y[j:j+512],d[j:j+512]); C[j:j+512]=np.clip(c,0,255); A_[j:j+512]=(np.stack([fo,we,wa],-1)*255); HH[j:j+512]=h
        cv2.imwrite(H+'/maps/near_color.jpg',C,[1,96]); cv2.imwrite(H+'/maps/near_aux.png',A_); np.save(H+'/maps/near_h.npy',HH); lo=cv2.GaussianBlur(HH,(0,0),12); cv2.imwrite(H+'/maps/near_relief.png',(np.clip((HH-lo)/.08*.5+.5,0,1)*65535).astype('u2')); print('o gan',HH.min(),HH.max(),flush=True)
    if 'cloud' in what:      # may that VIIRS: trang + khac anh khong may
        O=np.zeros((NH,NW),'u1'); B=512
        for j in range(NH*2//5//B*B,NH,B):
            v=Tv.lp(j,j+B,-.4).astype('f4'); b=Tb.lp(j,j+B,-1).astype('f4'); mn=v.min(-1); sat=(v.max(-1)-mn)/(v.max(-1)+1); a=sst(mn-np.minimum(b.min(-1)*.55,70),62,205)*(1-sst(sat,.22,.5)); O[j:j+B]=a*255
        cv2.imwrite(H+'/maps/cloud.png',O[::-1]); print('may',O.mean(),flush=True)
    print('XONG',round(time.time()-t0),flush=True)
