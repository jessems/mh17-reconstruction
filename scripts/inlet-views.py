"""Check for a repeated photograph. No coordinates enter the path tests."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, map_coordinates
from scipy.optimize import least_squares


def load(path,digest):
    file=Path('evidence')/path
    assert sha256(file.read_bytes()).hexdigest()==digest
    im=Image.open(file).convert('RGB')
    r,g,b=np.array(im,float).transpose(2,0,1)
    # Exclude strongly red pixels plus a margin throughout both images.
    bad=binary_dilation((r>g+40)&(r>b+40),iterations=5)
    return np.array(im.convert('L'),float),bad


a,bad_a=load('031.jpg','7e1278ccb78a2f6580440c3d739bd67f75d8cbba7ae1bdbe81fe1fc8947dd959')
b,bad_b=load('layers/dsb-060-280.jpg','ec6e760b8645187410dcfe200998f5864ab8b22cbf8a05a2c41f3dde7cc6ee91')
assert a.shape==(837,1006) and b.shape==(512,378)
y,x=np.mgrid[6:505:3,6:371:3]
initial=[837/512,73,0]
def sample(im,t,order=1):
    s,u,v=t
    return map_coordinates(im,[s*y+v,s*x+u],order=order)

keep=~(bad_b[y,x]|sample(bad_a,initial,0))
fit=((y>326)|(y<60))&keep
def standardize(v):
    return (v-v.mean())/v.std()
def residual(t):
    return standardize(sample(a,t)[fit])-standardize(b[y,x][fit])
res=least_squares(residual,initial,loss='soft_l1',f_scale=.4)
assert res.success and not sample(bad_a,res.x,0)[fit].any()
keep&=~sample(bad_a,res.x,0)
test=keep&~fit
out={'scale':res.x[0],'x':res.x[1],'y':res.x[2]}
for name,m in [('fit',fit),('withheld',test),('tear',test&(x>100)&(x<208)&(y>122)&(y<215)),
               ('background',test&(x>319)&(y>80)&(y<240))]:
    out[name]=dict(n=int(m.sum()),correlation=np.corrcoef(sample(a,res.x)[m],b[y,x][m])[0,1])
assert min(out[k]['correlation'] for k in ['withheld','tear','background'])>.93
print(out)
Path('inlet-comparison.json').write_text(json.dumps(out,indent=2)+'\n')
