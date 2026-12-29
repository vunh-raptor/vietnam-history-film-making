"""Day nha nhin tu cau Ba Son: Thu Thiem (Opera, Galleria, Hallmark, Mett, Crest), Golden River + Grand Marina, Landmark 81 + Central Park / Sunwah / Saigon Pearl. exec() trong city_blocks.py.
Mat bang: OSM (city_nat.json, osm_far.json). Chieu cao: do tren anh 360 Mapillary (tools/fit_skyline.py, skyline_heights.py). Mat tien: dem tang/nhip tren anh Mapillary + Commons data/melinh/lm81 (c117574726, c179846185-187, c144722734).
Suy doan: mat khuat khong co anh; phan hoan thien cua Grand Marina (anh 2023-24 con dang xay); nha OSM khong ghi so tang."""
FR=random.Random(81)
MATERIALS.update(g_hm=office_glass('g_hm',(.070,.120,.190),.07,.03,.92,.004,.0),g_hm2=office_glass('g_hm2',(.030,.060,.110),.07,.04,.90,.004,.0),g_mt=office_glass('g_mt',(.105,.165,.225),.08,.03,.92,.004,.0),g_op=office_glass('g_op',(.085,.128,.180),.14,.04,.90,.005,.02),g_gr=office_glass('g_gr',(.090,.165,.215),.34,.05,.86,.006,.06,(.20,.22,.22)),
 g_gm=office_glass('g_gm',(.095,.125,.150),.12,.05,.88,.005,.03),g_gmt=office_glass('g_gmt',(.045,.115,.115),.14,.05,.86,.005,.0),g_gal=office_glass('g_gal',(.055,.070,.080),.25,.05,.78,.006,.18,(.36,.34,.29)),g_lm=office_glass('g_lm',(.110,.215,.290),.10,.04,.92,.003,.0),g_lmd=office_glass('g_lmd',(.026,.056,.092),.12,.05,.88,.003,.0),g_sun=office_glass('g_sun',(.030,.070,.120),.18,.05,.80,.004,.05),
 terra=make_material('terra',(.47,.215,.150),.70),brnb=make_material('brnb',(.085,.048,.036),.50,.3),cream=make_material('cream',(.56,.53,.475),.70),galw=tiles('galw',(.40,.37,.32),(.43,.40,.345),1.2,.6,.010,.75,'uv',.15,(.28,.26,.22)),opg=make_material('opg',(.40,.385,.355),.80),slb=make_material('slb',(.47,.46,.44),.6),slv=make_material('slv',(.36,.375,.385),.38,.55),gmg=make_material('gmg',(.200,.208,.212),.55,.2),dkm=make_material('dkm',(.030,.036,.045),.50,.3),lmf=make_material('lmf',(.055,.105,.150),.35,.5),lmc=make_material('lmc',(.42,.50,.56),.35,.5),lmsp=make_material('lmsp',(.50,.51,.50),.45,.4),crw=make_material('crw',(.60,.60,.585),.75),crg=make_material('crg',(.33,.34,.345),.75),
 ap0=window_wall('ap0',(.52,.515,.495),(.045,.065,.085),.66,.52),ap1=window_wall('ap1',(.34,.345,.345),(.045,.065,.085),.70,.55),ap2=window_wall('ap2',(.60,.55,.46),(.09,.10,.10),.55,.50),ap3=window_wall('ap3',(.45,.46,.455),(.045,.075,.110),.78,.60,.6),rtile=make_material('rtile',(.27,.105,.065),.8),rgrey=make_material('rgrey',(.33,.34,.34),.6),manr=make_material('manr',(.075,.150,.235),.5,.2))
def footprint(q,k=1.):      # chu nhat xoay quanh tam
    return q
def floor_bands(W,g,z0,z1,mod,fl,sl='slb',so=.10,sh=.14,m='fdk',mw=.03,mo=.05,every=1,u0=0,u1=None,o=0):
    """Kinh + vach san moi tang + nep dung."""
    u1=W.L if u1 is None else u1; n=max(1,round((u1-u0)/mod)); nf=max(1,round((z1-z0)/fl)); pane(W,g,u0,u1,z0,z1,n,nf,o)
    for i in range(0,n+1,every): u=u0+(u1-u0)*i/n; W.box(m,u-mw,u+mw,z0,z1,o-.02,o+mo)
    for j in range(nf+1): z=z0+(z1-z0)*j/nf; W.box(sl,u0,u1,z-sh/2,z+sh/2,o-.02,o+so)
def balcony_rows(W,u0,u1,z0,z1,fl,dep=1.2,out=.9,g='g_gr',sl='slb',fin=None,rl='rail'):
    """O ban cong: khoet lui dep, tam san vuon out, lan can kinh."""
    nf=max(1,round((z1-z0)/fl)); fh=(z1-z0)/nf; pane(W,g,u0,u1,z0,z1,max(1,round((u1-u0)/1.5)),nf,-dep)
    for u in(u0,u1): bag.add(sl if fin is None else fin,[W.p(u,-dep,z0),W.p(u,0,z0),W.p(u,0,z1),W.p(u,-dep,z1)],[(0,1,2,3),(3,2,1,0)],[(0,z0),(dep,z0),(dep,z1),(0,z1)]*2)
    for j in range(nf+1):
        z=z0+j*fh; W.box(sl,u0,u1,z-.11,z+.11,-dep,out)
        if j<nf: W.box(rl,u0+.05,u1-.05,z+.12,z+1.12,out-.06,out-.03); W.box('fdk',u0,u1,z+1.12,z+1.17,out-.08,out-.01)
