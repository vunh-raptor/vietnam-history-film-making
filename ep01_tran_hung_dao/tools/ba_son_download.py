import json,sys,time,cv2,numpy as np,urllib.request,urllib.error,pathlib
D=pathlib.Path(__file__).resolve().parents[1]/'data/melinh/bason'; S=json.load(open(D/'sources.json',encoding='utf8'))
for k in sys.argv[1:]:
    f=D/(k+'.jpg')
    for n in range(5):
        if f.exists(): break
        try: time.sleep(2); f.write_bytes(urllib.request.urlopen(urllib.request.Request(S[k]['url'],headers={'User-Agent':'film-research/1.0'}),timeout=90).read())
        except urllib.error.HTTPError as e: print(k,e.code); time.sleep(int(e.headers.get('Retry-After') or 15)+1)
W=[]
for k in sys.argv[1:]:
    im=cv2.imread(str(D/(k+'.jpg')))
    if im is None: continue
    h,w=im.shape[:2]; q=min(620/w,440/h); im=cv2.resize(im,None,fx=q,fy=q,interpolation=cv2.INTER_AREA); c=np.zeros((440,620,3),np.uint8); c[:im.shape[0],:im.shape[1]]=im; cv2.putText(c,k,(4,430),0,.7,(0,255,255),2); W.append(c)
while len(W)%3: W.append(np.zeros((440,620,3),np.uint8))
cv2.imwrite(str(D/'sheet.jpg'),np.vstack([np.hstack(W[i:i+3]) for i in range(0,len(W),3)]))
