"""Mat bang khu ben Bach Dang + duong bay chim Lac -> render/stills/site_map.png"""
import json,sys,os,numpy as np, matplotlib; matplotlib.use('Agg')
from matplotlib import pyplot as plt
E=os.path.abspath(os.path.join(os.path.dirname(__file__),'..')); d=json.load(open(E+'/data/melinh/city_nat.json',encoding='utf8'))
nm={1116582923:'RFC108',1116582924:'Nexus137',820801081:'LeMeridien95',1435251318:'Kross137',409004246:'Waterfront109',1101627942:'lotte',1151169399:'exim',165887817:'landmark'}
f,a=plt.subplots(figsize=(14,14))
def rings(x):
    if isinstance(x,dict): x=x['q']
    if len(x) and isinstance(x[0][0],(int,float)): yield np.array([p[:2] for p in x],float)
    else:
        for y in x: yield from rings(y)
for k,c,l in (('far','#ccc',.6),('deck','#e69',1),('water','#4ae',1),('lane','#ff8c00',.6),('cent','#d00',.6),('edge','#999',.4),('zebra','#0a0',.8),('kerb','#863',.6),('shore','#06c',1)):
    for x in d.get(k,[]):
        for r in rings(x): a.plot(r[:,0],r[:,1],c=c,lw=l)
for b in d['bld']:
    for q in rings(b): a.fill(q[:,0],q[:,1],fc='#8ce' if b['id'] in nm else '#eee',ec='k',lw=.4); b['id'] in nm and a.text(*q.mean(0),nm[b['id']],fontsize=8)
t=np.array([x[:2] for x in d['trees']],float); a.plot(t[:,0],t[:,1],'g.',ms=3)
CL=np.array([(94.5,629),(111.5,615),(128,601.5),(145,589.5),(165,577),(185.5,564.5),(206,552.5),(501,390.5),(648,309),(668,298)]); a.plot(CL[:,0],CL[:,1],'k--',lw=1)
if len(sys.argv)>1: R=np.load(sys.argv[1]); a.plot(R[:,0],R[:,1],'m-',lw=1); [a.text(R[i,0],R[i,1],f'{i+1}:{R[i,2]:.1f}',color='m',fontsize=7) for i in range(0,len(R),24)]
x0,x1,y0,y1=[float(v) for v in (sys.argv[2] if len(sys.argv)>2 else '-60,330,-40,620').split(',')]
a.set_xlim(x0,x1); a.set_ylim(y0,y1); a.set_aspect('equal'); a.grid(alpha=.4); a.set_xticks(np.arange(x0//25*25,x1+1,25)); a.set_yticks(np.arange(y0//25*25,y1+1,25)); f.tight_layout(); f.savefig(E+'/render/stills/site_map.png',dpi=100,bbox_inches='tight')
