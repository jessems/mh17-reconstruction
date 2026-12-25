"""Build the single-hole demonstration from archived P10 outlines and the held-out fit."""
from pathlib import Path
import base64,json,csv
import cv2 as cv
import numpy as np
def read(s):return json.loads(Path(s+'.json').read_text())
h=read('evidence/nine/model')['holes'][0];assert h['id']=='P10'
t=read('evidence/trace/model');obs=read('src/cockpit-damage')
panel=read('evidence/assembly/features')
f=read('evidence/prediction/model')
assert set(f['zones']['P10 group'])=={'P10','Below P10','P11'} and len(f['ids'])==17
point=f['fits']['P10 group']['point']['p']
d=(np.array(point)-panel['P10']['x'])@t['basis']
az=np.degrees(np.arctan2(d[1],d[0]))%180
tilt=np.degrees(np.arctan2(abs(d[2]),np.hypot(*d[:2])))
assert d[0]<0 and d[1]<0 and d[2]>0
rows=next(r for r in csv.DictReader(open('evidence/prediction/sites.csv')) if r['planes']=='baseline' and r['excluded']=='P10 group' and r['model']=='point' and r['site']=='P10')
data=dict(az=az,tilt=tilt,views=[])
for i,v in enumerate(['J007','J012','J015']):
 img=cv.imread('evidence/cockpit/'+v+'.png')
 a,b,r,s=obs['views'][v];assert img.shape[:2]==(s-b,r-a)
 trace=np.array(obs['outlines'][v]['top'])
 w=int(2*np.ceil(max(np.ptp(trace,axis=0)*[1.65,2.15])/2));height=round(w*.66)
 u,y=np.round((trace.max(0)+trace.min(0)-[w,height])/2).astype(int)
 crop=img[y:y+height,u:u+w];assert crop.shape[:2]==(height,w)
 raw=base64.b64encode(cv.imencode('.png',crop)[1]).decode()
 ring=np.array(h['rings'][i])-h['centers'][i]
 assert np.allclose(ring[:,:2]+h['centers'][i][:2],t['polys'][v][0])
 m=cv.moments(np.float32(ring[:,:2]));e=np.linalg.eigh([[m['mu20'],m['mu11']],[m['mu11'],m['mu02']]])[1][:,1]
 theta=np.degrees(np.arctan2(e[1],e[0]))%180
 assert abs(abs(theta-az)-float(rows[v]))<1e-4
 data['views'].append(dict(id=v,width=w,height=height,img=raw,trace=(trace-[u,y]).tolist(),ring=ring[:,:2].round(6).tolist(),angle=theta))
print(az,tilt,[v['angle'] for v in data['views']])
page=Path('src/p10-bearing.html').read_text().replace('/*DATA*/',json.dumps(data,separators=(',',':')))
Path('p10-bearing-preview.html').write_text(page)
Path('p10-bearing.html').write_text(page.replace('<body>','<body class="full">'))
print(len(page))
