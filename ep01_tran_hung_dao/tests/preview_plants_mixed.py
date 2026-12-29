import bpy,sys,os,math; R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); sys.path.insert(0,os.path.join(R,'lib')); import core
s=core.reset(); PLANTS=R+'/assets/plants'; x=0
bpy.ops.mesh.primitive_plane_add(size=900); bpy.context.object.data.materials.append(core.pbr('g','aerial_grass_rock',.5))
def add(a,n,k=1):
    global x
    with bpy.data.libraries.load(f'{PLANTS}/{a}/{a}.blend') as (f,t): t.objects=[q for q in f.objects if q==n]
    o=t.objects[0]; s.collection.objects.link(o); w=o.dimensions.x*k; o.scale=(k,)*3; o.location=(x+w/2,0,0); x+=w+1.5; return o
add('jacaranda_tree','jacaranda_tree_LOD1',.6); add('island_tree_01','island_tree_01_LOD1',2); add('island_tree_02','island_tree_02_LOD1',2)
with bpy.data.libraries.load(f'{R}/tree_small_02/tree_small_02.blend') as (f,t): print(f.objects)
n=[q for q in f.objects if q.endswith('LOD1') and 'leaves' not in q and 'branch' not in q] or list(f.objects); add('tree_small_02',n[0],2)
with bpy.data.libraries.load(f'{R}/searsia_lucida/searsia_lucida.blend') as (f,t): print(f.objects); q=[z for z in f.objects if 'LOD0' in z]
add('searsia_lucida',q[-1],1.5)
for i in bpy.data.images: print('IMG',i.name,i.size[:],i.filepath[:80],i.has_data)
for m in bpy.data.materials:
    if 'leaves' in m.name: print('MAT',m.name,[(n.type,n.name) for n in m.node_tree.nodes])
core.hdri(s,'kloofendal_48d_partly_cloudy_puresky',1.1,sun=60); core.sun((50,0,25),3,(1,.95,.87),1.2); core.quality(s,2000,700,48,True)
core.camera(s,[(1,(x/2,-x*.95,4),(x/2,0,5.5))],lens=36); s.render.filepath=R+'/ep01_tran_hung_dao/render/stills/plants2.jpg'; s.render.image_settings.file_format='JPEG'; bpy.ops.render.render(write_still=True)
