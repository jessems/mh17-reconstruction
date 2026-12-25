"""Nose-ring geometry from intact photographs and the separate field mesh.
Run from the project root. All measurements are in metres or native crop pixels.
"""
import csv
import json
from pathlib import Path
import cv2 as cv
import numpy as np
from numpy.linalg import norm
from scipy.optimize import least_squares
from scipy.spatial import Delaunay
from scipy.spatial.transform import Rotation

cv.setNumThreads(1)
out = Path('evidence/nose-curve')
out.mkdir(exist_ok=True)


def load(name):
    return json.loads(Path(name+'.json').read_text())


def rows(name):
    with open('evidence/'+name+'.csv') as f:
        return list(csv.DictReader(f))


def save(name, records):
    with (out/(name+'.csv')).open('w', newline='') as f:
        writer = csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
        writer.writeheader()
        for r in records:
            writer.writerow({k:round(float(v),7) if isinstance(v,(float,np.floating)) else v for k,v in r.items()})


def unit(v):
    return v / norm(v)


def angle(a,b):
    return np.degrees(np.arccos(np.clip(abs(unit(a)@unit(b)),0,1)))


def rotation(a,b):
    cross = np.cross(a,b)
    return Rotation.from_rotvec(unit(cross)*np.arctan2(norm(cross),a@b)).as_matrix()


def project(m,xyz):
    q = np.asarray(xyz) @ m[:,:3].T + m[:,3]
    return q[...,:2]/q[...,2,None]


def rays(m,uv):
    inv = np.linalg.inv(m[:,:3])
    return -inv@m[:,3], np.c_[uv,np.ones(len(uv))]@inv.T


# Work in aircraft coordinates on the left. In HKG the right side is nearer
# the camera. Reflection is an explicit assumption checked on the far side.
cfg = load('src/nose-curve')
roof = load('src/roof-curvature')
frames = load('src/airframe-cockpit')
photos = load('evidence/airframe/sources')
cams = load('evidence/airframe/fits')
windows = np.array(load('evidence/airframe/cockpit')['referenceXYZ'])
corners = np.vstack([windows,windows[4:]*[1,-1,1]])
flip = np.diag([1,-1,1,1])
hk = roof['HKG']
labels = ['white-red','red-blue','blue-grey']
guides = cfg['guides']
images = {k:cv.imread('evidence/'+('airframe/' if k in frames else 'roof-curvature/')+
                     k.split()[0]+'-nose.png') for k in guides}


def hong_kong(focal,omit=-1):
    K = np.diag([float(focal),focal,1])
    K[:2,2] = np.array(hk['size'])/2-hk['box'][:2]
    keep = np.arange(len(corners))//4 != omit
    a,b = corners[keep], np.array(hk['corners'],float)[keep]
    ok,r,t = cv.solvePnP(a,b,K,None,flags=cv.SOLVEPNP_SQPNP)
    assert ok
    r,t = cv.solvePnPRefineLM(a,b,K,None,r,t)
    return K@np.c_[cv.Rodrigues(r)[0],t]


def side(k):
    box = (frames[k] if k in frames else roof[k])['box']
    m = np.array(cams[k]['matrix'])
    scale = np.array(photos[k]['size'])/photos[k]['workingSize']
    off = (np.array(cams[k]['offset'])+.5)*scale-.5-box[:2]
    m[:2] = m[:2]*scale[:,None]+off[:,None]*m[2]
    return m@flip if k in ('Z03','Z97') else m


def trace(k):
    b,g,r = cv.split(cv.GaussianBlur(images[k].astype(float),(0,0),1.2))
    result = []
    for (x,y,s,l,h),channel in zip(guides[k],[r-g,b-r,g]):
        grad = np.diff(channel,axis=0)
        readings = []
        for u in range(l,h+1):
            z = round(y+(u-x)*s)
            j = np.argmax(grad[z-8:z+8,u])+z-8
            assert z-8<j<z+7
            a,b0,c = grad[j-1:j+2,u]
            readings.append([u,j+.5+.5*(a-c)/(a+c-2*b0),b0])
        result.append(np.array(readings))
    return result


