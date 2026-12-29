"""Day nha Ton Duc Thang (IBC -> cau Ba Son) dung theo so do tren anh nan phang data/melinh/tdt (tools/ton_duc_thang_rectify.py) va anh phoi canh (tools/ton_duc_thang_aim.py).
Marina IFC, The Kross, Nexus: anh cong bo data/melinh/web (chi de xem). u = met tu goc trai khi nhin tu ngoai vao. exec() trong city_blocks.py, ghi de LANDMARKS."""
MATERIALS.update(lmk=tiles('lmk',(.50,.49,.465),(.53,.52,.495),1.2,.6,.006,.7,'uv',.1,(.36,.35,.33)),lpod=tiles('lpod',(.40,.285,.225),(.43,.305,.24),1.2,.6,.012,.8,'uv',.35,(.27,.19,.15)),exb=tiles('exb',(.33,.31,.275),(.36,.34,.30),1.1,.75,.010,.55,'uv',.2,(.22,.21,.19)),rbw=tiles('rbw',(.55,.49,.42),(.58,.52,.45),1.5,1.0,.012,.55,'uv',.2,(.26,.25,.23)),
 ifs=make_material('ifs',(.52,.475,.40),.6),finp=make_material('finp',(.045,.050,.085),.35,.5),brn=make_material('brn',(.20,.165,.14),.55),yfin=make_material('yfin',(.62,.42,.04),.45),dkp=make_material('dkp',(.018,.019,.022),.45,.3),exbl=make_material('exbl',(.02,.09,.42),.45),pred=make_material('pred',(.62,.05,.03),.45),pyel=make_material('pyel',(.70,.42,.04),.45),pblu=make_material('pblu',(.04,.20,.55),.45),
 lmkd=tiles('lmkd',(.27,.27,.26),(.30,.30,.29),1.2,.6,.012,.7,'uv',.15,(.20,.20,.19)),salm=make_material('salm',(.60,.33,.22),.85),brk=tiles('brk',(.23,.075,.045),(.30,.10,.06),.24,.08,.012,.9,'uv',.5,(.35,.30,.26)),nfin=make_material('nfin',(.20,.235,.29),.35,.6),fred=make_material('fred',(.50,.025,.025),.6),fyel=make_material('fyel',(.72,.45,.05),.6),fblu=make_material('fblu',(.08,.30,.45),.6),
 g_rfc=office_glass('g_rfc',(.085,.200,.250),.05,.03,.92,.004,.004),g_nex=office_glass('g_nex',(.100,.215,.265),.06,.03,.92,.004,.0),g_rbk=office_glass('g_rbk',(.028,.225,.190),.07,.04,.84,.004,.004,(.16,.34,.32)),g_krs=office_glass('g_krs',(.170,.265,.320),.07,.03,.92,.005,.02),g_wf=office_glass('g_wf',(.220,.290,.350),.09,.04,.9,.005,.05),g_lim=office_glass('g_lim',(.230,.310,.340),.08,.04,.9,.004,.03),g_cj=office_glass('g_cj',(.300,.420,.365),.06,.12,.35,.003,.0),g_cjb=office_glass('g_cjb',(.110,.200,.340),.15,.05,.85,.004,.05),g_ifc=office_glass('g_ifc',(.026,.046,.080),.12,.04,.85,.003,.0),g_lob=office_glass('g_lob',(.045,.055,.055),.30,.05,.6,.006,.08,(.20,.19,.16)))
def flush_glazing(W,g,z0,z1,mod,fl,o=0.,m='fdk',mw=.022,mo=.035,u0=0,u1=None):      # vach kinh phang, nep manh
    u1=W.L if u1 is None else u1; n=max(1,round((u1-u0)/mod)); nf=max(1,round((z1-z0)/fl)); pane(W,g,u0,u1,z0,z1,n,nf,o)
    for i in range(n+1):
        u=u0+(u1-u0)*i/n
        if g=='g_rfc' and W.n.x>.9 and 18.9<u<21.3: continue      # bo 2 nep dung o o kinh chim Lac dung soi bong (HU CAU, chi cho canh mo dau)
        W.box(m,u-mw,u+mw,z0,z1,o-.02,o+mo)
    for j in range(nf+1): z=z0+(z1-z0)*j/nf; W.box(m,u0,u1,z-mw*1.4,z+mw*1.4,o-.02,o+mo)
