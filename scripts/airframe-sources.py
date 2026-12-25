"""Freeze working photos and native detail crops. No points or report annotations are composited."""
from pathlib import Path
from PIL import Image
import pymupdf, os, hashlib, json, io
W=Path(os.environ.get('MH17_RESEARCH', 'research'))
T=W/'flickr/intact'
A=Path("evidence/airframe")
S=json.loads(Path("src/airframe.json").read_text())
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
urls=json.loads((T/'sources.json').read_text())
meta={}
for row in S['plates']+[{'id':'X12','i':26,'crop':[664,952,1096,1240]}]:
    k,i=row['id'],row['i']
    f=T/(str(i)+('h' if i in (16,26) else '')+'.jpg')
    im=Image.open(f)
    if k in ("Z03","Z97"):
        box=json.loads(Path("src/airframe-cockpit.json").read_text())[k]["box"]
        im.crop(box).save(A/(k+"-nose.png"))
    meta[k]=dict(page=urls[i][1],source=(T/(str(i)+'h.url')).read_text() if i in (16,26) else urls[i][2],
        size=im.size,sha256=sha(f))
    if 'crop' in row:
        im.crop(row['crop']).save(A/(k+'-detail.png'))
        meta[k]['crop']=row['crop']
    if k=='X12':continue
    w=960 if i==16 else 1240
    im=im.resize((w,round(im.height*w/im.width)),Image.Resampling.LANCZOS)
    im.save(A/(k+'.jpg'),quality=95)
    meta[k]['workingSize']=im.size
doc=pymupdf.open(W/'dsb.pdf')
assert 792 in [r[0] for r in doc[152].get_images()]
image=doc.extract_image(792)
assert image['ext']=='jpeg'
(A/'D792.jpg').write_bytes(image['image'])
meta['D792']=dict(page=S['report'],size=[image['width'],image['height']],sha256=sha(A/'D792.jpg'),pdfSha256=sha(W/'dsb.pdf'))
meta['Boeing']=dict(page=S['boeing'],sha256=sha(T/'boeing.pdf'))
(A/'sources.json').write_text(json.dumps(meta,indent=2)+'\n')
for f in [*A.glob('*.jpg'),*A.glob('*.png')]:
    Image.open(f).save(f.with_suffix('.webp'),quality=83 if 'detail' in f.stem else 74,method=6)
im=Image.open(A.parent/'aircraft/D590.jpg')
im.thumbnail((650,500))
im.save(A/'D590.webp',quality=76,method=6)