traces = {k:trace(k) for k in guides}
save('traces',[dict(view=k,boundary=labels[i],x=u,y=v,gradient=g)
               for k in guides for i,line in enumerate(traces[k]) for u,v,g in line])


def image_line(k,i,x,width):
    u,v,_ = traces[k][i].T
    use = abs(u-x) <= width
    slope,y = np.polyfit(u[use]-x,v[use],1)
    return np.array([x,y]),np.array([1.,slope])


def ruled(anchor,d,s,t):
    # The three seam contacts define a local quadratic. A ruled strip
    # extends aft along the directions measured on either side of the red.
    a,b,c = anchor
    return a+s*(b-a)+.5*s*(s-1)*(a-2*b+c)+t*unit((1-s)*d[0]+s*d[1])


def build(focal=6000,omit=-1,width=1.,change=None,far=False,straight=False,align=False):
    cam = hong_kong(focal,omit)
    m = [side('N13'),cam@flip]
    anchors,directions,picks = [],[],[]
    for i in range(3):
        samples = []
        for j,k in enumerate(['N13','HKG near']):
            x = guides[k][i][0]
            if change is not None and (j,i)==change[:2]:
                x += change[2]
            samples.append(image_line(k,i,x,width*[36,50][j]))
        uv = np.array([q[0] for q in samples])
        picks.append(uv.copy())
        if align:
            uv[1,1] += 10
        pt = least_squares(lambda x: (np.array([project(a,x) for a in m])-uv).ravel(),
                           [.92,-1,0]).x
        # An image line back-projects to a plane through the camera.
        # Intersect the two planes for direction, keeping position separate.
        planes = []
        for j,(p,d) in enumerate(samples):
            matrix = m[j]
            if j==1 and far:
                p,d = image_line('HKG far',i,guides['HKG far'][i][0],100)
                matrix = cam
            _,r = rays(matrix,np.array([p,p+d]))
            planes.append(unit(np.cross(*r)))
        direction = unit(np.cross(*planes))
        directions.append(direction*np.sign(direction[0]))
        anchors.append(pt)
    A,D = np.array(anchors),np.array(directions)
    if straight:
        A[2] = 2*A[1]-A[0]
    return A,D,np.array(picks)


A,D,picks = build()
near_camera = hong_kong(6000)
matrices = {k:side(k) for k in ('N13','Z03','Z97','Z98')}
matrices.update({'HKG near':near_camera@flip,'HKG far':near_camera})
checks = []
for k in guides:
    for i,(x,d) in enumerate(zip(A,D)):
        a,b = project(matrices[k],[x,x+.3*d])
        u,v,g = traces[k][i].T
        slope = (b[1]-a[1])/(b[0]-a[0])
        residual = v-a[1]-slope*(u-a[0])
        observed = np.polyfit(u,v,1)[0]
        checks.append(dict(view=k,boundary=labels[i],use='fit' if k in ('N13','HKG near') else 'check',
                           n=len(u),predicted_x=a[0],predicted_y=a[1],predicted_slope=slope,
                           measured_slope=observed,signed_px=residual.mean(),mae_px=abs(residual).mean(),
                           centred_mae_px=abs(residual-residual.mean()).mean(),
                           angle_deg=angle(np.array([1.,slope]),np.array([1.,observed]))))
save('checks',checks)
save('seam',[dict(boundary=labels[i],aft=x[0],right=x[1],up=x[2],
                  daft=d[0],dright=d[1],dup=d[2],x13=picks[i,0,0],y13=picks[i,0,1],
                  xhk=picks[i,1,0],yhk=picks[i,1,1],far_direction_gap_deg=angle(d,build(far=True)[1][i]))
             for i,(x,d) in enumerate(zip(A,D))])


