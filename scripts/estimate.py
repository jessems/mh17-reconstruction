"""Re-fit a common apparent origin from NLR Figure 24. No Table 20 input.
Run from the repository root with NumPy, SciPy and Pillow.
"""
import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.optimize import least_squares
from scipy.ndimage import maximum_filter

# Full JPEG coordinates (pixels from upper left). Diameter interpolation is
# deliberately separate from the viewer mesh and the 36 selected photograph landmarks.
path = Path('evidence/023.jpg')
assert hashlib.sha256(path.read_bytes()).hexdigest() == 'd159d9835350809e06d73b1d97f841ef9a3286cfe0835222caae316af6e5a63f'
image = np.array(Image.open(path).convert('L'), float)
assert image.shape == (692, 1474)
drawing = json.loads(Path('src/profile.json').read_text())
sta = drawing['stations']
metres_per_unit = (655-236.5)*0.0254/(sta['655']-sta['236.5'])
door = drawing['doors'][0]
tip = np.array([890., 442.])
door_x = ((door[0]+door[2])/2 - drawing['top'][0][0][0])*metres_per_unit
px_per_m = ((1332+1422)/2-tip[0])/door_x
# Front centre post, three port window boundaries, first door, blue emblem,
# and the first cabin window. Coordinates are hand readings of the renderings.
side = np.array([[975,360],[1014,320],[1025,359],[1054,319],[1073,368],
                 [1086,320],[1118,362],[1118,320],[1332,432],[1332,287],
                 [1422,432],[1422,287],[1441,343],[1473,359]])
oblique = np.array([[153,455],[174,395],[269,449],[280,384],[346,450],
                    [322,377],[393,421],[370,369],[532,425],[498,275],
                    [568,401],[541,258],[570,311],[585,317]])
# Approximate upper and lower silhouettes sampled from the side rendering.
u = [975,1014,1040,1054,1073,1086,1118,1332,1422,1473]
upper = [360,320,302,293,283,277,264,208,192,186]
lower = [516,533,535,544,550,553,566,611,618,620]

def detect(right):
    """Hough voting, x = slope * row + intercept. Search both panels independently."""
    if right:
        x0, y0 = 814, 18
        roi = image[y0:309, x0:1100]
        mask = roi > 40
        lo, hi = 700, 830
    else:
        x0, y0 = 140, 0
        roi = image[:376, x0:560]
        x = np.arange(roi.shape[1])
        neighbors = np.maximum(roi[:, np.minimum(x+4,len(x)-1)],roi[:, np.maximum(x-4,0)])
        mask = (roi <= 65) & np.where(neighbors>80,roi<45,roi>13)
        lo, hi = 385, 560
    y,x = np.where(mask)
    x += x0
    y += y0
    slopes = np.arange(.22,.96,.001)*(1 if right else -1)
    votes = np.array([np.histogram(x-s*y,bins=np.arange(lo,hi))[0] for s in slopes])
    peaks = np.argwhere((votes == maximum_filter(votes, size=(35,9))) & (votes>150))
    chosen = []
    for i,j in sorted(peaks,key=lambda ij:-int(votes[tuple(ij)])):
        k,b = slopes[i],lo+j+.5
        if any(abs(k-a)<.02 and abs(b-c)<5 for a,c in chosen):
            continue
        # Recenter each long peak on nearby pixels. Intersections are not paired.
        for _ in range(3):
            use = abs(x-k*y-b)<(1.6 if right else 2)
            k,b = np.polyfit(y[use],x[use],1)
        chosen.append((k,b))
    assert len(chosen)==6, chosen
    return np.array(sorted(chosen))

L, R = detect(False), detect(True)

def homogeneous(traces):
    return np.column_stack([np.ones(len(traces)), -traces])

def matrix(params, principal):
    az,el,roll = np.deg2rad(params[:3])
    right = np.array([np.cos(az),np.sin(az),0])
    front = np.array([np.sin(az)*np.cos(el),-np.cos(az)*np.cos(el),np.sin(el)])
    down = np.cross(right,front)
    rotation = np.array([right*np.cos(roll)-down*np.sin(roll),
                         right*np.sin(roll)+down*np.cos(roll),-front])
    f = params[3]
    K = np.array([[f,0,principal[0]],[0,f,principal[1]],[0,0,1]])
    return K @ np.column_stack([rotation,params[4:]])

