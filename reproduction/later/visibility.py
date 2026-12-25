"""Can any *one* fixed point produce green samples in both J015 and J016?

Keep holes and empty gaps in both masks. Each nonempty horizontal run of
pixel cells back-projects to four planes. Assess all pairs of those strips.
The separate standard-library checker eliminates x and y with integers.
"""

from itertools import combinations
import json

import cv2 as cv
import numpy as np

from layers import cameras as geo
from layers.io_utils import table, document
from .geometry import ROOT, local_points

# Each camera contributes four planes. Three planes from one camera
# can meet only at its pinhole, outside the image domain.
TRIPLES = np.array([t for t in combinations(range(8), 3) if t[0] < 4 <= t[2]])
SCALE = 10**9
WIDTHS = (0, 0.5, 1, 1.5, 2, 2.5, 3, 4, 6, 8, 8.5, 9, 10, 12, 15, 21)
SAMPLE = (0, 2.5, 9)


def camera_chart(f, centre, rotation, translation, origin, matrix):
    # Homogeneous mapping from local coordinates, dimensionless unit =
    # median adjacent spacing in row r. z increases away from the cameras.
    axes = rotation @ np.column_stack((matrix, origin))
    axes[:, -1] += translation
    k = np.array([[f, 0, centre[0]], [0, f, centre[1]], [0, 0, 1]])
    return (k @ axes) / axes[2, -1]


def calibration(spec, rear, front, cam, shift, local, omit=None):
    v = rear['front'].index('J015')
    controls = np.array([p for n, (role, p) in local.items() if role == 'controls' and n != omit])
    ref = np.array([local['r' + str(i)][1] for i in range(1, 5)])
    unit = np.median(np.linalg.norm(np.diff(ref, axis=0), axis=1))
    first = front['cam']
    if first['k'] or cam['k']:
        raise ValueError('The strip proof requires pinhole cameras')
    eyes = np.array([geo.centres(first)[v], geo.centres(cam)[0]])
    origin, basis = geo.plane(controls, eyes)
    z = -basis[2]
    if np.any((eyes - origin) @ z >= 0):
        raise ValueError('Cameras on opposite sides of reference plane')
    delta = ref[-1] - ref[0]
    axis = delta - z * float(z @ delta)
    x = axis / np.linalg.norm(axis)
    transform = np.stack((x, np.cross(z, x), z), axis=1) * unit
    c = first['centre'] * 4.5 - 0.5 - spec['frames']['J015']['ltrb'][:2]
    a = camera_chart(first['f'] * 4.5, c, first['R'][v], first['t'][v], origin, transform)
    b = camera_chart(cam['f'], cam['centre'], cam['R'][0], cam['t'][0], origin, transform)
    corrected = b.copy()
    corrected[:2] += shift[:, None] * b[2]

    # Store exactly the matrix used in the computation. The checker's
    # half-pixel strip boundaries and all coefficients are then integers.
    def fixed(h):
        return np.rint(h * SCALE).astype('int64').tolist()

    dots = (controls - origin) @ z / unit
    tips = {
        n: ((p - origin) @ transform) / unit**2
        for n, (role, p) in local.items()
        if n.startswith('narrow')
    }
    mid = np.mean(list(tips.values()), axis=0)
    sight = eyes - (origin + transform @ mid)
    sight /= np.linalg.norm(sight, axis=1, keepdims=True)
    return dict(
        early=fixed(a),
        raw=fixed(b),
        sill=fixed(corrected),
        min_round=dots.min(),
        max_round=dots.max(),
        tips=tips,
        angle_deg=np.degrees(np.arccos(np.clip(sight[0] @ sight[1], -1, 1))),
    )


