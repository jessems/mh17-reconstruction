"""Rebuild the vector data from the English DSB report, Figure 67 (PyMuPDF 2.2)."""
import json, sys, hashlib
from pathlib import Path
import pymupdf
pdf=Path(sys.argv[1])
assert hashlib.sha256(pdf.read_bytes()).hexdigest()=='79605157d23898089e134eccf7bd4a3bafe85456a0a1110cf8bba04c0b312066'
doc=pymupdf.open(pdf)
page=doc[150]
paths=page.get_drawings()
s=1200/page.rect.height
def xy(p):
    return [round(v*s,3) for v in p]
def curve(j,k):
    return [xy(p) for p in paths[j]['items'][k][1:]]
def boundary(j):
    # Preserve endpoints of every segment. Subdivide cubic arcs that span > 2 diagram units.
    out=[]
    for op,*p in paths[j]['items']:
        assert op in ['l','c']
        if not out: out.append(xy(p[0]))
        if op=='c' and abs(p[-1]-p[0])*s>2:
            for t in [.25,.5,.75]:
                u=1-t
                out.append(xy(p[0]*u**3+p[1]*(3*t*u**2)+p[2]*(3*t*t*u)+p[3]*t**3))
        out.append(xy(p[-1]))
    return out
def box(i): return [round(v*s,3) for v in paths[i]['rect']]
data=dict(top=[curve(426,k)[::-1] for k in (14,13,12)],bottom=[curve(426,k) for k in (15,0,1,2)],
          doors=[box(i) for i in [427,428]],cabin=[box(i) for i in range(432,453)],
          cockpit=[boundary(429)]+[[xy(p) for p in paths[j]['items'][0][1]] for j in [430,431]],
          left={j:boundary(j) for j in [*range(482,505),571,576]},
          right={j:boundary(j) for j in [*range(524,550)]},
          stations={n:box(i)[0] for n,i in [(148.75,89),(236.5,73),(655,23),(888,7),(909,5),(930,3)]})
Path('src/profile.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