def solid(q,h,m,top=None,z0=0): prism(m,q,z0,h,top or 'roofg')
def crown(q,h,k,dh,m='dkm',off=(0,0)):
    c=np.mean(q,0)+np.array(off); prism(m,[tuple(c+(np.array(p)-np.mean(q,0))*k) for p in q],h-.3,h+dh,'roofg')
def edges(q): return [W for W in walls(q)]
# ---------------- Thu Thiem
def hallmark(q,h=131.,zp=21.):      # The Hallmark: kinh xanh dam, nep dung day, cac khe nut toi chay suot
    roof_cap('roofg',q,h-.6); lg=max(edges(q),key=lambda w:w.L)
    for W in edges(q):
        if W.L<6: floor_bands(W,'g_hm2',0,h,1.5,4.2,'dkm',.03,.10,'dkm',.03,.04); continue
        notch=W.L<16; floor_bands(W,'g_hm2' if notch else 'g_hm',0,h+3.2,1.5,4.2,'dkm' if notch else 'nfin',.035,.09,'fdk',.02,.05)
        if not notch: n=round(W.L/1.5); [W.box('slv',W.L*i/n-.035,W.L*i/n+.035,zp+4,h+3.2,0,.30) for i in range(n+1)]
        W.box('slv',0,W.L,h+3.1,h+3.3,-.25,.32)
    crown(q,h,.55,3.0,'dkm')
    for W in sorted(edges(q),key=lambda w:-w.L)[:2]: facade_text('THE HALLMARK',W,max(2,W.L*.12),h-5.5,2.2,'gold2',.34,.12)
def mett(q,h=106.,zp=20.):      # The Mett: hop kinh xam xanh hai sac, vach dung
    roof_cap('roofg',q,h-.6)
    for i,W in enumerate(edges(q)):
        if W.L<6: floor_bands(W,'g_hm2',0,h+2,1.5,4.0,'dkm',.03,.1,'dkm',.03,.04); continue
        k=W.L*(.62 if i%2 else .38); floor_bands(W,'g_mt',0,h+2.5,1.5,4.0,'nfin',.03,.09,'slv',.03,.16,u1=k); floor_bands(W,'g_hm2' if W.L>40 else 'g_hm',0,h+2.5,1.5,4.0,'nfin',.03,.09,'slv',.03,.16,u0=k,o=-.12); W.box('slv',k-.12,k+.12,0,h+2.5,-.15,.24); W.box('slv',0,W.L,h+2.4,h+2.6,-.2,.2)
    crown(q,h,.5,3.2,'dkm')
def crest(q,h=105.,zp=20.):      # The Crest: nha o trang/den, ban cong chong tang
    roof_cap('roofg',q,h); fl=3.6
    for W in edges(q):
        if W.L<4: W.quad('crg',0,W.L,0,h+1.2); continue
        if W.L<20: floor_bands(W,'g_gal',0,h,1.4,fl,'crw',.18,.55,'crg',.22,.12,every=3); W.box('crw',0,W.L,h,h+1.4,-.2,.2); continue
        n=round(W.L/8.8); d=W.L/n
        for i in range(n): a=i*d; W.quad('crw',a,a+.7,0,h+1.2,.0); balcony_rows(W,a+.7,a+d*.60,0,h,fl,1.4,.35,'g_gal','crw'); floor_bands(W,'g_gal',0,h,1.3,fl,'crg',.05,.60,'fdk',.03,.05,u0=a+d*.60,u1=a+d);
        W.box('crw',0,W.L,h,h+1.4,-.2,.15)
    crown(q,h,.6,4.0,'crg')
