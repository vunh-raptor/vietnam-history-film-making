"""Kiem tra bang so cac tieng thu (toi khong nghe duoc): do lon, dinh, cham tran, khoang lang, pho nang luong. python measure.py <thu muc>"""
import sys,glob,os,numpy as np,soundfile as sf
for f in sorted(glob.glob(sys.argv[1]+'/*.wav')):
    x,r=sf.read(f); x=x if x.ndim==1 else x.mean(1); n=len(x); h=r//20; e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,n-h,h)]); F=np.abs(np.fft.rfft(x))**2; q=np.fft.rfftfreq(n,1/r); b=[F[(q>=a)&(q<c)].sum()/F.sum()*100 for a,c in((0,120),(120,500),(500,2000),(2000,8000),(8000,24000))]; on=[i*.05 for i in range(2,len(e)) if e[i]>2.2*e[i-2] and e[i]>.25*e.max()]; ds=[on[0]] if on else []; [ds.append(t) for t in on if t-ds[-1]>.25]
    print(f'{os.path.basename(f):18s} {n/r:4.1f}s  dinh {abs(x).max():.2f}  rms {20*np.log10(np.sqrt((x**2).mean())+1e-9):5.1f} dB  lang {100*(e<.003).mean():3.0f}%  pho% tram/am/trung/cao/rat cao {[round(v) for v in b]}  cu bat manh {[round(t,1) for t in ds][:12]}')
