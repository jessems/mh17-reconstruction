"""How well can *any* projective image of one plane explain the P10 edge?

All raw coordinates in the output are rounded to 1/1000 pixel. The linear
program supplies candidates. Integer identities, recorded with the results,
justify every exclusion without needing to trust the numerical solver.
"""

import csv
from fractions import Fraction
from itertools import permutations
import json
from math import gcd, lcm
from statistics import median

import numpy as np
from scipy.optimize import linprog

from . import photoset as pix

UNIT = 1000
STEP = 100  # determine thresholds to a tenth of a pixel
S = 100 * UNIT  # numerical conditioning, 100 pixels
DIRECTIONS = [(x, y) for x in range(-2, 3) for y in range(-2, 3) if gcd(x, y) == 1]


def save(path, rows):
    with path.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def inequalities(a, b, p, t):
    """H has denominator 1 at p. Each centre supplies four inequalities.

    (x,y) are the coordinates of a mark relative to p in the starting view.
    (u,v) are its measured coordinates in the other view. With H written by
    rows, the predicted horizontal position is (Ax+By+C)/(Gx+Hy+1). The
    vertical position uses the same denominator. Cross multiply to bound
    each prediction by its target plus or minus t.
    """
    rows = []
    for (sx, sy), (u, v) in zip(a, b, strict=True):
        x, y = sx - p[0], sy - p[1]
        for sign in (1, -1):
            h = sign * u + t
            rows.append([sign * x, sign * y, sign, 0, 0, 0, -h * x, -h * y, h])
        for sign in (1, -1):
            h = sign * v + t
            rows.append([0, 0, 0, sign * x, sign * y, sign, -h * x, -h * y, h])
    return rows


def normalized(rows):
    data = np.array(rows, dtype=float) / S
    A = data[:, :-1] * [1, 1, S, 1, 1, S, 1 / S, 1 / S]
    return A, data[:, -1]


def optimize(A, b, c):
    solution = linprog(-np.asarray(c, float), A, b, bounds=(None, None), method='highs-ds')
    if not solution.success:
        raise ValueError('No bounded perspective fit. Check the control positions. ' + solution.message)
    return solution