# The folded field sheet has a different shape. Measure distances between
# its matched centres before trying to place the mark on the intact surface.
spec = load('src/red-strip')
red = load('evidence/red-strip/model')
field = load('evidence/red-strip/field')
world = np.array(field['centres'])
m87 = np.array(field['camera87'])
pairs = np.array(spec['pairs'])
rings = np.array(spec['regions']['ring'])-1
fold = np.array(spec['regions']['fold'])-1
n0,x0,axis0 = (np.array(red[k]) for k in ('n','x','axis'))
edge = np.array(cfg['field']['edge'])


def ring_plane(indices,uv):
    q = world[indices]
    n = np.linalg.svd(q-q.mean(0))[2][-1]
    n *= -np.sign(n[1])
    origin,ray = rays(m87,uv)
    return origin+ray*((q.mean(0)-origin)@n/(ray@n))[:,None],n


def unfold(power=.5,omit=-1,keep_tear=False,span=300,edge_shift=0):
    excluded = set(cfg['field']['exclude']) | {omit}
    if keep_tear:
        excluded.remove(28)
    ids = np.array([i for i in range(29) if i+1 not in excluded])
    line = edge.astype(float).copy()
    line[1:-1,1] += np.linspace(-1,1,5)*edge_shift
    rim,n = ring_plane(rings[rings!=omit-1],line)
    uv = np.vstack([pairs[ids,:2],line[1:-1]])
    xyz = np.vstack([world[ids],rim[1:-1]])
    faces = []
    for t in Delaunay(uv).simplices:
        tri = uv[t]
        length = max(norm(tri-np.roll(tri,1,axis=0),axis=1))
        if length<span and abs(np.linalg.det(np.c_[tri,np.ones(3)]))>.06*length**2:
            faces.append(t)
    faces = np.array(faces)
    links = np.unique(np.sort(np.vstack([np.c_[f,np.roll(f,1)] for f in faces]),axis=1),axis=0)
    i,j = links.T
    assert len(np.unique(links))==len(xyz)
    dist = norm(xyz[i]-xyz[j],axis=1)
    up = unit(rim[1]-rim[-2])
    aft = np.cross(up,n)
    start = (xyz-rim[1])@np.array([up,aft]).T

    def error(z):
        y = z.reshape(-1,2)
        return np.r_[(norm(y[i]-y[j],axis=1)-dist)/dist**power,y[-5],y[-1,1]]

    fit = least_squares(error,start.ravel(),max_nfev=150)
    assert fit.success
    y = fit.x.reshape(-1,2)
    assert np.all(np.linalg.det(np.c_[y,np.ones(len(y))][faces])>0)
    stretch = norm(y[i]-y[j],axis=1)/dist-1
    # Estimate local rotation from neighbours alone. Fit a proper 2D
    # similarity so skew in one small triangle cannot define the bearing.
    keep = np.flatnonzero(np.isin(ids,fold))
    local = np.array([axis0,np.cross(axis0,n0)]).T
    u = (xyz[keep]-x0)@local
    v = y[keep]
    l,s,r = np.linalg.svd((u-u.mean(0)).T@(v-v.mean(0)))
    turn = l@r
    assert np.linalg.det(turn)>0
    scale = s.sum()/np.sum((u-u.mean(0))**2)
    pos = v.mean(0)-scale*u.mean(0)@turn
    origin = (rim[0]-rim[1])@up
    flat = y-[origin,0]
    support = [dict(a=int(a),b=int(b),measured_mm=d*1000,stretch_pct=s0*100)
               for a,b,d,s0 in zip(i,j,dist,stretch)]
    return dict(pos=pos-[origin,0],turn=local@turn,scale=scale,width=norm(rim[0]-rim[-1]),
                rms=1000*np.sqrt(np.mean(norm(scale*u@turn+pos-v,axis=1)**2)),
                mesh=xyz,flat=flat,uv=uv,faces=faces,rim=rim,n=n,up=up,links=support,
                p90=np.percentile(abs(stretch)*100,90),maximum=max(abs(stretch))*100,
                index=[f'R{i+1:02d}' for i in ids]+[f'E{i+1}' for i in range(5)])