def charts(spec, rear, models):
    charts = {}
    # Several later pose tests reuse the same early camera. Avoid recomputing
    # close-up points for every one of those tests.
    cache = {}
    for name, (front, cam, shift) in models.items():
        if front['cam']['k'] != 0:
            continue
        key = id(front['cam'])
        if key not in cache:
            cache[key] = local_points(front['cam'], rear['front'])
        points = cache[key]
        charts[name] = calibration(spec, rear, front, cam, shift, points)
        if name == 'main':
            for n, (role, _) in points.items():
                if role == 'controls':
                    charts['plane-omit-' + n] = calibration(spec, rear, front, cam, shift, points, n)
    return charts


def strips(mask):
    # Half-width is always .5 px before the allowance. Each run is closed
    # on both ends, including shared cell boundaries.
    result = []
    for y in np.flatnonzero(mask.any(axis=1)):
        dx = np.diff(mask[y].astype(int), prepend=0, append=0)
        for a, b in zip(np.where(dx == 1)[0], np.where(dx == -1)[0], strict=True):
            result.append([int(a), int(y), int(b - 1), int(y)])
    return result


def masks(spec, early, runs):
    damage = json.loads((ROOT / 'src/cockpit-damage.json').read_text(encoding='utf8'))
    a = np.array(damage['outlines']['J015']['narrow']) + damage['views']['J015'][:2]
    outline = a - spec['frames']['J015']['ltrb'][:2]
    region = cv.fillPoly(np.zeros(early.shape[:2], np.uint8), [np.int32(outline)], 1)
    green = early[:, :, 1].astype(int) - np.maximum(early[:, :, 0], early[:, :, 2]).astype(int)

    def early_region(cutoff=8, margin=2):
        inner = cv.erode(region, np.ones((margin * 2 + 1,) * 2, np.uint8))
        use = inner.astype(bool)
        if cutoff is not None:
            use &= green >= cutoff
        return strips(use)

    def later_region(cutoff=8, channel='green', lower=False):
        # Preserve every retained run on the selected side of x=100 in the
        # preselected box. The two green regions straddle a clear space.
        return [
            [int(r['first']), int(r['y']), int(r['last']), int(r['y'])]
            for r in runs
            if r['channel'] == channel
            and r['cutoff'] == cutoff
            and r['sigma_px'] == 0
            and ((int(r['first']) + int(r['last'])) / 2 < 100) == lower
        ]

    left, right = early_region(), later_region()
    return {
        'green': (left, right),
        'lower-control': (left, later_region(lower=True)),
        'cut-5': (early_region(5), later_region(5)),
        'cut-10': (early_region(10), later_region(10)),
        'cut-15': (early_region(15), later_region(15)),
        'edge-included': (early_region(margin=0), right),
        'inset-3': (early_region(margin=3), right),
        'outline-and-dark': (early_region(None, 0), later_region(140, 'dark')),
    }


def planes(chart, boxes, allow):
    h = np.array(chart, dtype=float) / SCALE
    lo = boxes[:, :2] - 0.5 - allow
    hi = boxes[:, 2:] + 0.5 + allow
    left = lo[:, :, None] * h[2] - h[:2]
    right = h[:2] - hi[:, :, None] * h[2]
    matrix = np.concatenate([left, right], axis=1)
    return matrix / np.linalg.norm(matrix[:, :, :3], axis=2, keepdims=True)


