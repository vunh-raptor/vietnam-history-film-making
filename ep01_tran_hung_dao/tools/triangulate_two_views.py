import json,numpy as np; from scipy.optimize import least_squares; from mapillary import OUT
u=json.load(open(OUT/'statue_ref.json'))['user']
def P(nm,q): v=u[nm]; p=np.array(v['R'])@(q-np.array(v['c'])); return np.array([v['w']/2+v['f']*p[0]/p[2],v['h']/2+v['f']*p[1]/p[2]])
for k,a,b in(('fist',(1048,578),(617,272)),('guard',(1037,530),(597,243)),('pommel',(1018,447),(572,207)),('scab',(1078,720),(668,350)),('tasBR',(880,706),(507,377)),('tasBL',(760,695),(443,375)),('tasTR',(872,625),(512,330)),('buckleC',(918,531),(537,273)),('kneeCuffL',(772,843),(470,462)),('eyeL',(938,270),(545,145)),('nose',(916,283),(521,150)),('chin',(918,318),(527,183)),('knot',(919,354),(533,192)),('capL',(972,275),(565,150)),('capR',(877,283),(512,150)),('emblem',(917,222),(521,122)),('elbowtop',(1113,540),(683,252)),('padTop',(1067,467),(640,220))):
    r=least_squares(lambda q:np.r_[P('n3',q)-a,(P('n1',q)-b)*2],np.array([.2,-.3,4.])); print(k,r.x.round(2).tolist(),np.abs(r.fun).max().round(1))