material = unfold()
save('unfolded',[dict(vertex=i,id=label,u=u,v=v,aft=x,right=y,up=z,along_mm=a*1000,across_mm=b*1000)
                 for i,(label,(u,v),(x,y,z),(a,b)) in enumerate(zip(material['index'],material['uv'],
                    material['mesh'],material['flat']))])

# Use distance down the seam, then distance along a geodesic leaving
# the seam at right angles. The tangent to that path and its perpendicular
# give the transported material directions. This assumes no added twist.
class Strip:
    def __init__(self,a,d):
        self.a,self.d = a,d
        self.v = a[1]-a[0]
        self.bend = a[0]-2*a[1]+a[2]
        self.diff = d[1]-d[0]
        self.span = self.arc(1.)

    def arc(self,s):
        nodes = .5+s*0+np.array([-.5,.5])/np.sqrt(3.)
        return s*norm(self.v+(s*nodes[:,None]-.5)*self.bend,axis=1).mean()

    def frame(self,s,t):
        # First and second partial derivatives of the ruled surface.
        u = self.d[0]+s*self.diff
        r = norm(u)
        d = u/r
        v = (self.diff-d*(d@self.diff))/r
        w = -2*v*(d@self.diff)/r-d*(v@v)
        j = np.c_[self.v+(s-.5)*self.bend+t*v,d]
        return j, self.bend+t*w, v

    def derivative(self,q):
        s,t,a,b = q
        j,k,v = self.frame(s,t)
        # A geodesic has zero tangential acceleration.
        accel = -np.linalg.solve(j.T@j,j.T@(k*a*a+2*v*a*b))
        return np.array([a,b,*accel])

    def place(self,pos,steps=6):
        along,across = pos
        s = -along/self.span
        for _ in range(4):
            s -= (self.arc(s)+along)/norm(self.v+(s-.5)*self.bend)
        j = self.frame(s,0.)[0]
        n = unit(np.cross(j[:,0],j[:,1]))
        aft = np.cross(-unit(j[:,0]),n)
        q = np.array([s,0.,*np.linalg.lstsq(j,aft,rcond=None)[0]])
        h = across/steps
        for _ in range(steps):
            a = self.derivative(q)
            b = self.derivative(q+h*a/2)
            c = self.derivative(q+h*b/2)
            d = self.derivative(q+h*c)
            q += h/6*(a+2*b+2*c+d)
        s,t = q[:2]
        j = self.frame(s,t)[0]
        n = unit(np.cross(j[:,0],j[:,1]))
        tangent = j@q[2:]
        assert abs(norm(tangent)-1)<1e-5
        aft = unit(tangent)
        up = np.cross(n,aft)
        return ruled(self.a,self.d,s,t),n,np.stack([up,aft]),s,t


def coords(r):
    return np.array([float(r[k]) for k in ('aft','right','up')])


points = {'first':coords(next(r for r in rows('small-marks/models') if r['data']=='direction' and r['model']=='point')),
          'refit':coords(next(r for r in rows('steep-view/refits') if r['readings']=='All six' and r['limit']=='35'))}
parallel = np.array([np.cos(3.04)*np.cos(.37),np.sin(3.04)*np.cos(.37),np.sin(.37)])
intact = Strip(A,D)
models,tests = {},[]
x1,n1,frame1,s1,t1 = intact.place(material['pos'])
fine = intact.place(material['pos'],steps=24)
assert norm(fine[0]-x1)<1e-7 and norm(fine[2]-frame1)<1e-6


def record(name,x,n,axis,store=False):
    axis = unit(axis)
    assert abs(axis@n)<1e-8
    model = dict(x=x,n=n,axis=axis)
    for key in ['first','refit','parallel']:
        ray = unit(points[key]-x) if key!='parallel' else parallel
        predicted = unit(ray-n*(n@ray))
        model[key] = predicted
        tests.append(dict(trial=name,model=key,miss_deg=angle(axis,predicted),elevation_deg=np.degrees(np.arcsin(n@ray)),
                          tilt_deg=angle(n,n0),aft=x[0],right=x[1],up=x[2],
                          nx=n[0],ny=n[1],nz=n[2],ax=axis[0],ay=axis[1],az=axis[2]))
    if store:
        models[name] = model