def galleria(q,h,zp=16.5):      # The Galleria: 12 tang; dai nau vuon ra, cot kem, mai hien kem, ban cong trang
    fl=(h-zp)/11; roof_cap('roofg',q,h)
    for W in edges(q):
        if W.L<3.2: W.quad('galw',0,W.L,0,h+1.0); continue
        if 7<=W.L<16 and W.L<12: W.quad('galw',0,W.L,0,h+1.0); [W.box('fdk',W.L*.25,W.L*.75,zp+j*fl+.9,zp+j*fl+2.7,-.02,.03) for j in range(11)]; continue
        if W.L<7: floor_bands(W,'g_gal',0,h,1.2,fl,'galw',.06,.5,'galw',.12,.10); continue
        if W.L>=22.5 and W.L<26 or 12<=W.L<16:      # dau hoi: hai canh kinh dai nau + khe ban cong giua hai cot kem
            c0,c1=(W.L*.36,W.L*.62) if W.L>=22 else (W.L*.99,W.L)
            for a,b in((0,c0),(c1,W.L)):
                if b-a<1: continue
                floor_bands(W,'g_gal',0,h-fl*.9,1.15,fl,'brnb',.55,.62,'brnb',.035,.10,u0=a,u1=b,o=.35); W.box('galw',a,b,0,h-fl*.9,-.1,.34); pane(W,'g_gal',a+.5,b-.5,h-fl*.9,h+.6,4,1,-.6); W.box('cream',a-.35,b+.35,h+.55,h+1.15,-3.6,1.1); [W.box('cream',u-.2,u+.2,h-fl*.9,h+.6,-.2,.25) for u in(a+.2,(a+b)/2,b-.2)]
            if c1-c0>3: balcony_rows(W,c0+.45,c1-.45,0,h-1.5,fl,1.5,.25,'g_gal','galw'); [W.box('cream',u-.42,u+.42,0,h+.4,-.3,.75) for u in(c0,c1)]
            continue
        n=max(1,round(W.L/8.6)); d=W.L/n      # mat dai: ban cong trang + cot kem
        for i in range(n):
            a=i*d; balcony_rows(W,a+.4,a+d*.56,0,h,fl,1.2,1.15,'g_gal','slb'); floor_bands(W,'g_gal',0,h,1.2,fl,'galw',.08,.70,'fdk',.03,.06,u0=a+d*.56,u1=a+d-.1); W.box('cream',a-.35,a+.40,0,h+.9,-.3,1.3)
        W.box('cream',0,W.L,h+.6,h+1.1,-1.8,1.2)
    crown(q,h,.55,3.2,'crg')
def galleria_podium(q,h=16.5):      # khoi de Galleria: khung dat nung, kinh, tang tret toi
    roof_cap('roofg',q,h)
    for W in edges(q):
        if W.L<3: W.quad('terra',0,W.L,0,h); continue
        pane(W,'g_lob',0,W.L,0,4.6,max(1,round(W.L/2.4)),1,-.9); W.box('terra',0,W.L,4.2,5.3,-1,.30); n=max(1,round(W.L/8.2)); d=W.L/n
        for i in range(n):
            a=i*d; k=(i*5+int(W.L))%3
            for j in range(3):
                z=5.3+j*3.45
                if k==1: balcony_rows(W,a+.4,a+d*.5,z,z+3.45,3.45,1.3,.0,'g_gal','terra'); floor_bands(W,'g_gal',z,z+3.45,1.1,3.45,'brnb',.10,.25,'brnb',.05,.14,u0=a+d*.5,u1=a+d-.35)
                else: floor_bands(W,'g_gal',z,z+3.45,1.1 if j!=1 else 1.65,3.45,'brnb',.10,.25,'brnb',.05,.16,u0=a+.35,u1=a+d-.35); j==1 and W.box('terra',a+d*.42,a+d*.52,z,z+3.45,0,.12)
            W.box('terra',a-.38,a+.38,0,h+.4,-.9,.42)
        W.box('terra',-.1,W.L+.1,h-.9,h+1.0,-.3,.50); W.box('rail',0,W.L,h+1.0,h+1.7,-1.6,-1.57)
def opera(q,h,zp=19.,seed=0):      # Opera Residence: kinh xanh dam; cot ban cong lech bac theo khoi tang; san trang vuon o goc
    q=[(x-3.8,y-4.2) for x,y in q]; roof_cap('roofg',q,h); nf=round((h-zp)/3.55); fl=(h-zp)/nf; r=random.Random(seed)
    for W in edges(q):
        W.quad('dkm',0,W.L,0,zp); long=W.L>40; ns=6 if long else 1; hw_=2.0 if long else .75; cw_=2.6 if long else 5.0; pos=[W.L*(k+.5)/ns for k in range(ns)]; sh=[r.uniform(-1.6,1.6) for _ in range(ns)]
        for j in range(nf):
            z=zp+j*fl
            if j%5==0 and j: sh=[max(-2.2,min(2.2,s_+r.choice((-1.1,1.1)))) for s_ in sh]
            x=0
            for p,s_ in zip(pos,sh):
                a,b=p+s_-hw_,p+s_+hw_; pane(W,'g_op',x,a,z,z+fl,max(1,round((a-x)/1.4)),1); W.box('nfin',x,a,z-.05,z+.05,0,.05); pane(W,'g_gal',a,b,z,z+fl,3,1,-1.3); W.box('slb',a,b,z-.10,z+.10,-1.3,.55); W.box('rail',a+.05,b-.05,z+.1,z+1.1,.47,.50); [bag.add('dkm',[W.p(u,-1.3,z),W.p(u,0,z),W.p(u,0,z+fl),W.p(u,-1.3,z+fl)],[(0,1,2,3),(3,2,1,0)]) for u in(a,b)]; x=b
            pane(W,'g_op',x,W.L,z,z+fl,max(1,round((W.L-x)/1.4)),1); W.box('nfin',x,W.L,z-.05,z+.05,0,.05)
            for a,b in((-1.5,cw_),(W.L-cw_*(1 if long else .7),W.L+1.5)): W.box('slb',a,b,z-.11,z+.11,-.4,1.5); W.box('rail',a,b,z+.11,z+1.1,1.42,1.45); W.box('fdk',a,b,z+1.1,z+1.15,1.40,1.47)
        for i in range(round(W.L/1.4)+1): u=min(W.L,i*1.4); any(abs(u-p)<4 for p in pos) or W.box('fdk',u-.02,u+.02,zp,h,0,.05)
        W.box('rail',0,W.L,h,h+3.0,-.1,-.05); W.box('slv',0,W.L,h+2.95,h+3.1,-.15,.02); [W.box('slv',W.L*i/20-.04,W.L*i/20+.04,h,h+3,-.12,-.02) for i in range(21)]
    crown(q,h,.6,3.4,'dkm')
