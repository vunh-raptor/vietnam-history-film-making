"""Signed distance image lookup without OpenCV (Blender python)"""
import numpy as np
def load(p): return np.load(p)
def look(g,u,v):
    h,w=g.shape; u=np.clip(u,0,w-1.01); v=np.clip(v,0,h-1.01); i=u.astype(np.int32); j=v.astype(np.int32); a=(u-i).astype(np.float32); b=(v-j).astype(np.float32); return (g[j,i]*(1-a)+g[j,i+1]*a)*(1-b)+(g[j+1,i]*(1-a)+g[j+1,i+1]*a)*b
