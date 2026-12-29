"""Lop khong khi "rung thu, gio vang" (mo=1, can nat=1). exec() trong me_linh_square.py ngay sau khi dat may anh.
KHONG doi hinh khoi, vi tri, vat lieu nha / tuong / cau. Chi doi: nang, suong, mau la, la rung, canh cay lam khung truoc ong kinh (cay khung la THEM VAO, khong co that).
Tham so: az, el (nang), fogd (mat do suong), fogh (cao lop suong, m), aut (0..1 do nga mau la), dof (khau do), frame=0 (bo cay khung), exp."""
ANIM=core.argv('anim','0')=='1'; FRAME_COUNT=int(core.argv('nf','120'))
if ANIM and shot=='mo1': core.camera(bpy_scene,[(1,(13,-9,1.75),(-19,-17,10.5)),(FRAME_COUNT,(11.75,-9.32,1.95),(-19,-17,10.9))],lens=24); core.linear(bpy_scene.camera); bpy_scene.frame_set(1)      # tien cham vao tuong
FLYING=shot=='bay'
if FLYING: ANIM=True; load_part('dressing_route'); grass_near([tuple(p) for p in RP if p[2]<16][::8],45)
leaf_random=np.random.default_rng(21); cam=bpy_scene.camera; bpy.context.view_layer.update(); CP=np.array(cam.matrix_world.translation); M3=np.array(cam.matrix_world.to_3x3()); FW=-M3[:,2]; VIEW_FLAT=np.array([FW[0],FW[1],0]); VIEW_FLAT/=np.linalg.norm(VIEW_FLAT); RT=np.array([VIEW_FLAT[1],-VIEW_FLAT[0],0])
# ---- 1. nang vang
for o in bpy_scene.objects:
    if o.type=='LIGHT' and o.data.type=='SUN': o.data.color=(1,.66,.33); o.data.energy=float(core.argv('msun','8')); o.data.angle=math.radians(.9)
def sun_direction(az,el): a,e=math.radians(az),math.radians(el); return Vector((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)))
def sun_is_possible(az,el): d=math.degrees(math.asin(math.sin(math.radians(10.775))*math.sin(math.radians(el))+math.cos(math.radians(10.775))*math.cos(math.radians(el))*math.cos(math.radians(az)))); return abs(d)<=23.4,d      # xich vi: mat troi co that su o vi tri nay tai TP.HCM trong nam khong
if core.argv('az')=='auto':      # do huong nang THAT lot qua khe nha, chieu toi tuong + mat dat truoc may
    dg=bpy.context.evaluated_depsgraph_get(); TG=[Vector((PLINTH_POINT.x+STATUE_OFFSET.x,PLINTH_POINT.y+STATUE_OFFSET.y,z)) for z in(13.,15.,17.5,19.)]*3 if shot=='mo1' else []
    TG+=[Vector((*(CP+VIEW_FLAT*d+RT*k*d)[:2],1.4)) for d in(5,8,12,17,24,32,42) for k in(-.5,-.25,0,.25,.5)]; best=[]
    for az_ in range(*((60,125,3) if core.argv('am') else (238,300,3))):
        for el_ in range(10,34,2):
            ok_,dc=sun_is_possible(az_,el_)
            if not ok_: continue
            v_=sun_direction(az_,el_); lit=np.mean([not bpy_scene.ray_cast(dg,p+v_*(4.0 if p.z>5 else .3),v_)[0] for p in TG]); best.append((lit-.008*el_,lit,az_,el_,dc))
    best.sort(reverse=True); print('NANG',[tuple(round(float(q),2) for q in b_) for b_ in best[:6]],flush=True); AZ,EL=best[0][2:4]
    for o in bpy_scene.objects:
        if o.type=='LIGHT' and o.data.type=='SUN': o.rotation_euler=(math.radians(90-EL),0,math.radians(180-AZ))
    for n in bpy_scene.world.node_tree.nodes:
        if n.type=='TEX_SKY': n.sun_elevation=math.radians(EL); n.sun_rotation=math.radians(AZ)
