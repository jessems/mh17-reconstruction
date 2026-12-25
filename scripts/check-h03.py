"""Attempt the same image-based camera fit as ABC04, retaining the failed H03 matches."""
import runpy, csv, hashlib
from pathlib import Path
import numpy as np

source=Path('evidence/aircraft/H03.jpg')
with (source.parent/'images.csv').open() as f:
    row=next(r for r in csv.DictReader(f) if r['id']=='H03')
assert hashlib.sha256(source.read_bytes()).hexdigest()==row['working_sha256']
s=runpy.run_path('scripts/abc04-pose.py')
def features(k):
    return s['features']('H03' if k=='ABC04' else k)
size=[int(row['width']),int(row['height'])]
s['fit'].__globals__.update(features=features,centre=np.array(size)/2,size=size)
rows=s['matches']()
xyz=np.array([s['points'][r[1]][1:4] for r in rows])
uv=np.array([r[4:6] for r in rows])
p=s['fit'](xyz,uv)
pred=s['projection'](p,xyz)
err=np.linalg.norm(pred-uv,axis=1)
with Path('evidence/sightlines/h03-rejected.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('source sample observed_x observed_y predicted_x predicted_y error_px'.split())
    for r,u,v,e in zip(rows,uv,pred,err):
        w.writerow([r[3],r[1]+1,*u,*v,e])
print('H03 descriptor fit',s['summary'](err))
