"""Landmarks triangulated from all solved user photos"""
import json,numpy as np; from mapillary import OUT
REF=json.load(open(OUT/'statue_ref.json'))['user']
def ray(k,u,v): V=REF[k]; d=np.array(V['R']).T@np.array([(u-V['w']/2)/V['f'],(v-V['h']/2)/V['f'],1.]); return np.array(V['c']),d/np.linalg.norm(d)
def px(k,X): V=REF[k]; p=np.array(V['R'])@(X-np.array(V['c'])); return np.array([V['w']/2+V['f']*p[0]/p[2],V['h']/2+V['f']*p[1]/p[2]])
def tri(o):
    M=sum(np.eye(3)-np.outer(d,d) for c,d in(ray(k,*p) for k,p in o.items())); b=sum((np.eye(3)-np.outer(d,d))@c for c,d in(ray(k,*p) for k,p in o.items())); X=np.linalg.solve(M,b); return X,{k:(px(k,X)-p).round(1).tolist() for k,p in o.items()}
if __name__=='__main__':
    for n,o in dict(finial=dict(n4=(282,94),s1=(280,109),s2=(489,29),s3=(303,110)),
     pommel=dict(n3=(1019,449),s2=(425,297),s3=(387,342)),guardL=dict(n3=(1055,517),s3=(378,388)),guardC=dict(n3=(1038,529),s2=(466,344)),guardR=dict(n3=(1018,532),s2=(436,360)),
     scabEnd=dict(n3=(1081,731),s2=(565,455)),lelbow=dict(n3=(1125,605),s1=(177,355),s2=(653,340),s3=(231,393)),relbow=dict(s1=(370,315),s3=(395,340)),
     lpadF=dict(n3=(1100,545),s2=(577,302)),lpadTop=dict(n3=(1065,465),s2=(544,250)),lpadB=dict(s2=(629,287),s1=(205,307)),tasBR=dict(n3=(875,707),s2=(381,523)),tasBL=dict(n3=(760,690),s2=(334,522),s3=(406,476),s1=(416,432)),tasBB=dict(s3=(328,472),s1=(362,426)),
     hemL=dict(n3=(1165,832),s2=(666,570)),hemLb=dict(n3=(1130,892),s2=(632,612)),hemCorner=dict(n3=(1104,766),s2=(572,486)),toeR=dict(s1=(433,539),s2=(325,688),s3=(407,596)),toeL=dict(s2=(504,679),),knee=dict(s1=(411,440),s3=(402,485)),rboot=dict(s2=(425,712),s3=(338,625)),lheel=dict(s2=(587,712),s3=(262,645)),lsh=dict(s2=(577,655),s3=(270,598))).items():
        if len(o)>1: X,r=tri(o); print(n,X.round(3).tolist(),r)
