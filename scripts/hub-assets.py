"""Collect the textures, photo crops and per-opening scores used by the project page.

Only needed when an opening, a crop or the cockpit mesh changes. Reads finished
study output, writes project/assets.json. Needs OpenCV and NumPy.
"""
import base64,csv,json,re
from collections import defaultdict
from pathlib import Path
import cv2,numpy as np

read=lambda p:json.loads(Path(p).read_text())
page=Path('joint.html').read_text()
raw=json.JSONDecoder().raw_decode
textures=raw(page.split('const pics=')[1])[0]
crops=raw(page.split(',thumbs=')[1])[0]
info=read('evidence/joint/model.json')['info']

def shrink(data,size,quality):
    im=cv2.imdecode(np.frombuffer(base64.b64decode(data),np.uint8),cv2.IMREAD_COLOR)
    if im.shape[0]>size:im=cv2.resize(im,(size,size),interpolation=cv2.INTER_AREA)
    return base64.b64encode(cv2.imencode('.webp',im,[cv2.IMWRITE_WEBP_QUALITY,quality])[1]).decode()

photos={}
for site,views in crops.items():
    if not info[site].get('x'):continue
    measured='axes' in info[site]
    photos[site]=[[v,shrink(b,240 if measured else 150,72 if measured else 55),line] for v,b,line in (views if measured else views[:1])]

# Mean agreement with the photograph left out of the fit, per opening and object.
total=defaultdict(lambda:defaultdict(list))
for path in sorted(Path('evidence/panel-scale/fits').glob('*.csv')):
    for r in csv.DictReader(path.open()):
        if r['model']=='point':total[r['site']][r['family']].append(float(r['score']))
scores={s:{k:round(float(np.mean(v)),4) for k,v in q.items()} for s,q in total.items()}
assert all(len(v)==18 for q in total.values() for v in q.values())

names={k:v['name'].replace(' · ',' ') for k,v in read('evidence/assembly/features.json').items()}
names.update(round='Roof round mark',open='Roof opening',pit='Roof pit',streak='Roof streak',start='Roof streak, start',end='Roof streak, end',upper='Front plate, upper mark',middle='Front plate, middle mark',lower='Front plate, lower mark')
out=dict(textures={k:dict(src=v['src'],crop=v['z']) for k,v in textures.items()},photos=photos,scores=scores,names=names)
Path('project/assets.json').write_text(json.dumps(out,separators=(',',':'),ensure_ascii=False))
print(len(photos),'openings,',sum(map(len,photos.values())),'crops,',len(scores),'scored,',Path('project/assets.json').stat().st_size//1024,'KB')
