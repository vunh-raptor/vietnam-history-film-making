"""Doi chieu dang dau tu hai ben + sau lung (anh Mapillary | mo hinh) -> render/stills/cmp_side.png"""
import cv2,numpy as np; from pathlib import Path
E=Path(__file__).resolve().parents[1]; rows=[]
for k in('683255','285459','122948','992942','546494','433194'):
    p=cv2.resize(cv2.imread(str(E/f'data/melinh/v_{k}.png')),(900,900)); m=cv2.resize(cv2.imread(str(E/f'render/stills/sv_{k}.png'),-1),(900,900)); a=m[:,:,3:]/255.; al=m[:,:,3]; m=(m[:,:,:3]*a+np.array([190,160,130])*(1-a)).astype(np.uint8); ys,xs=np.where(al>128); t=ys.min(); cx=int(np.median(xs[ys<t+150])); y0=max(t-25,0); x0=max(cx-110,0)
    rows.append(np.vstack([(255*(cv2.resize(i[y0:y0+220,x0:x0+220],(400,400),interpolation=cv2.INTER_CUBIC)/255.)**.6).astype(np.uint8) for i in(p,m)]))
cv2.imwrite(str(E/'render/stills/cmp_side.png'),np.hstack(rows))
