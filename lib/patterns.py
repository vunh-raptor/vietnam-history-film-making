"""Ve hoa van bang numpy/OpenCV: ban do do cao cho giap (theo tuong Kim Cuong chua Doi Son, the ky 12) va hinh xam (Toan thu: 'thai long' o bung, lung, dui; chu Sat That o tay).
python lib/patterns.py -> assets/character/*.png (16 bit cho do cao, 8 bit cho hinh xam: trang = khong co muc)."""
import os,sys,math,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','character'); N=1024
y,x=np.mgrid[0:N,0:N].astype('f4'); X=(x-N/2)/(N/2); Y=(N/2-y)/(N/2); R=np.hypot(X,Y); TH=np.arctan2(Y,X); P=lambda a: (int(round((a[0]+1)*N/2)),int(round((1-a[1])*N/2)))
def outline(cs,w,pr=1.):      # song noi doc duong cong: cs danh sach duong [(x,y)..], w nua be rong
    m=np.full((N,N),255,'u1')
    for c in cs: cv2.polylines(m,[np.array([P(q) for q in c],'i4')],False,0,2,cv2.LINE_AA)
    d=cv2.distanceTransform((m>127).astype('u1'),cv2.DIST_L2,5)/(N/2); return np.clip(1-(d/w)**2,0,1)**.5*pr
def spiral(cx,cy,r0,r1,turns,a0=0.,sg=1,n=160): t=np.linspace(0,1,n); r=r0+(r1-r0)*t**.85; a=a0+sg*turns*2*math.pi*t; return np.c_[cx+r*np.cos(a),cy+r*np.sin(a)]
def knob(cx,cy,r,h=1.,ky=1.): d=np.hypot(X-cx,(Y-cy)/ky)/r; return np.sqrt(np.clip(1-d*d,0,1))*h
def beads(r,n,rb,h=1.): o=np.zeros((N,N),'f4'); [np.maximum(o,knob(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),rb,h),o) for i in range(n)]; return o
highest=lambda *a: np.maximum.reduce(a); mirror_x=lambda c: np.c_[-np.asarray(c)[:,0],np.asarray(c)[:,1]]
def bezier(*p,n=40): p=np.array(p,'f8'); t=np.linspace(0,1,n)[:,None]; k=len(p)-1; return sum(math.comb(k,i)*(1-t)**(k-i)*t**i*p[i] for i in range(k+1))
def chest_plate():      # tam nguc tron, xoay oc (Doi Son)
    dome=np.sqrt(np.clip(1-(R/1.02)**2,0,1))*.22; s=highest(outline([spiral(0,0,.03,.70,2.15,-.6)],.085),outline([spiral(0,0,.03,.70,2.15,-.6+math.pi)],.045,.55),knob(0,0,.10,1.1)); rim=highest(outline([spiral(0,0,.90,.90,1)],.07),outline([spiral(0,0,.755,.755,1)],.022,.6)); return np.where(R<1,dome+.30*highest(s,rim)+.16*beads(.825,44,.030),0),R<.985