# A second reconstruction fits the field lengths directly on the intact
# surface. The geodesic construction supplies a starting point only.
def refold(surface,flat,scale=1.,power=.5,omit=None,seed=None):
    anchors = (np.array([surface.place(p*scale,steps=3)[3:] for p in flat['flat']])
               if seed is None else seed.copy())
    anchors[-5:,1] = 0
    count = len(anchors)-5
    i,j = np.array([[v['a'],v['b']] for v in flat['links']]).T
    length = np.array([v['measured_mm']*.001*scale for v in flat['links']])
    use = np.arange(len(length)) != omit if omit is not None else slice(None)
    a,d = surface.a,surface.d

    def sample(values):
        st = np.vstack([values.reshape(-1,2),anchors[-5:]])
        s,t = st.T[:, :, None]
        q = (1-s)*d[0]+s*d[1]
        e = q/norm(q,axis=1,keepdims=True)
        xyz = a[0]+s*surface.v+.5*s*(s-1)*surface.bend+t*e
        return st,xyz

    def residual(values):
        xyz = sample(values)[1]
        return ((norm(xyz[i]-xyz[j],axis=1)-length)/length**power)[use]

    def jacobian(values):
        st,xyz = sample(values)
        delta = xyz[i]-xyz[j]
        vec = delta/(norm(delta,axis=1)*length**power)[:,None]
        deriv = np.array([surface.frame(*p)[0] for p in st])
        mat = np.zeros((len(i),len(xyz),2))
        mat[np.arange(len(i)),i] = np.einsum('ij,ijk->ik',vec,deriv[i])
        mat[np.arange(len(i)),j] = -np.einsum('ij,ijk->ik',vec,deriv[j])
        return mat[:,:count].reshape(len(i),-1)[use]

    sol = least_squares(residual,anchors[:count].ravel(),jac=jacobian,x_scale='jac')
    assert sol.success
    st,xyz = sample(sol.x)
    valid = np.all(np.linalg.det(np.c_[st,np.ones(len(st))][flat['faces']])<0)
    if omit is not None:
        # Keep failed flips and rank loss visible. The field positions and
        # initial chart still use the original data, so this is internal.
        return (100*(norm(xyz[i[omit]]-xyz[j[omit]])/length[omit]-1),
                int(valid),int(np.linalg.matrix_rank(sol.jac)==2*count))
    assert valid
    keep = np.array([flat['index'].index(f'R{i+1:02d}') for i in fold if f'R{i+1:02d}' in flat['index']])
    # Map the neighbours from the original tangent plane to the restored
    # one with one rotation, one scale and translation. No R03 constraint.
    src = np.array([axis0,np.cross(axis0,n0)])
    u = (flat['mesh'][keep]-x0)@src.T
    pos = st[keep].mean(0)
    for _ in range(4):
        J = surface.frame(*pos)[0]
        n = unit(np.cross(*J.T))
        up = -unit(J[:,0])
        dst = np.stack([up,np.cross(up,n)])
        v = (xyz[keep]-ruled(a,d,*pos))@dst.T
        l,b,r = np.linalg.svd((u-u.mean(0)).T@(v-v.mean(0)))
        R = l@r
        assert np.linalg.det(R)>0
        k = b.sum()/np.sum((u-u.mean(0))**2)
        shift = v.mean(0)-k*u.mean(0)@R
        pos += np.linalg.solve(dst@J,shift)
    assert norm(shift)<1e-7
    local = k*u@R+shift-v
    pct = 100*(norm(xyz[i]-xyz[j],axis=1)/length-1)
    return dict(x=ruled(a,d,*pos),pos=pos,n=n,map=src.T@R@dst,mesh=xyz,st=st,pct=pct,scale=k,
                rms=1000*np.sqrt(np.mean(norm(local,axis=1)**2)))


