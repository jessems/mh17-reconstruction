"""Extract a wider, lossless reverse-view crop for the six additional sites."""
import zipfile,sys,hashlib,csv
from PIL import Image
from pathlib import Path
from io import BytesIO
row=next(x for x in csv.DictReader(open('evidence/behind/sources.csv')) if x['file']=='J075.png')
with zipfile.ZipFile(sys.argv[1]) as archive:
    b=archive.read(row['source_file'])
assert hashlib.sha256(b).hexdigest()==row['source_sha256']
im=Image.open(BytesIO(b))
assert im.size==(4608,2592)
assert im.crop((1240,605,2170,1410)).tobytes()==Image.open('evidence/behind/J075.png').tobytes()
im.crop((960,605,2170,1410)).save('evidence/nine/J075-wide.png')
