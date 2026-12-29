import sys,os; R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); sys.path.insert(0,os.path.join(R,'lib'))
import core, people, time
s=core.reset(); core.quality(s,1400,700,32); t=time.time()
core.hdri(s,'kloppenheim_06_puresky',.5); core.sun((50,0,-35),3)
L=[people.person('THD',age=.72,skin='old_asian_male',outfit='lord',beard=.8,beardcol=(.09,.085,.08),pose_name='staff'),
 people.person('YK',age=.5,skin='young_asian_male',muscle=.85,outfit='khoto',col=(.05,.035,.025),headgear='band',pose_name='hammer'),
 people.person('LINH',age=.5,skin='young_asian_male',outfit='soldier',col=(.10,.06,.03),trim=(.03,.02,.02),headgear='non',pose_name='bow'),
 people.person('OMN',age=.6,skin='middleage_caucasian_male',outfit='yuan',col=(.05,.07,.14),headgear='yuan',beard=.5,pose_name='point'),
 people.person('Q',age=.55,skin='middleage_asian_male',outfit='lord',col=(.2,.2,.18),headgear='wrap',beard=.2,pose_name='kneel')]
for i,r in enumerate(L): r.location.x=(i-2)*1.25
import bpy; bpy.ops.mesh.primitive_plane_add(size=40)
print('BUILD',time.time()-t)
o=os.path.join(R,'ep01_tran_hung_dao','render','stills'); os.makedirs(o,exist_ok=True)
core.camera(s,[(1,(0,-7,1.5),(0,0,.95))],lens=40); s.render.filepath=o+'/t_people.png'; bpy.ops.render.render(write_still=True)
s.camera.location=(-2.75,-1.15,1.6); bpy.data.objects['camT'].location=(-2.5,0,1.5); s.camera.animation_data_clear(); bpy.data.objects['camT'].animation_data_clear(); s.camera.data.lens=60; s.render.resolution_x=900; s.render.filepath=o+'/t_face.png'; bpy.ops.render.render(write_still=True)
print('ALL',time.time()-t)
