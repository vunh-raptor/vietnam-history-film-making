"""python fit_skyline.py out.jpg tag:yaw:pitch:fov ... : chieu khoi OSM (chieu cao thu trong HT) len anh 360 de chot chieu cao / vi tri."""
import json,sys,cv2,math,numpy as np
from corridor_view import view,S,OUT
F={b['id']:b for b in json.load(open(OUT/'osm_far.json',encoding='utf8'))}
HT={1518796651:118,1518796654:96,1518796656:84,1159237479:46,1159237480:46,1159237481:46,1347034687:90,1347034688:98,622296616:193,622296617:399,622296618:457,
 781472132:188,1151026866:188,1595534714:188,1595534711:188,1151026867:180,1595757583:176,781446087:175,1595757582:174,1595757581:147,700018338:126,875450341:155,875450342:140,1047550718:140,608504307:180,608504308:180,608504309:180,608504310:180,608504311:180,608504313:180}
exec(open('skyline_heights.py').read()) if __import__('os').path.exists('skyline_heights.py') else None
CL=[(-191,898),(-175.5,881.5),(94.5,629),(111.5,615),(128,601.5),(145,589.5),(165,577),(185.5,564.5),(206,552.5),(501,390.5),(648,309),(668,298)]
S1=[(0,.25),(24,.8),(70,3.6),(115,6.0),(180,6.9),(395,7.6),(450,8.6),(528,11.2),(620,12.9),(735,13.3),(800,12.2),(866,9.6),(930,5.8),(1000,1.6),(1055,.15)]
def deckz(x,y):
    q=np.array(CL,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; b=(9e9,0)
    for a,c,d0,d1 in zip(q,q[1:],d,d[1:]): t=np.clip(np.dot((x,y)-a,c-a)/np.dot(c-a,c-a),0,1); r=np.hypot(*((x,y)-a-(c-a)*t)); b=min(b,(r,d0+t*(d1-d0)))
    return float(np.interp(b[1],*zip(*S1))) if b[0]<14 else 0
def campos(t): g=S[t]['computed_geometry']['coordinates']; x=(g[0]-106.70665)*111320*math.cos(math.radians(10.77546))+1.5; y=(g[1]-10.77546)*110574+2.5; return np.array([x,y,deckz(x,y)+2.1])
def draw(t,yaw,pitch,fov,w=1500,h=1160,off=(0,0)):
    im=view(t,yaw,pitch,fov,w,h); C=campos(t); y,p=math.radians(yaw),math.radians(pitch); Fw=np.array([math.sin(y)*math.cos(p),math.cos(y)*math.cos(p),math.sin(p)]); Rr=np.array([math.cos(y),-math.sin(y),0]); U=np.cross(Rr,Fw); f=w/2/math.tan(math.radians(fov/2))
    def pr(P): d=np.array(P)-C; z=d@Fw; return None if z<3 else (int(np.clip(w/2+f*(d@Rr)/z,-9999,9999)),int(np.clip(h/2-f*(d@U)/z,-9999,9999)))
    for k,(i,H) in enumerate(HT.items()):
        q=np.array(F[i]['q']); c=[(0,255,255),(255,0,255),(0,255,0),(0,128,255),(255,255,0)][k%5]
        for a,b in zip(q,np.roll(q,-1,0)):
            for A,B in(((*a,H),(*b,H)),((*a,0),(*a,H))):
                A_,B_=pr(A),pr(B)
                if A_ and B_: cv2.line(im,A_,B_,c,1,cv2.LINE_AA)
    return im
if __name__=='__main__':
    V=[draw(a.split(':')[0],*map(float,a.split(':')[1:])) for a in sys.argv[2:]]
    if len(V)%2: V.append(V[0]*0)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(V[k:k+2]) for k in range(0,len(V),2)]),[1,88])
