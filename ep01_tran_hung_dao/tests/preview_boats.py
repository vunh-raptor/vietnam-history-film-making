import sys,os; R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); sys.path.insert(0,os.path.join(R,'lib'))
import core, people, boats, bpy
s=core.reset(); core.quality(s,1400,700,32)
core.hdri(s,'kloofendal_48d_partly_cloudy_puresky',.6,sun=40); core.sun((55,0,-50),3)
with core.into('src'):
    y=[people.bake(people.person('y%d'%i,skin='middleage_asian_male',outfit='yuan',col=c,headgear='yuan',detail=False,pose_name=p),decimate=.3) for i,(c,p) in enumerate([((.05,.07,.14),'stand'),((.14,.05,.04),'spear')])]
    r=[people.bake(people.person('r',skin='young_asian_male',outfit='khoto',col=(.05,.035,.025),headgear='band',detail=False,pose_name='row'),decimate=.3)]
    v=[people.bake(people.person('v%d'%i,skin='young_asian_male',outfit='soldier',col=(.10,.06,.03),trim=(.03,.02,.02),headgear='non',detail=False,pose_name=p),decimate=.3) for i,p in enumerate(['bow','spear'])]
with core.into('Y',False): boats.yuan_ship(y)
with core.into('Vb',False) as c: boats.viet_boat(r,v,frames=30)
for o in c.objects:
    if not o.parent: o.location.x+=11; o.location.y-=8
core.water(400,10)
o=os.path.join(R,'ep01_tran_hung_dao','render','stills')
core.camera(s,[(1,(24,-32,7),(4,-1,5))],lens=30); s.render.filepath=o+'/t_boats.png'; bpy.ops.render.render(write_still=True)
s.camera.animation_data_clear(); t=bpy.data.objects['camT']; t.animation_data_clear(); s.camera.location=(17,-20,2.4); t.location=(11,-9,.9); s.render.filepath=o+'/t_boat2.png'; bpy.ops.render.render(write_still=True)