def opera_podium(q,h=19.):      # khoi de Opera: khung be tong mau da, kinh toi, tang ket thuy tinh tren mai
    roof_cap('roofg',q,h)
    for W in edges(q):
        if W.L<3: W.quad('opg',0,W.L,0,h+1); continue
        n=max(1,round(W.L/7.6)); d=W.L/n; pane(W,'g_lob',0,W.L,0,4.8,n*3,1,-1.0);
        for i in range(n):
            a=i*d
            for j in range(4): z=4.8+j*3.55; pane(W,'g_gal',a+.35,a+d-.35,z,z+3.55,4,1,-1.1); W.box('rail',a+.4,a+d-.4,z+.3,z+1.3,-.12,-.08); W.box('fdk',a+d*.5-.04,a+d*.5+.04,z,z+3.5,-1.1,-1.0)
            W.box('opg',a-.36,a+.36,0,h,-1.1,.35)
        for j in range(5): z=4.8+j*3.55; W.box('opg',0,W.L,z-.32,z+.32,-1.1,.30)
        W.box('rail',0,W.L,h+.3,h+1.4,-.1,-.06)
def thu_thiem_podium(q,h,m='slv',g='g_hm2',fr_=4.2):      # khoi de Hallmark/Mett/Crest: khung xam, kinh, lam dung
    roof_cap('roofg',q,h-.6)
    for W in edges(q):
        if W.L<2.5: W.quad(m,0,W.L,0,h); continue
        n=max(1,round(W.L/8.4)); d=W.L/n; pane(W,'g_lob',0,W.L,0,5.0,n*4,1,-2.0); W.box('slb',0,W.L,4.7,5.0,-2.0,0); nf=max(1,round((h-5.8)/fr_)); fh=(h-5.8)/nf
        for i in range(n):
            a=i*d; lv=(i*3+n)%5==2
            for j in range(nf):
                z=5.8+j*fh
                if lv: W.quad('dkm',a+.3,a+d-.3,z,z+fh,-.35); [W.box(m,u-.05,u+.05,z,z+fh,-.35,.05) for u in np.arange(a+.6,a+d-.4,.55)]
                else: pane(W,g,a+.3,a+d-.3,z,z+fh,5,1,-.12); [W.box('fdk',a+d*k/5-.025,a+d*k/5+.025,z,z+fh,-.12,-.04) for k in range(1,5)]
            W.box(m,a-.3,a+.3,0,h,-.4,.22)
        [W.box(m,0,W.L,5.8+j*fh-.25,5.8+j*fh+.25,-.4,.20) for j in range(nf)]; W.box(m,-.1,W.L+.1,h-1.0,h+.4,-.4,.35)
# ---------------- Golden River + Grand Marina
def golden_river(q,h,txt=None,fl=3.45):      # Vinhomes Golden River: kinh xanh sam gan kin mat, cot ban cong hep, vach trang dut quang, tang ky thuat giua than, dinh vay xam (anh c117574726)
    roof_cap('roofg',q,h); nf=round(h/fl); fh=h/nf; jm=round(nf*.40); r=random.Random(int(h*7)+len(q))
    for W in edges(q):
        if W.L<2.2: floor_bands(W,'g_gr',0,h+3,1.2,fh,'nfin',.05,.12,'slv',.03,.07) if W.L>.5 else W.quad('g_gr',0,W.L,0,h+3); continue
        if W.L<7: pane(W,'g_lmd',0,W.L,0,h,2,nf,-.05); [W.box('gmg',0,W.L*.5 if j%2 else W.L,j*fh-.13,j*fh+.13,-.05,.35) for j in range(1,nf+1)]; [W.box('dkm',u-.12,u+.12,0,h+2,-.1,.25) for u in(.12,W.L-.12)]; continue
        end=W.L<24; n=max(1,round(W.L/(8.6 if not end else 6.0))); d=W.L/n
        for i in range(n):
            a=i*d; g0=a+d*(.70 if not end else .55); floor_bands(W,'g_gr',0,h,1.25,fh,'nfin',.05,.13,'fdk',.03,.06,u0=a,u1=g0); pane(W,'g_lmd',g0,a+d,0,h,2,nf,-1.3)
            for u in(g0,a+d): bag.add('dkm',[W.p(u,-1.3,0),W.p(u,0,0),W.p(u,0,h),W.p(u,-1.3,h)],[(0,1,2,3),(3,2,1,0)])
            for j in range(nf):
                z=j*fh; W.box('gmg',g0,a+d,z-.10,z+.10,-1.3,.30 if j%2 else .12); W.box('rail',g0+.05,a+d-.05,z+.10,z+1.10,.10,.13); r.random()<.38 and W.box('crg',g0-.05,g0+.07,z+.1,z+fh-.1,-.3,.18)
                if end and j%4<2: W.box('gmg',a+d*.10,a+d*.10+.8,z+.3,z+fh-.3,-.02,.10)
        W.box('dkm',0,W.L*(.72 if not end else 1),jm*fh,(jm+1)*fh,-.3,.10); W.box('nfin',0,W.L,h-.15,h+.25,-.2,.12)
        m=max(2,round(W.L/1.3)); W.box('crg' if not end else 'dkm',0,W.L,h+.25,h+4.6,-.5,-.2); [W.box('gmg',W.L*k/m-.09,W.L*k/m+.09,h+.25,h+4.9,-.35,.05) for k in range(m+1)]
    crown(q,h,.55,6.2,'dkm')
    if txt:
        for W in sorted(edges(q),key=lambda w:-w.L)[:2]: facade_text(txt,W,W.L*.06,h+1.4,2.0,'white',.3,.2)
