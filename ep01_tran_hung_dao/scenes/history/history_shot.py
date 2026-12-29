"""Bo dung chung cac canh tran Bach Dang tren dia hinh that. Cycles, 1 don vi = 1 m, goc = bai coc Yen Giang (earth/place.json), x dong, y bac, z = cao do dia phuong.
blender -b --python history_shot.py -- scene=ambush_closes cam=oars fr=1,100,216 pct=60 spp=16     (khong fr: ca canh, hoac span=20-90 -> render/frames/<scene>-<cam>; cloth=0: bo buoc tinh vai, thu goc may cho nhanh)
Moi canh: stage_*.py (thoi gian, dan canh). Goc may: camera_setups.py. Anh sang: natural_look.py. Hien vat: river_site.py. Mau vat, nguon, gia dinh: ../docs/04_bach_dang_artifacts.md
THAT: hinh song, do cao, bai coc, duong mat troi, mat trang, muc trieu, anh troi. CHON CHO PHIM: tam troi nao, do day suong, do sang."""
import sys,os,math,site; HERE=os.path.dirname(os.path.abspath(__file__)); EP=os.path.abspath(os.path.join(HERE,'..','..')); sys.path[:0]=[os.path.join(EP,'..','lib'),EP+'/earth']; sys.path+=[HERE,os.environ.get('SITEPKG',site.getusersitepackages())]
def load_part(name): exec(compile(open(f'{HERE}/{name}.py',encoding='utf8').read(),name+'.py','exec'),globals())      # nap vao chung mot khong gian ten
load_part('river_props')      # nguoi, thuyen, vu khi; va bpy_scene, core, people, boats, river_random
import acting, soldiers, armor, striking, numpy as np, land, sky1288; from node_builder import *; from mathutils import Quaternion; from scipy.interpolate import PchipInterpolator as pchip
option=core.argv; QUALITY=float(option('q','1')); MAPS=EP+'/earth/maps/'; TEXTURES=EP+'/../assets/tex/'; collection=bpy_scene.collection; smoothstep=lambda x,a,b: float(land.sst(x,a,b)); radians=math.radians
import natural_look
[load_part(q_) for q_ in('stage_battle','stage_hold','stage_court','stage_parade','camera_setups')]; scene_name=option('scene'); CAM_NAME=option('cam',''); SETUP=SETUPS[scene_name,CAM_NAME] if CAM_NAME else None; SCENE=dict(META[scene_name]); SCENE.update(SETUP.meta if SETUP else {}); SHOT_NAME=scene_name+('-'+CAM_NAME if CAM_NAME else ''); VIEW=None; FRAME_COUNT=int(option('nf',str(SCENE['frames']))); FRAMES=np.arange(1,FRAME_COUNT+1); DATE=SCENE.get('date',(1288,4,9))
# ================= thoi gian: gio, trieu, mat troi
def hour(f):      # noi suy em giua cac moc (khung, gio); gio am = dem hom truoc
    H=SCENE['hour']
    if not isinstance(H,list): return H
    if f<=H[0][0]: return H[0][1]
    for (a,x),(b,y) in zip(H,H[1:]):
        if f<=b: t=(f-a)/(b-a); return x+(y-x)*(t**3*(t*(6*t-15)+10))
    return H[-1][1]
def tide(h): return .045+1.475*math.cos(math.pi*(h-5.6)/12.4)      # nhat trieu: cao nhat +1,52 thap nhat -1,43 (docs/04); gio dinh 5 h 36 la GIA DINH
def water_level(f): return SCENE['water'] if 'water' in SCENE else tide(hour(f))
def sky_at(h):      # (mat troi, mat trang) that: (phuong vi, do cao) theo ngay va gio cua canh
    j=sky1288.jd_jul(*DATE)+(h-sky1288.LO/15)/24; sl,ml,mb,_,T_e=sky1288.sunmoon(j); return sky1288.hor(*sky1288.equ(sl,0,T_e),j),sky1288.hor(*sky1288.equ(ml,mb,T_e),j)
