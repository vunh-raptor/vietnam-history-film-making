"""python reference_download.py <sheet> id id ... : tai anh da chon (data/melinh/lm81/<id>.jpg) + ghep bang xem"""
import json,sys,pathlib,cv2,numpy as np
src=open('tools/commons_landmark81.py',encoding='utf8').read().split('P={}')[0].replace('__file__',"'"+str(pathlib.Path('tools/x.py').resolve()).replace('\\','/')+"'"); exec(src); D=pathlib.Path('data/melinh/lm81'); S=json.load(open(D/'sources.json',encoding='utf8')); I=[]
for k in sys.argv[2:]:
    f=D/(k+'.jpg')
    if not f.exists():
        try: f.write_bytes(fetch(S[k]['url']))
        except Exception as e: print(k,e); continue
    im=cv2.imread(str(f))
    if im is None: print('hong',k); continue
    h=620; im=cv2.resize(im,(int(im.shape[1]*h/im.shape[0]),h)); im=im[:,:1000]; c=np.zeros((h,1000,3),np.uint8); c[:,:im.shape[1]]=im; cv2.putText(c,k,(8,h-12),0,1,(0,255,255),2); I.append(c)
while len(I)%2: I.append(I[0]*0)
cv2.imwrite(str(D/(sys.argv[1]+'.jpg')),np.vstack([np.hstack(I[i:i+2]) for i in range(0,len(I),2)]),[1,85]); print('ok',len(I))
