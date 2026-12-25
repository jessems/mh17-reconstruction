"""Re-estimate three poses on four-view tracks outside the study, with varying common lenses."""
import json
import numpy as np
from pathlib import Path
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
import p11 as geo
from p11 import rear as cam,norm

def tracks(src):
    ids,seen,points,rows = [],set(),[],[]
    panel = json.loads(Path('evidence/aircraft/panel-points.json').read_text())
    for row,item in enumerate(panel,1):
        obs = {n:np.array([x,y])/2 for n,x,y,*_ in item[-1] if n in src['fit']}
        if len(obs)!=4: continue
        # Discard every track that enters any crop used in the local study.
        if any(np.all(q*cam.scale-.5>=src['boxes'][n][:2]) and
               np.all(q*cam.scale-.5<src['boxes'][n][2:]) for n,q in obs.items()):continue
        keys = {(n,*q) for n,q in obs.items()}
        if seen.intersection(keys):continue
        seen.update(keys)
        # Image-search samples all have feature ID zero. Only the row is unique.
        rows.append(row)
        ids.append(item[0])
        points.append([obs[n] for n in src['fit']])
    return ids,rows,np.array(points)

def rays(uv,f,k):
    u = (uv-cam.principal)/f
    q = u
    for _ in range(10):q = u/(1+k*(q*q).sum(-1,keepdims=True))
    return q

def stereo(mats,uv,xy,f,k):
    # Variable projection. Re-triangulate every track at each trial pose.
    r,t = mats[:,:,:3],mats[:,:,3]
    a = r[:,:2]-xy[...,None]*r[:,2:3]
    b = xy*t[:,2,None]-t[:,:2]
    aa = a.reshape(len(uv),-1,3)
    at = aa.transpose(0,2,1)
    x = np.linalg.solve(at@aa,at@b.reshape(len(uv),-1,1))
    for i in range(4):
        v = r@x[:,None,:,:]+t[None,:,:,None]
        z = v[:,:,2,:]
        q = v[:,:,:2,0]/z
        scale = 1+k*(q*q).sum(-1,keepdims=True)
        residual = q*scale-(uv-cam.principal)/f
        if i==3:
            return x[:,:,0],f*cam.scale*residual
        jac = ((np.eye(2)*scale[...,None]+2*k*q[...,None]*q[:,:,None,:]) @
               (r[:,:2]-q[...,None]*r[:,2:3]))/z[...,None]
        j = jac.reshape(len(uv),-1,3)
        jt = j.transpose(0,2,1)
        x -= np.linalg.solve(jt@j,jt@residual.reshape(len(uv),-1,1))

def run(src):
    ids,rows,uv = tracks(src)
    views = src['fit']
    # Use axes and origin of J007. Hold the last camera's translation z constant to fix scale.
    mats = np.array([cam.views[n] for n in views])
    rot = mats[:,:,:3]@mats[0,:,:3].T
    trans = mats[:,:,:3]@geo.eye(views[0])+mats[:,:,3]
    last = trans[-1,2]
    initial = np.c_[Rotation.from_matrix(rot[1:]).as_rotvec(),trans[1:]].ravel()[:-1]
    def poses(v):
        q = np.r_[v,last].reshape(3,6)
        out = np.zeros((4,3,4))
        out[0,:,:3] = np.eye(3)
        out[1:,:,:3] = Rotation.from_rotvec(q[:,:3]).as_matrix()
        out[1:,:,3] = q[:,3:]
        return out
    marknames = list(src['label'])
    readings = (np.array([[src['front'][name][n] for n in views] for name in marknames])+.5)/cam.scale
    row = np.array([[geo.frame(n,q) for n,q in zip(views,geo.damage['controls']['r'+str(i)])] for i in range(1,5)])
    assert len(ids)>30
    tests = []
    for factor,k in [(1,cam.radial),(.95,cam.radial),(1.05,cam.radial),(.9,cam.radial),(1.1,cam.radial),(1,0)]:
        f = factor*cam.focal
        xy = rays(uv,f,k)
        def objective(v):
            return stereo(poses(v),uv,xy,f,k)[1].ravel()
        opt = least_squares(objective,initial,x_scale='jac',max_nfev=80)
        assert opt.success
        m = poses(opt.x)
        xyz,err = stereo(m,readings,rays(readings,f,k),f,k)
        marks = dict(zip(marknames,xyz))
        anchors,_ = stereo(m[:3],row,rays(row,f,k),f,k)
        pitch = np.median(norm(np.diff(anchors,axis=0)))
        q = np.array([marks[j] for j in 'GDES'])
        axis = np.linalg.svd(q-q.mean(0),full_matrices=False)[2][-1]
        axis *= np.sign(-axis@q.mean(0))
        depths = {}
        for name,tri in src['tests'].items():
            a,b,c = [marks[j] for j in tri[0].split()]
            n = np.cross(b-a,c-a)
            depths[name] = (marks[name]-a)@n/(n@axis)/pitch
        e = norm(opt.fun.reshape(-1,2))
        tests.append(dict(factor=factor,k=k,poses=m,iterations=opt.nfev,median=np.median(e),
                          rms=np.sqrt(np.mean(e**2)),residuals=dict(zip(marknames,norm(err).max(1))),
                          depths=depths,pitch=pitch,xyz=marks,axis=axis))
    return ids,rows,tests