def grand_marina(q,h,fl=3.7,m='gmg',can=True,strip=4):      # Grand Marina: luoi khung xam bac, vai dai kinh xanh ngoc, mai phang vuon
    roof_cap('roofg',q,h); nf=round(h/fl); fh=h/nf; jm=round(nf*.34)
    for W in edges(q):
        if W.L<2: W.quad(m,0,W.L,0,h); continue
        n=max(1,round(W.L/3.3)); d=W.L/n
        for i in range(n):
            t=strip and i%strip==strip//2 and W.L>8; a=i*d; pane(W,'g_gmt' if t else 'g_gm',a,a+d,0,h,2,nf,-.55 if t else -.05); W.box(m,a-.16,a+.16,0,h+1.2,-.55,.32); W.box('fdk',a+d/2-.03,a+d/2+.03,0,h,-.05,.02)
            if t: [W.box('slb',a+.16,a+d-.16,j*fh-.10,j*fh+.10,-.55,.20) for j in range(1,nf)]; [W.box('rail',a+.16,a+d-.16,j*fh+.1,j*fh+1.1,.12,.15) for j in range(1,nf)]
        W.box(m,W.L-.16,W.L+.16,0,h+1.2,-.5,.32)
        for j in range(1,nf+1): W.box(m,0,W.L,j*fh-.34,j*fh+.16,-.1,.16)
        W.box('dkm',0,W.L,jm*fh,(jm+1)*fh-.3,-.1,.22)
    crown(q,h,.74,4.3,'dkm')
    if can: prism('gmg',scale(drop_collinear(q),1,-.8),h+4.2,h+4.8,'roofg')
# ---------------- Landmark 81
LMC=np.array([1659.,2159.]); _a=math.radians(36.9); LMU,LMV=np.array([math.cos(_a),math.sin(_a)]),np.array([-math.sin(_a),math.cos(_a)])
def landmark81_quad(u0,u1,v0,v1): return [tuple(LMC+LMU*u+LMV*v) for u,v in((u0,v0),(u1,v0),(u1,v1),(u0,v1))]
def landmark81_tube(u0,u1,v0,v1,h,z0=0,g='g_lm',dark=False):      # mot ong vuong: kinh xanh ngoc, vach san va nep dung TOI, go goc sang manh, tang ky thuat toi
    q=landmark81_quad(u0,u1,v0,v1); roof_cap('roofg',q,h-1.0)
    for W in edges(q):
        n=max(2,round(W.L/1.6)); fl=3.75; nf=round((h-z0)/fl); pane(W,g,0,W.L,z0,h,n,nf)
        for j in range(nf+1): z=z0+(h-z0)*j/nf; big=z<283 or j%2==0; W.box('dkm' if dark else 'lmf',0,W.L,z-(.42 if big else .10),z+(.42 if big else .10),-.02,.12)
        for i in range(0,n+1,2): W.box('dkm' if dark else 'lmf',W.L*i/n-.06,W.L*i/n+.06,z0,h,-.02,.10)
        for u in(.15,W.L-.15): W.box('dkm' if dark else 'lmc',u-.15,u+.15,z0,h+.8,-.05,.22)
        for zb in(83,207,281,366):
            if zb+4<h: W.box('dkm',-.05,W.L+.05,zb,zb+4.4,-.05,.26)
        W.box('lmc',-.1,W.L+.1,h-.2,h+.8,-.2,.24)
