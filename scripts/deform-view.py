"""Create the photo comparison and a self-contained 3D extension."""
import json,base64,csv,gzip
from pathlib import Path
d=Path('evidence/deform')
def b64(b):return base64.b64encode(b).decode()
def get(file):return json.loads(Path(file).read_text())
def rows(name):return list(csv.DictReader((d/(name+'.csv')).open()))
cases=get(d/'pair-test.json');crops=get('src/p10-readings.json')['crops'];views=get('src/cockpit-damage.json')['views']
photos={}
for v,b in views.items():
 x,y,r,l=crops[v]
 photos[v]=dict(box=[x-b[0]-.5,y-b[1]-.5,r-x,l-y],image=b64(Path('evidence/p10/'+v+'.png').read_bytes()))
for z in cases:
 z['contrast']={r['model']:float(r['median_contrast']) for r in rows('contrast') if r['anchor']==z['anchor'] and r['omitted']==z['held'] and r['sigma']=='1.3' and r['radius']=='4'}
s=Path('src/profile.js').read_text()
head=s.split(' const fit=')[0].replace('mesh,photos','mesh,photos,summary')
scene=' const matrix='+s.split(' const matrix=')[1].split(' function detail()')[0]
scene=scene.replace("p?'All views · finite fit':'All views · parallel'","views[view]+' omitted · '+(p?'finite fit':'parallel')")
controls=s[s.index(" $('reset').onclick"):]
controls=controls.replace("detail()","detail()")
intro='const pair='+json.dumps(dict(cases=cases,photos=photos),separators=(',',':'))+';\n'
for compact in [True,False]:
 template=Path('src/deform.html').read_text()
 parts=template.split('<!--STUDY-->')
 app=intro+Path('src/deform-photo.js').read_text()
 if compact:
  html=parts[0]+parts[2]
 else:
  html=''.join(parts)
  t=get(d/'model.json')
  t['mesh']=get('evidence/assembly/mesh.json')
  tiles=json.loads(Path('joint.html').read_text().split('thumbs=')[1].split(';\n')[0])
  t['photos']={k:[next(p for p in tiles[k] if p[0]==v) for v in t['views']] for k in t['ids']}
  dirs={(r['scale'],r['family'],r['model'],r['excluded'],r['kind'],float(r['parameter'])):[float(r['dir_'+a]) for a in ['aft','right','up']] for r in rows('fits')}
  # Store only omitted-view fits and deduplicate identical predictions.
  t['summary']={};lookup=[];index={}
  for m,table in t['results'].items():
   for family,pair in table.items():
    for method,pack in pair.items():
     for trial,q in pack.items():
      folds=[]
      for v,fold in zip(t['views'],q['folds']):
       key=(m,family,method,v,fold['kind'],fold['parameter'])
       if key not in index:
        fold['d']=dirs[key];index[key]=len(lookup);lookup.append(fold)
       folds.append(index[key])
      pack[trial]=dict(scores=q['scores'],folds=folds)
  t['summary']=lookup
  pics=Path('joint.html').read_text().split('const pics=')[1].split(',encoded=')[0]
  payload=b64(gzip.compress(json.dumps(t,separators=(',',':')).encode(),mtime=0))
  app+='\nconst pics='+pics+',encoded="'+payload+'";\n'+Path('src/photo-mesh.js').read_text()+'\n'+head+scene+Path('src/deform-study.js').read_text()+controls
 html=html.replace('CLASS','compact' if compact else 'full').replace('/*JS*/',app)
 Path('deform'+('-preview' if compact else '')+'.html').write_text(html)
 print(len(html))
