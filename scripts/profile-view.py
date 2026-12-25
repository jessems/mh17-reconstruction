from pathlib import Path
import json,gzip,base64
d=Path('evidence/profile-origin')
tiles=json.loads(Path('joint.html').read_text().split('thumbs=')[1].split(';\n')[0])
for compact in [True,False]:
 data=json.loads((d/'model.json').read_text())
 pics='{}'
 if compact:
  pick=[data['ids'].index(k) for k in ['P10','Below P10','P11']]
  for name in ['ids','obs','x']:data[name]=[data[name][i] for i in pick]
  for table in data['results'].values():
   for family,pair in table.items():
    for fit in pair.values():
     fit['avg']=sum(sum(a) for a in fit['test'])/51
     fit['sites']=[fit['sites'][i] for i in pick]
     fit['test']=[fit['test'][i] for i in pick]
 else:
  data['mesh']=json.loads(Path('evidence/assembly/mesh.json').read_text())
  pics=Path('joint.html').read_text().split('const pics=')[1].split(',encoded=')[0]
 data['photos']={k:[next(t for t in tiles[k] if t[0]==v) for v in data['views']] for k in data['ids']}
 raw=json.dumps(data,separators=(',',':')).encode()
 payload=base64.b64encode(gzip.compress(raw,mtime=0)).decode()
 script='const pics='+pics+',encoded="'+payload+'";\n'+Path('src/photo-mesh.js').read_text()+'\n'+Path('src/profile.js').read_text()
 html=Path('src/profile.html').read_text().replace('CLASS','compact' if compact else 'full').replace('/*JS*/',script)
 print(len(html))
 Path('profile-origin'+('-preview' if compact else '')+'.html').write_text(html)