restored = refold(intact,material)
def test(name,surface=intact,flat=material,scale=1.,axis=axis0,store=False):
    fit = restored if surface is intact and flat is material and scale==1. else refold(surface,flat,scale)
    record(name,fit['x'],fit['n'],axis@fit['map'],store)


record('field',x0,n0,axis0,True)
test('fitted',store=True)
record('tilt',restored['x'],restored['n'],rotation(n0,restored['n'])@axis0,True)
record('geodesic',x1,n1,axis0@material['turn']@frame1)
for power in (0,1):
    alt = refold(intact,material,power=power)
    record('surface weight '+str(power),alt['x'],alt['n'],axis0@alt['map'])
test('band scale',scale=intact.span/material['width'])
test('short chord',surface=Strip(*build(straight=True)[:2]))
test('far paint',surface=Strip(*build(far=True)[:2]))
test('vertical shift',surface=Strip(*build(align=True)[:2]))
for width in [.55,.75,1.3]:
    test('trace '+str(width),surface=Strip(*build(width=width)[:2]))
for focal in [1000,1500,3000,12000]:
    test('focal '+str(focal),surface=Strip(*build(focal=focal)[:2]))
for i in range(5):
    test('omit window '+str(i+1),surface=Strip(*build(omit=i)[:2]))
for j,k in enumerate(['N13','HKG']):
    for i in range(3):
        for shift in [-1,1]:
            test(f'{k} {labels[i]} {shift:+d}px',surface=Strip(*build(change=(j,i,shift))[:2]))
for power in [0,1]:
    test('weight '+str(power),flat=unfold(power=power))
for shift in [-8,8]:
    test('rim skew '+str(shift),flat=unfold(edge_shift=shift))
test('include tear',flat=unfold(keep_tear=True))
for i in [*fold,*rings]:
    test('omit field R%02d'%(i+1),flat=unfold(omit=i+1))
for cut,views in red['outlines'].items():
    axes = [np.array(v['axis']) for v in views.values()]
    test('colour '+cut,axis=unit(axes[0]+np.sign(axes[0]@axes[1])*axes[1]))
    if cut=='35':
        for k,a in zip(views,axes):
            test(k,axis=a)
# A wider range of surface slopes from the two field end patches is
# insufficient to fix a new in-plane bearing. Keep both endpoint readings.
bridged = rotation(n0,material['n'])@axis0
basis = np.stack([material['up'],np.cross(material['up'],material['n'])])
record('two planes',x1,n1,bridged@basis.T@frame1)

# A physical check independent of angle agreement. Compare distances before
# and after wrapping, then test the local angle at each paint intersection.
placed = np.array([intact.place(uv)[0] for uv in material['flat']])
links = material['links']
stretch = []
for r,err in zip(links,restored['pct']):
    a,b = r['a'],r['b']
    length = 1000*norm(placed[a]-placed[b])
    r.update(wrapped_mm=length,wrapped_pct=100*(length/r['measured_mm']-1),fitted_pct=err)
    stretch.append(abs(r['wrapped_pct']))
start = np.array([intact.place(p,steps=3)[3:] for p in material['flat']])
for idx,r in enumerate(links):
    if min(r['a'],r['b']) >= len(start)-5:
        r.update(omitted_pct='',no_flips='',full_rank='')
        continue
    gap,valid,rank = refold(intact,material,omit=idx,seed=start)
    r.update(omitted_pct=gap,no_flips=valid,full_rank=rank)
save('lengths',links)
corners_test = []
for i,(label,region) in enumerate([('upper','ring'),('lower','end')]):
    ix = np.array(spec['regions'][region])-1
    pts,normal = ring_plane(ix,np.array([*cfg['field'][label],edge[1],edge[-2]]))
    aft = unit(pts[1]-pts[0])
    along = unit(pts[2]-pts[3])
    before = -unit(intact.frame(i,0.)[0][:,0])
    corners_test.append(dict(boundary=labels[i],field_deg=np.degrees(np.arccos(aft@along)),
                             intact_deg=np.degrees(np.arccos(before@D[i]))))
