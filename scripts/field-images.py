"""Cache unchanged photographic inputs and working display images from the two July albums."""
import hashlib,io,json,os,zipfile
from pathlib import Path
from PIL import Image
D=Path('evidence/wreckage')
F=Path(os.environ.get('MH17_RESEARCH', 'research'))/'flickr'
regions=json.loads(Path('src/field-regions.json').read_text())
for n,r in json.loads((D/'sources.json').read_text()).items():
 name=n+'.jpg'
 if n in ('A005','A006','A072','J030','J010','J046'):
  with zipfile.ZipFile(next((F/'reserve').glob('2014-07-'+('20' if n[0]=='A' else '23')+'-site-*.zip'))) as z:
   blob=z.read(r['member'])
  assert hashlib.sha256(blob).hexdigest()==r['original_sha256']
  orig=Image.open(io.BytesIO(blob))
  if n not in ['J010','J046']:orig.resize((2048,1152),Image.Resampling.LANCZOS).save(D/name,quality=98,subsampling=0)
  if n in ['A072','J010','J046']:
   if n=='J010':orig=orig.crop([round(a*2.25) for a in (460,70,1130,540)])
   if orig.width>2400:orig.thumbnail((2400,1350))
   orig.save(D/(n+'-texture.jpg'),quality=95,subsampling=0)
   orig.thumbnail((992,695));orig.save(D/(n+'-small.webp'),quality=76,method=6)
 path=D/name if (D/name).exists() else D.parent/'aircraft'/name
 assert hashlib.sha256(path.read_bytes()).hexdigest()==r['working_sha256']
 im=Image.open(path);im.thumbnail((950,535));im.save(D/(n+'.webp'),quality=76,method=5)
 im.thumbnail((260,147));im.save(D/(n+'-thumb.webp'),quality=50,method=5)
for n in ['J010','A072','J046']:
 im=Image.open(D/(n+'-texture.jpg'));im.thumbnail((855,600))
 im.save(D/(n+'-mini.webp'),quality=61,method=6)