def lobby(q,h,col='hsl',d=2.8,st=8.8):      # tang tret lui vao, cot, tran
    for W in walls(q):
        if W.L<3: continue
        a,b=min(d,W.L*.2),W.L-min(d,W.L*.2); flush_glazing(W,'g_lob',0,h,1.8,h/2,-d,u0=a,u1=b); W.box('hso',0,W.L,h-.45,h,-d-.3,0); n=max(1,round(W.L/st)); [W.box(col,max(.1,W.L*i/n-.45),min(W.L-.1,W.L*i/n+.45),0,h-.4,-1.2,-.3) for i in range(n+1)]
def the_landmark(q):
    q=drop_collinear(q); Z=[50.6-3.25*k for k in range(13)]; roof_cap('roofg',q,50.55); rail_=lambda W,z,a,b,o:(W.box('rail',a,b,z+.12,z+1.0,o-.02,o+.02),W.box('hsl',a,b,z+1.0,z+1.06,o-.04,o+.04))
    def bay(W,a,b,ks,log=lambda z:False,np_=5):
        for k in ks:
            z,zt=Z[k+1],Z[k]; W.box('lmk',a,b,z-.38,z+.62,-.35,.0)
            if log(z): pane(W,'g_hdk',a,b,z,zt,3,1,-2.2); W.box('lmk',a,b,z-.38,z,-2.2,0); rail_(W,z+.45,a,b,-.1); W.box('lmk',a,a+.25,z,zt,-2.2,-.3); W.box('lmk',b-.25,b,z,zt,-2.2,-.3)
            else: flush_glazing(W,'g_wf',z+.62,zt-.38,(b-a)/np_,9,-.22,'white',.03,.05,a,b)
        W.box('lmk',a,b,50.2,50.62,-.35,0)
    for W in walls(q):
        E,S_=W.n.x>.7,W.n.y<-.7; L=W.L
        if E: P_=[.45,7.6,15.25,38.2,46.0,54.6]
        elif S_: P_=[13.2,20.6]
        else: n=max(2,round(L/7.7)); P_=[.45+(L-.9)*i/n for i in range(n+1)]
        for u in P_: W.box('lmk',u-.45,u+.45,0,57,-.6,.14)
        for z in(53.4,56.55): W.box('lmk',0,L,z,z+.55,-.6,.10)      # khung rong tren mai
        n_=max(2,round(L/7.7)); [W.box('lmk',L*i/n_-.3,L*i/n_+.3,50.5,57,-.6,.0) for i in range(n_+1)]
        if E:
            hi=lambda z:z>=30.5
            bay(W,.9,7.15,range(12),hi); bay(W,8.05,14.8,range(12)); bay(W,38.65,45.55,range(12)); bay(W,46.45,54.15,range(12),hi); W.quad('lmk',54.6,L,11.6,50.6,-.1)
            for z in(50.6,53.85): pane(W,'g_hdk',46.4,54.2,z,z+2.6,3,1,-2.4); W.box('lmk',46.2,54.4,z+2.6,z+3.2,-2.6,0); rail_(W,z+.1,46.4,54.2,-.1)
            for a,b in((15.7,18.8),(35.3,37.75)):      # khe lom hai ben
                for k in range(12): W.box('lmk',a,b,Z[k+1]-.35,Z[k+1]+.8,-3.4,-3.1); pane(W,'g_hdk',a,b,Z[k+1]+.8,Z[k]-.35,2,1,-3.3)
            [W.box('lmk',a,b,11,50.6,-3.4,0) for a,b in((15.4,15.7),(37.75,38.0))]
            for k in range(13): z=Z[k]; W.box('lmk',18.8,35.3,z-.42,z,-3.3,.35)
            for k in range(12):
                z,zt=Z[k+1],Z[k]; up=1<=k<=6; o=-.35 if k==0 else (-2.9 if up else -1.5); flush_glazing(W,'g_rbk' if k==0 else 'g_hdk',z,zt-.42,1.65,9,o,'white' if k else 'fdk',.03,.05,18.9,35.2)
                if up: rail_(W,z,18.9,35.2,.25); [W.box('hsl',u-.02,u+.02,z,z+1.0,.23,.27) for u in np.arange(18.9,35.3,.55)]
                [W.box('lmk',u-.28,u+.28,z,zt-.4,-1.35,-.78) for u in(23.2,30.9)]
        elif S_:
            W.box('lmk',-3.9,-3.4,0,54,-6,-.6); [(W.box('lmk',-3.9,0,z-.4,z,-6,-.5),W.box('lmk',-3.9,0,z,z+.75,-.75,-.6)) for z in Z[1:]]; W.box('dkp',-3.6,0,0,50,-6,-3)      # dai lo gia tay nam
            for a,b in((0,6.3),(8.9,12.8)): W.quad('lmkd',a,b,0,50.6,0)
            for k in range(16): z=2+3.25*k; (W.box('yfin',7.0,8.2,z,z+3.25,-.5,-.05) if z>31 else pane(W,'g_hdk',6.3,8.9,z,z+3.25,2,1,-.5))
            [W.quad('lmkd',a,b,31,50.6,-.05) for a,b in((6.3,7.0),(8.2,8.9))]; W.box('lmk',0,.8,0,57,-.6,.14); W.box('lmk',0,L,50.2,50.9,-.4,.1)
            for a,b in((1,4),(7,4),(7.2,10.2),(13.2,10.2)): bag.add('lmk',[W.p(a+k,o,z) if z>52 else W.p(b+k,o,z) for o in(0,-.4) for z in(51,56.5) for k in(-.25,.25)],[(0,1,3,2),(4,6,7,5),(0,2,6,4),(1,5,7,3)],[(0,0)]*16)
            bay(W,13.6,20.2,range(12),lambda z:z>=30.5,4)
        else:
            for a,b in zip(P_,P_[1:]): bay(W,a+.4,b-.4,range(12))
        flush_glazing(W,'g_lob',0,11.4,1.9,3.8,-1.6); W.box('lmk',0,L,5.9,8.3,-1.4,-.05); W.box('dkp',0,L,8.3,11.0,-1.5,-1.4); W.box('lmk',0,L,10.9,11.65,-1.7,.05)
        if E: facade_text('The Landmark',W,22.5,6.5,1.25,'gold2',-.02,.08,'C:/Windows/Fonts/timesbd.ttf')