def pixel(P, xyz):
    q = np.asarray(xyz) @ P[:,:3].T + P[:,3]
    return q[...,:2] / q[...,2:]

def calibrate(width=1.,principal=(397,346),scale=px_per_m,keep=14,mirror=True):
    # Orthographic side projection. The longitudinal coordinate and height
    # come from the side image. Only transverse offset needs an extra model.
    x,z = ((side-tip)/[scale,-scale]).T
    y = -np.sqrt(np.maximum(0,(side[:,1]-np.interp(side[:,0],u,upper))*
                            (np.interp(side[:,0],u,lower)-side[:,1])))*width/scale
    y[:2] = 0  # central windscreen joint
    xyz = np.column_stack([x,y,z])[:keep]
    uv = oblique[:keep]
    if mirror:
        xyz = np.vstack([xyz,xyz[[2,3]]*[1,-1,1]])
        uv = np.vstack([uv,[106,421],[134,365]])
    def residual(params):
        return (pixel(matrix(params,principal),xyz)-uv).ravel()
    cam = least_squares(residual,[-57,20,-5,900,-3,2.3,8.5],
                        bounds=([-89,-20,-40,100,-30,-20,1],[-5,70,40,5000,10,50,80]))
    assert cam.success
    P = matrix(cam.x,principal)
    Q = np.array([[scale,0,0,tip[0]],[0,0,-scale,tip[1]],[0,0,0,1.]])
    # Evaluate the visibility of extrapolation error when door and cabin controls are withheld.
    if keep==8:
        omitted = np.column_stack([x,y,z])[8:]
        print("Held-out door and cabin RMS per coordinate (px)",
              np.sqrt(np.mean((pixel(P,omitted)-oblique[8:])**2)))
    return P,Q,np.sqrt(np.mean(cam.fun**2))

def backproject(P,Q):
    # The preimage of a line l is the plane (l^T P) X = 0.
    planes = np.vstack([homogeneous(L)@P,homogeneous(R)@Q])
    return planes/np.linalg.norm(planes[:,:3],axis=1,keepdims=True)

def fit(planes):
    point, _, rank, _ = np.linalg.lstsq(planes[:,:3],-planes[:,3],rcond=None)
    assert rank==3
    return point

def bounds(samples):
    return np.round([np.min(samples,axis=0),np.max(samples,axis=0)],3).tolist()

if __name__ == "__main__":
    P,Q,rms = calibrate()
    A = backproject(P,Q)
    point = fit(A)
    distances = A[:,:3]@point+A[:,3]
    print('Trace coefficients',L.round(4),R.round(4))
    print('Side scale in pixels per metre',px_per_m,'camera RMS (px per coordinate)',rms)
    print('Estimate (m)',point,'distance to tip',np.linalg.norm(point))
    print('Plane RMS (m)',np.mean(distances**2)**.5,'largest absolute miss',max(abs(distances)))
    print('Projected centres',pixel(P,point),pixel(Q,point))
    print('Omit any one trace from each image', bounds([
        fit(np.delete(A,[i,6+j],axis=0)) for i in range(6) for j in range(6)]))
    for opts in [dict(width=.9),dict(width=1.1),dict(keep=12),dict(keep=8),
                 dict(mirror=False),dict(scale=(432-287)/((door[3]-door[1])*metres_per_unit))]:
        p,q,err = calibrate(**opts)
        print(opts,fit(backproject(p,q)).round(3),'camera RMS',round(err,3))
    print('Width and optical centre trials',bounds([
        fit(backproject(*calibrate(width=w,principal=(cx,cy))[:2]))
        for cx in [297,397,497] for cy in [246,346,446] for w in [.9,1,1.1]]))
    # These digits preserve reproducibility of the projection. They are not physical precision.
    data = dict(point=point.round(5).tolist(), centres=[pixel(m,point).round(2).tolist() for m in (P,Q)],
                lines=[a.round(6).tolist() for a in (L,R)])
    Path('src/estimate.json').write_text(json.dumps(data,indent=2)+'\n')