def sun_at(h): return sky_at(h)[0]
def direction(az,el): a,e=radians(az),radians(el); return Vector((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)))
HOURS=np.array([hour(f) for f in FRAMES]); WATER=np.array([water_level(f) for f in FRAMES]); SUN_ANGLES=np.array([sun_at(h) for h in HOURS]); SUN_DIRS=np.array([direction(a,e) for a,e in SUN_ANGLES]); CLOCK=HOURS%24
LOW_SUN=np.array([(1-smoothstep(h,6.8,9.2)) if h<11 else smoothstep(h,12.2,16.6) for h in CLOCK]); TWILIGHT=np.array([(1-smoothstep(h,5.9,6.9)) if h<11 else smoothstep(h,17.2,18.15) for h in CLOCK]); NIGHTFALL=np.array([(1-smoothstep(h,4.3,5.75)) if h<11 else smoothstep(h,18.5,19.8) for h in CLOCK]); TIME_RATE=np.clip(np.r_[0,np.abs(np.diff(HOURS))]/.105,0,1)      # low nang thap, dusk hoang hon, night dem, rate toc do nen thoi gian
SCENE_VALUES=value_group('TIM',dict(W=WATER,low=LOW_SUN,sun=SUN_DIRS,rate=TIME_RATE,rot=np.radians(-(17.-HOURS)*15.*SCENE.get('sky_rate',1.)),dusk=TWILIGHT,night=NIGHTFALL)); REDNESS=float(SCENE.get('redness',0)); UNDERWATER=bool(SCENE.get('underwater')); print(SHOT_NAME,'hour',HOURS[[0,-1]].round(2),'tide',WATER[[0,-1]].round(2),'sun',SUN_ANGLES[[0,-1]].round(1).tolist(),flush=True)
# ================= anh sang: troi that, suong, nang, trang (natural_look.py)
LIGHT_HOUR=float(HOURS[int(SCENE.get('light_at',FRAME_COUNT//2))-1]); LIGHT_SUN,LIGHT_MOON=sky_at(LIGHT_HOUR); LIGHT_SUN=SCENE.get('sun_at',LIGHT_SUN)      # sun_at: chon huong nang khac gio that (ghi trong docs/04)
LOOK=natural_look.NaturalLook(SCENE['look'],LIGHT_SUN,LIGHT_MOON,float(WATER[FRAME_COUNT//2]),underwater=UNDERWATER,red=REDNESS,star_angle=math.radians(-(17.-LIGHT_HOUR)*15.),**{k:float(v) for k,v in ((k,option(k)) for k in('gain','exposure','sun','fog_distance','ambient','fill','moon')) if v},**SCENE.get('light',{}))
FOG=LOOK.fog; print('light',LOOK.name,'sun',[round(v) for v in LIGHT_SUN],'moon',[round(v) for v in LIGHT_MOON],flush=True)
def silt_color(z): return LOOK.silt(z)
WRAPPED=set()
def add_murk_and_fog(m,murk=True,alpha=False,fog=True):      # boc mot vat lieu co san: chim trong nuoc duc + khong khi + mo dan (nguoi)
    if m.name in WRAPPED: return
    WRAPPED.add(m.name); t=m.node_tree; o=next((n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output),None)
    if not o or not o.inputs[0].is_linked: return
    sh=o.inputs[0].links[0].from_socket; z=NB(t); g=z.n('ShaderNodeNewGeometry').outputs; lp=z.n('ShaderNodeLightPath').outputs
    if murk and not UNDERWATER: dp=z.m('MAXIMUM',z.m('SUBTRACT',z.grp(SCENE_VALUES)['W'],z.xyz(g['Position'])[2]),0.); sh=z.mxs(z.m('SUBTRACT',1.,z.m('EXPONENT',z.m('MULTIPLY',dp,-3.6))),sh,z.n('ShaderNodeBsdfDiffuse',{0:silt_color(z),'Normal':(0,0,1)}).outputs[0])
    if fog: a=z.grp(FOG,z.v('SCALE',g['Incoming'],k=-1.),lp['Ray Length']); sh=z.mxs(z.m('MULTIPLY',a[1],z.m('MAXIMUM',lp['Is Camera Ray'],lp['Is Glossy Ray'])),sh,z.n('ShaderNodeEmission',{0:a[0],1:1.}).outputs[0])      # bong in duoi nuoc cung phai mo dan theo suong, khong thi rung xa in xuong mot dai xanh
    if alpha: sh=z.mxs(z.n('ShaderNodeObjectInfo').outputs['Alpha'],z.n('ShaderNodeBsdfTransparent').outputs[0],sh)
    t.links.new(sh,o.inputs[0])
def mesh(name,V,F,m,uv=None,smooth=True):
    me=bpy.data.meshes.new(name); V=np.asarray(V,'f4'); F=np.asarray(F,'i4'); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,F.shape[1],'i4'))
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.asarray(uv,'f4').ravel())
    me.polygons.foreach_set('use_smooth',np.full(len(F),smooth)); me.update(); me.validate()
    if m: me.materials.append(m)
    o=bpy.data.objects.new(name,me); collection.objects.link(o); return o
def grid_faces(n,k): i=np.arange((n-1)*k).reshape(n-1,k)[:,:-1].ravel(); return np.stack([i,i+1,i+k+1,i+k],1)
def keyframe(o,path,f,v=None,index=-1):
    if v is not None: setattr(o,path,v)
    o.keyframe_insert(path,index=index,frame=int(f)) if index>=0 else o.keyframe_insert(path,frame=int(f))
# ================= he toa do bai coc, day song
FIELD_AZIMUTH=land.STK['az']; FIELD_ALONG=np.array([math.sin(FIELD_AZIMUTH),math.cos(FIELD_AZIMUTH)]); FIELD_ACROSS=np.array([FIELD_ALONG[1],-FIELD_ALONG[0]]); FIELD_LENGTH,FIELD_WIDTH=land.STK['L'],land.STK['W']; field_point=lambda u,v: FIELD_ALONG*u+FIELD_ACROSS*v; heading_vector=lambda a: np.array([math.sin(radians(a)),math.cos(radians(a))])
def bed(x,y):      # day song + cac doi bun nho nho len khi nuoc can
    x=np.atleast_1d(np.asarray(x,'f4')); y=np.atleast_1d(np.asarray(y,'f4')); sh=x.shape; n=x.size; k_=max(1,-(-n//4096)); w_=-(-n//k_); x,y=[np.resize(v.ravel(),(k_,w_)) for v in(x,y)]; d=np.hypot(x,y); E,sd=land.fields(x,y); g,_=land.flat(x,y,sd,d); k=np.exp(-((x+80)**2+(y-20)**2)/(2*150.**2)); g=g+k*(np.maximum(land.noise(1,x,y,46,3,8),-.6)*.115+land.noise(2,x,y,9,5,1)*.028); return g.ravel()[:n].reshape(sh)
ORIGIN=np.array(SCENE.get('place',(0.,0.)),float); INLAND='indoors' in SCENE; AT_SEA=np.hypot(*ORIGIN)>15000 and not INLAND      # geo: vi tri that (m) dat vao goc canh, de so thuc du min. SEA: canh ngoai bien Ha Long; NHA: canh tren can, nha = (cao do goc, r0, r1) ho nuoc quanh nha
def terrain_height(X,Y,D):      # do cao: ham bai trieu o gan, ban do do cao that o xa
    Z=np.zeros(X.shape,'f4')
    if not AT_SEA and not INLAND:
        for i in range(0,len(X),200): Z[i:i+200]=bed(X[i:i+200].ravel(),Y[i:i+200].ravel()).reshape(X[i:i+200].shape)
    if UNDERWATER: Z=np.mean([bed((X+a).ravel(),(Y+b).ravel()).reshape(X.shape) for a in(-.3,-.1,.1,.3) for b in(-.3,-.1,.1,.3)],0).astype('f4')
    if D.max()<=260 and not AT_SEA and not INLAND: return Z
    X,Y=X+ORIGIN[0],Y+ORIGIN[1]
    HT=np.load(MAPS+'height.npy',mmap_mode='r'); d0=np.hypot(X,Y); k=0 if AT_SEA or INLAND else np.nonzero(D[:,0]>260)[0][0]; j=np.clip(land.row(np.maximum(d0[k:],21)),0,land.NH-1.01); a=((np.degrees(np.arctan2(X[k:],Y[k:]))%360)/360*land.NW-.5)%land.NW; j0,a0=j.astype(int),a.astype(int); fj,fa=j-j0,a-a0; a1=(a0+1)%land.NW; J=np.asarray(HT[j0.min():j0.max()+2]); o=j0.min(); h=(J[j0-o,a0]*(1-fa)+J[j0-o,a1]*fa)*(1-fj)+(J[j0-o+1,a0]*(1-fa)+J[j0-o+1,a1]*fa)*fj
    if INLAND: z0_,r0,r1=SCENE['indoors']; k_=land.sst(D,r0,r1); far=land.sst(D,17000,24000); return ((h-z0_+.6)*k_*(1-far)-2.5*(1-k_)-3*far).astype('f4')
    if AT_SEA:      # dao da voi: vach dung hon, mat da go ghe (DEM 30 m qua min)
        x,y=X.astype('f4'),Y.astype('f4'); nz=land.noise(0,x,y,900,3,1)*.7+land.noise(0,x,y,260,9,5)*.35; v=h+nz*np.clip(h/14,0,1)*8-3.; p_=np.maximum(v,0); p_=np.where(p_>45,45+38*(1-np.exp(-(p_-45)/38)),p_); k_=np.clip(p_/6,0,1); Z=np.where(v>0,p_**.70*3.4+np.maximum(p_-25,0)*.35+k_*(land.noise(1,x,y,120,1,7)*1.8+land.noise(1,x,y,38,4,2)*.7),-6.+np.maximum(v,-3)*.3).astype('f4'); return Z
    ld=land.sst(h,-1.36,-1.1); Z[k:]=np.where(h>-1.36,Z[k:]*(1-ld)+h*ld,np.minimum(Z[k:],-1.75)); far=land.sst(D[k:],9000,12900); Z[k:]=Z[k:]*(1-far)-3*far; return Z
# ================= may anh
rs=np.random.default_rng(3); HAND_SHAKE=np.stack([np.convolve(rs.normal(size=FRAME_COUNT+60),np.hanning(k)/np.sqrt((np.hanning(k)**2).sum()),'same')[30:-30] for k in(26,26,22,30,30,40)],1); camera_data=bpy.data.cameras.new('cam'); camera=bpy.data.objects.new('cam',camera_data); collection.objects.link(camera); bpy_scene.camera=camera; camera_data.sensor_width=36; camera_data.clip_start=.02; camera_data.clip_end=60000; camera.rotation_mode='QUATERNION'
def bake_camera(Pf,hh=1.,shake=(),fst=5.6):
    """Pf(f) -> (vi tri, diem nhin, lens, khoang net). hh: do rung cam tay; shake: [(khung, bien do)]"""
    O=[]
    for f in FRAMES:
        p,q,ln,fd=Pf(int(f)); p=np.array(p,float); j=HAND_SHAKE[f-1]; d=Vector(np.array(q,float)-p).normalized(); r=d.to_track_quat('-Z','Y'); a=b=dz=0
        for f0,am in shake:
            if f>=f0: t=(f-f0)/24; e=am*math.exp(-t/.28); a+=e*.012*math.sin(t*52); b+=e*.010*math.sin(t*41+1); dz+=e*.05*math.sin(t*47)
        r=r@Quaternion((1,0,0),j[2]*.0016*hh+a)@Quaternion((0,1,0),j[3]*.0018*hh)@Quaternion((0,0,1),j[4]*.0016*hh+b); p=p+[j[0]*.012*hh,j[1]*.012*hh,j[5]*.008*hh+dz]; O.append(p); keyframe(camera,'location',f,p); keyframe(camera,'rotation_quaternion',f,r); keyframe(camera_data,'lens',f,ln); camera_data.dof.focus_distance=fd or (Vector(q)-Vector(p)).length; camera_data.dof.keyframe_insert('focus_distance',frame=int(f))
    camera_data.dof.use_dof=option('dof','1')=='1'; camera_data.dof.aperture_fstop=float(option('fst',str(fst))); return np.array(O)
def camera_keys(K_,ease=True):      # [(f,p,q,lens,net)] -> ham noi suy em
    K_=[(k+(None,)*5)[:5] for k in K_]; f=[k[0] for k in K_]; X=np.array([[*k[1],*k[2],k[3] or 28,k[4] or 0] for k in K_],float)
    if len(K_)==2:
        def g(x): t=np.clip((x-f[0])/(f[1]-f[0]),0,1); t=t*.35+.65*t*t*(3-2*t) if ease else t; return X[0]+(X[1]-X[0])*t
    else: g=pchip(f,X,axis=0)
    def F(x): v=g(min(max(x,f[0]),f[-1])); return v[:3],v[3:6],float(v[6]),float(v[7])
    return F
[load_part(q_) for q_ in('river_site','interiors')]      # ham dung hien vat
def report_memory(k):      # bo nho tien trinh (GB)
    import ctypes; from ctypes import wintypes as T_
    class P_(ctypes.Structure): _fields_=[('cb',T_.DWORD),('pf',T_.DWORD)]+[(n,ctypes.c_size_t) for n in('pw','ws','a','b','c','d','pagefile','peak','priv')]
    q=P_(); q.cb=ctypes.sizeof(P_); K_=ctypes.windll.kernel32; K_.GetCurrentProcess.restype=ctypes.c_void_p; ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(K_.GetCurrentProcess()),ctypes.byref(q),q.cb); print('RAM',k,round(q.pagefile/2**30,1),'GB',flush=True)
core.light=LOOK.tame(core.light); _face_light=acting.face_light; acting.face_light=lambda r,vt,e,color,co=.5: _face_light(r,vt,e*LOOK.look.fill*1.4,color,co)      # den phu dat san trong canh: giam sang, tra mau ve trung tinh
report_memory('start'); CAMERA_PATH=None; STAGING[scene_name](); SETUP and SETUP.after and SETUP.after(); report_memory('staged')      # dan canh (dat CAM, dat, nuoc, tau, nguoi ...)
def ignite(m,height=.48,core=16.): natural_look.flame_material(m,height,core,FRAME_COUNT); WRAPPED.add(m.name)
for m in list(bpy.data.materials):
    if m.name.startswith('flame'): ignite(m)
    elif m.name.startswith('cflame'): natural_look.candle_flame_material(m); WRAPPED.add(m.name)
    elif m.node_tree and m.users>int(m.use_fake_user) and m.name not in WRAPPED: add_murk_and_fog(m)
# ================= troi, nang
LOOK.build_world(bpy_scene); LOOK.add_sun(collection,float(SCENE.get('sun_strength',1.)))
# ================= render
for m in bpy.data.materials:
    if m.node_tree: m.cycles.emission_sampling='NONE'
land.G.clear(); import gc; gc.collect()
r=bpy_scene.render; r.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices(); [setattr(d,'use',d.type=='OPTIX') for d in p.devices]; c=bpy_scene.cycles; c.device='GPU'; c.samples=int(option('spp','32')); c.use_adaptive_sampling=True; c.adaptive_threshold=.015; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_use_gpu=True; c.denoising_prefilter='ACCURATE'; c.max_bounces=5; c.diffuse_bounces=1; c.glossy_bounces=2; c.transmission_bounces=2; c.transparent_max_bounces=20; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=4; c.sample_clamp_direct=30; r.use_persistent_data=True
bpy_scene.view_settings.view_transform='AgX'; bpy_scene.view_settings.look='AgX - Medium High Contrast'; bpy_scene.view_settings.exposure=float(option('exp','0'))+SCENE.get('exposure',0.)+LOOK.look.exposure
r.use_motion_blur=option('mb','1')=='1'; r.motion_blur_shutter=SCENE.get('shutter',.35); r.resolution_x,r.resolution_y=1280,536; r.resolution_percentage=int(option('pct','100')); bpy_scene.frame_start,bpy_scene.frame_end,bpy_scene.frame_step=1,FRAME_COUNT,int(option('step','1')); r.image_settings.file_format='JPEG'; r.image_settings.quality=96; r.use_overwrite=False
if option('save'): bpy.ops.wm.save_as_mainfile(filepath=EP+f'/models/battle_{SHOT_NAME}.blend',compress=True)
import time
fr=[int(v) for v in option('fr','').split(',') if v]; acting.finish(FRAME_COUNT,fr or None,option('cloth','1')=='1'); report_memory('ready')      # chop mat, vai ao
meta_=EP+'/render/meta'; os.makedirs(meta_,exist_ok=True); step_=4 if FRAME_COUNT>40 else 1; import json
json.dump(dict(look=LOOK.name,frames=FRAME_COUNT,step=step_,sun=None if LOOK.look.night or UNDERWATER else natural_look.sun_track(bpy_scene,camera,LOOK.sun_direction,range(1,FRAME_COUNT+1,step_))),open(f'{meta_}/{SHOT_NAME}.json','w'))
if option('camera'): exec(compile(open(EP+'/../.claude/skills/nolan-epic-style/scripts/camera_export.py',encoding='utf8').read(),'camera_export.py','exec')); export_camera(bpy_scene,f'{meta_}/{SHOT_NAME}_camera.json',step=int(option('camera')))      # do bang check_camera.py
for f in fr: bpy_scene.frame_set(f); r.use_overwrite=True; r.filepath=EP+f'/render/stills/{SHOT_NAME}_{f:04d}{option("tag","")}.jpg'; t0=time.time(); bpy.ops.render.render(write_still=True); print('FRAME',f,round(time.time()-t0,1),'s',flush=True); report_memory('rendered')
spans=[] if fr or option('norender','0')=='1' else [[int(v) for v in q.split('-')] for q in option('span',f'1-{FRAME_COUNT}').split(',')]      # span=1-60,84-143: nhieu khuc trong mot lan dung canh
for a_,b_ in spans: bpy_scene.frame_start,bpy_scene.frame_end=a_,b_; r.filepath=EP+f'/render/{option("out","frames")}/{SHOT_NAME}/f_'; bpy.ops.render.render(animation=True)
print('DONE',SHOT_NAME,flush=True)