def eximbank(q,H=50):
    q=drop_collinear(q); roof_cap('roofg',q,H); c=np.mean(q,0); prism('exb',[tuple(c+(np.array(p)-c)*.72) for p in q],H-.2,H+3.2,'roofg')
    for W in walls(q):
        E=W.n.x>.7; nf=12; fl=(H-7.4)/nf; m='lmk' if E else 'exb'
        for j in range(nf): z=7.4+j*fl; W.box(m,0,W.L,z-.15,z+1.35,-.4,.0); flush_glazing(W,'g_rbk',z+1.35,z+fl-.15,1.5,9,-.18,'fgn',.025,.04)
        W.box(m,0,W.L,H-.5,H+1.0,-.4,.06); [W.box(m,a,b,0,H+1,-.4,.08) for a,b in((0,.9),(W.L-.9,W.L))]
        if E and W.L<9 and H>48:      # cua vom + tran tuong bo tron
            m0,rr=W.L/2,1.75; V=[(m0+rr*math.cos(i*math.pi/14),48.6+rr*math.sin(i*math.pi/14)) for i in range(15)]; ring_=[(m0-rr,42.2),(m0+rr,42.2)]+V; W.box('lmk',.9,W.L-.9,41.5,H+1,-.4,.10); V2=[(m0+2.6*math.cos(i*math.pi/14),H+.9+1.7*math.sin(i*math.pi/14)) for i in range(15)]; bag.add('lmk',[W.p(u,o,z) for o in(.1,-.4) for u,z in V2],[tuple(range(15))]+[(i,i+15,i+16,i+1) for i in range(14)],[(0,0)]*(15+56)); bag.add('g_rbk',[W.p(u,.13,z) for u,z in ring_],[tuple(range(len(ring_)))],[(u/1.2,z/1.7) for u,z in ring_])
            [W.box('hsl',m0-rr,m0+rr,z-.04,z+.04,.1,.17) for z in(43.9,45.5,47.1,48.7)]; [W.box('hsl',u-.03,u+.03,42.2,48.7,.1,.17) for u in(m0-.6,m0+.6)]
        if W.L>15: n=max(1,round(W.L/7)); [W.box(m,W.L*i/n-.35,W.L*i/n+.35,0,H,-.4,.05) for i in range(1,n)]
        flush_glazing(W,'g_lob',0,7.3,2,3.6,-1.0)
        if E and W.L<9: W.box('exbl',-.2,W.L+.2,5.6,7.9,-.1,.9); facade_text('EXIMBANK',W,.7,6.3,1.0,'hsl',.92,.05)
