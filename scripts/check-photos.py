"""Recreate the photograph results in a directory without the earlier models."""
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copyfile
from subprocess import run
import sys
import json
from math import isclose

root = Path(__file__).resolve().parent.parent

def same(a, b):
    if isinstance(a, dict):
        return a.keys()==b.keys() and all(same(a[k],b[k]) for k in a)
    if isinstance(a, list):
        return len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
    if isinstance(a, float):
        return isclose(a,b,rel_tol=1e-6,abs_tol=1e-7)
    return a==b

with TemporaryDirectory() as folder:
    tmp=Path(folder)
    for d in ['src','scripts','evidence']:
        (tmp/d).mkdir()
    for f in ['scripts/photographs.py','evidence/010.jpg','evidence/dsb33.jpg']:
        copyfile(root/f,tmp/f)
    run([sys.executable,'-I','scripts/photographs.py'],cwd=tmp,check=True)
    for file in ['photo-matches.csv','photo-contrast.csv']:
        assert (tmp/file).read_text()==(root/file).read_text(),file
    assert same(*[json.loads((base/'src/photo.json').read_text()) for base in [root,tmp]])
print('Reproduced with the two photographs, the measurement script and its standard dependencies.')
