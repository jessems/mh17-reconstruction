"""Measure the actual clearances of the reconstructed opening axes, in metres."""
import csv, json, subprocess
from pathlib import Path
import numpy as np

out = Path('evidence/origin')
def read(path):
    return json.loads(Path(path).read_text())

# Use the viewer geometry, with its twelve subdivisions on each pane.
mesh = json.loads(subprocess.check_output(['node','--input-type=module','-e',"""
import fs from 'node:fs'
import {airframe} from './src/airframe-model.mjs'
const read=n=>JSON.parse(fs.readFileSync(n+'.json'))
const model=airframe(read('src/airframe'), read('evidence/airframe/fits'),12)
console.log(JSON.stringify(Object.fromEntries(Object.entries(model).map(([k,v])=>[k,v.map(f=>f.slice(0,3))]))))
"""]))
def dot(a,b):
    return np.sum(a*b,axis=-1)

def geometry(faces):
    a,b,c=np.asarray(faces).transpose(1,0,2)
    u,v=b-a,c-a
    N=np.cross(u,v)
    den=np.linalg.norm(N,axis=1)
    mask=den>1e-12
    return [x[mask] for x in (a,b,c,u,v)]+[N[mask]/den[mask,None]]

def measure(tris,p,q):
    """Closest mesh point to p. Also test the infinite unit line p+t*q."""
    a,b,c,u,v,n=tris
    # Möller–Trumbore in both directions, keeping the signed line parameter.
    h=np.cross(q,v)
    k=np.cross(p-a,u)
    det=dot(u,h)
    with np.errstate(divide='ignore',invalid='ignore'):
        x,y,t=dot(p-a,h)/det,dot(q,k)/det,dot(v,k)/det
    hits=(abs(det)>1e-12)&(x>=-1e-10)&(y>=-1e-10)&(x+y<=1+1e-10)
    valid=np.ones(len(a),bool)
    nearest=np.inf
    # For a nonintersecting line, project the triangles perpendicular to q.
    # The nearest projected point lies on an edge, including parallel cases.
    best=np.inf
    for start,end in [(a,b),(b,c),(c,a)]:
        e=end-start
        w=p-start
        valid &= dot(np.cross(e,w),n)>=0
        for is_line in (False,True):
            f=e-dot(e,q)[:,None]*q if is_line else e
            g=w-dot(w,q)[:,None]*q if is_line else w
            z=np.clip(dot(f,g)/np.maximum(dot(f,f),1e-25),0,1)
            residual=g-z[:,None]*f
            d=dot(residual,residual)
            j=np.argmin(d)
            if is_line:
                best=min(best,d[j])
            elif d[j]<nearest:
                nearest,point=d[j],start[j]+z[j]*e[j]
    heights=dot(p-a,n)
    if valid.any():
        j=np.argmin(np.where(valid,abs(heights),np.inf))
        if heights[j]**2<nearest:
            nearest,point=heights[j]**2,p-heights[j]*n[j]
    return np.sqrt(nearest),point,0 if hits.any() else np.sqrt(best),np.sort(t[hits])

def frame(row):
    # Reconstruct the rotated panel basis from the two non-collinear directions
    # saved for every fit. The panel frame is left handed.
    centre,foot,trial=row[1:4],row[4:7],row[7:10]
    normal=trial-foot
    along=(foot-centre)/np.linalg.norm(foot-centre)
    mat=np.column_stack([along,np.cross(normal,along),normal])
    assert np.allclose(mat.T@mat,np.eye(3),atol=1e-9)
    return mat

def save(name,fields,rows):
    with (out/name).open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)

shell=geometry(mesh['Fuselage'])
full=geometry([f for group in mesh.values() for f in group])
placement=list(csv.reader((out/'placement.csv').open()))[1:]
nominal=np.array(placement[0][1:],float)
centre=nominal[1:4]
ref=np.array(read(out/'panel-frame.json')['panelToAircraft'])
assert np.allclose(frame(nominal)[:,2],ref[:,2]/nominal[0])
axes=list(csv.reader((out/'extensions.csv').open()))[1:]
assert len(axes)==12 and len(placement)==26
# Check that the source points are exterior by a ray along the aircraft's
# lateral axis. Also compare to the measured field marks before planarization.
def exterior(p):
    _,_,_,t=measure(shell,p,np.array([0.,1.,0.]))
    assert len(t)==2
    return np.min(t)>0

rows=[]
for r in axes:
    p,d=np.array(r[5:8],float),np.array(r[8:],float)
    assert np.isclose(dot(d,d),1)
    gap,point,miss,hits=measure(shell,p,d)
    fg,_,fm,fh=measure(full,p,d)
    rows.append([*r[:2],gap,*point,miss,len(hits),fg,fm,len(fh),int(exterior(p))])
save('contact.csv','reading opening anchor_gap_m nearest_x nearest_y nearest_z axis_gap_m shell_hits anchor_to_all_m axis_to_all_m all_hits outside',rows)
# Use direct landmark observations from the panel placement as a second check.
raw=read('evidence/cockpit-state/model.json')['panel']
B=np.asarray(read(out/'panel-frame.json')['fieldToMounted'])
A=np.asarray(read('evidence/airframe/cockpit.json')['matrix'])
direct=[]
for key in ['P10','below','P11']:
    xyz=A@np.r_[B@np.r_[raw[key]['x'],1],1]
    direct.append([key,*xyz,measure(shell,xyz,np.array([0.,1.,0.]))[0]])
save('contact-landmarks.csv','landmark x y z shell_gap_m',direct)
print('direct',direct)
# Exact tests for the reference and all 25 omissions.
summary=[]
for title,*coords in placement:
    row=np.asarray(coords,float)
    R=frame(row)@frame(nominal).T
    anchor=row[1:4]
    gap,point,_,t=measure(shell,anchor,np.array([0.,1.,0.]))
    assert len(t)==2
    gaps,misses=[],[]
    for r in axes:
        p=anchor+R@(np.array(r[5:8],float)-centre)*row[0]/nominal[0]
        d=R@np.array(r[8:],float)
        g,_,m,_=measure(shell,p,d)
        gaps.append(g)
        misses.append(m)
    summary.append([title,gap if t.min()>0 else -gap,*point,min(gaps),max(gaps),min(misses),sum(v==0 for v in misses)])
save('contact-variants.csv','variant signed_centre_gap_m nearest_x nearest_y nearest_z min_anchor_gap_m max_anchor_gap_m min_axis_gap_m intersecting_axes',summary)
print('nominal',summary[0])
print('centre gap range',min(x[1] for x in summary[1:]),max(x[1] for x in summary[1:]))
print('any hits',[(r[0],r[-1]) for r in summary if r[-1]])