def landmark81():
    """Bo ong ghep 9,6 m, xoay 36,9 do. Bac giat cap do tren anh c117574726 (0,585 m/diem anh, nhin tu ben Bach Dang): 400, 395, 384, 341, 328, 308, 304, 299, 215 m; tang ky thuat 366-370, 281-285, 207-213 m."""
    landmark81_tube(-6.5,16.5,2.5,18.5,380,0,'g_lmd',True)      # loi toi giua cac ong
    for a in((-9.6,3.2,10.0,21.2,395),(5.2,19.2,10.6,21.2,392),(-9.6,3.2,-.4,8.8,384),(5.2,19.2,-.4,8.8,389)): landmark81_tube(*a)      # cum dinh
    prism('g_lmd',landmark81_quad(-7,1.5,11.5,19.5),394,400.5,'roofg'); [W.box('dkm',0,W.L,390.2,395.2,-.05,.26) for W in edges(landmark81_quad(-9.6,3.2,10.0,21.2))]
    for a in((-19.6,-9.6,8.4,17.2,341),(-23.6,-9.6,12.4,21.6,328),(-27.4,-9.6,14.5,23.6,304),(-27.4,-20,20,23.6,308),(-9.6,4.0,-9.2,-.4,299),(6.6,19.8,-9.2,-.4,299)): landmark81_tube(*a)
    landmark81_tube(-17,-5,-1.5,9,296,0,'g_lmd',True)
    for a in((19.2,27,-8,.6,303),(19.2,27,9.4,19.2,309),(-9.6,3.0,21.2,28.8,232),(8,21,21.2,28.8,224),(-28.8,-14.4,23.6,28.8,215),(-28.8,-14.4,4.5,14.5,213)): landmark81_tube(*a)
    landmark81_tube(17,25.5,-4,14,240,0,'g_lmd',True); landmark81_tube(-24,-9.6,-4.5,4.5,190); landmark81_tube(-14,14,-7,24,186,0,'g_lmd',True)
    for a in((-22,-7,-19.2,-9.2,170),(-2.4,12,-19.2,-9.2,176),(16,28.8,-19.2,-9.2,166),(-28.8,-14,-28.8,-19.2,84),(-9.6,9.6,-28.8,-19.2,84),(14,28.8,-28.8,-19.2,84),(-28.8,-22,-19.2,8,84)): landmark81_tube(*a)
    landmark81_tube(-26,26,-26,-12,80,0,'g_lmd',True)
    q=landmark81_quad(-5.6,4.2,5.9,13.7)      # ngon: hop luoi thep xam sang, long rong nhin thay khung
    prism('nfin',scale(q,1,-1.3),380,455,'nfin')
    for W in edges(q):
        W.quad('lmsp',0,W.L,380,402); n=4
        for i in range(n+1): W.box('lmsp',W.L*i/n-(.26 if i in(0,n) else .09),W.L*i/n+(.26 if i in(0,n) else .09),380,457,-.3,.05)
        for z in np.arange(402,457.1,2.5): W.box('lmsp',0,W.L,z-.16,z+.16,-.3,.02)
        for k,z in enumerate(np.arange(402,454,5.0)): bag.add('lmsp',[W.p(W.L*(k%2),0,z),W.p(W.L*(k%2)+(.45 if k%2==0 else -.45),0,z),W.p(W.L*(1-k%2),0,z+5),W.p(W.L*(1-k%2)-(.45 if k%2==0 else -.45),0,z+5)],[(0,1,2,3),(3,2,1,0)])
    c=np.mean(q,0); prism('lmsp',[tuple(c+np.array(o)*.9) for o in((-1,-1),(1,-1),(1,1),(-1,1))],456,459,'lmsp'); prism('dkm',[tuple(c+np.array(o)*.25) for o in((-1,-1),(1,-1),(1,1),(-1,1))],459,461.2,'dkm')
# ---------------- Central Park, Sunwah, Saigon Pearl, Manor... (cach 1,2-2,3 km)
def apartment_tower(q,h,w='ap0',g='g_sun',rec=11.,fl=3.4,cr='crg',lines='crw',rd=1.5,kr=.62):      # thap can ho: luoi cua so + khe toi co ban cong
    q=drop_collinear(q); roof_cap('roofg',q,h); nf=round(h/fl); fh=h/nf
    for W in walls(q):
        if W.L<7: pane(W,w,0,W.L,0,h,max(1,round(W.L/3.3)),nf); continue
        n=max(1,round(W.L/rec)); d=W.L/n
        for i in range(n):
            a=i*d; r0,r1=a+d*.40,a+d*.40+2.9; pane(W,w,a,r0,0,h+1.4,max(1,round((r0-a)/2.6)),nf); pane(W,w,r1,a+d,0,h+1.4,max(1,round((a+d-r1)/2.6)),nf); pane(W,g,r0,r1,0,h,2,nf,-rd)
            [bag.add(lines,[W.p(u,-rd,0),W.p(u,0,0),W.p(u,0,h),W.p(u,-rd,h)],[(0,1,2,3),(3,2,1,0)]) for u in(r0,r1)]; [W.box(lines,r0,r1,j*fh-.12,j*fh+.12,-rd,-.1) for j in range(1,nf+1)]
            W.box(lines,a-.25,a+.25,0,h+1.8,-.05,.35)
        [W.box(lines,0,W.L,j*fh-.12,j*fh+.12,-.05,.10) for j in range(0,nf+1,1)] if W.L>9 else None; W.box(cr,0,W.L,h+.6,h+1.8,-.3,.2)
    if kr: crown(q,h,kr,6.5,cr); crown(q,h,.35,10.,cr)