def extremes(first, second):
    # Stack pairs of strip cones. At a vertex at least three boundary planes
    # meet. For a bounded nonempty intersection a linear depth extremum occurs
    # at a vertex. For the main cameras this is also checked without vertices.
    nx, ny = len(first), len(second)
    q = np.repeat(first, ny, axis=0)
    m = np.concatenate((q, np.tile(second, (nx, 1, 1))), axis=1)
    t = m[:, TRIPLES]
    idx = np.where(np.abs(np.linalg.det(t[:, :, :, :3])) > 1e-12)
    q = t[idx]
    xyz = np.linalg.solve(q[:, :, :3], -q[:, :, 3, None])[:, :, 0]
    err = np.einsum('ijk,ik->ij', m[idx[0]], np.column_stack((xyz, np.ones(len(xyz)))))
    use = err.max(axis=1) < 1e-8
    if not use.any():
        return None
    indices = idx[0][use]
    pts = xyz[use]
    coeff = pts[:, 2]
    lo = np.full(nx * ny, np.inf)
    hi = np.full(nx * ny, -np.inf)
    np.minimum.at(lo, indices, coeff)
    np.maximum.at(hi, indices, coeff)
    j = int(coeff.argmax())
    return dict(
        point=pts[j],
        a=int(indices[j] // ny),
        b=int(indices[j] % ny),
        low=lo,
        high=hi,
        feasible=np.isfinite(lo),
    )


def project(chart, p):
    q = np.array(chart, dtype=float) @ np.r_[p, 1.0]
    if q[2] <= 0:
        raise ValueError('Witness behind a pinhole')
    return q[:2] / q[2]


def total(rects):
    return sum(r[2] - r[0] + 1 for r in rects)


def merge(lo, hi):
    spans = []
    for a, b in sorted(zip(lo, hi, strict=True)):
        if spans and a <= spans[-1][1] + 1e-9:
            spans[-1][1] = max(b, spans[-1][1])
        else:
            spans.append([a, b])
    return spans


def bounds(model, tag, shift, kind, regions, ea, eb):
    a, b = regions
    result = dict(
        test=tag,
        shift=shift,
        selection=kind,
        early_px=total(a),
        late_px=total(b),
        early_allow=ea,
        late_allow=eb,
        pairs=len(a) * len(b),
        feasible=0,
        intervals=0,
        nearest='',
        furthest='',
        at_zero=0,
        at_one=0,
        first_run='',
        second_run='',
        X='',
        Y='',
        Z='',
        x15='',
        y15='',
        x16='',
        y16='',
    )
    if not a or not b:
        return result, []
    p = planes(model['early'], np.array(a), ea)
    q = planes(model[shift], np.array(b), eb)
    solution = extremes(p, q)
    if solution is None:
        return result, []
    keep = solution['feasible']
    lo, hi = solution['low'][keep], solution['high'][keep]
    union = merge(lo, hi)
    witness = solution['point']
    x15, y15 = project(model['early'], witness)
    x16, y16 = project(model[shift], witness)
    result.update(
        feasible=keep.sum(),
        intervals=len(union),
        nearest=lo.min(),
        furthest=hi.max(),
        at_zero=int(np.any((lo <= 0) & (hi >= 0))),
        at_one=int(np.any((lo <= 1) & (hi >= 1))),
        first_run=solution['a'],
        second_run=solution['b'],
        X=witness[0],
        Y=witness[1],
        Z=witness[2],
        x15=x15,
        y15=y15,
        x16=x16,
        y16=y16,
    )
    return result, union


def measure(spec, early, runs, rear, models, out):
    cal = charts(spec, rear, models)
    data = masks(spec, early, runs)
    cases, spans = [], []

    def trial(name, shift, kind, wa, wb):
        row, intervals = bounds(cal[name], name, shift, kind, data[kind], wa, wb)
        cases.append(row)
        if name == 'main':
            for low, high in intervals:
                spans.append(
                    dict(
                        shift=shift,
                        selection=kind,
                        early_allow=wa,
                        late_allow=wb,
                        nearest=low,
                        furthest=high,
                    )
                )

    for name in cal:
        for shift in ('raw', 'sill'):
            for w in WIDTHS if name == 'main' else SAMPLE:
                trial(name, shift, 'green', w, w)
            if name == 'main':
                for kind in data:
                    if kind != 'green':
                        for w in SAMPLE:
                            trial(name, shift, kind, w, w)
                for w in (2.5, 4, 9):
                    trial(name, shift, 'green', 0, w)
                    trial(name, shift, 'green', w, 0)
    document(out / 'slot-models.json', dict(cameras=cal, masks=data, scale=SCALE))
    table(out / 'slot-bounds.csv', cases)
    table(out / 'slot-intervals.csv', spans)
    print(len(cal), 'pinhole and reference plane choices.', len(cases), 'visibility tests.')
