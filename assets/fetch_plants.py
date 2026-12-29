"""Cay, bui, co (model .blend, CC0) + texture duong 2K tu Poly Haven. python fetch_plants.py"""
import json,urllib.request,os,concurrent.futures as cf
H={'User-Agent':'film-previz/1.0'}
def get(u):
    for k in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=180).read()
        except Exception as e: err=e
    raise err
def save(u,p):
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p),exist_ok=True); b=get(u); open(p,'wb').write(b)
J=[]
for a in ['jacaranda_tree','island_tree_01','island_tree_02','tree_small_02','searsia_lucida','shrub_02','shrub_03','shrub_04','pachira_aquatica_01','fern_02','periwinkle_plant','calathea_orbifolia_01','anthurium_botany_01','grass_bermuda_01','grass_medium_02','potted_plant_02']:
    f=json.loads(get('https://api.polyhaven.com/files/'+a))['blend']; r='2k' if a.endswith(('tree','01','02')) and 'tree' in a else '1k'; b=f.get(r,f['1k'])['blend']
    J.append((b['url'],f'plants/{a}/{a}.blend')); J+=[(v['url'],f'plants/{a}/{k}') for k,v in b.get('include',{}).items()]
for a in ['asphalt_02','asphalt_04','clean_asphalt','worn_asphalt','aerial_asphalt_01','asphalt_pit_lane','granite_tile','granite_tile_03','concrete_pavers','square_concrete_pavers','rectangular_paving','concrete_floor_worn_001','concrete_wall_008','leafy_grass','aerial_grass_rock']:
    f=json.loads(get('https://api.polyhaven.com/files/'+a))
    for m,s in(('Diffuse','diff'),('nor_gl','nor'),('Rough','rough')):
        if m in f: J.append((f[m]['2k']['jpg']['url'],f'tex2k/{a}_{s}.jpg'))
with cf.ThreadPoolExecutor(6) as x: list(x.map(lambda j:save(*j),J))
print(len(J),'files')
