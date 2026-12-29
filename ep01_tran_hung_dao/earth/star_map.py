"""Ban do sao (Yale Bright Star Catalogue) xoay ve troi chieu 9-4-1288 tai bai coc: tue sai J2000 -> 1288, gio sao dia phuong. -> maps/stars.hdr (equirect, khung x dong y bac z len)."""
import re; from logpolar import *; import sky1288
S=json.load(open(H+'/data/stars/bsc.json',encoding='utf8')); n=lambda t:[float(v) for v in re.findall(r'\d+\.?\d*',t)]; hr=float(PL.get('hour',17)); jd=sky1288.jd_jul(1288,4,9)+(hr-LO/15)/24; T=(jd-2451545)/36525; as_=math.pi/180/3600
z1,z2,th=(2306.2181*T+.30188*T*T+.017998*T**3)*as_,(2306.2181*T+1.09468*T*T+.018203*T**3)*as_,(2004.3109*T-.42665*T*T-.041833*T**3)*as_
W,Hh=8192,4096; M=np.zeros((Hh,W,3),'f4'); c=0
for s in S:
    if 'RA' not in s or 'Dec' not in s: continue
    a=n(s['RA']); d=n(s['Dec']); ra=math.radians((a[0]+a[1]/60+a[2]/3600)*15); de=math.radians((d[0]+d[1]/60+d[2]/3600)*(-1 if s['Dec'][0] in'-−' else 1)); A=math.cos(de)*math.sin(ra+z1); B=math.cos(th)*math.cos(de)*math.cos(ra+z1)-math.sin(th)*math.sin(de); C=math.sin(th)*math.cos(de)*math.cos(ra+z1)+math.cos(th)*math.sin(de); r2,d2=math.degrees(math.atan2(A,B)+z2),math.degrees(math.asin(C)); az_,el=sky1288.hor(r2%360,d2,jd)
    v=float(s.get('V','6')); k=float(s.get('K','6500') or 6500); x,y,z=math.sin(math.radians(az_))*math.cos(math.radians(el)),math.cos(math.radians(az_))*math.cos(math.radians(el)),math.sin(math.radians(el)); u=(-math.atan2(y,x)/(2*math.pi)+.5)*W; w=(math.acos(z)/math.pi)*Hh; I=10**(-.4*(v-2.2)*.72); col=np.interp(k,[3000,4500,6000,9000,20000],[0,1,2,3,4]); pal=np.array([(1,.55,.30),(1,.78,.55),(1,.95,.88),(.82,.90,1),(.62,.76,1)]); cc=np.array([np.interp(col,range(5),pal[:,i]) for i in range(3)]); sg=1.05+max(0,1.8-v)*.28; r=int(4*sg)+1; sx=1/max(.05,math.sin(math.acos(z)))
    rx=min(int(r*sx),400)
    for yy in range(int(w)-r,int(w)+r+1):
        if not 0<=yy<Hh: continue
        xs=np.arange(int(u)-rx,int(u)+rx+1); g=I*np.exp(-.5*((xs-u)**2/(sg*sx)**2+(yy-w)**2/sg**2)); np.add.at(M[yy],xs%W,(g[:,None]*cc[::-1]).astype('f4'))
    c+=1
cv2.imwrite(H+'/maps/stars.hdr',M); print('sao',c,M.max())