wn=bpy_scene.world.node_tree; bgw=next(n for n in wn.nodes if n.type=='BACKGROUND'); src=bgw.inputs[0].links[0].from_socket; bw=wn.nodes.new('ShaderNodeRGBToBW'); wn.links.new(src,bw.inputs[0]); wm=wn.nodes.new('ShaderNodeMix'); wm.data_type='RGBA'; wm.blend_type='MULTIPLY'; wm.inputs[0].default_value=1; wn.links.new(bw.outputs[0],wm.inputs[6]); wm.inputs[7].default_value=(1.42,.98,.56,1)
wx_=wn.nodes.new('ShaderNodeMix'); wx_.data_type='RGBA'; wn.links.new(src,wx_.inputs[6]); wn.links.new(wm.outputs[2],wx_.inputs[7]); wl=wn.nodes.new('ShaderNodeLightPath'); wr=wn.nodes.new('ShaderNodeMapRange'); wr.inputs[3].default_value=.55; wr.inputs[4].default_value=.88; wn.links.new(wl.outputs['Is Camera Ray'],wr.inputs[0]); wn.links.new(wr.outputs[0],wx_.inputs[0]); wn.links.new(wx_.outputs[2],bgw.inputs[0])      # troi mat ong; anh sang hat vao bong con giu chut lanh
# ---- 2. suong thap, dong deu (tia nang do nha va tan la cat ra that su) + mu xa mau mat ong
FD,FZ=float(core.argv('fogd','.0008')),float(core.argv('fogh','60'))
if FD>0:
    for hz_,kz_ in ([(FZ,1.)] if not FLYING else [(28,.25),(52,.25),(84,.25),(128,.25)]):      # canh bay: nhieu lop chong nhau de mep tren cua suong tan dan, khong cat ngang than thap
        bpy.ops.mesh.primitive_cube_add(size=1,location=(CP[0]+VIEW_FLAT[0]*250,CP[1]+VIEW_FLAT[1]*250,hz_/2-1) if not FLYING else (150,250,hz_/2-1)); fo=bpy.context.object; fo.scale=(900,900,hz_) if not FLYING else (2200+hz_,2200+hz_,hz_); fm=bpy.data.materials.new('mofog'); fm.use_nodes=True; N,L=fm.node_tree.nodes,fm.node_tree.links; N.clear(); a=N.new('ShaderNodeOutputMaterial'); v=N.new('ShaderNodeVolumeScatter'); v.inputs['Color'].default_value=(1,.90,.74,1); v.inputs['Density'].default_value=FD*kz_; v.inputs['Anisotropy'].default_value=float(core.argv('fogg','.45')); L.new(v.outputs[0],a.inputs['Volume']); fo.data.materials.append(fm)
        if FLYING:      # tam nhin tren cau dai hon nen suong mong hon, vao pho thi day dan
            for f,k_ in((1,.25),(bf(.02),.35),(bf(.5),.5),(bf(.85),1.)): v.inputs['Density'].default_value=FD*k_*kz_; v.inputs['Density'].keyframe_insert('default_value',frame=f)
    bpy_scene.cycles.volume_bounces=0
for n in bpy_scene.compositing_node_group.nodes:
    if n.type=='MIX': n.inputs[7].default_value=(.95,.62,.33,1)
# ---- 3. la: ho phach / gi sat / vang, moi cay mot sac, con sot xanh o liu
AUT=float(core.argv('aut','.85'))
for m in bpy.data.materials:
    if not m.name.startswith('l_') or not m.node_tree or m.name.startswith('l_tue'): continue
    N,L=m.node_tree.nodes,m.node_tree.links; hs_=next((n for n in N if n.type=='HUE_SAT'),None)
    if not hs_: continue
    to=[l.to_socket for l in hs_.outputs[0].links]; g=N.new('ShaderNodeNewGeometry'); oi=N.new('ShaderNodeObjectInfo'); ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.45; mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=.55; L.new(oi.outputs['Random'],mu.inputs[0]); L.new(g.outputs['Random Per Island'],ad.inputs[0]); L.new(mu.outputs[0],ad.inputs[2])
    r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=0; e[0].color=(.13,.030,.012,1); e[1].position=1; e[1].color=(.50,.27,.035,1)
    for p_,c_ in((.28,(.27,.065,.014)),(.52,(.38,.125,.018)),(.74,(.44,.19,.024)),(.86,(.17,.14,.025))): q_=e.new(p_); q_.color=(*c_,1)
    L.new(ad.outputs[0],r.inputs[0]); x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[0].default_value=AUT*(.35 if 'grass' in m.name else .55 if 'hedge' in m.name else 1); L.new(hs_.outputs[0],x.inputs[6]); L.new(r.outputs[0],x.inputs[7]); [L.new(x.outputs[2],t_) for t_ in to]
