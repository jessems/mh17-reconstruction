"""Textured surface of the strip beside the nose ring, for the 3D page.
Run: python scripts/ring-strip-mesh.py N088.jpg X16.jpg"""
import sys,json,base64,io,contextlib,importlib.util
from pathlib import Path
N88,X16=sys.argv[1:3];sys.path.insert(0,'scripts');sys.argv=['x',N88]
import cv2,numpy as np
from scipy.spatial import Delaunay
q=importlib.util.spec_from_file_location('t','scripts/ring-strip-test.py');T=importlib.util.module_from_spec(q)
with contextlib.redirect_stdout(io.StringIO()):q.loader.exec_module(T)
s,A=T.s,T.s.A;AFT,SPAN=1.2,.15;K=json.loads(Path('src/ring-strip.json').read_text());O=np.array(K['outline'],float)
H=cv2.findHomography(s.P,s.Q,0)[0];to16=lambda p:cv2.perspectiveTransform(np.float64(p)[None],H)[0]
def lift(p,aft):
 """Sight lines through the hangar photograph, met with the measured plane."""
 n,_,x,_=T.place(aft);R=[]
 for u in to16(p)/2.88:
  o,d=A.ray('H16',u);o=A.xform(A.air,o);d=d@A.air[:,:3].T;R.append(o+d*((x-o)@n)/(d@n))
 return np.array(R)
inside=lambda p:cv2.pointPolygonTest(np.float32(O),(float(p[0]),float(p[1])),False)>=0
edge=np.concatenate([a+(b-a)*np.linspace(0,1,max(2,int(np.hypot(*(b-a))//110)+1))[:-1,None] for a,b in zip(O,np.roll(O,-1,0))])
G=np.stack(np.meshgrid(np.arange(0,1600,140),np.arange(-250,2150,140)),-1).reshape(-1,2).astype(float);G=G[[cv2.pointPolygonTest(np.float32(O),tuple(map(float,g)),True)>45 for g in G]]
P=np.r_[edge,G];F=Delaunay(P).simplices;F=F[[inside(P[f].mean(0)) and abs(np.linalg.det(np.c_[P[f],np.ones(3)]))>50 for f in F]]
V=lift(P,AFT);near,far=lift(O,AFT-SPAN),lift(O,AFT+SPAN)
print('size %.2f by %.2f m'%(np.ptp(V@T.unit(np.cross(T.n,[0,0,1]))),np.ptp(V[:,2])),'centre',V.mean(0).round(2),'faces',len(F),'shift at the ends of the range: %.2f and %.2f m'%tuple(np.linalg.norm(z.mean(0)-lift(O,AFT).mean(0)) for z in(near,far)))
im=cv2.rotate(cv2.imread(N88),cv2.ROTATE_90_CLOCKWISE);ox,oy=im.shape[1]-1950,1950;lo=np.floor(O.min(0)-10).astype(int);hi=np.ceil(O.max(0)+10).astype(int);c=im[oy+lo[1]:oy+hi[1],ox+lo[0]:ox+hi[0]]
t=cv2.resize(c,None,fx=.42,fy=.42,interpolation=cv2.INTER_AREA);b=base64.b64encode(cv2.imencode('.webp',t,[cv2.IMWRITE_WEBP_QUALITY,72])[1]).decode()
Path('evidence/ring-strip/mesh.json').write_text(json.dumps(dict(view='N088',vertices=[[*map(float,v.round(5)),*map(float,p.round(1))] for v,p in zip(V,P)],faces=F.tolist(),aft_uncertainty=SPAN,texture=dict(src='data:image/webp;base64,'+b,crop=[int(lo[0]),int(lo[1]),int(hi[0]-lo[0]),int(hi[1]-lo[1])])),separators=(',',':')))
# Check: does the traced edge land on the strip in the hangar photograph?
h=cv2.imread(X16);p=to16(O);a=(p.min(0)-60).astype(int);z=(p.max(0)+60).astype(int);v=cv2.resize(h[a[1]:z[1],a[0]:z[0]],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC);cv2.polylines(v,[np.int32((p-a)*4)],True,(0,200,255),2,cv2.LINE_AA);cv2.imwrite('evidence/ring-strip/outline.jpg',v,[1,84])
