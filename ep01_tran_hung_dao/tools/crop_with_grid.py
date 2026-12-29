"""crop_with_grid.py file x0 y0 x1 y1 out_width step out.png [gamma] : enlarged crop with pixel grid"""
import cv2,sys,numpy as np
f,x0,y0,x1,y1,W,st,o=sys.argv[1:9]; g=float(sys.argv[9]) if len(sys.argv)>9 else 1.; x0,y0,x1,y1,W,st=map(int,(x0,y0,x1,y1,W,st)); s=W/(x1-x0)
im=cv2.imread(f)[y0:y1,x0:x1]; im=(255*(im/255.)**g).astype(np.uint8); im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC if s>1 else cv2.INTER_AREA)
for x in range((x0+st-1)//st*st,x1,st): X=int((x-x0)*s); cv2.line(im,(X,0),(X,im.shape[0]),(0,200,200),1); cv2.putText(im,str(x),(X+2,11),0,.4,(0,0,255),1)
for y in range((y0+st-1)//st*st,y1,st): Y=int((y-y0)*s); cv2.line(im,(0,Y),(im.shape[1],Y),(0,200,200),1); cv2.putText(im,str(y),(1,Y-2),0,.4,(0,0,255),1)
cv2.imwrite(o,im)