def lotte_annex(q,h=69):
    W0=max((w for w in walls(drop_collinear(q)) if w.n.x>.7),key=lambda w:w.L); L=W0.L; D_=abs(signed_area(q))/L; box=lambda u0,u1,o0,o1:[tuple(W0.p(u,o,0)[:2]) for u,o in((u0,-o1),(u1,-o1),(u1,-o0),(u0,-o0))]; e=(L-56)/2
    for u0,u1,o0,o1,H,n,main in((e,L-e,0,D_,h,12,True),(0,e,1.6,D_-1.6,47,1,False),(L-e,L,1.6,D_-1.6,47,1,False)):
        k=box(u0,u1,o0,o1); k=k if signed_area(k)>0 else k[::-1]; roof_cap('roofg',k,H-.3)
        for W in walls(k):
            fr=abs(W.n.dot(W0.n))>.7; d=W.L/n; rows=[]; C_=[i*d+d/2 for i in range(n)]
            if fr:
                rows=[(22.15+3.35*j,22.15+3.35*j+1.75,[(c-.78,c+.78,'g_grid',2,1) for c in C_]) for j in range(12) if 22.15+3.35*j+2.8<H]
                if main: rows.append((62.5,64.9,[((c-1.85,c+1.85,'g_hdk',3,1) if 2<=i<=8 else (c-.78,c+.78,'g_grid',2,1)) for i,c in enumerate(C_)]))
            facade(W,'pink',0,H,rows,.36,fr='white',fw=.06)
            for za,zb,ws in rows:
                for a,b,*_ in ws: W.box('yelt',a-.17,b+.17,za-.24,za,-.02,.17); W.box('yelt',a-.14,b+.14,zb,zb+.14,-.02,.08); W.box('yelt',a-.14,a,za,zb,-.02,.07); W.box('yelt',b,b+.14,za,zb,-.02,.07)
            W.box('yelt',-.1,W.L+.1,21.2,21.5,-.05,.12)
            if main: [W.box('yelt',-.12,W.L+.12,z,z+.35,-.05,.18) for z in(61.6,65.6)]
            cornice(W,'yelt',H-1.1,((.35,.18),(.35,.36),(.4,.6)))
            if main and fr and W.n.x>.7: facade_text('LOTTE HOTELS',W,W.L/2-7.6,66.35,1.5,'hsl',.22,.10)
    W0.box('lpod',14,46,9.3,11.0,2.5,13); W0.box('yelt',13.8,46.2,11.0,11.3,2.5,13.2); [W0.box('lpod',u-.6,u+.6,0,9.3,11,12.2) for u in(15,25,35,45)]; facade_text('LOTTE HOTELS & RESORTS',W0,21,9.65,.95,'hsl',13.05,.06)
def lotte_podium(q):
    q=drop_collinear(q); roof_cap('roofg',q,16.6)
    for W in walls(q):
        n=max(1,round(W.L/4.67)); d=W.L/n; rows=[(.2,3.6,[(i*d+.5,(i+1)*d-.5,'g_lob',2,1) for i in range(n)])] if W.L>8 else []
        if W.L>8: rows+=[(10.6,11.6,[(W.L*.12,W.L*.88,'g_hdk',max(1,round(W.L/1.6)),1)]),(14.9,15.9,[(i*d+d/2-.5,i*d+d/2+.5,'g_hdk',1,1) for i in range(n)])]
        facade(W,'lpod',0,17,rows,.3,fr='fdk'); [W.box('lpod',-.06,W.L+.06,z,z+.22,-.05,.10) for z in(9.0,13.4,16.7)]
def blue_glass_tower(q,H,g,fin,u0,du,fw=.24,gap=1.35,fl=3.9,base=9.,crown=True,belt=(),mod=1.5):
    q=drop_collinear(q); roof_cap('roofg',q,H-3.2); lobby(q,base,'dkp' if crown else 'hsl')
    for W in walls(q):
        flush_glazing(W,g,base,H-3 if crown else H,mod,fl); L=W.L
        if crown: pane(W,g,0,L,H-3,H,round(L/mod),1); n=round(L/3); [W.box('hsl',L*i/n-.05,L*i/n+.05,H-3,H,-.35,-.05) for i in range(n+1)]; W.box('fdk',0,L,H-.12,H,-.1,.06)
        n=max(1,int((L-2*u0-gap)/du+1.001)); s0=(L-(n-1)*du-gap)/2
        for i in range(n):
            u=s0+i*du; [W.box(fin,x-fw/2,x+fw/2,base,H-(9 if i==n-1 and crown else 0),-.05,.28) for x in(u,u+gap)]
        for z in belt: W.box('fdk',0,L,z,z+.9,-.05,.22)
def the_kross(q):
    blue_glass_tower(q,137,'g_krs','hsl',1.2,7.6,.42,1.2,3.75,16.,False,(74,),1.35); q=drop_collinear(q); c=np.mean(q,0); prism('rnc',[tuple(c+(np.array(p)-c)*.5) for p in q],136,141,'roofg')
    for W in walls(q): [(W.box('hsl',.2,W.L-.2,z-.5,z,-2.5,.7),W.box('rail',.3,W.L-.3,z+.05,z+1.0,.6,.64)) for z in(5,8.7,12.4)]
