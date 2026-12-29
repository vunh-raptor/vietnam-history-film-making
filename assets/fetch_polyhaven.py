"""Tai texture/HDRI CC0 tu Poly Haven (API cong khai)."""
import json,urllib.request,os,sys
H={'User-Agent':'film-previz/1.0'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=90).read()
A=json.loads(get('https://api.polyhaven.com/assets'))
want={'hdri':['kloofendal_48d_partly_cloudy_puresky','qwantani_dusk_2_puresky','kloppenheim_06_puresky','overcast_soil_puresky','belfast_sunset_puresky'],
'tex':['weathered_brown_planks','bark_brown_02','brown_mud_03','brown_mud_leaves_01','asphalt_02','roof_07','clay_roof_tiles_02','beige_wall_001','dark_wooden_planks','rough_linen','fabric_pattern_07','concrete_wall_008','aerial_grass_rock','wood_planks_dirt','coast_sand_rocks_02']}
for kind,L in want.items():
    for a in L:
        if a not in A: print('MISSING',a,[k for k in A if a.split('_')[0] in k][:6]); continue
        f=json.loads(get('https://api.polyhaven.com/files/'+a))
        if kind=='hdri': jobs=[(f['hdri']['2k']['hdr']['url'],f'hdri/{a}.hdr')]
        else:
            jobs=[]
            for m,s in(('Diffuse','diff'),('nor_gl','nor'),('Rough','rough')):
                if m in f: jobs.append((f[m]['1k']['jpg']['url'],f'tex/{a}_{s}.jpg'))
        for u,p in jobs:
            if not os.path.exists(p): open(p,'wb').write(get(u))
        print('ok',a)
