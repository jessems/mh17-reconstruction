"""The creased band in photograph J015. Run: python scripts/rear-crease-figure.py WORK"""
import sys,csv;from pathlib import Path
import cv2,numpy as np
W=Path(sys.argv[1]);Z=np.load(W/'six.npz');x=Z['J015_x'];p=Z['J015_uv'];k=(x[:,0]>2.75)&(x[:,0]<3.3)&(x[:,2]>.3)&(x[:,2]<.62);x,p=x[k],p[k]
f=lambda a,u:np.c_[np.ones(np.size(a)),a,u,np.multiply(a,u),np.square(a)];c=np.linalg.lstsq(f(x[:,0],x[:,2]),p,rcond=None)[0];o=np.array([1950,850]);w,h=1700,1240
im=cv2.cvtColor(cv2.imread(str(W/'J015-grey.png'),0)[o[1]:o[1]+h,o[0]:o[0]+w],cv2.COLOR_GRAY2BGR);u=np.linspace(.36,.60,30);line=lambda a:(f(np.full(30,a),u)@c-o).astype(np.int32)
q=np.r_[line(3.0),line(3.12)[::-1]];z=im.copy();cv2.fillPoly(z,[q],(40,150,255));im=cv2.addWeighted(z,.22,im,.78,0);cv2.polylines(im,[q],True,(40,130,255),4,cv2.LINE_AA)
for r in csv.DictReader(open('evidence/rear-crease/density.csv')):
 if r['photo']!='J015':continue
 b=line(float(r['aft']))[0];t='%.0f'%float(r['per_dm2']);t0=(int(b[0])-28,h-40);cv2.putText(im,t,t0,0,1.5,(0,0,0),9,cv2.LINE_AA);cv2.putText(im,t,t0,0,1.5,(255,255,255),3,cv2.LINE_AA)
cv2.imwrite('evidence/rear-crease/band.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,85])