# ---- 4. la rung tren mat dat (tia chieu xuong de nam dung mat via / mat duong / mat nuoc) va la dang bay
def dry_leaf_material(n,c): z=NodeTree(n); isl=z.n('NewGeometry').outputs['Random Per Island']; z.base(z.hsv((*c,1),z.mr(isl,0,1,.47,.53),1,z.mr(isl,0,1,.55,1.4)),.6)
dry_leaf_material('mo1',(.42,.13,.02)); dry_leaf_material('mo2',(.50,.27,.04)); dry_leaf_material('mo3',(.22,.055,.015)); QB=Bag()
def add_dry_leaf(p,l,U,V_):
    w=l*leaf_random.uniform(.38,.6); n_=np.cross(U,V_); QB.add('mo%d'%leaf_random.integers(1,4),[tuple(p-U*l),tuple(p-V_*w+n_*l*.25),tuple(p+U*l),tuple(p+V_*w+n_*l*.25)],[(0,1,2),(0,2,3)],[(0,0)]*6)
ROAD=[p for p in RP if p[2]<10] if FLYING else []
if CP[2]<12 or FLYING:
    dg=bpy.context.evaluated_depsgraph_get(); k=0; GB=None
    if FLYING:      # s.ray_cast duyet moi vat (60 nghin) nen rat cham: dung cay BVH rieng cho mat dat gan duong bay
        from mathutils.bvhtree import BVHTree
        gv,gf=[],[]; ra_=np.array(ROAD)[::6,:2]
        for o in bpy_scene.objects:
            if o.type!='MESH' or not o.name.startswith('ml_') or not len(o.data.polygons): continue
            me=o.data; V=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); near=(V[:,2]<1)&(V[:,2]>-.5)&(V[:,0]>-90)&(V[:,0]<130)&(V[:,1]>-90)&(V[:,1]<400)
            if not near.any(): continue
            n_=len(me.polygons); st_=np.empty(n_,'i'); me.polygons.foreach_get('loop_start',st_); lv=np.empty(len(me.loops),'i'); me.loops.foreach_get('vertex_index',lv); nz=np.empty(n_*3,'f'); me.polygons.foreach_get('normal',nz); nz=abs(nz.reshape(-1,3)[:,2]); en=np.r_[st_[1:],len(lv)]; low=V[:,2]<1
            for i in np.nonzero((nz>.85)&low[lv[st_]])[0]:
                ix=lv[st_[i]:en[i]]; b0=len(gv); gv.extend(map(tuple,V[ix].tolist())); gf.append(tuple(range(b0,b0+len(ix))))
        GB=BVHTree.FromPolygons(gv,gf); print('mat dat',len(gf),flush=True)
    for _ in range(int(core.argv('nleaf','16000'))):
        d_=2.0+55*leaf_random.random()**1.7; q_=CP+VIEW_FLAT*d_+RT*leaf_random.uniform(-1,1)*d_*.95 if not FLYING else ROAD[leaf_random.integers(len(ROAD))]+leaf_random.normal(size=3)*[13,13,0]
        if math.sin(q_[0]*.55+1.7*math.sin(q_[1]*.31))*math.sin(q_[1]*.47+q_[0]*.2)+leaf_random.normal()*.45<(.05 if core.argv('lm','0')!='1' else -.25): continue      # gom thanh dam nhu gio lua
        if GB: lo,nn,*_x=GB.ray_cast((q_[0],q_[1],.95),(0,0,-1),1.2); ok=lo is not None
        else: ok,lo,nn,*_x=bpy_scene.ray_cast(dg,(q_[0],q_[1],.95),(0,0,-1),distance=1.2)
        if not ok or abs(nn.z)<.85: continue
        a_=leaf_random.uniform(0,6.283); add_dry_leaf(np.array(lo)+[0,0,.012],leaf_random.uniform(.03,.06)*(1.75 if core.argv('lm','0')=='1' else 1),np.array([math.cos(a_),math.sin(a_),leaf_random.uniform(-.12,.12)]),np.array([-math.sin(a_),math.cos(a_),leaf_random.uniform(-.12,.12)])); k+=1
    if not ANIM:
        for _ in range(int(core.argv('nfly','90'))):
            d_=leaf_random.uniform(3.5,28); q_=CP+VIEW_FLAT*d_+RT*leaf_random.uniform(-.75,.75)*d_; q_[2]=leaf_random.uniform(.5,1.5+d_*.45); U,_r=np.linalg.qr(leaf_random.normal(size=(3,3))); add_dry_leaf(q_,leaf_random.uniform(.03,.055),U[:,0],U[:,1])
    print('la rung',k,flush=True); QB.make('mo_')
