"""Mapillary pose -> local metres (x east, y north, origin 10.77546,106.70665). Triangulate a point seen in panoramas."""
import json,math,pathlib,numpy as np
from mapillary import OUT,xy,EP
M={i['id']:i for i in json.load(open(OUT/'mly_meta.json'))}
def R(i):
    r=np.array(i['computed_rotation']); a=np.linalg.norm(r); k=r/a; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]])
    return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K      # world -> camera (OpenSfM)
def C(i): x,y=xy(i['computed_geometry']['coordinates']); return np.array([x,y,i.get('computed_altitude',0)])
def ray(i,u,v):       # pano pixel, 0..1 -> world direction
    lo=(u-.5)*2*math.pi; la=(.5-v)*math.pi
    return R(i).T@np.array([math.cos(la)*math.sin(lo),-math.sin(la),math.cos(la)*math.cos(lo)])
def project(i,P):     # -> u,v in 0..1 and depth; flat images use perspective with k1,k2
    p=R(i)@(np.asarray(P)-C(i)); d=np.linalg.norm(p)
    if i['is_pano']: return math.atan2(p[0],p[2])/(2*math.pi)+.5, .5+math.asin(p[1]/d)/math.pi, d
    if p[2]<=0: return None
    x,y=p[0]/p[2],p[1]/p[2]; f,k1,k2=(i.get('camera_parameters') or [.8,0,0])[:3]; r=x*x+y*y; s=f*(1+k1*r+k2*r*r); w,h=i['width'],i['height']; m=max(w,h)
    return .5+x*s*m/w,.5+y*s*m/h,d
def tri(obs):
    A=np.zeros((3,3));b=np.zeros(3)
    for i,u,v in obs: d=ray(M[i],u,v);d/=np.linalg.norm(d);Q=np.eye(3)-np.outer(d,d);A+=Q;b+=Q@C(M[i])
    return np.linalg.solve(A,b)
