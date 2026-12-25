"""Rebuild from photo inputs alone, then verify the line test by angular sampling."""
import json
from pathlib import Path
from shutil import copyfile
from subprocess import run
import sys
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image
from layers import CASES, FILES, transversal

root=Path(__file__).resolve().parent.parent
with TemporaryDirectory() as directory:
    tmp=Path(directory)
    sources=['scripts/layers.py','scripts/photographs.py','src/layer-readings.json',
             'evidence/010.jpg','evidence/dsb33.jpg']+['evidence/layers/'+k+'.jpg' for k in FILES]
    for rel in sources:
        (tmp/rel).parent.mkdir(exist_ok=True,parents=True)
        copyfile(root/rel,tmp/rel)
    # With isolated mode the scripts directory must be added explicitly.
    run([sys.executable,'-I','-c',"import sys;sys.path.insert(0,'scripts');import layers;layers.run()"],
        check=True,cwd=tmp,capture_output=True)
    for f in ['layer-tests.csv','layer-points.csv','layer-field.csv','src/layers.json']:
        assert (root/f).read_bytes()==(tmp/f).read_bytes(),f
    png='evidence/layers/frame-g.png'
    assert np.array_equal(np.asarray(Image.open(root/png)),np.asarray(Image.open(tmp/png)))

data=json.loads((root/'src/layers.json').read_text())
readings=json.loads((root/'src/layer-readings.json').read_text())
assert not data['verifiedPaths']
assert data['dark']==[[204,1,118],[153,0,132]]
assert data['frame']['controls']==16
assert data['frame']['bolt'][0]<1.21 and data['frame']['bolt'][1]>69
assert all(data[k]['withheldMax']>29 and data[k]['p14Alt']<3 for k in ('AtoC','BtoC'))
assert transversal([[[2,1]],[[2,4]],[[2,5]]])['pad']==0
assert transversal([[[1,5]],[[3,5]],[[7,5]]])['pad']==0
assert transversal([[[0,0]],[[2,0]],[[0,2]]])['pad']==.5

# Independent sampling. Take evenly spaced angles, then convert the normal
# distance to equal horizontal and vertical padding in the image.
angles=np.linspace(0,np.pi,200001)
nx,ny=np.cos(angles),np.sin(angles)
scale=np.abs(nx)+np.abs(ny)
assert len(CASES)==12
for view in ('F','G'):
    d=data['views'][view]
    intervals=[]
    for region in readings[view]:
        p=np.stack([x*nx+y*ny for x,y in region])
        intervals.append((p.min(axis=0),p.max(axis=0)))
    for trial,indices in CASES.items():
        a=np.maximum.reduce([intervals[i][0] for i in indices])
        b=np.minimum.reduce([intervals[i][1] for i in indices])
        grid=max(0,np.min((a-b)/(2*scale)))
        t=d[trial]
        assert abs(t['pad']-grid)<.01,(view,trial,grid,t['pad'])
        x,y,z=t['line']
        assert abs(abs(x)+abs(y)-1)<1e-10
        for i in indices:
            pts=np.array(d['hulls'][i])
            delta=pts @ [x,y]-z
            assert delta.min()<=t['pad']+1e-9 and delta.max()>=-t['pad']-1e-9
def passing(key,threshold=0):
    return {k for k in CASES if max(d[k][key] for d in data['views'].values())<=threshold}
assert passing('pad')=={'round','span','tear'}
assert passing('inner')=={'round'}
assert passing('point')==set()
assert passing('box')==passing('pad',2)=={'centre','round','span','tear','swap352','swap412'}
print('Reproduced all layer outputs from image inputs. Verified 24 line tests against 200,001 angles each.')