def tiger_face():      # mat ho phu o vai
    d=np.sqrt(np.clip(1-(X/.98)**2-(Y/1.0)**2,0,1))**.7*.45; L=[]; mat=lambda f: highest(f(1),f(-1)); q=lambda c,s: np.c_[np.asarray(c)[:,0]*s,np.asarray(c)[:,1]]
    brow=mat(lambda s: highest(outline([q(bezier((.07,.20),(.22,.46),(.52,.44),(.66,.24)),s)],.085),outline([q(spiral(.66,.40,.02,.17,1.35,-1.6),s)],.040,.9))); eyes=mat(lambda s: highest(knob(.30*s,.12,.150,1.15,.85),outline([q(spiral(.30,.12,.185,.185,1),s)],.030,.8))); ng=mat(lambda s: knob(.30*s,.12,.050,-.35)); nose=highest(knob(0,-.13,.17,1.2,.75),mat(lambda s: knob(.135*s,-.17,.085,1.0)),outline([bezier((0,.42),(0,.1),(0,-.05))],.075,.85)); lo=mat(lambda s: knob(.085*s,-.205,.036,-.7))
    cheeks=mat(lambda s: highest(outline([q(spiral(.62,-.18,.02,.21,1.5,2.4),s)],.045,.9),outline([q(bezier((.20,-.22),(.36,-.20),(.52,-.34),(.56,-.52)),s)],.055,.9))); mouth=highest(outline([bezier((-.56,-.42),(-.25,-.30),(0,-.36),(.25,-.30),(.56,-.42))],.065,1.)); teeth=np.zeros((N,N),'f4')
    for i,rx in enumerate(np.linspace(-.46,.46,9)): c=abs(abs(rx)-.345)<.06; h=.30 if c else .13; w=.060 if c else .048; m=(np.abs(X-rx)<w*(1-np.clip((-.42-Y)/h,0,1)**(1.2 if c else 3)))&(Y<-.40)&(Y>-.42-h); teeth=np.maximum(teeth,cv2.GaussianBlur(m.astype('f4'),(0,0),4)*1.05)
    ears=mat(lambda s: outline([q(bezier((.46,.62),(.60,.92),(.80,.72),(.74,.50)),s)],.06)); mane=highest(*[outline([spiral(rr*math.cos(a),rr*math.sin(a),.015,.10,1.25,a+2.2)],.030,.8) for rr,a in [(.86,k) for k in np.linspace(-.35,math.pi+.35,15)]]); king_mark=highest(outline([bezier((-.10,.56),(0,.60),(.10,.56))],.03),outline([bezier((-.13,.66),(0,.70),(.13,.66))],.03),outline([bezier((0,.52),(0,.74))],.03)); h=d+.34*highest(brow,eyes,nose,cheeks,mouth,ears,king_mark*.8,mane*.8)+.30*teeth+.20*(ng+lo); throat=(np.abs(X)<.42)&(Y<-.60)&(Y>-.95); return np.where(throat,h*.35,h),(X/.99)**2+(Y/1.0)**2<1
def blossom():      # hoa tron nhieu canh: goi, khoa dai, gu mu
    p=np.clip(np.cos(TH*8)*.5+.5,0,1)**.6*np.clip(1-np.abs(R-.52)/.24,0,1)**.5; return np.where(R<1,np.sqrt(np.clip(1-R**2,0,1))*.4+.32*highest(p,knob(0,0,.24,1.2),outline([spiral(0,0,.90,.90,1)],.08))+.14*beads(.90,36,.035),0),R<.98
def chime_plate():      # tam bung hinh khanh, may cuon
    bottom=-.55-.30*np.cos(X*math.pi*.98)+.10*np.abs(np.sin(X*math.pi*2.5)); m=(np.abs(X)<.96)&(Y<.93)&(Y>bottom); d=cv2.distanceTransform(m.astype('u1'),cv2.DIST_L2,5)/(N/2); v=np.clip(1-((d-.05)/.045)**2,0,1)**.5; S=[]
    for s in(1,-1): f=lambda c: np.c_[c[:,0]*s,c[:,1]]; S+=[f(spiral(.40,.42,.02,.26,1.6,2.6)),f(spiral(.66,-.06,.02,.17,1.4,1.)),f(spiral(.26,-.20,.02,.17,1.4,4.)),f(bezier((.62,.62),(.95,.5),(.75,.15),(.80,-.02))),f(bezier((.14,.42),(.02,.10),(.10,-.05),(.18,-.08)))]
    r=highest(outline(S,.040),*[.8*knob(a,b,.045) for a,b in((0,.66),(0,-.45),(.52,-.32),(-.52,-.32),(.86,.70),(-.86,.70),(0,.15))]); return np.where(m,.30+.34*highest(r,v)+.05*np.clip(d/.05,0,1),0),m