save('corners',corners_test)
for check in corners_test:
    delta = np.radians(check['intact_deg']-check['field_deg'])
    # Positive bearing runs from the upward seam towards the aft direction.
    turn = Rotation.from_rotvec(-restored['n']*delta)
    record('align '+check['boundary'],restored['x'],restored['n'],turn.apply(models['fitted']['axis']))
save('trials',tests)
local = axis0@material['turn']
if local[0]<0: local = -local
summary = dict(field_span=material['width'],intact_span=intact.span,
               down=-material['pos'][0],across=material['pos'][1],
               bearing=np.degrees(np.arctan2(local[1],local[0])),
               tilt=angle(n0,restored['n']),twist=angle(models['tilt']['axis'],models['fitted']['axis']),
               restored_fit_mm=restored['rms'],restored_scale=restored['scale'],
               fit90=np.percentile(abs(restored['pct']),90),fit_max=max(abs(restored['pct'])),
               field_fit_mm=material['rms'],field_scale=material['scale'],
               links=len(links),unfold90=material['p90'],unfold_max=material['maximum'],
               wrap90=np.percentile(stretch,90),wrap_max=max(stretch),
               mark_s=restored['pos'][0],mark_t=restored['pos'][1])
save('summary',[summary])
print(summary)
for key in ['field','fitted','tilt','band scale','far paint','two planes','geodesic']:
    print(key,[round(r['miss_deg'],2) for r in tests if r['trial']==key])

# Curvature here describes the changing directions of the fitted surface.
# Only three seam contacts constrain the bend. Include a straight control.
profiles = []
for name,shape in [('main',intact),('far paint',Strip(*build(far=True)[:2])),
                   ('short chord',Strip(*build(straight=True)[:2]))]:
    for s in np.linspace(0,1,11):
        j,k,_ = shape.frame(s,0.)
        n = unit(np.cross(*j.T))
        profiles.append(dict(trial=name,red_fraction=s,arc_mm=shape.arc(s)*1000,
                             nx=n[0],ny=n[1],nz=n[2],
                             curve_per_m=norm(np.cross(j[:,0],k))/norm(j[:,0])**3,
                             from_top_deg=angle(n,np.cross(*shape.frame(0.,0.)[0].T))))
save('curvature',profiles)

# Put the field texture on the same matched triangles on both sides of
# the comparison. The detail viewer applies an actual rigid rotation to
# the two local tangent vectors and the texture, with no new image pixels.
uv = material['uv']
lo = uv.min(0).astype(int)-3
hi = uv.max(0).astype(int)+4
crop = cv.imread('evidence/red-strip/N087.png')
tex = crop[lo[1]:hi[1],lo[0]:hi[0]]
assert cv.imwrite(str(out/'patch.webp'),tex,[cv.IMWRITE_WEBP_QUALITY,92])
def frame(n,d):
    return np.stack([d,np.cross(n,d),n])
base = frame(n0,axis0)
for key,m in models.items():
    m['turn'] = frame(m['n'],m['axis']).T@base
    assert norm(m['turn']@n0-m['n'])<1e-7
for key,points3 in [('field',material['mesh']),('fitted',restored['mesh'])]:
    models[key]['vertices'] = np.c_[points3,uv]
    models[key]['centre'] = points3.mean(0)
mesh = dict(models=models,faces=material['faces'],crop=np.r_[lo,hi-lo],
            edge=material['rim'][1:-1],
            surface=[[ruled(A,D,s,t) for t in np.linspace(0,.195,9)] for s in np.linspace(0,.65,13)])
(out/'model.json').write_text(json.dumps(mesh,default=lambda a:a.tolist(),allow_nan=False,separators=(',',':'))+'\n')
save('fitted',[dict(id=i,s=s,t=t,aft=x,right=y,up=z)
               for i,(s,t),(x,y,z) in zip(material['index'],restored['st'],restored['mesh'])])


