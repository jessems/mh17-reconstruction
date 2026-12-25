"""Typical misses and the map of slopes, from evidence/steep-view/cells.csv. Run: python scripts/steep-view-map.py"""
import csv,json
import numpy as np,cv2
C=[{k:float(v) if v else None for k,v in r.items()} for r in csv.DictReader(open('evidence/steep-view/cells.csv'))];g=lambda k:np.array([c[k] for c in C]);wrap=lambda a:(a+90)%180-90
z=1/(g('error')**2+16) # 4 degrees allowed for sheet and camera
with open('evidence/steep-view/misses.csv','w') as h:
 h.write('model,typical_miss_deg,patches\n')
 for m in ['point','trend','parallel','fixed']:h.write('%s,%.1f,%d\n'%(m,np.sqrt((wrap(g('observed')-g(m))**2*z).sum()/z.sum()),len(C)))
mesh=json.load(open('evidence/assembly/mesh.json'))['July panel'];V=np.array(mesh['vertices'])[:,:3];F=np.array(mesh['faces']);M=np.array(json.load(open('evidence/panel-place/pose.json'))['measured']);V=V@M[:,:3].T+M[:,3]
S=950;lo=V[:,[0,2]].min(0)-.06;hi=V[:,[0,2]].max(0)+.06;H=int((hi[1]-lo[1])*S)+110;im=np.full((H,int((hi[0]-lo[0])*S),3),255,np.uint8);P=lambda a,u:(int((a-lo[0])*S),int((hi[1]-u)*S))
for t in F:cv2.fillConvexPoly(im,np.array([P(*V[i][[0,2]]) for i in t]),(232,228,222))
def tick(a,u,ang,col,w,l):
 q=np.radians(ang);x,y=P(a,u);d=np.array([np.cos(q),-np.sin(q)])*l;cv2.line(im,(int(x-d[0]),int(y-d[1])),(int(x+d[0]),int(y+d[1])),col,w,cv2.LINE_AA)
K=[('parallel',(150,150,150),5,'Parallel paths'),('point',(200,120,20),5,'Nearby point'),('observed',(40,40,200),8,'Measured')]
for c in C:
 for m,col,w,_ in K:tick(c['aft'],c['up'],c[m],col,w,75 if m!='observed' else 60)
x=30
for m,col,w,t in K:
 cv2.line(im,(x,H-45),(x+60,H-45),col,w,cv2.LINE_AA);cv2.putText(im,t,(x+75,H-35),cv2.FONT_HERSHEY_SIMPLEX,.95,(40,40,40),2,cv2.LINE_AA);x+=360
cv2.putText(im,'nose',(10,40),0,.9,(90,90,90),2,cv2.LINE_AA);cv2.putText(im,'tail',(im.shape[1]-80,40),0,.9,(90,90,90),2,cv2.LINE_AA)
cv2.imwrite('evidence/steep-view/map.png',im);print(im.shape,open('evidence/steep-view/misses.csv').read())