def sunwah(q,h,sgn=False):
    q=drop_collinear(q); roof_cap('roofg',q,h); nf=round(h/3.4); fh=h/nf
    for W in walls(q):
        n=max(1,round(W.L/10)); d=W.L/n
        for i in range(n):
            a=i*d
            if i%2 or n==1 and W.L<7: floor_bands(W,'g_sun',0,h,1.6,fh,'nfin',.05,.10,'fdk',.03,.05,u0=a,u1=a+d,o=-.9)
            else: pane(W,'ap3',a,a+d,0,h+1.5,max(1,round(d/2.5)),nf); [W.box('crg',a,a+d,j*fh-.09,j*fh+.09,-.05,.10) for j in range(nf+1)]; [W.box('crw',u-.18,u+.18,0,h+1.5,-1,.25) for u in(a,a+d)]
        W.box('crw',0,W.L,h+.6,h+1.8,-.9,.2)
    crown(q,h,.6,7,'g_sun' if False else 'dkm')
    if sgn:
        for W in sorted(walls(q),key=lambda w:-w.L)[:4]:
            if W.n.y<.2: W.box('crg',W.L*.1,W.L*.9,h-6,h+2,.2,.6); facade_text('SUNWAH PEARL',W,W.L*.13,h-3.6,W.L*.8/8.2,'white',.65,.2)
def the_manor(q,h):      # The Manor: hai thap kem mai mansard xanh tren khoi thap hon (c117574726)
    a,b,c,d=[np.array(p) for p in drop_collinear(q)[:4]]
    if np.linalg.norm(b-a)<np.linalg.norm(c-b): a,b,c,d=b,c,d,a
    P_=lambda u,v: tuple((a*(1-u)+b*u)*(1-v)+(d*(1-u)+c*u)*v); R_=lambda u0,u1,v0,v1:[P_(u0,v0),P_(u1,v0),P_(u1,v1),P_(u0,v1)]
    apartment_tower(R_(0,1,.06,.94),h*.72,'ap2','g_sun',10,3.3,'cream','cream',1.1,0)
    for u0,u1 in((.10,.46),(.56,.95)):
        t=R_(u0,u1,0,1); apartment_tower(t,h,'ap2','g_sun',10,3.3,'cream','cream',1.1,0); m=np.mean(t,0); q0=[tuple(m+(np.array(p)-m)*.80) for p in t]; q1=[tuple(m+(np.array(p)-m)*.46) for p in t]; prism('cream',q0,h,h+3.5,'cream'); bag.add('manr',[(*p,h+3.5) for p in q0]+[(*p,h+11) for p in q1],[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)]+[(4,5,6,7)])
OSF={}
for b in json.load(open(EP+'/data/melinh/osm_far.json',encoding='utf8')): b['q']=[tuple(p) for p in b['q']]; b['q']=b['q'] if signed_area(b['q'])>0 else b['q'][::-1]; OSF[b['id']]=b
LANDMARKS.update({1518796651:hallmark,1518796654:mett,1518796656:crest,1159237479:lambda q:galleria(q,56),1159237480:lambda q:galleria(q,55),1159237481:lambda q:galleria(q,56),1159237476:galleria_podium,1159237477:galleria_podium,1159237478:galleria_podium,1347034688:lambda q:opera(q,103,seed=1),1347034687:lambda q:opera(q,98,seed=2),1082491359:opera_podium,
 1518796652:lambda q:thu_thiem_podium(q,21,'dkm','g_hm2'),1518796657:lambda q:thu_thiem_podium(q,20,'slv','g_mt'),1518796655:lambda q:thu_thiem_podium(q,20,'gmg','g_gal'),1518796658:lambda q:thu_thiem_podium(q,20,'gmg','g_gal'),
 1151026866:lambda q:grand_marina(q,188,strip=5),1595534711:lambda q:grand_marina(q,188,strip=4),1595534714:lambda q:grand_marina(q,188,strip=5),1151026867:lambda q:grand_marina(q,180,strip=4),1151026864:lambda q:grand_marina(q,150,strip=3),1151026862:lambda q:grand_marina(q,96,strip=3,can=False),1151026863:lambda q:grand_marina(q,96,strip=3,can=False)})
def edge_strip(q,i,t):      # lay dai rong t doc canh i cua mat bang (khi OSM ve gop khoi de)
    a,b,c,d=[np.array(q[(i+k)%len(q)]) for k in range(4)]; n=(d-a)/np.linalg.norm(d-a); return [tuple(p) for p in(a,b,b+n*t,a+n*t)]
def pearl_plaza(q,h):      # thap Pearl Plaza: luoi trang, bang kinh xanh
    apartment_tower(q,h,'ap3','g_sun',99,3.6,'crw','crw',.6,.5)
    for W in sorted(walls(drop_collinear(q)),key=lambda w:-w.L)[:4]: W.L>15 and pane(W,'g_sun',W.L*.28,W.L*.70,h*.62,h*.84,8,8,.3)