bpy_scene.cycles.adaptive_threshold=.008
if FLYING: bpy_scene.cycles.denoiser='OPENIMAGEDENOISE'; bpy_scene.cycles.denoising_prefilter='ACCURATE'; bpy_scene.cycles.denoising_use_gpu=True      # OptiX de lai hat den tren day vang nhoe chuyen dong (thu 28/12: f sach nhat, van giu o cua)
def glowing_leaf_material(n,c):      # la bay: nang xuyen qua la (translucent) + chut tu sang de khong thanh dom den khi nguoc sang
    m=bpy.data.materials.new(n); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; out=next(x for x in N if x.type=='OUTPUT_MATERIAL'); N.remove(N['Principled BSDF']); d=N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(*c,1); r=N.new('ShaderNodeBsdfTranslucent'); r.inputs[0].default_value=(*[min(1,v*1.7) for v in c],1); a=N.new('ShaderNodeMixShader'); a.inputs[0].default_value=.65; L.new(d.outputs[0],a.inputs[1]); L.new(r.outputs[0],a.inputs[2])
    e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=float(core.argv('glow','.55')); b=N.new('ShaderNodeAddShader'); L.new(a.outputs[0],b.inputs[0]); L.new(e.outputs[0],b.inputs[1]); L.new(b.outputs[0],out.inputs[0]); return m
def set_key(o,ch,f,v):
    setattr(o,ch,v); o.keyframe_insert(ch,frame=f)
if ANIM: GL=[glowing_leaf_material('gl1',(.62,.17,.02)),glowing_leaf_material('gl2',(.75,.36,.04)),glowing_leaf_material('gl3',(.50,.09,.015))]
if ANIM:      # la roi that: roi ~0,9 m/s, luon ngang, xoay; moi la mot vat rieng
    for i in range(int(core.argv('nfly','90'))):
        d_=leaf_random.uniform(2.6,5) if i%7==0 else leaf_random.uniform(5,24); q0=CP+VIEW_FLAT*d_+RT*leaf_random.uniform(-.8,.8)*d_; z0=leaf_random.uniform(1.5,3.5+d_*.5); l=leaf_random.uniform(.04,.07); w=l*leaf_random.uniform(.45,.65)
        me=bpy.data.meshes.new('fl'); me.from_pydata([(-l,0,0),(0,-w,l*.25),(l,0,0),(0,w,l*.25)],[],[(0,1,2),(0,2,3)]); me.materials.append(GL[leaf_random.integers(0,3)]); o=bpy.data.objects.new('fl',me); bpy_scene.collection.objects.link(o)
        if FLYING: k_=int(leaf_random.uniform(.50,1.0)*FRAME_COUNT); q0=RP[min(FRAME_COUNT-1,k_)]+np.array([leaf_random.normal()*7,leaf_random.normal()*7,0]); z0=leaf_random.uniform(1,9)
        ph,sw,vz,r0,rv,wd=leaf_random.uniform(0,6.28),leaf_random.uniform(.12,.35),leaf_random.uniform(.6,1.1),leaf_random.uniform(0,6.28,3),leaf_random.uniform(-2.6,2.6,3),leaf_random.uniform(.15,.5)
        for f in (range(1,FRAME_COUNT+1,4) if not FLYING else range(max(1,k_-96),min(FRAME_COUNT+48,k_+72),6)):
            tt=(f-1)/24 if not FLYING else (f-k_+96)/24; g_=0; tt=min(tt,(z0-.25)/vz); set_key(o,'location',f,tuple(q0*[1,1,0]+RT*(sw*math.sin(ph+tt*2.4)+wd*tt)+np.array([0,0,z0-vz*tt]))); set_key(o,'rotation_euler',f,tuple(r0+rv*tt+np.array([.5*math.sin(ph+tt*2.4),0,0])))
# ---- 5. khung canh la sat ong kinh, chi vat rat gan bi nhoe; tuong va nha van net
FRM=dict(mo1=[('me_1',3.2,-4.6,1.0),('viet_1',2.3,3.1,.62)],mo2=[('viet_1',2.2,3.0,.62)],mo3=[('me_0',4.0,-5.2,.95),('viet_1',2.4,3.3,.62)])
if core.argv('frame','1')=='1':
    for nm,f_,r_,k_ in FRM.get(shot,[]):
        p_=CP+VIEW_FLAT*f_+RT*r_; o=place(TREE_MESHES[nm],(p_[0],p_[1],.1),leaf_random.uniform(0,6.28),k_)
        if ANIM:
            r0=tuple(o.rotation_euler)
            for f in range(1,FRAME_COUNT+13,6): set_key(o,'rotation_euler',f,(r0[0]+.006*math.sin(f/24*1.9),r0[1]+.005*math.sin(f/24*2.7+1),r0[2]))      # canh khe dua