def combination(rows, ids, target):
    """Find exact nonnegative weights on the solver's active inequalities.

    Only the basis indices come from the solver. Eliminate using integers, then
    back-substitute with fractions. A failed identity aborts the measurement.
    """
    size = len(ids)
    M = [[rows[i][j] for i in ids] + [y] for j, y in enumerate(target)]
    for j in range(size):
        pivot = next((r for r in range(j, len(M)) if M[r][j]), None)
        if pivot is None:
            raise ValueError('Dependent rows in a perspective certificate')
        M[j], M[pivot] = M[pivot], M[j]
        for r in range(j + 1, len(M)):
            if not M[r][j]:
                continue
            row = [x * M[j][j] - y * M[r][j] for x, y in zip(M[r], M[j])]
            div = gcd(*row) or 1
            M[r] = [x // div for x in row]
    values = [Fraction(0)] * size
    for j in reversed(range(size)):
        values[j] = (Fraction(M[j][-1]) - sum(M[j][k] * values[k] for k in range(j + 1, size))) / M[j][
            j
        ]
    denominator = lcm(*(x.denominator for x in values))
    weights = [int(v * denominator) for v in values]
    if any(w < 0 for w in weights) or any(
        sum(w * rows[i][j] for i, w in zip(ids, weights)) != denominator * y
        for j, y in enumerate(target)
    ):
        raise ValueError('Inexact perspective inequality')
    total = sum(w * rows[i][-1] for i, w in zip(ids, weights))
    return [denominator, [[i, w] for i, w in zip(ids, weights) if w]], total


def certify(rows, objective, solution):
    ids = np.flatnonzero(solution.ineqlin.marginals < -1e-10).tolist()
    try:
        return combination(rows, ids, objective)
    except ValueError:
        # A genuinely small coefficient may be necessary.
        return combination(rows, np.flatnonzero(solution.ineqlin.marginals < 0).tolist(), objective)


def fit(a, b, origin, t):
    rows = inequalities(a, b, origin, t)
    A, rhs = normalized(rows)
    objective = [0] * 8 + [-1]
    # Maximise the common margin below the four box edges at each centre.
    sol = optimize(np.c_[A, -np.ones(len(A))], rhs, objective)
    if sol.fun > 1e-9:
        augmented = [r[:-1] + [-1, r[-1]] for r in rows]
        cert, total = certify(augmented, objective, sol)
        if total >= 0:
            raise ValueError('No strict contradiction')
        return False, cert
    return True, sol.x[:-1]


def first_budget(a, b):
    lo, hi = 0, 1
    while not fit(a, b, a[0], hi * STEP)[0]:
        lo, hi = hi, 2 * hi
        if hi > 1280:
            raise ValueError('No reasonable fit to the centres')
    while lo + 1 < hi:
        t = (lo + hi) // 2
        if fit(a, b, a[0], t * STEP)[0]:
            hi = t
        else:
            lo = t
    feasible, negative = fit(a, b, a[0], lo * STEP)
    if feasible:
        raise ValueError('Exact planar data need no nonzero allowance')
    _, h = fit(a, b, a[0], hi * STEP)
    return hi * STEP, negative, h


def support(a, b, q, t):
    rows = inequalities(a, b, q, t)
    A, rhs = normalized(rows)
    limits = []
    proofs = []
    for x, y in DIRECTIONS:
        target = [0, 0, x, 0, 0, y, 0, 0]
        solution = optimize(A, rhs, target)
        cert, total = certify(rows, target, solution)
        limits.append(-(-total // cert[0]))  # round outwards
        proofs.append(cert)
    return limits, proofs


def gap(limits, edge):
    """Every segment must be reached somewhere. Allow any part of the curve."""
    lines = np.array(DIRECTIONS, dtype=np.int64)
    projection = np.asarray(edge, dtype=np.int64) @ lines.T
    excess = np.minimum(projection[1:], projection[:-1]) - limits
    by_direction = excess // np.abs(lines).sum(axis=1)
    per_segment = by_direction.max(axis=1)
    return int(max(0, per_segment.min()))


def transform(h, origin, pts):
    x = (np.asarray(pts) - origin) / S
    m = np.r_[h, 1].reshape(3, 3)
    u = np.c_[x, np.ones(len(x))] @ m.T
    if np.min(u[:, 2]) <= 0 or np.linalg.det(m) <= 0:
        raise ValueError('Degenerate or reversing example')
    return u[:, :2] / u[:, 2:] * S


def directions(curve):
    def turns(points):
        chain = []
        for q in points:
            while len(chain) >= 2:
                (x, y), (u, v) = chain[-2:]
                if (u - x) * (q[1] - v) > (v - y) * (q[0] - u):
                    break
                chain.pop()
            chain.append(q)
        return chain[:-1]

    hull = turns(curve) + turns(curve[::-1])
    norms = {(0, 1), (1, 0), (0, -1), (-1, 0)}
    for (x, y), (u, v) in zip(hull, hull[1:] + hull[:1]):
        d = gcd(v - y, x - u)
        norms.add(((v - y) // d, (x - u) // d))
    return sorted(norms)


def relaxed(q, curve, t):
    x, y = q
    constraints = []
    for nx, ny in directions(curve):
        norm = abs(nx) + abs(ny)
        edge = max(nx * X + ny * Y for X, Y in curve) + t * norm
        constraints.append(
            ([nx * x, nx * y, nx, ny * x, ny * y, ny, -edge * x, -edge * y, edge], norm, (nx, ny))
        )
    return constraints


def distances(pts, curve):
    v = curve[1:] - curve[:-1]
    diff = pts[:, None, :] - curve[:-1]
    params = [np.zeros(diff.shape[:2]), np.ones(diff.shape[:2])]
    for nx, ny in [(1, 0), (0, 1), (1, 1), (1, -1)]:
        top = diff @ [nx, ny]
        bottom = v @ [nx, ny]
        params.append(np.clip(top / np.where(bottom == 0, 1, bottom), 0, 1))
    p = np.array(params).transpose(1, 2, 0)
    dist = np.max(np.abs(diff[:, :, None, :] - p[:, :, :, None] * v[None, :, None, :]), axis=3)
    scores = dist.reshape(len(pts), -1)
    keys = scores.argmin(axis=1)
    z, k = np.unravel_index(keys, dist.shape[1:])
    return scores.min(axis=1), z, p[np.arange(len(pts)), z, k]


def search(a, b, ps, edge, t):
    """Reach any segment of the second edge, using one common map.

    A segment range is replaced by its convex hull enlarged by the permitted
    square. A failure applies to the whole range. When a fit only reaches the
    interior between segments, split one range and cover both halves.
    """
    stats = [0, 0]
    A0 = inequalities(a, b, a[0], t)
    shifts = [[p[0] - a[0][0], p[1] - a[0][1]] for p in ps]
    curve = np.array(edge)

    def node(ranges, depth=0):
        stats[0] += 1
        stats[1] = max(stats[1], depth)
        if stats[0] > 15000:
            raise ValueError('Too many curve intervals to certify')
        rows = A0.copy()
        norms = [1] * len(A0)
        labels = list(range(len(A0)))
        for index, ((left, r), q) in enumerate(zip(ranges, shifts)):
            for row, n, normal in relaxed(q, edge[left : r + 1], t):
                labels.append([index, *normal])
                rows.append(row)
                norms.append(n)
        A, rhs = normalized(rows)
        scales = np.array(norms)
        objective = [0] * 8 + [-1]
        solution = optimize(np.c_[A / scales[:, None], -np.ones(len(A))], rhs / scales, objective)
        if solution.fun > 1e-9:
            aug = [r[:-1] + [-n, r[-1]] for r, n in zip(rows, norms)]
            cert, total = certify(aug, objective, solution)
            if total >= 0:
                raise ValueError('no contradiction')
            # List the supporting line itself. The verifier never needs to
            # reconstruct a convex hull or reproduce a solver's choice of basis.
            return False, [cert[0], [[labels[i], w] for i, w in cert[1]]]
        h = solution.x[:-1]
        proj = transform(h, a[0], ps)
        errs, z, alpha = distances(proj, curve)
        if max(errs) <= t + 1e-6:
            return True, [h, z, alpha, errs]
        # Due to nonconvexity a predicted point can hit the other half and still satisfy its chosen hull.
        active = [i for i, x in enumerate(errs) if x > t and ranges[i][1] - ranges[i][0] > 1]
        i = max(active, key=lambda j: errs[j])
        left, r = ranges[i]
        mid = (left + r) // 2
        children = []
        for span in [(left, mid), (mid, r)]:
            yes, cert = node(ranges[:i] + [span] + ranges[i + 1 :], depth + 1)
            if yes:
                return True, cert
            children.append(cert)
        return False, [i, mid, *children]

    return node([(0, len(edge) - 1)] * len(ps))


def joint_threshold(a, b, ps, edge, minimum):
    """The search never needs a failing interval above the first success."""
    lo = minimum // STEP - 1
    hi = lo + 1
    trials = {}

    def test(t):
        if t not in trials:
            trials[t] = search(a, b, ps, edge, t * STEP)
        return trials[t]

    while not test(hi)[0]:
        lo, hi = hi, hi * 2
        if hi > 2560:
            raise ValueError('Could not find a map reaching the boundary')
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if test(mid)[0]:
            hi = mid
        else:
            lo = mid
    return hi * STEP, (test(lo)[1] if hi * STEP != minimum else None), test(hi)[1][0]


def example(a, b, ps, edge, h):
    # The precise integers are the proof of attainability. Save the positions
    # for the reader separately, so rounding in the display is immaterial.
    H = [int(round(z * 10**12)) for z in h] + [10**12]
    rounded = np.array(H[:8]) / H[-1]
    centers = transform(rounded, a[0], a)
    arc = transform(rounded, a[0], ps)
    errors, _, _ = distances(arc, np.array(edge))
    return dict(
        H=H,
        control_px=round(float(np.abs(centers - b).max()) / UNIT, 6),
        edge_px=round(float(errors.max()) / UNIT, 6),
    )


def case(a, b, ps, edge):
    base, lower, h = first_budget(a, b)
    full, tree, H = joint_threshold(a, b, ps, edge, base)
    plain = example(a, b, ps, edge, h)
    joint = example(a, b, ps, edge, H)
    if plain['control_px'] > base / UNIT or max(joint['control_px'], joint['edge_px']) > full / UNIT:
        raise ValueError('Rounding lost the example at the first feasible step')
    return dict(base=base, full=full, plain=plain, joint=joint), dict(controls=lower, edge=tree)


def measure(folder, originals, out):
    spec, marks = pix.inputs(folder)
    views = spec['main']
    spec['frames'] = {v: spec['frames'][v] for v in views}
    photos = pix.images(spec, None, originals)
    keys = list(marks[views[0]])
    ref = spec['reference_level']
    levels = [ref] + [v for v in spec['levels'] if v != ref]
    controls, curves = {}, {}
    for v in views:
        frame = spec['frames'][v]
        controls[v] = np.rint(np.array([marks[v][k] for k in keys]) * UNIT).astype(int).tolist()
        for level in levels:
            line = pix.boundary(photos[v], frame, level, spec['sigma_px'])
            curves.setdefault(str(level), {})[v] = dict(
                points=np.rint(pix.sample(line, frame) * UNIT).astype(int).tolist(),
                edge=np.rint(line * UNIT).astype(int).tolist(),
            )
    out.mkdir(parents=True, exist_ok=True)
    archive = dict(
        controls=controls,
        names=keys,
        levels=levels,
        curves=curves,
        directions=DIRECTIONS,
        groups=spec.get("omit_groups", []),
        pairs=[],
    )
    pairs, detail, checks, certificates, swaps = [], [], [], [], []
    for v, w in permutations(views, 2):
        a, b = controls[v], controls[w]
        runs = []
        cases = []
        settings = [(lv, None, False) for lv in levels] + [
            (ref, name, solo) for solo in (False, True) for name in keys
        ]
        settings.extend((ref, ' '.join(g['marks']), False) for g in archive['groups'])
        for level, drop, solo in settings:
            base = curves[str(level)]
            ps, edge = base[v]['points'], base[w]['edge']
            if solo:
                ps = [ps[4]]
            ids = [i for i, k in enumerate(keys) if k not in (drop or "").split()]
            info, proof = case([a[j] for j in ids], [b[j] for j in ids], ps, edge)
            t, u = info['base'], info['full']
            row = dict(
                start=v,
                held=w,
                level=level,
                omit=drop or '',
                stations=len(ps),
                centres_px=t / UNIT,
                with_edge_px=u / UNIT,
                extra_px=(u - t) / UNIT,
            )
            cases.append(dict(level=level, omit=drop, solo=solo, **info))
            runs.append(proof)
            checks.append(row)
            if solo:
                ref_t = cases[0]['base']
                swaps.append(
                    dict(
                        start=v,
                        held=w,
                        omit=drop,
                        thirteen_marks_px=ref_t / UNIT,
                        twelve_and_one_px=u / UNIT,
                        extra_px=(u - ref_t) / UNIT,
                    )
                )
            if drop is not None or level != ref:
                continue
            print(v, w, 'centres', t / UNIT, 'including edge', u / UNIT, flush=True)
            limits, bounds, weights = [], [], []
            for index, q in enumerate(ps):
                sides, cert = support(a, b, q, t)
                d = gap(sides, edge)
                limits.append(sides)
                weights.append(cert)
                bounds.append(d)
                detail.append(
                    dict(
                        start=v,
                        held=w,
                        index=index,
                        x=q[0] / UNIT,
                        y=q[1] / UNIT,
                        lower_bound_px=d / UNIT,
                        excluded=d > t,
                    )
                )
            pairs.append(
                dict(
                    **row,
                    median_lower_px=median(bounds) / UNIT,
                    excluded=sum(d > t for d in bounds),
                    joint_mark_max=info['joint']['control_px'],
                    joint_edge_max=info['joint']['edge_px'],
                )
            )
        certificates.append(dict(start=v, held=w, trials=runs, supports=weights))
        archive['pairs'].append(dict(start=v, held=w, bounds=bounds, limits=limits, cases=cases))
    save(out / 'pairs.csv', pairs)
    save(out / 'stations.csv', detail)
    save(out / 'trials.csv', checks)
    save(out / 'swaps.csv', swaps)
    for name, data in [('envelopes', archive), ('certificates', certificates)]:
        (out / (name + '.json')).write_text(
            json.dumps(data, separators=(',', ':')) + '\n', encoding='ascii'
        )
