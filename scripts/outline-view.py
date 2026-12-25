import json,csv
from pathlib import Path
d=Path('evidence/outline-fit')
raw=json.loads((d/'data.json').read_text())
tiles=json.loads(Path('joint.html').read_text().split('thumbs=')[1].split(';\n')[0])
summary=list(csv.DictReader(open(d/'summary.csv')))
for compact in [True,False]:
 ids=['P10','Below P10','P11']
 if not compact:ids+=[k for k in raw if k not in ids]
 out=dict(scores=summary,sites={k:dict(**raw[k],photos=[next(t for t in tiles[k] if t[0]==v) for v in ['J007','J012','J015']]) for k in ids})
 html=Path('src/outline-fit.html').read_text().replace('/*DATA*/',json.dumps(out,separators=(',',':'))).replace('CLASS','' if compact else 'full')
 Path('outline-fit'+('-preview' if compact else '')+'.html').write_text(html)
 print(len(html))