def the_riverbank(q):
    S_=0; X=walls(q); Hs=lambda s:float(np.interp(s,(0,8,20,32,45,62),(95,95.4,95.8,95.8,95.4,94.8))); roof_cap('roofg',drop_collinear(q),88); k0=0
    for W in X:
        if W.n.x>.8:
            n=max(1,round(W.L/1.5)); 
            for i in range(n):
                a,b=W.L*i/n,W.L*(i+1)/n; ha,hb=Hs(S_+a),Hs(S_+b); bag.add('g_rbk',[W.p(a,0,8),W.p(b,0,8),W.p(b,0,hb),W.p(a,0,ha)],[(0,1,2,3)],[(k0+i,0),(k0+i+1,0),(k0+i+1,(hb-8)/3.45),(k0+i,(ha-8)/3.45)]); W.box('fgn',a-.018,a+.018,8,ha,-.02,.03); W.box('fgn',a,b,min(ha,hb)-.1,max(ha,hb)+.05,-.3,.05)
            k0+=n; [W.box('fgn',0,W.L,z-.03,z+.03,-.02,.03) for z in np.arange(8,min(Hs(S_),Hs(S_+W.L)),3.45)]
            flush_glazing(W,'g_lob',0,8,2,4,-2); W.box('hso',0,W.L,7.6,8,-2.2,0); u_=lambda s:s-S_
            S_<38 and S_+W.L>22 and [W.box(m_,max(0,22-S_)+e_,min(W.L,38-S_)-e_,za_,zb_,0,o_) for m_,e_,za_,zb_,o_ in(('hsl',0,45.5,46.1,1.8),('g_hdk',.15,46.1,47.6,1.6),('hsl',0,47.6,48.2,1.9))]; S_<42 and S_+W.L>20 and W.box('hsl',max(0,20-S_),min(W.L,42-S_),9.0,9.6,0,5.5); xc=30.
            for ch,cw in zip('LE MERIDIEN',(2,2,1.2,2.5,2,2.1,1.1,2.2,1.1,2,2)):
                if S_<=xc<S_+W.L and ch!=' ': facade_text(ch,W,xc-S_,Hs(xc+1)+.5,2.7,'dkp',-.3,.25)
                xc+=cw
            S_+=W.L
        else:
            L=W.L; N=W.n.y>.3; W.quad('rbw',0,L,0,8,0)
            for j in range(24):
                z=8+3.45*j; W.box('rbw',0,L,z,z+2.25,-.4,0); pane(W,'g_hdk' if not N else 'g_rbk',0,L,z+2.25,z+3.45,max(1,round(L/1.4)),1,-.32)
            W.box('rbw',0,L,90.8,92.2,-.4,.05)
            if N: W.box('brn',10.4,11.9,0,93,-.3,.6); W.box('rbw',11.9,16,0,92,-.3,.06)
            elif L>18: W.box('dkp',L-5.4,L-1.4,12,72,-.3,.05); flush_glazing(W,'g_hdk',12,72,1.3,3.45,.06,u0=L-5.3,u1=L-1.5)
def the_waterfront(q):
    Zb=[8,15,22.5,30,41,48,54.7,61.6,68.6,75.5,82.4,89.3,96.3,104]; X=walls(q); roof_cap('roofg',q,104); q2=scale(drop_collinear(q),off=.9); prism('hsl',q2,107.4,109,'hsl'); c=np.mean(q,0); prism('wht',[tuple(c+(np.array(p)-c)*.42) for p in q],109,117,'roofg'); rg=random.Random(4)
    for W in X:
        L=W.L; n=max(1,round(L/2.75)); pane(W,'dkp',0,L,104,107.4,1,1,-.6)
        for a,b in zip(Zb,Zb[1:]): k=max(1,round((b-a)/3.6)); pane(W,'g_wf',0,L,a,b,n*2,k); W.box('dkp',0,L,b-.42,b+.1,-.05,.10); [W.box('fdk',0,L,a+(b-a)*i/k-.03,a+(b-a)*i/k+.03,-.02,.03) for i in range(1,k)]
        for i in range(n+1): W.box('hsl',L*i/n-.09,L*i/n+.09,0 if L>9 else 8,107.4,-.05,.48); i<n and W.box('fdk',L*(i+.5)/n-.025,L*(i+.5)/n+.025,8,104,-.02,.04)
        flush_glazing(W,'g_lob',0,8,2.75,4,-1.2); W.box('hsl',0,L,7.6,8.1,-1.3,.6)
        south=W.n.y<-.7 and L>20; west=W.n.x<-.8 and L>20
        if south or west:
            u0,u1=(17.2,21.8) if south else (L-7.5,L-3); W.box('dkp',u0,u1,48 if south else 8,104,.0,.50)
            for z in np.arange(49 if south else 9,102,3.45): x=u0+rg.choice((.2,1.3,2.4,3.2)); W.box('gold2',x,x+1.25,z,z+3.4,.50,.62)
        if south: [W.box('dkp',1.3,2.7,z+2.2,z+5.6,.0,.12) for z in np.arange(48,102,6.95)]