# Audit plates. Archive the raw image columns and draw in native crop
# coordinates. White dots mark the hand-read horizontal seam positions.
ink,gold,blue,white = (33,28,23),(66,181,255),(255,215,103),(255,255,255)
def panel(k,box,w,title,observed=False):
    u,v,right,bottom = box
    ratio = w/(right-u)
    h = int(round((bottom-v)*ratio))
    tile = cv.resize(images[k][v:bottom,u:right],(w,h),interpolation=cv.INTER_CUBIC)
    def screen(xy):
        return np.int32(np.rint((np.array(xy)-[u,v]+.5)*[ratio,h/(bottom-v)]-.5))
    def line(a,b,col):
        for color,width in [(ink,4),(col,2)]:
            cv.line(tile,screen(a),screen(b),color,width,cv.LINE_AA)
    for i in range(3):
        points = traces[k][i]
        m = matrices[k]
        a,b = project(m,[A[i],A[i]+.34*D[i]])
        span = points[[0,-1],0]
        y = a[1]+(span-a[0])*(b[1]-a[1])/(b[0]-a[0])
        if not observed:
            line(*np.c_[span,y],blue)
        for pos in points[::max(1,len(points)//12),:2]:
            cv.circle(tile,screen(pos),4,ink,-1,cv.LINE_AA)
            cv.circle(tile,screen(pos),3,gold,-1,cv.LINE_AA)
        if observed:
            q = picks[i,0 if k=='N13' else 1]
            for color,width in [(ink,5),(white,2)]:
                cv.circle(tile,screen(q),7,color,width,cv.LINE_AA)
    tile = cv.copyMakeBorder(tile,38,0,0,0,cv.BORDER_CONSTANT,value=ink)
    cv.putText(tile,title,(12,26),cv.FONT_HERSHEY_SIMPLEX,.58,white,1,cv.LINE_AA)
    return tile


cv.imwrite(str(out/'contacts.png'),np.hstack([
    panel('N13',[36,132,176,252],560,'N13     /     Left side',True),
    panel('HKG near',[212,395,394,551],560,'HKG     /     Right side, seen from above',True)]))
cv.imwrite(str(out/'checks.png'),np.vstack([
    np.hstack([panel('Z97',[271,196,471,356],520,'Z97     /     1997'),
               panel('Z03',[170,140,320,260],520,'Z03     /     2003')]),
    np.hstack([panel('Z98',[66,212,266,372],520,'Z98     /     1998'),
               panel('HKG far',[357,412,547,564],520,'HKG     /     Left side, same photograph')])]))

# Show where the measurements stop. Gold marks the five rim samples.
# The ends of the paint boundaries lie beyond them.
plate = crop.copy()
uv = np.int32(np.rint(material["uv"]))
overlay = plate.copy()
for r in links:
    cv.line(overlay,tuple(uv[r['a']]),tuple(uv[r['b']]),blue,2,cv.LINE_AA)
cv.addWeighted(plate,.47,overlay,.53,0,plate)
for name in ['upper','lower']:
    u,v = cfg['field'][name]
    for color,width in [(ink,6),(white,3)]:
        cv.line(plate,tuple(u),tuple(v),color,width,cv.LINE_AA)
for i,p in enumerate(edge):
    for color,width in [(ink,6),(white if i in (0,6) else gold,3)]:
        cv.circle(plate,tuple(p),12,color,width,cv.LINE_AA)
for color,width in [(ink,7),(gold,3)]:
    cv.circle(plate,tuple(pairs[2,:2]),22,color,width,cv.LINE_AA)
cv.putText(plate,'R03',(598,260),cv.FONT_HERSHEY_SIMPLEX,.82,ink,5,cv.LINE_AA)
cv.putText(plate,'R03',(598,260),cv.FONT_HERSHEY_SIMPLEX,.82,gold,2,cv.LINE_AA)
cv.imwrite(str(out/'field.jpg'),plate,[cv.IMWRITE_JPEG_QUALITY,94])
