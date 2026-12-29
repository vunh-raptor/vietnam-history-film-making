"""Vi tri Mat Troi, Mat Trang va sao luc 17:00 gio mat troi dia phuong, 9-4-1288 (lich Julius = 8/3 am lich). Cong thuc rut gon (Meeus, Astronomical Algorithms), sai so mat trang ~0,3 do."""
import math,json,os
D=math.radians; H=os.path.dirname(os.path.abspath(__file__)); LA,LO=20.9362,106.7805
def jd_jul(y,m,d):      # lich Julius
    if m<=2: y-=1; m+=12
    return int(365.25*(y+4716))+int(30.6001*(m+1))+d-1524.5
def sunmoon(jd):
    T=(jd-2451545)/36525; L0=280.46646+36000.76983*T; M=D(357.52911+35999.05029*T); sl=L0+(1.914602-.004817*T)*math.sin(M)+(.019993)*math.sin(2*M)+.00029*math.sin(3*M)
    Lp=218.3164477+481267.88123421*T-.0015786*T*T; Dm=D(297.8501921+445267.1114034*T-.0018819*T*T); Mp=D(134.9633964+477198.8675055*T+.0087414*T*T); F=D(93.272095+483202.0175233*T-.0036539*T*T); S=math.sin
    ml=Lp+6.288774*S(Mp)+1.274027*S(2*Dm-Mp)+.658314*S(2*Dm)+.213618*S(2*Mp)-.185116*S(M)-.114332*S(2*F)+.058793*S(2*Dm-2*Mp)+.057066*S(2*Dm-M-Mp)+.053322*S(2*Dm+Mp)+.045758*S(2*Dm-M)
    mb=5.128122*S(F)+.280602*S(Mp+F)+.277693*S(Mp-F)+.173237*S(2*Dm-F)+.055413*S(2*Dm-Mp+F)+.046271*S(2*Dm-Mp-F)
    dist=385000.56-20905.355*math.cos(Mp)-3699.111*math.cos(2*Dm-Mp)-2955.968*math.cos(2*Dm)-569.925*math.cos(2*Mp); return sl%360,ml%360,mb,dist,T
def equ(l,b,T): e=D(23.43929-.0130042*T); l,b=D(l),D(b); return math.degrees(math.atan2(math.sin(l)*math.cos(e)-math.tan(b)*math.sin(e),math.cos(l)))%360,math.degrees(math.asin(math.sin(b)*math.cos(e)+math.cos(b)*math.sin(e)*math.sin(l)))
def hor(ra,dec,jd):
    T=(jd-2451545)/36525; th=280.46061837+360.98564736629*(jd-2451545)+.000387933*T*T; h=D(th+LO-ra); d,p=D(dec),D(LA); el=math.asin(math.sin(p)*math.sin(d)+math.cos(p)*math.cos(d)*math.cos(h)); az=math.atan2(-math.cos(d)*math.sin(h),math.sin(d)*math.cos(p)-math.cos(d)*math.cos(h)*math.sin(p)); return math.degrees(az)%360,math.degrees(el)
if __name__=='__main__':
    O=[]
    for hr in range(5,20):
        jd=jd_jul(1288,4,9)+(hr-LO/15)/24; sl,ml,mb,ds,T=sunmoon(jd); sr,sd=equ(sl,0,T); mr,md=equ(ml,mb,T); a=hor(sr,sd,jd); b=hor(mr,md,jd); O.append((hr,*a,*b)); print(f'{hr}h  mat troi az {a[0]:.1f} el {a[1]:.1f} (xich vi {sd:.1f}) | mat trang az {b[0]:.1f} el {b[1]:.1f} xich vi {md:.1f} cach {ds:.0f} km pha {(ml-sl)%360:.0f} do')