if shot in('mo1','bay') and float(core.argv('fill','1'))>0:      # tam hat sang am, CHI chieu tuong + be (light linking), khong lan ra nha
    tg=Vector((PLINTH_POINT.x+STATUE_OFFSET.x,PLINTH_POINT.y+STATUE_OFFSET.y,14)); fl=core.light('AREA',(tg.x+17,tg.y+9,10),1900*float(core.argv('fill','1')),(1,.80,.58),7,tg); fl.visible_camera=fl.visible_glossy=False; fc_=bpy.data.collections.new('fill'); [fc_.objects.link(o) for o in bpy_scene.objects if o.name.startswith('tuong') or o.name in('ml_stone','ml_terra') or (o.type in('FONT','MESH') and o.data and (o.matrix_world.translation.xy-tg.xy).length<6 and 5<o.matrix_world.translation.z<12)]; fl.light_linking.receiver_collection=fc_; print('fill',[o.name for o in fc_.objects],flush=True)
cam.data.dof.use_dof=True; cam.data.dof.focus_distance=float(core.argv('foc','60')); cam.data.dof.aperture_fstop=float(core.argv('dof','2.8' if FLYING else '.5'))
bpy_scene.view_settings.exposure=float(core.argv('exp','.75'))
if FLYING:
    for f,e_ in ((1,float(core.argv('exp0','.70'))),(bf(0),.70),(bf(.25),.80),(bf(.42),1.25),(bf(.82),1.25),(FRAME_COUNT,.85)): bpy_scene.view_settings.exposure=e_; bpy_scene.view_settings.keyframe_insert('exposure',frame=f)      # pho trong bong nha: mo khau dan nhu nguoi quay that
if FLYING: bpy_scene.render.use_motion_blur=True; bpy_scene.render.motion_blur_shutter=.4
LMN=core.argv('lm','0')=='1'
if LMN: load_part('drifting_leaves')      # lop lang man
if FLYING:      # canh nen cho doan bay (scenes/flight): khong render o day
    bpy_scene['statue_xy']=[float(PLINTH_POINT.x+STATUE_OFFSET.x),float(PLINTH_POINT.y+STATUE_OFFSET.y)]; bpy.ops.wm.save_as_mainfile(filepath=EP+f"/models/{core.argv('save','city_base')}.blend",copy=True,compress=False,relative_remap=False); print('DONE city base',flush=True); sys.exit()
if ANIM:
    bpy_scene.render.resolution_x,bpy_scene.render.resolution_y=1280,536; bpy_scene.render.resolution_percentage=int(core.argv('pct','100')); bpy_scene.frame_step=int(core.argv('step','1')); bpy_scene.frame_start,bpy_scene.frame_end=1,FRAME_COUNT; bpy_scene.render.image_settings.file_format='JPEG'; bpy_scene.render.image_settings.quality=95; bpy_scene.render.use_overwrite=False; bpy_scene.render.use_persistent_data=core.argv('giu','0')=='1'; _fd=EP+'/render/frames/'+(core.argv('vao','') or f'mood_{shot}{"_lm" if LMN else ""}')+'/f_'
    _k=[int(v) for v in core.argv('fr','').split(',') if v]
    if core.argv('thu',''):      # thu nhieu cach dat tren cung khung: thu="ten;lenh python|ten2;lenh" (chi de chinh)
        import time
        for f in _k:
            for v_ in core.argv('thu').split('|'): n_,_,c_=v_.partition(';'); exec(c_.replace('~','=')); bpy_scene.frame_set(f); bpy_scene.render.filepath=EP+f'/render/stills/_thu_{f}_{n_}.jpg'; t0_=time.time(); bpy.ops.render.render(write_still=True); print('THU',f,n_,round(time.time()-t0_,1),flush=True)
        sys.exit()
    for f in _k: bpy_scene.frame_set(f); bpy_scene.render.filepath=_fd+f'{f:04d}.jpg' if not core.argv('ra','') else EP+f"/render/stills/{core.argv('ra')}_{f:04d}.jpg"; bpy.ops.render.render(write_still=True)
    if not _k: bpy_scene.render.filepath=_fd; bpy.ops.render.render(animation=True)
    print('DONE anim',shot,flush=True); sys.exit()