def clip_polygon(q,p0,t,c):      # giu phan (p-p0).t >= c
    o=[]; f=lambda p:(p[0]-p0[0])*t[0]+(p[1]-p0[1])*t[1]-c
    for a,b in zip(q,q[1:]+q[:1]):
        fa,fb=f(a),f(b)
        if fa>=0: o.append(a)
        if fa*fb<0: k=fa/(fa-fb); o.append((a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k))
    return o
def lim_block(q,H=127.):
    q=drop_collinear(q); a=min(q,key=lambda p:p[1]); i=q.index(a); b=q[(i+1)%len(q)]; t=np.array(b)-np.array(a); t=t/np.linalg.norm(t); nf=34; fl=(H-3)/nf; cut=lambda z:max(0,(z-100)*.37)
    for j in range(nf):
        z=3+j*fl; k=[p for p in clip_polygon(q,a,t,cut(z+fl/2))]; k2=[p for i_,p in enumerate(k) if math.dist(p,k[i_-1])>.05]
        for W in walls(k2): flush_glazing(W,'g_lim',z,z+fl-.72,1.55,9,0,'fdk',.02,.03); W.box('dkp',-.05,W.L+.05,z+fl-.72,z+fl,-.2,.16); W.box('hso',-.1,W.L+.1,z+fl-.10,z+fl-.02,-.1,.30)
        if z>95 or j==nf-1: roof_cap('roofg',k2,z+fl-.05)
    [flush_glazing(W,'g_lob',0,3,2,3,-.8) for W in walls(q)]
def cj_building(q,H=81.):
    q=drop_collinear(q); roof_cap('roofg',q,H-4); rg=random.Random(9)
    for W in walls(q):
        L=W.L; flush_glazing(W,'g_cj',9,H-4,1.5,1.78,0,'vfr',.02,.03); flush_glazing(W,'g_lob',0,9,2.2,4.5,-1.2); top=W.n.y>.3 and W.n.x>.3; se=W.n.y<-.3 and W.n.x>.3; W.quad('rbw',0,L,H-10 if top else H-4,H-1.5,.05); [W.box('hsl',u-.05,u+.05,H-1.5,H+1.2,-.2,.0) for u in np.arange(.3,L,1.5)]; W.box('hsl',0,L,H-1.6,H-1.4,-.2,.08)
        for j in range(17):
            z=13+3.5*j
            if z>H-13: break
            s=[(.08,.86),(.04,.48),(.12,.88),(.52,.97),(.05,.42),(.30,.92)][(j*5+int(L))%6]; pane(W,'g_cjb',L*s[0],L*s[1],z,z+1.25,max(1,round(L*(s[1]-s[0])/1.5)),1,.04); (j%3==1) and s[1]<.6 and pane(W,'g_cjb',L*.9,L,z,z+1.25,2,1,.04)
        if se:
            W.box('dkp',10.3,11.0,9,52,0,.10); W.box('yfin',10.3,11.0,52,92,-.3,1.1); W.box('dkp',23.6,24.8,28,H-5,.0,.12)
            for j in range(14): z=27+3.5*j; W.box('dkp',30.6,34.6,z,z+1.4,.0,.10)
        if top:
            facade_text('CJ',W,1.6,H-8.2,3.0,'finp',.12,.1)
            for x,z,m in((8.3,H-5.2,'pblu'),(9.6,H-7.3,'pyel'),(7.6,H-8.3,'pred')): bag.add(m,[W.p(x+1.15*math.cos(i*math.tau/20),.16,z+1.3*math.sin(i*math.tau/20)) for i in range(20)],[tuple(range(20))],[(0,0)]*20)
