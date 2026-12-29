"""python count_frames.py <thu muc khung> <so khung can co>: chi DOC. In so khung con thieu; khung hong hoac sai co 1280x536 liet ke ra stderr de nguoi xem quyet dinh."""
import os,sys
from PIL import Image
d,n=sys.argv[1],int(sys.argv[2]); F=sorted(f for f in os.listdir(d) if f.endswith('.jpg')) if os.path.isdir(d) else []; hong=[]
for f in F:
    try:
        with Image.open(os.path.join(d,f)) as im: im.load(); hong+=[] if im.size==(1280,536) else [f'{f} {im.size}']
    except Exception as e: hong.append(f'{f} {type(e).__name__}')
if hong: print('CAN XEM',d,len(hong),'khung hong/sai co, vd',hong[:3],file=sys.stderr)
print(max(0,n-len(F)))
