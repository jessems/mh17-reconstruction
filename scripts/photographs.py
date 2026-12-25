"""Compare landmarks on one broken panel in two independent camera views.
Only the unmarked JPEGs are read. Coordinates are image pixels, x right, y down.
No source coordinate, path, panel pose, camera calibration or scale is supplied.
"""
from pathlib import Path
import hashlib
import csv
import json

import numpy as np
from PIL import Image
from scipy.optimize import least_squares

IMAGES = [
    ('010', 'fe4967750a8e75cb1cb2872746e7904ce38982ea6587e3661ed40f479bf4781e'),
    ('dsb33', '6b791a853d1e937b8d046396c84f25222b95eb8ea483aae0e00c702f5d4850b2')
]
# Manual readings in the two original images. The first group fits the
# image-to-image map. The second group is held out of that optimisation.
CONTROLS = [
    ('C01','leftmost upper tip',37,93,139,48),
    ('C02','upper spur',337,23,367,40),
    ('C03','dark spot near bend',372,204,353,180),
    ('C04','first round mark on sill',478,191,427,197),
    ('C05','irregular mark on sill',536,183,472,198),
    ('C06','fastener on right',655,157,567,202),
    ('C07','small feature below left edge',206,261,225,187),
    ('C08','right spot on grey patch',402,295,356,252),
    ('C09','round mark near colour boundary',380,418,316,333),
    ('C10','small mark above fork',513,512,400,428),
    ('C11','spot in red paint',468,589,352,474),
    ('C12','large rim in red paint',379,639,275,493),
    ('C13','small opening below slot',710,298,580,314),
]
CHECKS = [
    ('P01','Upper strip',142,150,203,101),
    ('P02','Left edge',196,214,229,155),
    ('P03','Recessed rim',243,283,245,210),
    ('P04','Triangular edge',280,338,264,262),
    ('P05','Near paint',300,441,259,335),
    ('P06','Grey patch',381,288,345,243),
    ('P07','Dark slot',476,383,398,333),
    ('P08','Sill mark',522,187,462,198),
    ('P09','Jagged tear',618,295,514,291),
    ('P10','Wide slot',696,260,574,283),
    ('P11','Narrow slot',769,282,627,314),
    ('P12','Fork in red',530,545,407,456),
    ('P13','Lower rim',534,625,392,517),
    ('P14','Paint edge',325,515,262,394),
]


def project(h, xy):
    v = xy @ h[:, :2].T + h[:, 2]
    return v[..., :2]/v[..., 2:]


def mapping(a, b):
    # Least squares in B's pixels, eight free parameters with H[2,2]=1.
    m = np.column_stack([a, np.ones(len(a))])
    affine = np.linalg.lstsq(m, b, rcond=None)[0].T
    def mat(t):
        return np.r_[t, 1].reshape(3, 3)
    result = least_squares(lambda t: (project(mat(t), a)-b).ravel(),
                           np.r_[affine.ravel(),0,0], x_scale='jac',ftol=1e-12)
    assert result.success
    return mat(result.x), np.vstack([affine,[0,0,1]])


def read(name, checksum):
    file = Path('evidence')/(name+'.jpg')
    assert hashlib.sha256(file.read_bytes()).hexdigest() == checksum
    return Image.open(file).convert('RGB')


def main():
    images = [read(*entry) for entry in IMAGES]
    assert [img.size for img in images]==[(999,836),(1224,842)]
    grey = [np.array(img.convert('L')) for img in images]
    rows = CONTROLS+CHECKS
    a,b = np.array([r[2:] for r in rows],float).reshape(len(rows),2,2).transpose(1,0,2)
    n = len(CONTROLS)
    h, affine = mapping(a[:n], b[:n])
    pred = project(h, a)
    error = np.linalg.norm(pred-b,axis=1)
    alt = np.linalg.norm(project(affine, a)-b,axis=1)
    drops = np.array([project(mapping(np.delete(a[:n],i,axis=0),
                                     np.delete(b[:n],i,axis=0))[0],a[n:]) for i in range(n)])
    shift = np.linalg.norm(drops-pred[n:],axis=2)
    def stats(err):
        return dict(median=np.median(err),rms=np.sqrt(np.mean(err**2)),worst=err.max())
    report = dict(images=[dict(id=k,sha256=v,size=img.size) for (k,v),img in zip(IMAGES,images)],
                  h=h.tolist(),affine=affine.tolist(),fit=stats(error[:n]),test=stats(error[n:]),
                  alt=stats(alt[n:]),drop=shift.max(),controls=[],checks=[])
    print({k:report[k] for k in ['fit','test','alt','drop']})
    # Pixel darkness is a photometric diagnostic only. No aperture sizes are
    # inferred. Vary the window and cutoff to show sensitivity.
    counts=[]
    with Path('photo-matches.csv').open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow('id,name,a_x,a_y,b_x,b_y,projected_b_x,projected_b_y,error_px,affine_error_px,max_shift_if_one_control_removed_px'.split(','))
        for i,(key,name,x,y,u,v) in enumerate(rows):
            omitted = '' if i<n else round(shift[:,i-n].max(),4)
            out.writerow([key,name,x,y,u,v,*pred[i].round(4),round(error[i],4),round(alt[i],4),omitted])
            r = dict(id=key,name=name,a=[x,y],b=[u,v],pred=pred[i].round(3).tolist(),error=round(error[i],3))
            if i<n:
                report['controls'].append(r)
                continue
            for radius in [8,12,16]:
                for cutoff in [35,55,75]:
                    k=[int((im[j-radius:j+radius+1,l-radius:l+radius+1]<cutoff).sum())
                       for im,(l,j) in zip(grey,[(x,y),(u,v)])]
                    counts.append([key,radius,cutoff,*k])
                    if radius==12 and cutoff==55:
                        r['dark']=k
            print(key, pred[i].round(1), round(error[i],2), omitted, r['dark'])
            report['checks'].append(r)
    with Path('photo-contrast.csv').open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['id','half_width_px','cutoff','dark_pixels_a','dark_pixels_b'])
        out.writerows(counts)
    Path('src/photo.json').write_text(json.dumps(report,separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