def ifc_tower(q,pod):
    q=drop_collinear(q); c=np.mean(q,0); sc=lambda e,r=0,ox=0,oy=0:[tuple(c+np.array([ox,oy])+np.array([[math.cos(r),-math.sin(r)],[math.sin(r),math.cos(r)]])@((np.array(p)-c)*(1+e/np.linalg.norm(np.array(p)-c)))) for p in q]
    lobby(q,14,'ifs',4,9)
    for z0,z1 in((14,150),(192,235)):
        for W in walls(q):
            flush_glazing(W,'g_ifc',z0,z1,1.5,2.1,0,'fdk',.03,.05); n=round(W.L/4.5); [W.box('hso',W.L*i/n-.07,W.L*i/n+.07,z0,z1,-.02,.16) for i in range(n+1)]
        roof_cap('roofg',q,z1-.1)
    for W in walls(q): W.box('ifs',0,W.L,238.6,240,-1.2,.1); n=round(W.L/9); [W.box('ifs',W.L*i/n-.6,W.L*i/n+.6,235,239,-1.2,.0) for i in range(n+1)]; W.box('ifs',0,W.L,234.6,235.3,-1.2,.12)
    prism('g_hdk',sc(-6.5),149,193,'roofg'); rg=random.Random(6)
    for k in range(9):      # san vuon nho ra, xoay so le
        z=151.2+4.9*k; e,r_,ox,oy=(1.5,3.2,.8,3.8,2.2,3.4,1.2,2.8,.6)[k],(.0,.05,-.045,.03,-.05,.045,-.02,.035,0)[k],*[rg.uniform(-1,1) for _ in range(2)]; p=sc(e,r_,ox,oy); prism('ifs',p,z,z+1.15,'ifs')
        for W in walls(p): W.box('rail',.2,W.L-.2,z+1.2,z+2.2,-.25,-.21)
        for W in walls(sc(-2.5)): n=round(W.L/8); [W.box('ifs',W.L*i/n-.55,W.L*i/n+.55,z+1.1,z+4.95,-1.2,.0) for i in range(n+1)]
    a,b,c_,d=[np.array(p) for p in pod]      # khoi de 5 san lui dan (a,d: phia thap; b,c: phia dong bac)
    for k in range(5):
        f=1-.085*k; p=[tuple(x) for x in(a,a+(b-a)*f,d+(c_-d)*f,d)]; z=5.2*(k+1); prism('ifs',scale(p,off=1.3),z-1.0,z,'ifs'); i_=scale(p,off=-2.2)
        for W in walls(i_): flush_glazing(W,'g_lob',z-5.2,z-1,2,4.2)
        for W in walls(scale(p,off=1.1)): W.box('rail',.2,W.L-.2,z+.05,z+1.0,-.1,-.06)
def louvred_block(q,H=21.):      # khoi lam trang (Bao tang/nha trung bay): lam ngang 0,4 m tu z 8,3
    q=drop_collinear(q); roof_cap('roofg',q,H-.2); rg=random.Random(2)
    for W in walls(q):
        W.quad('salm' if W.L>12 else 'wht',0,W.L,0,8.3,-.5); W.box('hsl',0,W.L,7.9,8.3,-.6,.2); W.L>12 and [f_ for f_ in(W.box('brk',W.L*.40,W.L*.46,0,7.9,-.5,-.35),W.box('brk',W.L*.72,W.L*.80,0,7.9,-.5,-.35),flush_glazing(W,'g_lob',.2,5.4,1.6,2.6,-.40,u0=W.L*.48,u1=W.L*.70))]; W.quad('louv',0,W.L,8.3,H,-.25); [W.box('louv',-.05,W.L+.05,z,z+.23,-.25,.10) for z in np.arange(8.3,H,.40)]
        for z in(10.35,16.2,18.35):
            a=rg.uniform(.15,.4)*W.L; W.box('dkp',a,a+W.L*.45,z,z+.17,-.2,.11)
def barracks(q,H=19.4):      # 4 tang: vom tret, 2 tang cap o vuong, tang tren vom rong (do vang5_1_1)
    q=drop_collinear(q); roof_cap('roofg',q,H-.8)
    for W in walls(q):
        if W.L<6: W.quad('yel',0,W.L,0,H,0); continue
        n=max(1,round(W.L/5.0)); d=W.L/n; two=lambda i:[(i*d+.5,i*d+d/2-.2,'g_hdk',1,1),(i*d+d/2+.2,(i+1)*d-.5,'g_hdk',1,1)]; one=[(i*d+.5,(i+1)*d-.5,'g_hdk',1,1) for i in range(n)]
        facade(W,'yel',0,H,[(.3,4.4,one),(6.0,8.1,[w for i in range(n) for w in two(i)]),(10.6,12.75,[w for i in range(n) for w in two(i)]),(15.2,17.5,one)],1.6,fr=None)
        for za,zt,r in((.3,4.4,1.3),(15.2,17.5,.75)):      # vom dep
            for a,b,*_ in one:
                V=[]; k=12
                for t in range(k+1): x=(a+b)/2-(b-a)/2*math.cos(math.pi*t/k); V+=[W.p(x,.0,zt-r+r*math.sin(math.pi*t/k)),W.p(x,.0,zt)]
                bag.add('yel',V,[(2*t,2*t+2,2*t+3,2*t+1) for t in range(k)],[(0,0)]*4*k)
        for z in(5.0,9.5,14.2): W.box('yelt',-.05,W.L+.05,z,z+.28,-.05,.22); W.box('yelt',0,W.L,z+.75,z+.95,-.1,.08)
        for i in range(n+1): W.box('yel',max(0,i*d-.35),min(W.L,i*d+.35),0,H-1,-.05,.14)
        cornice(W,'yelt',H-1.4,((.35,.2),(.35,.4),(.3,.6)))
        if W.n.x>.7: W.box('yel',W.L/2-2.2,W.L/2+2.2,H-.4,H+1.2,-.5,.1); W.box('yel',W.L/2-1.1,W.L/2+1.1,H+1.2,H+2.3,-.5,.1)