def save_pattern(k,h,m): h=np.clip(h/1.25,0,1); cv2.imwrite(f'{OUT}/{k}.png',(h*65535).astype('u2')); cv2.imwrite(f'{OUT}/{k}_m.png',(m*255).astype('u1'))
def dragon(k,W_,H_,points,body_width,head_angle,clouds=10,seed=1):      # rong Ly - Tran: than tron lan uon deu, bom toc bay, khong gan guoc. ve net muc
    SS=2; im=np.full((H_*SS,W_*SS),255,'u1'); c=[]; n=900; p=np.array(points,'f8')*[W_*SS,H_*SS]; from scipy.interpolate import splprep,splev; tck,_=splprep(p.T,s=0,k=3); u=np.linspace(0,1,n); C=np.array(splev(u,tck)).T; T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; Nn=np.c_[-T[:,1],T[:,0]]; w=body_width*SS*W_*(.40+.60*np.sin(np.clip(u*1.12+.18,0,1)*math.pi)**.7)*np.where(u>.70,np.clip((1-u)/.30,0,1)**.8*.98+.02,1); Pn=lambda q: np.round(np.asarray(q)).astype('i4'); L=lambda q,t,cl=False: cv2.polylines(im,[Pn(q)],cl,0,max(1,int(t*1.75*SS)),cv2.LINE_AA)
    A,B=C+Nn*w[:,None],C-Nn*w[:,None]; cv2.fillPoly(im,[Pn(np.r_[A,B[::-1]])],135); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; step=body_width*SS*W_*.62; ds=np.interp(np.arange(0,s[-1],step),s,np.arange(n)).astype(int)
    for j,i in enumerate(ds[2:-2]):      # vay: hai hang cung tron so le; bung: vach ngang
        for o in((-.50,.05) if j%2 else (-.22,.33)):
            q=C[i]+Nn[i]*w[i]*o; r=w[i]*.34; a0=math.degrees(math.atan2(T[i,1],T[i,0])); cv2.ellipse(im,tuple(Pn(q)),(max(1,int(r)),max(1,int(r))),a0,-88,88,0,max(1,int(2.6*SS)),cv2.LINE_AA)
        L([C[i]+Nn[i]*w[i]*.62,C[i]+Nn[i]*w[i]*.96+T[i]*w[i]*.12],1.6)
    L(C+Nn*(w*.60)[:,None],1.8); L(A,3.6); L(B,3.6)
    for i in ds[3:-6:1]: q=B[i]; L(np.array([q-T[i]*w[i]*.30,q-Nn[i]*w[i]*.42+T[i]*w[i]*.26,q+T[i]*w[i]*.34]),2.4)      # vay lung rang cua
    rg=np.random.default_rng(seed); h=C[0]; g=math.radians(head_angle); D=np.array([math.cos(g),math.sin(g)]); E=np.array([-D[1],D[0]]); 
    if E[1]>0: E=-E      # E: phia tren dau
    k_=body_width*SS*W_*2.15; F=lambda a,b: h+D*a*k_+E*b*k_; poly=lambda q,t=3.2,closed=True,nen=165: (cv2.fillPoly(im,[Pn(q)],nen),L(q,t,closed))
    for j in range(13): a=-.35-.10*j; e=.62-.115*j; q=bezier(F(-.05,.25-.05*j),F(a,e+.15),F(a-1.25-.1*(j%3),e+.75+.35*math.sin(j)),F(-2.3-.28*(j%4),e*1.2+.55+.25*(j%2)),F(-2.9-.3*(j%3),e+.25)); L(q,3.0)      # bom toc bay ve sau
    poly(np.r_[bezier(F(-.35,.36),F(.1,.62),F(.55,.52),F(1.02,.30)),bezier(F(1.02,.30),F(1.32,.40),F(1.34,.12),F(1.08,.04)),bezier(F(1.08,.04),F(.75,.10),F(.45,-.02),F(.28,-.10)),bezier(F(.28,-.10),F(.60,-.20),F(.88,-.22),F(1.02,-.34)),bezier(F(1.02,-.34),F(.70,-.52),F(.1,-.46),F(-.35,-.34))],3.6,False,135)
    for j in range(9): e=.40-.095*j; q=bezier(F(.10-.05*abs(j-3),e*.92),F(-.25,e+.10),F(-.55-.08*(j%3),e*.9-.08),F(-1.05-.14*(j%4),e*.75+.05*math.sin(j*2.1))); L(q,3.0); L(bezier(q[len(q)//2],F(-.6,e+.12),F(-.85,e-.06)),1.8)      # bom phu len cho dau noi than: khong lo duong cat
    e_=F(.36,.33); r=k_*.115; cv2.circle(im,tuple(Pn(e_)),int(r*1.5),0,int(2.6*SS),cv2.LINE_AA); cv2.circle(im,tuple(Pn(e_)),int(r*.62),0,-1,cv2.LINE_AA); L(bezier(F(.08,.44),F(.34,.72),F(.62,.60)),4.5)
    for t in np.linspace(.40,.98,7): L([F(t,.05),F(t+.035,-.10),F(t+.075,.05)],2.0)
    L(np.array([F(.95,.02),F(1.00,-.17),F(1.07,.06)]),2.6); L(bezier(F(1.12,.34),F(1.50,.75),F(1.15,1.05),F(1.42,1.30)),3.4); L(bezier(F(1.05,.36),F(1.30,.70),F(1.0,.95),F(1.18,1.22)),2.2); L(bezier(F(.85,-.30),F(.9,-.6),F(.62,-.72)),2.6); L(bezier(F(1.15,.22),F(1.7,.1),F(1.75,-.45),F(2.05,-.35)),2.6)      # mao lua, rau
    for i,(cf,sg) in enumerate(((.20,1),(.30,-1),(.62,1),(.72,-1))):      # bon chan ba mong
        j=int(cf*n); b=C[j]+Nn[j]*w[j]*.8*sg; d=Nn[j]*sg*w[j]; t=T[j]*w[j]; kn=b+d*1.0+t*.9; an=kn+d*.75-t*1.0; poly(np.r_[bezier(b-t*.5,kn-t*.2,an-t*.1),bezier(an+t*.25,kn+t*.45,b+t*.5)],2.8)
        for a in(-.9,-.2,.5): L(bezier(an,an+d*.5+t*a*.7,an+d*.55+t*(a*1.3-.3)),3.2)
    for _ in range(clouds):      # may cuon lap khoang trong
        q=rg.random(2)*[W_*SS*.9,H_*SS*.9]+[W_*SS*.05,H_*SS*.05]; r=body_width*SS*W_*rg.uniform(.7,1.2)
        if np.min(np.linalg.norm(C-q,axis=1))<r*1.9+w.max(): continue
        a=rg.random()*6; sg=rg.choice((-1,1)); t=np.linspace(0,1,60); rr=r*(.06+.94*t**.9); an=a+sg*t*8.; c_=np.c_[q[0]+rr*np.cos(an),q[1]+rr*np.sin(an)*.8]; L(c_,2.4); e=c_[-1]; v=c_[-1]-c_[-4]; v/=np.linalg.norm(v); L(bezier(e,e+v*r*1.2,e+v*r*2.+np.array([-v[1],v[0]])*r*.5*sg),2.2)
    im=cv2.resize(im,(W_,H_),interpolation=cv2.INTER_AREA); im=cv2.GaussianBlur(im,(0,0),.8); cv2.imwrite(f'{OUT}/{k}.png',im)
def glyphs(k,s,font_file,size=440):
    f=ImageFont.truetype(font_file,size); im=Image.new('L',(512,512*len(s)),255); d=ImageDraw.Draw(im)
    for i,c in enumerate(s): b=d.textbbox((0,0),c,font=f); d.text((256-(b[0]+b[2])/2,256+512*i-(b[1]+b[3])/2),c,font=f,fill=0,stroke_width=5)
    a=np.array(im).astype('f4'); rg=np.random.default_rng(3); n=cv2.GaussianBlur(rg.normal(size=a.shape).astype('f4'),(0,0),7); n/=n.std(); a=cv2.GaussianBlur(a,(0,0),3)+n*14; a=np.clip((a-120)*5+128,0,255); cv2.imwrite(f'{OUT}/{k}.png',cv2.GaussianBlur(a,(0,0),1.2).astype('u1'))
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); [save_pattern(k,*f()) for k,f in(('chest',chest_plate),('tiger',tiger_face),('flower',blossom),('chime_plate',chime_plate))]
    dragon('dragon_front',1024,1400,[(.62,.16),(.38,.10),(.18,.22),(.34,.35),(.68,.34),(.84,.47),(.62,.58),(.28,.57),(.16,.69),(.38,.80),(.68,.78),(.80,.88),(.60,.95)],.050,8,16,1)
    dragon('dragon_back',1024,1400,[(.40,.13),(.66,.08),(.86,.20),(.66,.33),(.30,.33),(.13,.46),(.36,.57),(.72,.56),(.86,.68),(.62,.79),(.30,.77),(.20,.88),(.44,.95)],.054,172,16,2)
    dragon('dragon_thigh',640,900,[(.60,.14),(.30,.12),(.16,.27),(.44,.38),(.80,.42),(.82,.58),(.46,.64),(.20,.74),(.40,.88),(.66,.93)],.066,10,6,3)
    F='C:/Windows/Fonts/'; ph=next(F+f for f in('simkai.ttf','kaiu.ttf','simsun.ttc','msjh.ttc','msyh.ttc','mingliub.ttc') if os.path.exists(F+f)); print(ph); glyphs('sat_that','殺韃',ph); glyphs('flag_toan','破強敵報皇恩',ph)
