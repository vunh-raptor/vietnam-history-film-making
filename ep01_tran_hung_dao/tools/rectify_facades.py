"""Fit OSM footprints to the point cloud (one shift), then rectify every facade that faces the square from the best panoramas -> data/melinh/facade/<name>_<edge>.jpg (measuring reference)."""
from ground_ortho import *; import itertools
E={e['id']:e for e in json.load(open(OUT/'osm.json',encoding='utf8'))['elements'] if e['type']=='way'}
def poly(k): return np.array([xy((p['lon'],p['lat'])) for p in E[k]['geometry']])[:-1]
B={'renaissance':(193142021,95),'melinhpoint':(193142016,95),'hilton':(741084351,165),'vcb':(402859385,210),'ibc':(741094458,45)}
cl=np.load(OUT/'cloud.npz')['P']; cl=cl[cl[:,2]>7]
def segd(P,q):
    best=np.full(len(P),1e9)
    for a,b in zip(q,np.roll(q,-1,0)):
        t=np.clip(((P-a)@(b-a))/((b-a)@(b-a)),0,1); best=np.minimum(best,np.linalg.norm(P-(a+t[:,None]*(b-a)),axis=1))
    return best
def fit():
    r={}
    for n,(k,h) in B.items():
        q=poly(k); c=q.mean(0); P=cl[np.linalg.norm(cl[:,:2]-c,axis=1)<np.linalg.norm(q-c,axis=1).max()+8][:,:2]
        g=[(np.mean(np.minimum(segd(P-[dx,dy],q),3)),dx,dy) for dx in np.arange(-5,6,.5) for dy in np.arange(-5,6,.5)]; r[n]=min(g)[1:]; print(n,len(P),'shift',min(g))
    return r
if __name__=='__main__':
    SH=fit(); D=OUT/'facade'; D.mkdir(exist_ok=True); json.dump({k:list(map(float,v)) for k,v in SH.items()},open(OUT/'shift.json','w'))
    keys=[k for k in M if M[k]['is_pano'] and M[k]['merge_cc']==M['636136145225989']['merge_cc'] and (OUT/'img'/(k+'.jpg')).exists()]
    for n,(k,H) in B.items():
        q=poly(k)+SH[n]; 
        if ((np.roll(q,-1,0)-q)[:,0]*(np.roll(q,-1,0)+q)[:,1]).sum()>0: q=q[::-1]     # make counter-clockwise
        for j,(a,b) in enumerate(zip(q,np.roll(q,-1,0))):
            L=np.linalg.norm(b-a); 
            if L<9: continue
            t=(b-a)/L; nrm=np.array([t[1],-t[0]]); m=(a+b)/2; c=[]
            for kk in keys:
                v=C(M[kk])[:2]-m; d=np.linalg.norm(v); cs=v@nrm/d
                if cs>.25 and d<190: c.append((cs/d*(M[kk].get('quality_score') or .5),kk,d,cs))
            if not c: continue
            c=sorted(c,reverse=True); s=max(.06,max(L,H)/1500); W,Hh=int(L/s),int(H/s); u,v=np.meshgrid((np.arange(W)+.5)*s,H-(np.arange(Hh)+.5)*s)
            _,kk,d,cs=c[0]; i=M[kk]; im=load(kk); cc=C(i); g0=cc[2]-1.9
            P=np.stack([a[0]+t[0]*u-cc[0],a[1]+t[1]*u-cc[1],v+g0-cc[2]],-1)@R(i).T; nn=np.linalg.norm(P,axis=-1)
            mu=((np.arctan2(P[...,0],P[...,2])/(2*np.pi)+.5)*im.shape[1]).astype(np.float32); mv=((.5+np.arcsin(P[...,1]/nn)/np.pi)*im.shape[0]).astype(np.float32)
            o=cv2.remap(im,mu,mv,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
            for z in range(0,H,10): cv2.putText(o,str(z),(2,int((H-z)/s)-2),0,.6,(0,0,255),2); cv2.line(o,(0,int((H-z)/s)),(12,int((H-z)/s)),(0,0,255),2)
            cv2.imwrite(str(D/f'{n}_{j}.jpg'),o); print(n,j,'L%.1f'%L,'from %.0fm cos %.2f'%(d,cs),kk,a.round(1),b.round(1))
