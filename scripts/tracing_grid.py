"""The anonymous readers’ 800 px image and coordinate scale."""
import cv2 as cv
import numpy as np
SIDE=800
PAD=40
def frame(tile,cross):
 f=np.full((SIDE+2*PAD,SIDE+2*PAD,3),255,np.uint8);f[PAD:-PAD,PAD:-PAD]=tile
 for t in range(0,SIDE+1,50):
  n=9 if t%100==0 else 5
  for a,b in [((PAD+t,PAD-n),(PAD+t,PAD)),((PAD+t,PAD+SIDE),(PAD+t,PAD+SIDE+n)),((PAD-n,PAD+t),(PAD,PAD+t)),((PAD+SIDE,PAD+t),(PAD+SIDE+n,PAD+t))]:cv.line(f,a,b,0,1)
  if t%100==0:
   for q in [(PAD+t-12,PAD-14),(PAD+t-12,PAD+SIDE+24)]:cv.putText(f,str(t),q,0,.42,0,1,cv.LINE_AA)
   for q in [(3,PAD+t+4),(PAD+SIDE+10,PAD+t+4)]:cv.putText(f,str(t),q,0,.38,0,1,cv.LINE_AA)
 c=np.rint(cross+PAD).astype(int)
 for col,w in [((0,0,0),4),((255,255,0),2)]:
  cv.line(f,(c[0]-9,c[1]),(c[0]+9,c[1]),col,w);cv.line(f,(c[0],c[1]-9),(c[0],c[1]+9),col,w)
 return f
