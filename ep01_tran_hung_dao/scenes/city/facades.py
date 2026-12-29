"""Mat tien cac toa nha quanh cong truong Me Linh. Chay bang exec() trong me_linh_square.py (dung bag, Wall, way_ring, prism, tiles, glass...).
Can cu: anh nan phang data/melinh/facade/*_front|_east.jpg, Commons c54381800, c57999524, c57881279/90/98, c59237683, c59145606, anh n3 (Hilton). Mat khuat: suy doan."""
facade_random=random.Random(11)
def office_glass(name,col,var=.25,rough=.05,metal=.85,wob=.010,blind=.25,bcol=(.42,.42,.38)):
    """Kinh theo TUNG TAM: 1 o UV = 1 tam, nen mang sang/toi trung khung. blind = ti le tam co rem keo xuong."""
    m=bpy.data.materials.new(name); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; b=N['Principled BSDF']
    def nd(t,**k): n=N.new(t); [setattr(n,a,v) for a,v in k.items()]; return n
    def M(op,a,c=None): n=nd('ShaderNodeMath',operation=op); [L.new(v,n.inputs[i]) if hasattr(v,'links') else setattr(n.inputs[i],'default_value',v) for i,v in enumerate((a,c)) if v is not None]; return n.outputs[0]
    uv=nd('ShaderNodeUVMap'); f=nd('ShaderNodeVectorMath',operation='FLOOR'); L.new(uv.outputs[0],f.inputs[0]); fr=nd('ShaderNodeVectorMath',operation='FRACTION'); L.new(uv.outputs[0],fr.inputs[0]); w=nd('ShaderNodeTexWhiteNoise',noise_dimensions='2D'); L.new(f.outputs[0],w.inputs['Vector']); sp=nd('ShaderNodeSeparateColor'); L.new(w.outputs['Color'],sp.inputs[0]); fy=nd('ShaderNodeSeparateXYZ'); L.new(fr.outputs[0],fy.inputs[0])
    r=nd('ShaderNodeMapRange'); r.inputs[3].default_value=1-var; r.inputs[4].default_value=1+var; L.new(w.outputs['Value'],r.inputs[0])
    x=nd('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); x.inputs[0].default_value=1; x.inputs[6].default_value=(*col,1); L.new(r.outputs[0],x.inputs[7])
    has=M('LESS_THAN',sp.outputs[0],blind); low=M('GREATER_THAN',fy.outputs[1],M('MULTIPLY',sp.outputs[1],.8)); bl=M('MULTIPLY',M('MULTIPLY',has,low),.55)
    y=nd('ShaderNodeMix',data_type='RGBA'); L.new(bl,y.inputs[0]); L.new(x.outputs[2],y.inputs[6]); y.inputs[7].default_value=(*[c*.6+d*.4 for c,d in zip(bcol,col)],1); L.new(y.outputs[2],b.inputs['Base Color']); L.new(M('SUBTRACT',metal,M('MULTIPLY',bl,metal*.8)),b.inputs['Metallic'])
    g=nd('ShaderNodeNewGeometry'); v=nd('ShaderNodeVectorMath',operation='SUBTRACT'); v.inputs[1].default_value=(.5,.5,.5); L.new(w.outputs['Color'],v.inputs[0]); sc=nd('ShaderNodeVectorMath',operation='SCALE'); sc.inputs['Scale'].default_value=wob; L.new(v.outputs[0],sc.inputs[0]); a=nd('ShaderNodeVectorMath',operation='ADD'); L.new(g.outputs['Normal'],a.inputs[0]); L.new(sc.outputs[0],a.inputs[1]); n=nd('ShaderNodeVectorMath',operation='NORMALIZE'); L.new(a.outputs[0],n.inputs[0]); L.new(n.outputs[0],b.inputs['Normal'])
    b.inputs['Roughness'].default_value=rough; return m
def window_wall(name,wall,win,wx_=.62,wy=.52,rough=.8):
    """Nha phia xa: 1 o UV = 1 o cua so (3,3 x 3,4 m); cua so lom bang bump."""
    m=office_glass(name,win,.45,.12,.55,.0,.35); N,L=m.node_tree.nodes,m.node_tree.links; b=N['Principled BSDF']
    uv=N.new('ShaderNodeUVMap'); s_=N.new('ShaderNodeSeparateXYZ'); f=N.new('ShaderNodeVectorMath'); f.operation='FRACTION'; L.new(uv.outputs[0],f.inputs[0]); L.new(f.outputs[0],s_.inputs[0]); mk=None
    for i,k in((0,wx_),(1,wy)):
        a=N.new('ShaderNodeMath'); a.operation='SUBTRACT'; a.inputs[1].default_value=.5 if i==0 else .54; L.new(s_.outputs[i],a.inputs[0]); c=N.new('ShaderNodeMath'); c.operation='ABSOLUTE'; L.new(a.outputs[0],c.inputs[0]); d=N.new('ShaderNodeMath'); d.operation='LESS_THAN'; d.inputs[1].default_value=k/2; L.new(c.outputs[0],d.inputs[0])
        if mk is None: mk=d.outputs[0]
        else: e=N.new('ShaderNodeMath'); e.operation='MULTIPLY'; L.new(mk,e.inputs[0]); L.new(d.outputs[0],e.inputs[1]); mk=e.outputs[0]
    no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=.25; no.inputs['Detail'].default_value=6; g=N.new('ShaderNodeNewGeometry'); L.new(g.outputs['Position'],no.inputs['Vector']); r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; r.inputs[3].default_value=.72; r.inputs[4].default_value=1.1; L.new(no.outputs[0],r.inputs[0]); wc=N.new('ShaderNodeMix'); wc.data_type='RGBA'; wc.blend_type='MULTIPLY'; wc.inputs[0].default_value=1; wc.inputs[6].default_value=(*wall,1); L.new(r.outputs[0],wc.inputs[7])
    old=b.inputs['Base Color'].links[0].from_socket; x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(mk,x.inputs[0]); L.new(wc.outputs[2],x.inputs[6]); L.new(old,x.inputs[7]); L.new(x.outputs[2],b.inputs['Base Color'])
    om=b.inputs['Metallic'].links[0].from_socket; q=N.new('ShaderNodeMath'); q.operation='MULTIPLY'; L.new(om,q.inputs[0]); L.new(mk,q.inputs[1]); L.new(q.outputs[0],b.inputs['Metallic']); rr=N.new('ShaderNodeMapRange'); rr.inputs[3].default_value=rough; rr.inputs[4].default_value=.12; L.new(mk,rr.inputs[0]); L.new(rr.outputs[0],b.inputs['Roughness'])
    for l in list(b.inputs['Normal'].links): L.remove(l)
    bp=N.new('ShaderNodeBump'); bp.invert=True; bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.15; L.new(mk,bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
MATERIALS.update(
 g_teal=office_glass('g_teal',(.068,.195,.200),.20,.04,.88,.008,.05,(.30,.45,.42)),g_ren=office_glass('g_ren',(.065,.135,.115),.40,.06,.75,.01,.40,(.24,.33,.29)),g_hil=office_glass('g_hil',(.215,.245,.265),.14,.04,.9,.008,.07,(.34,.36,.36)),g_hdk=office_glass('g_hdk',(.05,.065,.08),.3,.05,.8,.008,.05),
 g_vcb=office_glass('g_vcb',(.47,.51,.555),.12,.05,.9,.008,.12,(.55,.57,.56)),g_core=office_glass('g_core',(.155,.21,.26),.25,.04,.9,.008,.0),g_ts=office_glass('g_ts',(.066,.180,.172),.14,.05,.9,.010,.03,(.10,.22,.21)),g_ibc=office_glass('g_ibc',(.045,.05,.055),.45,.07,.7,.010,.25,(.20,.20,.18)),g_bit=office_glass('g_bit',(.34,.44,.52),.18,.06,.9,.008,.1),
 mlp=tiles('mlp',(.108,.043,.030),(.126,.053,.038),1.45,.86,.022,.38,'uv',.35,(.055,.024,.018)),mlp2=tiles('mlp2',(.092,.037,.026),(.105,.043,.031),1.45,.70,.02,.35,'uv',.35,(.05,.02,.015)),mlc=make_material('mlc',(.135,.060,.043),.42),
 rnw=tiles('rnw',(.365,.310,.245),(.385,.330,.262),1.5,1.05,.016,.7,'uv',.25,(.27,.235,.195)),rnc=make_material('rnc',(.385,.330,.262),.65),rnp=tiles('rnp',(.225,.092,.064),(.255,.108,.076),1.5,.75,.022,.4,'uv',.35,(.10,.04,.03)),rnq=make_material('rnq',(.20,.080,.056),.42),
 vsl=tiles('vsl',(.50,.445,.37),(.53,.475,.40),1.4,1.33,.014,.55,'uv',.25,(.30,.27,.22)),vsp=make_material('vsp',(.36,.37,.36),.3,.3),vfr=make_material('vfr',(.42,.42,.41),.35,.7),
 hsl=make_material('hsl',(.62,.64,.65),.35,.25),hso=make_material('hso',(.16,.17,.18),.6),hbg=tiles('hbg',(.29,.25,.175),(.32,.28,.195),1.5,.95,.03,.45,'uv',.3,(.22,.19,.14)),rail=glass('rail',(.30,.40,.40),(2,2,2),.1,.04,.55),
 fdk=make_material('fdk',(.030,.032,.032),.4,.5),fgn=make_material('fgn',(.030,.050,.045),.45,.3),ibw=tiles('ibw',(.62,.51,.29),(.64,.53,.305),6,3.3,.012,.8,'uv',.15,(.46,.38,.22)),ibt=make_material('ibt',(.70,.60,.38),.75),tsm=make_material('tsm',(.17,.29,.285),.4,.5),
 ww0=window_wall('ww0',(.50,.47,.41),(.10,.13,.14)),ww1=window_wall('ww1',(.56,.54,.50),(.09,.13,.15),.72,.48),ww2=window_wall('ww2',(.40,.33,.24),(.08,.10,.10),.5,.55),ww3=window_wall('ww3',(.33,.34,.35),(.16,.24,.29),.88,.62,.5),ww4=window_wall('ww4',(.52,.42,.27),(.07,.09,.09),.45,.58),roofg=make_material('roofg',(.23,.22,.21),.9),tank=make_material('tank',(.45,.46,.47),.3,.8))
for k_ in('mlp','mlp2','rnw','rnp','vsl','hbg'): next(n for n in MATERIALS[k_].node_tree.nodes if n.type=='TEX_BRICK').offset=0      # da op xep thang hang
# ----------------- dung cu
def pane(W,m,u0,u1,z0,z1,nu,nv,o=0):
    k=facade_random.randrange(4000); j=facade_random.randrange(4000); bag.add(m,[W.p(u0,o,z0),W.p(u1,o,z0),W.p(u1,o,z1),W.p(u0,o,z1)],[(0,1,2,3)],[(k,j),(k+nu,j),(k+nu,j+nv),(k,j+nv)])
def window_hole(W,m,a,b,za,zb,o,dep,g,nu=1,nv=1,fr='fdk',fw=.05,sill=None):
    """Lo cua so lom that: 4 mat trong + khung + do + kinh."""
    i=o-dep; P_=W.p
    for V in((P_(a,o,za),P_(a,i,za),P_(a,i,zb),P_(a,o,zb)),(P_(b,i,za),P_(b,o,za),P_(b,o,zb),P_(b,i,zb)),(P_(a,i,zb),P_(b,i,zb),P_(b,o,zb),P_(a,o,zb)),(P_(a,o,za),P_(b,o,za),P_(b,i,za),P_(a,i,za))): bag.add(m,V,[(0,1,2,3)],[(0,za),(dep,za),(dep,zb),(0,zb)])
    pane(W,g,a,b,za,zb,nu,nv,i)
    if fr:
        for u in([a+fw/2]+[a+(b-a)*k/nu for k in range(1,nu)]+[b-fw/2]): W.box(fr,u-fw/2,u+fw/2,za,zb,i,i+.07)
        for z in([za+fw/2]+[za+(zb-za)*k/nv for k in range(1,nv)]+[zb-fw/2]): W.box(fr,a,b,z-fw/2,z+fw/2,i,i+.06)
    if sill: W.box(sill,a-.08,b+.08,za-.10,za,o-.02,o+.10)
def facade(W,m,z0,z1,rows,dep=.22,o=0,u0=0,u1=None,fr='fdk',fw=.05,sill=None):
    """rows=[(za,zb,[(a,b,kinh,so tam ngang,so tam doc)])] theo z tang dan."""
    u1=W.L if u1 is None else u1; z=z0
    for za,zb,ws in rows:
        if za>z: W.quad(m,u0,u1,z,za,o)
        x=u0
        for a,b,g,nu,nv in ws:
            if a>x: W.quad(m,x,a,za,zb,o)
            window_hole(W,m,a,b,za,zb,o,dep,g,nu,nv,fr,fw,sill); x=b
        if x<u1: W.quad(m,x,u1,za,zb,o)
        z=zb
    if z<z1: W.quad(m,u0,u1,z,z1,o)
def roof_cap(m,q,z): bag.add(m,[(x,y,z) for x,y in q],[tuple(range(len(q)))],[(x,y) for x,y in q])
def cornice(W,m,z,steps,ext=.0):      # gio chi nhieu bac: steps=[(cao,do vuon)]
    for h,o in steps: W.box(m,-o-ext,W.L+o+ext,z,z+h,-.15,o); z+=h
def drop_collinear(q,eps=.03):      # bo dinh thang hang
    r=[]
    for i,p in enumerate(q):
        a,b,c=Vector(q[i-1]),Vector(p),Vector(q[(i+1)%len(q)]); d1,d2=(b-a).normalized(),(c-b).normalized()
        if abs(d1.x*d2.y-d1.y*d2.x)>eps: r.append(p)
    return r
def bowed_walls(W,u0,u1,sag,n,o=0):      # cung cong loi ra ngoai tren mat W -> cac doan tuong
    r=((u1-u0)**2/4+sag*sag)/(2*sag); c=(u0+u1)/2; h=math.asin((u1-u0)/2/r); P_=[W.p(c+r*math.sin(-h+2*h*i/n),o+sag-r+r*math.cos(-h+2*h*i/n),0)[:2] for i in range(n+1)]; return [Wall(a,b) for a,b in zip(P_,P_[1:])],P_
def rail(W,z,u0=0,u1=None,o=.0,h=1.1):
    u1=W.L if u1 is None else u1; W.box('rail',u0,u1,z+.08,z+h-.06,o-.02,o+.02); W.box('fdk',u0,u1,z+h-.06,z+h,o-.04,o+.04); n=max(1,round((u1-u0)/1.6)); [W.box('fdk',u0+(u1-u0)*i/n-.025,u0+(u1-u0)*i/n+.025,z,z+h,o-.03,o+.03) for i in range(n+1)]
# ----------------- Renaissance Riverside
def renaissance():
    q=way_ring(193142021,(0,3.0)); X=walls(q); Z=[20.6+3.17*i for i in range(17)]; H=1.95
    # khoi de granit hong
    for i,W in enumerate(X):
        n=max(1,int(W.L//4.0)); d=W.L/n; big=[(j*d+.7,(j+1)*d-.7) for j in range(n)] if W.L>3 else []
        facade(W,'rnp',0,14.6,[(.5,4.7,[(a,b,'g_ibc',2,1) for a,b in big]),(7.0,9.4,[(a,b,'g_ren',3,1) for a,b in big]),(11.3,13.2,[(a+.4,b-.4,'g_hdk',4,3) for a,b in big])],.35,fw=.07)
        for z in(5.6,10.3): W.box('rnq',-.1,W.L+.1,z,z+.28,-.05,.16)
        cornice(W,'rnq',13.9,((.25,.18),(.25,.38),(.30,.62)))
    roof_cap('rnq',scale(q,off=.4),14.7); t=scale(q,off=-.55); T=walls(t); roof_cap('roofg',t,75.6)
    for i,W in enumerate(T):
        # tang ky thuat 14.7-19.6: lam che
        n=max(1,int(W.L//4.0)); d=W.L/n; facade(W,'rnw',14.6,Z[0]-.75,[(15.6,18.4,[(j*d+.6,(j+1)*d-.6,'g_hdk',1,9) for j in range(n)])] if W.L>3 else [],.25)
        W.box('rnc',-.1,W.L+.1,19.1,19.5,-.05,.28)
        front=W.n.y>.7; bay=front and 5.5<W.L<8 and .1<W.n.x<.33
        if bay:      # khoi cong giua mat truoc: 4 tam kinh moi tang
            S,P_=bowed_walls(W,.1,W.L-.1,1.15,8,.0)
            for k,w in enumerate(S):
                rows=[(z,z+H,[(0,w.L,'g_ren',1,1)]) for z in Z] if 0<k<7 else []
                z=19.5
                for za,zb,_ in rows:
                    w.quad('rnw',0,w.L,z,za); pane(w,'g_ren',0,w.L,za,zb,.67,1,-.14); w.box('rnc',-.02,w.L+.02,za-.12,za,-.15,.10); w.box('rnc',-.02,w.L+.02,zb,zb+.10,-.15,.04); w.box('fgn',0,w.L,zb-.55,zb-.50,-.14,-.08); z=zb
                    if k in(1,2,4,5): w.box('fgn',-.035,.035,za,zb,-.14,-.06)
                w.quad('rnw',0,w.L,z,76.6); w.box('rnc',-.03,w.L+.03,76.4,76.9,-.2,.35); w.box('rnc',-.03,w.L+.03,72.9,73.2,-.1,.18); rail(w,76.9,0,w.L,.2,1.2); w.box('mband',-.05,w.L+.05,78.5,78.8,-1.2,.35)
            roof_cap('rnc',P_[::-1],76.6); roof_cap('rnc',P_,19.5); facade_text('R',W,W.L/2-.95,73.7,2.5,'mband',1.22,.10,'C:/Windows/Fonts/georgiab.ttf'); continue
        if front:
            L=W.L; near=i==min((k for k,w in enumerate(T) if w.n.y>.7),default=0); big=(.55,L-2.35) if near else (2.35,L-.55); sm=(L-1.55,L-.80) if near else (.80,1.55); ws=sorted([(*big,'g_ren',3,1),(*sm,'g_ren',1,1)])
            facade(W,'rnw',Z[0]-.75,79.2,[(z,z+H,ws) for z in Z],.28,fr='fgn',fw=.07)
            for z in Z: W.box('rnc',big[0]-.1,big[1]+.1,z-.14,z,-.05,.09)
        elif abs(W.n.x)>.8 and W.L>9:      # rang cua: moi phong mot cua so goc
            n=int(W.L//3.9); d=W.L/n
            for j in range(n):
                a,b=j*d,(j+1)*d; s0,s1=a+.45,b-.45; mm=s0+(s1-s0)*(.68 if W.n.x>0 else .32); pr=[W.p(s0,0,0)[:2],W.p(mm,1.05,0)[:2],W.p(s1,0,0)[:2]]
                W.quad('rnw',a,s0,Z[0]-.75,79.2); W.quad('rnw',s1,b,Z[0]-.75,79.2); W.quad('rnw',s0,s1,Z[-1]+H+.45,79.2)
                for p1,p2 in zip(pr,pr[1:]):
                    w=Wall(p1,p2); e0,e1=(.10,w.L-.03) if p1==pr[0] else (.03,w.L-.10); facade(w,'rnw',Z[0]-.75,Z[-1]+H+.45,[(z,z+H,[(e0,e1,'g_ren',2 if w.L>1.7 else 1,1)]) for z in Z],.12,fr='fgn',fw=.06); [w.box('rnc',0,w.L,z-.14,z,-.02,.07) for z in Z]
                for zz in(Z[0]-.75,Z[-1]+H+.45): bag.add('rnc',[(*p,zz) for p in pr],[(0,1,2)],[(0,0)]*3)
        else:
            n=max(1,int(W.L//3.2)); d=W.L/n; facade(W,'rnw',Z[0]-.75,79.2,[(z,z+H,[(j*d+.7,(j+1)*d-.7,'g_ren',2,1) for j in range(n)] if W.L>3 else []) for z in Z],.25,fr='fgn',fw=.06)
        for z in Z[::4]: W.box('rnc',-.05,W.L+.05,z-.95,z-.88,-.03,.03)
        cornice(W,'rnc',78.6,((.25,.12),(.35,.26)))
    prism('rnw',scale(t,off=-6),75,81.5,'roofg')
    W=next(w for w in X if w.n.y>.7 and .1<w.n.x<.33); m=W.L/2      # sanh: mai dua + chu
    for z,h,o in((5.35,.30,4.6),(5.65,.55,5.0),(6.20,.22,5.25)): W.box('rnq',-4.6-(o-4.6),W.L+4.6+(o-4.6),z,z+h,-.3,o)
    for u in(-3.6,W.L+2.8): W.box('rnp',u,u+.8,0,5.35,3.2,4.0)
    facade_text('RENAISSANCE',W,m-2.55,11.6,.78,'white',.45,.05,'C:/Windows/Fonts/times.ttf'); facade_text('RIVERSIDE HOTEL SAIGON',W,m-4.0,10.75,.66,'white',.45,.05,'C:/Windows/Fonts/times.ttf')
    W.box('rnp',m-4.6,m+4.6,10.3,16.4,0,.40); W.box('rnq',m-4.8,m+4.8,16.4,16.8,0,.6); D_=[W.p(m+1.15*math.cos(-math.tau*i/28),.46,14.6+1.15*math.sin(-math.tau*i/28)) for i in range(28)]; bag.add('rnq',D_,[tuple(range(27,-1,-1))],[(0,0)]*28); facade_text('R',W,m-.62,13.95,1.7,'white',.50,.03,'C:/Windows/Fonts/georgiab.ttf')
# ----------------- Me Linh Point
def me_linh_point():
    q0=way_ring(193142016,(-3.0,1.5)); f0=Vector((-72.5,-83)); ax=Vector((-.55,-.83)).normalized(); q=[tuple(Vector(p)-ax*max(0,(Vector(p)-f0).dot(ax))*.24) for p in q0]; F=[21.9+3.42*i for i in range(17)]; h=1.75
    for W in walls(scale(q,off=.4)):      # khoi de
        n=max(1,round(W.L/4.6)); d=W.L/n; ws=[(j*d+.75,(j+1)*d-.75) for j in range(n)]
        facade(W,'mlp2',0,20.3,[(.2,5.2,[(a-.25,b+.25,'g_ibc',2,2) for a,b in ws]),(7.4,9.9,[(a+.3,b-.3,'g_teal',2,2) for a,b in ws]),(11.4,13.9,[(a+.3,b-.3,'g_teal',2,2) for a,b in ws]),(16.2,18.3,[(a,b,'g_hdk',2,1) for a,b in ws])],.45,fw=.07)
        for j in range(n+1): W.box('mlp2',j*d-.42,j*d+.42,0,19.3,-.1,.28)
        for z in(5.8,14.7): W.box('mlc',-.2,W.L+.2,z,z+.42,-.1,.42)
        cornice(W,'mlc',19.2,((.35,.35),(.35,.60),(.45,.95)))
    roof_cap('roofg',scale(q,off=.6),20.35); roof_cap('roofg',q,79.3)
    for W in walls(q):
        n=max(1,round(W.L/2.75)); d=W.L/n; big=W.L>12; rows=[]
        for k,z in enumerate(F):
            if big and k in(4,12):      # khe loggia ngang toi (anh c54381800)
                a,b=(.34*W.L,.74*W.L); rows.append((z-.35,z+2.35,sorted([(a,b,'g_hdk',int((b-a)//1.5),1)]+[((j+.5)*d-.48,(j+.5)*d+.48,'g_teal',1,1) for j in range(n) if (j+.5)*d+.6<a or (j+.5)*d-.6>b])))
            else: rows.append((z,z+h,[((j+.5)*d-.48,(j+.5)*d+.48,'g_teal',1,2) for j in range(n)] if W.L>3 else []))
        facade(W,'mlp',20.3,78.6,rows,.30,fw=.06); cornice(W,'mlc',77.9,((.5,.30),(.5,.70),(.55,1.15)))
    A_=Vector((-61.4+OSM_SHIFT_X-3.0,-92.5+OSM_SHIFT_Y+1.5)); B_=Vector((-78.4+OSM_SHIFT_X-3.0,-77.0+OSM_SHIFT_Y+1.5)); W=Wall(A_,B_); m=W.L/2; O=3.9
    def side(a,b,z0,z1,o,mm='mlp'):      # ma ben cua khoi nho ra
        for u,s_ in((a,1),(b,-1)): V=[W.p(u,-2,z0),W.p(u,o,z0),W.p(u,o,z1),W.p(u,-2,z1)]; bag.add(mm,V if s_>0 else V[::-1],[(0,1,2,3)],[(0,z0),(o+2,z0),(o+2,z1),(0,z1)] if s_>0 else [(0,z1),(o+2,z1),(o+2,z0),(0,z0)])
    for a,b in((m-11.0,m-7.4),(m+7.4,m+11.0)):      # canh hai ben: mot cot cua so
        facade(W,'mlp',20.3,78.6,[(z,z+h,[((a+b)/2-.48,(a+b)/2+.48,'g_teal',1,2)]) for z in F],.30,1.7,a,b,fw=.06); side(a,b,20.3,78.6,1.7)
        z=77.9
        for hh,o in((.5,.30),(.5,.70),(.55,1.15)): W.box('mlc',a-(o if a<m-8 else 0),b+(o if a>m else 0),z,z+hh,-2,1.7+o); z+=hh
    ws=[(u-.48,u+.48,'g_teal',1,2) for u in(m-5.75,m-3.95,m+3.95,m+5.75)]; lo=[(z,z+h,sorted(ws+([(m-.85,m+.85,'g_teal',2,2)] if z<31 else []))) for z in F[:3]]
    facade(W,'mlp',20.3,31.6,lo,.30,O,m-7.4,m+7.4,fw=.06)
    for a,b,w2 in((m-7.4,m-2.75,ws[:2]),(m+2.75,m+7.4,ws[2:])): facade(W,'mlp',31.6,40.6,[(z,z+h,w2) for z in F[3:5]],.30,O,a,b,fw=.06); W.box('mlc',a-.05,b+.05,40.5,40.85,-1,O+.1); side(a,b,31.6,40.6,O)
    side(m-7.4,m+7.4,20.3,40.6,O); W.quad('mlp',m-2.8,m+2.8,31.6,42.6,2.4)
    for a,b in((m-7.4,m-6.05),(m+6.05,m+7.4)): W.quad('mlp',a,b,40.6,82.2,O); side(a,b,40.6,82.2,O); W.box('mlc',a-.08,b+.08,82.0,82.4,-2,O+.12)
    c=W.p(m,.55,0)[:2]; ang=math.degrees(math.atan2(W.n.y,W.n.x)); r=6.05
    def drum(r,a,z0,z1,n,rows):
        Q=lambda rr:[(c[0]+rr*math.cos(math.radians(ang-a+2*a*i/n)),c[1]+rr*math.sin(math.radians(ang-a+2*a*i/n))) for i in range(n+1)]; k0=facade_random.randrange(900); P_=Q(r)
        for i,(p1,p2) in enumerate(zip(P_,P_[1:])):
            w=Wall(p1,p2); bag.add('g_teal',[w.p(0,0,z0),w.p(w.L,0,z0),w.p(w.L,0,z1),w.p(0,0,z1)],[(0,1,2,3)],[(k0+i,k0),(k0+i+1,k0),(k0+i+1,k0+rows),(k0+i,k0+rows)]); w.box('fdk',-.03,.03,z0,z1,-.02,.045)
            for j in range(rows+1): z=z0+(z1-z0)*j/rows; w.box('fdk',-.01,w.L+.01,z-.035,z+.035,-.02,.05)
        return Q
    def ringband(r,a,z0,z1,n,mm='mlc',d=.32):
        P_=[(c[0]+r*math.cos(math.radians(ang-a+2*a*i/n)),c[1]+r*math.sin(math.radians(ang-a+2*a*i/n))) for i in range(n+1)]
        for p1,p2 in zip(P_,P_[1:]): Wall(p1,p2).box(mm,-.03,Wall(p1,p2).L+.03,z0,z1,-.8,d)
    for z0,z1 in((72.0,80.3),(64.6,71.0),(57.2,63.6),(49.9,56.2),(42.6,48.9)):
        drum(r,62,z0,z1,14,5 if z1-z0>7 else 4); ringband(r,64,z1,z1+1.0,28)
        for a,b in((m-6.05,m-5.0),(m+5.0,m+6.05)): pane(W,'g_teal',a,b,z0,z1,1,5 if z1-z0>7 else 4,O-.45); [W.box('fdk',a,b,z0+(z1-z0)*j/4-.035,z0+(z1-z0)*j/4+.035,O-.45,O-.38) for j in range(5)]; W.box('mlc',a,b,z1,z1+1.0,O-1.4,O-.1)
    ringband(r,64,41.7,42.6,28)
    for z0,z1 in((36.6,41.7),(31.7,35.8)): drum(r,26,z0,z1,6,3); ringband(r,27.5,z1,z1+.8,12)
    ringband(r,27.5,31.2,31.7,12)
    ringband(r+.15,74,81.3,83.4,32,'mlp',.25); ringband(r+.15,74,83.4,83.7,32,'mlc',.45)      # vanh mai tron phang (khong phai vom)
    cu=bpy.data.fonts.load('C:/Windows/Fonts/arialbd.ttf',check_existing=True); S_='MÊ LINH POINT'; wd=[1.35 if ch=='M' else .55 if ch in'I ' else 1.05 for ch in S_]; tot=sum(wd); acc=0; r2=r+.45
    for ch,w_ in zip(S_,wd):
        a=math.radians(ang)+(acc+w_/2-tot/2)*1.42/r2; acc+=w_
        if ch==' ': continue
        k=bpy.data.curves.new('ml','FONT'); k.body=ch; k.size=2.5; k.extrude=.14; k.align_x='CENTER'; k.font=cu; k.materials.append(MATERIALS['mband']); o=bpy.data.objects.new('ml',k); bpy_scene.collection.objects.link(o); o.location=(c[0]+r2*math.cos(a),c[1]+r2*math.sin(a),83.9); o.rotation_euler=(math.pi/2,0,a+math.pi/2)
    for i in range(18): a=math.radians(ang-70+140*i/17); p=(c[0]+r2*.985*math.cos(a),c[1]+r2*.985*math.sin(a)); bag.add('fdk',[(p[0]+dx,p[1]+dy,z) for z in(83.6,84.4) for dx,dy in((-.03,-.03),(.03,-.03),(.03,.03),(-.03,.03))],BOX_FACES,[(0,0)]*24)
    tq=[(c[0]+4.2*math.cos(math.tau*i/8),c[1]+4.2*math.sin(math.tau*i/8),84.2) for i in range(8)]+[(*c,87.4)]; bag.add('ibt',tq,[(i,(i+1)%8,8) for i in range(8)],[(0,0)]*24); bag.add('fdk',[(c[0]+dx,c[1]+dy,z) for z in(87.2,90) for dx,dy in((-.04,-.04),(.04,-.04),(.04,.04),(-.04,.04))],BOX_FACES,[(0,0)]*24)
    for u,rad,zc in((m,3.4,9.0),(m-7.2,2.4,5.6),(m+7.2,2.4,5.6)):      # sanh vom trang + dong ho
        n=32; V=[]
        for o in(4.4,5.1):
            for i in range(n+1): t=math.pi*i/n; V+=[W.p(u+rr_*math.cos(t),o,zc+rr_*math.sin(t)) for rr_ in(rad,rad*.78)]
        k=2*(n+1); bag.add('white',V,[f for i in range(n) for f in((k+2*i,k+2*i+2,k+2*i+3,k+2*i+1),(2*i,2*i+2,k+2*i+2,k+2*i),(2*i+1,k+2*i+1,k+2*i+3,2*i+3))],[(0,0)]*(12*n))
        W.box('white',u-rad,u-rad*.78,0,zc,4.4,5.1); W.box('white',u+rad*.78,u+rad,0,zc,4.4,5.1); [W.box('white',u+s_*rad*.89-rad*.16,u+s_*rad*.89+rad*.16,zc-.18,zc+.12,4.35,5.2) for s_ in(-1,1)]; pane(W,'g_ibc',u-rad*.78,u+rad*.78,.1,zc,4,3,4.45); [W.box('fdk',u-rad*.78+rad*1.56*i/4-.04,u-rad*.78+rad*1.56*i/4+.04,.1,zc,4.45,4.55) for i in range(5)]
        if rad<3: bag.add('red',[W.p(u+rad*.78*math.cos(math.pi*i/16),4.6,zc+rad*.78*math.sin(math.pi*i/16)) for i in range(17)],[tuple(range(17))],[(0,0)]*17)
    us=[m-10.5+21*j/6 for j in range(7)]; facade(W,'mlp2',0,20.3,[(13.6,15.6,[(a+.7,b-.7,'g_teal',2,1) for a,b in zip(us,us[1:]) if abs((a+b)/2-m)>3.6]),(16.6,18.6,[(a+.55,b-.55,'g_hdk',3,1) for a,b in zip(us,us[1:])])],.5,4.4,m-10.5,m+10.5,fw=.07); side(m-10.5,m+10.5,0,20.3,4.4,'mlp2')
    [W.box('mlp2',u-.38,u+.38,0,19.2,4.3,4.75) for u in us if abs(u-m)>4]; [W.box('mlc',m-10.8,m+10.8,z,z+h_,-1,4.4+o) for z,h_,o in((16.0,.3,.4),(19.2,.35,.4),(19.55,.35,.65),(19.9,.45,1.0))]; bag.add('roofg',[W.p(u,o,20.36) for u,o in((m-10.5,-1),(m+10.5,-1),(m+10.5,4.9),(m-10.5,4.9))],[(0,1,2,3)],[(0,0)]*4)
    for R_,o,mm in((1.75,5.2,'white'),(1.5,5.24,'cream2')): bag.add(mm,[W.p(m+R_*math.cos(-math.tau*i/32),o,10.2+R_*math.sin(-math.tau*i/32)) for i in range(32)],[tuple(range(31,-1,-1))],[(0,0)]*32)
    for a,l,w_ in((.9,.8,.10),(-1.2,1.2,.07)): d_=(math.sin(a),math.cos(a)); n_=(d_[1],-d_[0]); bag.add('awn',[W.p(m+n_[0]*w_/2*k-d_[0]*.1+d_[0]*l*j,5.27,10.2+n_[1]*w_/2*k-d_[1]*.1+d_[1]*l*j) for j,k in((0,-1),(0,1),(1,1),(1,-1))],[(0,1,2,3)],[(0,0)]*4)
# ----------------- Hilton Saigon
def hilton():
    q=way_ring(741084351); ZS=[0,5.5,9.8,14.0,18.3,22.6,27.0,33.4,38.4,43.4]; X=walls(q); roof_cap('hso',q,43.5); prism('g_hdk',scale(q,off=-1.6),0,43.3)
    for W in X:
        dark=W.n.y>.9 and W.L>8; n=max(1,round(W.L/1.45)); ter=W.L>12 and W.n.x>.85 and W.n.y>.3       # mat dong co ban cong lom z 33-43
        for z0,z1 in zip(ZS,ZS[1:]):
            g='g_hdk' if dark or W.n.x<-.5 or z0==0 else 'g_hil'; e=W.L
            if ter and z0>33: a=W.L*.30; pane(W,g,0,a,z0,z1,max(1,round(a/1.45)),1); pane(W,'g_hdk',a,e,z0,z1,round((e-a)/1.45),1,-1.45); W.box('hsl',a,e,z1-.18,z1+.16,-1.45,.55); [W.box('g_hdk',u-.05,u+.05,z0,z1,-1.45,0) for u in(a,e)]; rail(W,z1+.16,a,e,.48) if z1<43 else 0
            else: pane(W,g,0,e,z0,z1,n,1)
            W.box('hsl',-.12,W.L+.12,z1-.12,z1+.16,-.1,.26); W.box('hso',0,W.L,z1-.62,z1-.12,-.05,.05)
        [W.box('fdk',W.L*i/n-.035,W.L*i/n+.035,0,43.4 if not(ter and i*W.L/n>W.L*.3) else 33.3,-.02,.09) for i in range(n+1)]; rail(W,43.55,0,W.L,.1,1.25)
    a=Vector((-91.2+OSM_SHIFT_X-.6,-57.3+OSM_SHIFT_Y+1.6)); b=Vector((-99.0+OSM_SHIFT_X+1.9,-21.0+OSM_SHIFT_Y-8.6)); W=Wall(a,b); tw=[W.p(0,0,0)[:2],W.p(W.L*.40,-1.7,0)[:2],W.p(W.L*.84,-1.0,0)[:2],W.p(W.L,-2.2,0)[:2],W.p(W.L,-25,0)[:2],W.p(0,-27,0)[:2]]; T=walls(tw); prism('g_hdk',scale(tw,off=-1.2),43.5,125,'hso'); FL=[43.55+3.62*j for j in range(23)]
    for i,w in enumerate(T):
        n=max(1,round(w.L/1.5)); us=[w.L*k/n for k in range(n+1)]
        for j,z in enumerate(FL):
            zt=z+3.62; pane(w,'g_hil',0,w.L,z,zt-.45,n,1); w.box('hso',0,w.L,zt-.62,zt-.30,-.05,.10); pane(w,'g_hdk',0,w.L,zt-.45,zt,n,1,-.02)
            f=lambda x:.30+.75*(.5+.5*math.sin(j*.30+x)); d0,d1=f(i*1.3),f(i*1.3+1.3)      # lam san vuon ra khac nhau tung tang, noi lien o goc
            V=[w.p(0,-.05,zt),w.p(w.L,-.05,zt),w.p(w.L,d1,zt),w.p(0,d0,zt)]; V=[(x,y,k_-.30) for x,y,k_ in V]+[(x,y,k_-.02) for x,y,k_ in V]; bag.add('hsl',V,[(4,5,6,7),(2,3,7,6),(3,0,4,7),(1,2,6,5)],[(0,0)]*16); bag.add('hso',V[:4],[(0,3,2,1)],[(0,0)]*4)
        for k,u in enumerate(us): w.box('fdk',u-.03,u+.03,43.5,126.8,-.02,.07)
    zt=FL[-1]+3.62
    for i,w in enumerate(T):      # dinh: tam kim loai mau be, lo vuong thua dan theo duong cheo
        n=max(1,round(w.L/1.55)); d=w.L/n; rows=[]
        for k in range(7):
            z=zt+1.2+k*2.15; rows.append((z,z+.95,[(j*d+.40,(j+1)*d-.40,'g_hdk',1,1) for j in range(n) if (j+.5)/n>.30+(k-1)*.10-(.25 if i in(2,3) else 0)]))
        facade(w,'hbg',zt,144,rows,.30,.18,-.18,w.L+.18,None); w.box('hbg',-.3,w.L+.3,143.8,144.3,-.8,.32); w.box('hso',0,w.L,zt-.25,zt,-.1,.15)
    roof_cap('roofg',tw,142.5)
# ----------------- Vietcombank Tower
def vietcombank_tower():
    tiers=[(1151203205,17,139),(1151203206,139,149),(1151203207,149,163.5),(1151203208,163.5,168),(1151203209,168,175.5),(1151203210,175.5,188)]; F=Wall((-104+OSM_SHIFT_X,1.8+OSM_SHIFT_Y),(-91.4+OSM_SHIFT_X,27.3+OSM_SHIFT_Y)); fm=F.L/2+.1
    for k,z0,z1 in tiers:
        q=drop_collinear(way_ring(k)); roof_cap('roofg',q,z1)
        for W in walls(q):
            if W.L<2.2: W.quad('vsl',0,W.L,z0,z1+1.2,.0); continue
            pier=min(1.3,W.L*.08); n=max(1,round((W.L-2*pier)/1.42)); side=W.L>30; d=(W.L-2*pier)/n; us=[pier+i*d for i in range(n+1)]; nf=max(1,round((z1-z0)/4.0)); fh=(z1-z0)/nf; fw=.22 if side else .13
            for j in range(nf):
                z=z0+j*fh; W.box('vsp',pier,W.L-pier,z,z+.95,-.05,.06); pane(W,'g_vcb',pier,W.L-pier,z+.95,z+fh-.75,n*2,1); pane(W,'g_vcb',pier,W.L-pier,z+fh-.75,z+fh,n*2,1); W.box('vfr',pier,W.L-pier,z+fh-.80,z+fh-.72,0,.09); W.box('vfr',pier,W.L-pier,z+.92,z+1.02,0,.16)
                if side: [W.box('vsl',u-.30,u+.30,z+.86,z+1.02,.1,.60) for u in us[1:-1:2]]
            for i,u in enumerate(us):
                W.box('vsl',u-fw,u+fw,z0,z1+1.2,-.05,.42)
                if i<n: W.box('vfr',u+d/2-.03,u+d/2+.03,z0,z1,0,.10)
            for a,b in((0,pier),(W.L-pier,W.L)): W.box('vsl',a,b,z0,z1+1.5,-.1,.46)
            W.box('vsl',0,W.L,z1,z1+1.0,-.3,.2)
    for z0,z1 in((55,139),(139,163)):      # khe kinh giua mat dong
        nf=round((z1-z0)/4); fh=(z1-z0)/nf
        pane(F,'g_core',fm-1.75,fm+1.75,z0,z1,3,nf*2,.62); [F.box('fdk',fm-1.75+3.5*i/3-.04,fm-1.75+3.5*i/3+.04,z0,z1,.60,.72) for i in range(4)]; [F.box('vfr',fm-1.75,fm+1.75,z0+fh*j-.05,z0+fh*j+.05,.60,.74) for j in range(nf+1)]; [F.box('fdk',u-.05,u+.05,z0,z1,0,.7) for u in(fm-1.8,fm+1.8)]; F.box('vfr',fm-1.85,fm+1.85,z0-.3,z0,0,.75)
    q=way_ring(1151203210); c=np.mean(q,0); V=[]
    for z,r in((175,1.4),(188,1.1),(200,.5),(216,.06)): V+=[(c[0]+r*math.cos(i*math.pi/6),c[1]+r*math.sin(i*math.pi/6),z) for i in range(12)]
    bag.add('vfin',V,[(j*12+i,j*12+(i+1)%12,j*12+12+(i+1)%12,j*12+12+i) for j in range(3) for i in range(12)],[(0,0)]*144)
    q=drop_collinear(way_ring(1151203205)); inn=scale(q,off=-3.5); prism('g_ibc',inn,0,15,'vsl',cap=False); prism('vsl',scale(q,off=.5),15,17.3,'vsl'); bag.add('vsp',[(x,y,15) for x,y in scale(q,off=.5)][::-1],[tuple(range(len(q)))],[(0,0)]*len(q))
    for W in walls(inn): pane(W,'g_ibc',0,W.L,0,15,max(1,round(W.L/1.8)),4,.03); [W.box('vfr',W.L*i/max(1,round(W.L/1.8))-.05,W.L*i/max(1,round(W.L/1.8))+.05,0,15,.03,.15) for i in range(max(1,round(W.L/1.8))+1)]; [W.box('vfr',0,W.L,z-.05,z+.05,.03,.16) for z in(3.75,7.5,11.25)]
    for W in walls(q):
        if W.L<4: continue
        n=max(1,round(W.L/5.6)); us=[.9+(W.L-1.8)*i/n for i in range(n+1)]
        for u in us: W.box('vsl',u-.75,u+.75,.0,15,-1.4,.15); W.box('vsl',u-.95,u+.95,0,.9,-1.6,.35); W.box('vsl',u-.95,u+.95,14.2,15,-1.6,.35)
        W.box('vsl',-.2,W.L+.2,16.7,17.3,-.1,.85)
    p=scale(way_ring(402859385),off=-1.2); p=drop_collinear(p); roof_cap('roofg',p,32.5)
    for W in walls(p):
        n=max(1,round(W.L/2.0)); d=W.L/n; ws=[(j*d+.28,(j+1)*d-.28,'g_vcb',1,1) for j in range(n)] if W.L>4 else []
        facade(W,'vsl',0,33.4,[(.4,4.2,[(a,b,'g_ibc',1,2) for a,b,*_ in ws])]+[(z+.9,z+3.5,ws) for z in(4.6,8.8,13.0,17.2,21.4)]+[(26.6,32.0,[(a,b,'g_hdk',1,14) for a,b,*_ in ws])],.35,fr='vfr'); [W.box('vsl',j*d-.14,j*d+.14,4.6,33.4,0,.30) for j in range(n+1)] if W.L>4 else 0; W.box('vsl',-.1,W.L+.1,33.2,33.9,-.3,.4)
# ----------------- IBC
def ibc_tower():
    q=way_ring(741094458,(-1.0,0)); roof_cap('roofg',q,20.6)
    for W in walls(q):
        S=[] if W.L<=18 else [(3.4,4.9),(6.1,7.5),(16.1,17.5),(18.9,20.4)] if W.n.y<-.8 else [(2,3.3),(4.9,6.4),(7.1,8.6),(10.1,11.6),(12.3,13.8),(15.4,16.8)]; S=[x for x in S if x[1]<W.L]; ft=W.n.y<-.8
        ws=sorted([(a,b,'g_ibc',1,8) for a,b in S]); facade(W,'ibw',4.4,20.2,[(5.0,18.2,ws)] if ws else [],.38,fw=.06)
        n=max(1,round(W.L/2.2)); facade(W,'ibw',0,4.4,[(.3,3.4,[(.4+(W.L-.8)*j/n+.06,.4+(W.L-.8)*(j+1)/n-.06,'g_ibc',1,1) for j in range(n)])] if W.L>5 else [],.3)
        W.box('awn',0,W.L,3.5,4.4,0,.75)
        cornice(W,'ibt',18.95,((.22,.12),(.22,.26),(.28,.42),(.30,.62),(.42,.85),(.55,.70)))
        for a,b in S:
            c=(a+b)/2; r=(b-a)/2; n=14
            ar=[W.p(c+r*math.cos(math.pi*i/n),.012,18.2+.42*math.sin(math.pi*i/n)) for i in range(n+1)]; bag.add('g_ibc',ar,[tuple(range(n+1))],[(.5,.5)]*(n+1))
            V=[W.p(c+(r+e)*math.cos(math.pi*i/n),o,18.2+(.42+e)*math.sin(math.pi*i/n)) for o in(0,.12) for i in range(n+1) for e in(0,.17)]; k=2*(n+1); bag.add('ibt',V,[f for i in range(n) for f in((k+2*i,k+2*i+1,k+2*i+3,k+2*i+2),(2*i+1,2*i+3,k+2*i+3,k+2*i+1),(2*i,k+2*i,k+2*i+2,2*i+2))],[(0,0)]*(12*n))
            for x in(a-.17,b): W.box('ibt',x,x+.17,5,18.25,0,.12)
            W.box('ibt',a-.25,b+.25,4.75,5.0,0,.22)
        if ft:
            facade(W,'ibw',4.4,19.6,[(5,18.2,[(10,13.4,'g_ibc',3,8)])],.38,1.0,9.2,14.3,fw=.07); [W.box('ibw',a,b,0,19.6,-.1,1.0) for a,b in((9.2,9.22),(14.28,14.3))]; [W.box('ibt',a,b,4.4,19.0,1.0,1.14) for a,b in((9.25,9.55),(13.95,14.25),(9.8,10),(13.4,13.6))]; W.box('ibt',9.0,14.5,18.3,18.6,1.0,1.2); cornice_=((.22,.12),(.22,.26),(.28,.42),(.30,.62),(.42,.85)); z=18.95
            for h_,o in cornice_: W.box('ibt',9.2-o,14.3+o,z,z+h_,0,1.0+o); z+=h_
            W.box('ibw',4.5,W.L-.8,20.9,23.6,-9,-2.4); [pane(W,'g_ibc',a,a+2.6,21.5,23.1,3,1,-2.37) for a in(5.2,8.6,12,15.4,18.8)]; W.box('ibt',4.3,W.L-.6,23.6,23.9,-9.2,-2.0)
            W.box('navy',6.8,23.4,22.6,27.0,-1.2,-1.0); facade_text('HYOSUNG',W,8.6,24.1,2.5,'white',-.98,.02,'C:/Windows/Fonts/georgiab.ttf')
            for u in np.arange(7,23.5,1.8): W.box('metal',u-.05,u+.05,20.9,22.6,-1.18,-1.08); W.box('metal',u-.04,u+.04,20.9,26.8,-2.6,-2.52); W.box('metal',u-.03,u+.03,24.6,24.66,-2.6,-1.2); W.box('metal',u-.03,u+.03,27.0,27.9,-1.1,-1.04); W.box('lamp',u-.12,u+.12,27.8,27.95,-1.0,-.6)
            W.box('white',.2,6.6,21.0,22.0,.45,.52); W.box('white',15.0,22.0,21.0,22.0,.45,.52); facade_text('KHẢI HOÀN LAND',W,15.5,21.2,.68,'navy',.54,.03); facade_text('KHẢI HOÀN LAND',W,.45,21.2,.62,'navy',.54,.03)
            c=W.p(8,-12,0); bag.add('metal',[(c[0]+dx*k,c[1]+dy*k,z) for z,k in((20.6,1),(31,.25)) for dx,dy in((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))],BOX_FACES,[(0,0)]*24)
        elif W.L>18 and W.n.x>.8: W.box('awn',2,W.L-2,3.5,4.6,.74,.80); facade_text('METRANG COFFEE',W,W.L/2-3.6,3.75,.68,'white',.82,.03)
# ----------------- nha phia sau
def times_square():
    q=drop_collinear(way_ring(165491082)); roof_cap('roofg',q,163)
    for W in walls(q):
        n=max(1,round(W.L/1.5)); nf=45; fh=165/nf; pane(W,'g_ts',0,W.L,0,165,n,nf*2)
        for j in range(nf+1): W.box('tsm' if j==31 else 'fgn',0,W.L,j*fh-(.35 if j==31 else .05),j*fh+(.35 if j==31 else .05),0,.09)
        for i in range(n+1): b=i%2==0; W.box('tsm' if b else 'fgn',W.L*i/n-(.10 if b else .03),W.L*i/n+(.10 if b else .03),0,166.5 if b else 165,0,.24 if b else .08)
        k=max(1,round(W.L/6)); [pane(W,'g_ts',W.L*i/k+.5,W.L*(i+1)/k-.5,165,168.5,3,1,.02) for i in range(k)]
def generic_block(q,h,seed,m=None):
    r=random.Random(seed); q=drop_collinear(q); m=m or ('ww3' if h>45 and r.random()<.6 else r.choice(('ww0','ww0','ww1','ww2','ww4'))); 
    if len(q)<3: return
    roof_cap('roofg',q,h-.1); lv=max(1,round((h-.6)/3.4))
    for W in walls(q):
        n=max(1,round(W.L/3.3)); 
        if W.L<2: W.quad('ibt' if m=='ww4' else 'rnc',0,W.L,0,h+.9); continue
        pane(W,m,0,W.L,0,h-.3,n,lv); W.box('rnc',-.1,W.L+.1,h-.4,h+.9,-.25,.12)
        if m!='ww3': [W.box('rnc',0,W.L,j*(h-.3)/lv-.08,j*(h-.3)/lv+.08,-.02,.09) for j in range(1,lv)]
        else: [W.box('vfr',W.L*i/n-.06,W.L*i/n+.06,0,h,-.02,.12) for i in range(n+1)]
    c=np.mean(q,0); k=.30; A2=abs(signed_area(q))
    if A2>90: prism(m if False else 'rnc',[tuple(c+(np.array(p)-c)*k) for p in q],h-.1,h+2.9,'roofg')
    if A2>60 and h<70:
        for _ in range(r.randint(1,3)): p=c+(np.array(r.choice(q))-c)*r.uniform(.45,.7); a=[(p[0]+.65*math.cos(math.tau*i/10),p[1]+.65*math.sin(math.tau*i/10)) for i in range(10)]; prism('tank',a,h+.4,h+2.0,'tank')
def bitexco(cx=-246,cy=-416):      # Bitexco 262 m, san bay truc thang tang 52
    n=48; nf=65; rr=lambda z:27*(1-.10*z/262-.72*max(0,z/262-.35)**1.75); P_=lambda z,e=0:[(cx+(rr(z)+e)*1.05*math.cos(i*math.tau/n),cy+(rr(z)+e)*.80*math.sin(i*math.tau/n)) for i in range(n+1)]
    for j in range(nf):
        z0,z1=262*j/nf,262*(j+1)/nf; a,b=P_(z0),P_(z1)
        for i in range(n): k=facade_random.randrange(900); bag.add('g_bit' if j not in(17,18) else 'vfr',[(*a[i],z0+.7),(*a[i+1],z0+.7),(*b[i+1],z1),(*b[i],z1)],[(0,1,2,3)],[(k,j),(k+2,j),(k+2,j+1),(k,j+1)])
        o=P_(z0,.35); [bag.add('vfin',[(*a[i],z0),(*a[i+1],z0),(*o[i+1],z0),(*o[i],z0),(*a[i],z0+.7),(*a[i+1],z0+.7),(*o[i+1],z0+.7),(*o[i],z0+.7)],[(3,2,6,7),(7,6,5,4),(0,1,2,3)],[(0,0)]*12) for i in range(n)]
    d=[(cx+26+17*math.cos(i*math.tau/36),cy+14+12*math.sin(i*math.tau/36)) for i in range(36)]; prism('vfin',d,190.5,192.5,'roofg'); prism('vfr',scale(d,off=-4),187.5,190.5); bag.add('vfr',[(x,y,190.5) for x,y in d][::-1],[tuple(range(36))],[(0,0)]*36)