def riverside_office(q):      # Saigon Riverside Office: vai 12 tang 40 m, thap hong 62 m + tum 66 (do tren anh nan phang mat (-60,311)-(-21,300))
    W0=Wall((-60.3,311.0),(-21.0,300.1)); D_=28.5; box=lambda u0,u1,o0,o1:[tuple(W0.p(u,-o,0)[:2]) for u,o in((u0,o0),(u1,o0),(u1,o1),(u0,o1))]
    for k,H,zb,tw in((box(0,W0.L,0,D_),40,0,0),(box(3,W0.L-8,2.5,D_-3),62.5,40,1),(box(10,W0.L-15,7,D_-8),66.5,62.5,2)):
        k=k if signed_area(k)>0 else k[::-1]; roof_cap('roofg',k,H-.2)
        for W in walls(k):
            n=max(1,round(W.L/4.7)); d=W.L/n; rows=[]
            for j in range(40):
                z=5.6+3.22*j
                if tw==2 or z<zb+.5 or z+2.2>H: continue
                rows.append((z,z+1.45,[(((i+.5)*d-1.5,(i+.5)*d+1.5) if tw and abs(i+.5-n/2)<1.1 else ((i+.5)*d-.65,(i+.5)*d+.65))+('g_hdk',2,1) for i in range(n)]))
            facade(W,'pink',zb,H,rows,.3,fr='white',fw=.05); [W.box('yelt',-.06,W.L+.06,z,z+.25,-.05,.14) for z in((26.5,) if not tw else (55.2,) if tw==1 else ())]; cornice(W,'yelt',H-.9,((.3,.18),(.3,.34),(.3,.5)))
def parking_block(q,H=15.):      # khoi thap truoc thap hong: tuong trang, hai hang khe toi
    q=drop_collinear(q); roof_cap('roofg',q,H-.3)
    for W in walls(q): n=max(1,round(W.L/5.5)); d=W.L/n; facade(W,'wht',0,H,[(z,z+1.5,[(i*d+.5,(i+1)*d-.5,'g_hdk',2,1) for i in range(n)]) for z in(4.2,8.2,11.6)] if W.L>4 else [],.4,fr=None); W.box('hsl',-.3,W.L+.3,H-.35,H,-.2,.5)
_f=Wall((-8.4,221.6),(23.2,237.6))      # tuong rao son mau: chi lay mau, KHONG chep tranh
for _i in range(10):
    _a,_b=_f.L*_i/10,_f.L*(_i+1)/10; _f.box(('fred','fred','fyel','fblu')[_i%4],_a,_b,.45,2.7,-.08,0); _f.box('fblu',_a,_b,0,.45,-.08,.01); _m=(_a+_b)/2; bag.add('wht' if _i%4!=2 else 'fblu',[_f.p(_m+1.2*math.cos(t*math.tau/24),.012,1.6+.72*math.sin(t*math.tau/24)) for t in range(24)],[tuple(range(24))],[(0,0)]*24)
LANDMARKS.pop(1151188380,None); LMSKIP-={1151188382}; LMSKIP|={1151026868,1151188380}
LANDMARKS.update({165887817:the_landmark,1151169399:eximbank,1151169398:lambda q:parking_block(q,13),1101627942:lotte_annex,1151199131:lotte_podium,1116582923:lambda q:blue_glass_tower(q,108,'g_rfc','finp',5,8.85),1116582924:lambda q:blue_glass_tower(q,137,'g_nex','nfin',4,8.85),
 820801081:the_riverbank,1435251318:the_kross,409004246:the_waterfront,193085711:lim_block,193141998:cj_building,1432358258:lambda q:ifc_tower(q,[(163.8,752.1),(196.1,786.4),(169.7,811.0),(137.3,776.6)]),1151188382:louvred_block,741094459:barracks,165887834:riverside_office,165887836:parking_block})