FAR={781472132:lambda q:grand_marina(q,172,3.6,'slv',True,0),1595757583:lambda q:golden_river(q,172),781446087:lambda q:golden_river(q,171,'VINHOMES GOLDEN RIVER'),1595757582:lambda q:golden_river(q,170),1595757581:lambda q:golden_river(q,143),700018338:lambda q:golden_river(q,122),622296615:lambda q:grand_marina(q,22,5.5,'slv',False,0),622296616:None,622296617:None,622296618:None,
 875450341:lambda q:sunwah(q,150),875450342:lambda q:sunwah(edge_strip(drop_collinear(q),next(i for i,(a,b) in enumerate(zip(drop_collinear(q),drop_collinear(q)[1:]+drop_collinear(q)[:1])) if b[1]<a[1]-40 and b[0]>a[0]),27.),150),1047550718:lambda q:sunwah(q,146,True),
 193288959:lambda q:the_manor(q,86),1041009973:lambda q:the_manor(q,100),1041009972:lambda q:apartment_tower(q,58,'ap2',lines='cream',cr='cream'),193288949:lambda q:apartment_tower(q,120,'ap2',lines='cream',cr='cream'),1041161640:lambda q:apartment_tower(q,128,'ap2',lines='cream',cr='cream'),193288938:lambda q:apartment_tower(q,120,'ap2',lines='cream',cr='cream'),502984598:lambda q:apartment_tower(q,84,'ap3',lines='crw',cr='crw',kr=.4),
 576987250:lambda q:apartment_tower(q,164,'ap0'),576987251:lambda q:apartment_tower(q,38,'ap3',lines='crw',cr='crw',kr=0),1300985216:lambda q:pearl_plaza(q,126),1300985217:lambda q:apartment_tower(q,90,'ap1',kr=0),192289496:lambda q:apartment_tower(q,68,'ap1')}
TTG=json.load(open(EP+'/data/melinh/tt_green.json')); paver('lawn','aerial_grass_rock',.055,.50,(.52,.92,.26)); paver('earth','aerial_grass_rock',.045,.72,(1.15,.95,.66)); ground_sheet('lawn',TTG['grass'],.215); ground_sheet('earth',TTG['soil'],.17); BTF=json.load(open(EP+'/data/melinh/bt_fill.json')); CITY_DATA['ttrees']=TTG['trees']+BTF['trees']      # bo Thu Thiem (tools/thu_thiem_green.py)
def far_city():
    n=0; ww=('ww0','ww0','ww1','ww1','ww2','ww4','ap0')
    for k,b in OSF.items():
        if k in BUILDINGS or k in LANDMARKS: continue
        q=b['q']; t=b['t']
        if k in FAR:
            if FAR[k]: FAR[k](q)
            n+=1; continue
        A_=abs(signed_area(q)); r=random.Random(k)
        if A_<30: continue
        try: h=float(str(t.get('height','')).split()[0])
        except (ValueError,IndexError): h=0
        lv=str(t.get('building:levels','')).split(';')[0]; h=h or (float(lv)*3.4+1 if lv.replace('.','',1).isdigit() else 0)
        if not h: h=3.5*r.choice((3,3,4,5) if A_<160 else (3,4,5,6) if A_<700 else (3,4,6))+.6
        nm=t.get('name','')
        if h>=60 and ('Park' in nm or 'Central' in nm or 'Landmark' in nm or math.dist(np.mean(q,0),LMC)<480): apartment_tower(q,h,'ap1' if r.random()<.35 else 'ap0')
        elif h>=45: apartment_tower(q,h,r.choice(('ap0','ap1','ap2')),rec=r.uniform(9,13))
        else:
            w=r.choice(ww); q=drop_collinear(q)
            if len(q)<3: continue
            for W in walls(q): pane(W,w,0,W.L,0,h+.7,max(1,round(W.L/3.2)),max(1,round(h/3.4)))
            roof_cap('roofg',q,h)
        n+=1
    r=random.Random(3)      # nha pho lap cho trong OSM (tools/binh_thanh_houses.py): vi tri tung can la ngau nhien
    for q,h in BTF['houses']:
        w=r.choice(('ww0','ww0','ww1','ww1','ww2','ww4')); X=walls([tuple(p) for p in q])
        for i,W in enumerate(X): pane(W,w,0,W.L,0,h+.8,max(1,round(W.L/2.6)),max(1,round(h/3.5))) if W.L<9 and i%2==0 else W.quad(r.choice(('rnc','wht','roofg')),0,W.L,0,h+.8)
        roof_cap(r.choice(('roofg','roofg','rtile','rgrey')),[tuple(p) for p in q],h)
    q=OSF[7932943]['q']; c=np.mean(q,0); apartment_tower([(x-c[0]+1532,y-c[1]+2126) for x,y in q],162,'ap0')      # thap Central Park OSM thieu: tim bang giao hai tia nhin c117574726 + pano b05 (sai so vi tri ~ +-100 m theo chieu sau)
    landmark81(); print('nha xa OSM',n,'mat',sum(len(d[1]) for d in bag.d.values()),flush=True)
