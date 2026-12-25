"""Exact projection of an evenly spaced row onto an image.

Coordinates passed in are integers in one common unit. A possible missing
position is the origin of the index i, with image coordinates x,y. Each row
has its own scale, direction and perspective coefficient g. For instance,

    horizontal prediction at i = (x + i*a) / (1 + i*g).

A shared position means two sequences have the same x,y. There is no
assumed right angle, equal scale between rows, camera solution or 3D shape.
Two rounds of interval intersection eliminate the nuisance parameters.
All clipping, inclusion and intersection decisions use integers.
"""

from math import gcd


def reduce_tuple(*parts):
    d = gcd(*parts)
    return tuple(n // d for n in parts) if d > 1 else parts


def row_bounds(points, error, projection, start=2):
    """Return integer triples for A*x+B*y <= C, after eliminating a,b,g."""
    if start <= 0 or error < 0:
        raise ValueError('Use positive half-step counts and nonnegative errors')
    # Twice the index keeps half-step alternatives integral. The slopes
    # a,b and perspective g are expressed per half step throughout.
    indices = list(range(start, start + 2 * len(points), 2))
    rules = set()
    for axis in (0, 1):
        # The unknown slope must exceed every lower bound and be below
        # every upper bound. Compare all lower i and upper j, including i=j.
        for i, p in zip(indices, points):
            lower = p[axis] - error
            for j, q in zip(indices, points):
                upper = q[axis] + error
                coeff = i - j
                a, b = (coeff, 0) if axis == 0 else (0, coeff)
                rules.add((a, b, i * j * (lower - upper), i * upper - j * lower))
    if projection == 'affine':
        return {reduce_tuple(a, b, rhs) for a, b, _, rhs in rules}
    if projection != 'perspective':
        raise ValueError('Unknown row projection')
    # Prevent a point at infinity. The denominator at 0 is 1. Require
    # 1+n*g >= 1/1000, hence all intermediate denominators are positive.
    rules.add((0, 0, -1000 * indices[-1], 999))
    lower = [r for r in rules if r[2] < 0]
    upper = [r for r in rules if r[2] > 0]
    result = {reduce_tuple(a, b, rhs) for a, b, g, rhs in rules if g == 0}
    for a, b, g, h in lower:
        for u, v, k, m in upper:
            result.add(reduce_tuple(k * a - g * u, k * b - g * v, k * h - g * m))
    return result


def clip(polygon, line):
    """A vertex (x,y,w) represents (x/w,y/w), with w positive."""
    a, b, c = line
    next_poly = []
    prior = polygon[-1]
    before = a * prior[0] + b * prior[1] - c * prior[2]
    for current in polygon:
        after = a * current[0] + b * current[1] - c * current[2]
        if before * after < 0:
            # Positive combination on the boundary. Remove common factors
            # so denominators cannot accumulate over successive clips.
            cross = reduce_tuple(*(abs(after) * p + abs(before) * q for p, q in zip(prior, current)))
            next_poly.append(cross)
        if after <= 0:
            next_poly.append(current)
        prior, before = current, after
    return next_poly


def allowed(rows, error, projection, size, starts=None):
    """Closed set of shared positions in the crop. May be a line or a point."""
    width, height = size
    poly = [(0, 0, 1), (width, 0, 1), (width, height, 1), (0, height, 1)]
    for points, initial in zip(rows, starts or [2] * len(rows), strict=True):
        for rule in sorted(row_bounds(points, error, projection, initial)):
            poly = clip(poly, rule)
            if not poly:
                return []
    # A lower-dimensional feasible region can accumulate duplicate endpoints.
    return list(dict.fromkeys(poly))


def turn(a, b, p):
    x, y, w = a
    u, v, h = b
    r, s, k = p
    return (u * w - h * x) * (s * w - y * k) - (v * w - y * h) * (r * w - x * k)


def between(a, b, p):
    return all((a[i] * p[2] - p[i] * a[2]) * (b[i] * p[2] - p[i] * b[2]) <= 0 for i in (0, 1))


def touch(a, b, p, q):
    s, t, u, v = turn(a, b, p), turn(a, b, q), turn(p, q, a), turn(p, q, b)
    if s * t < 0 and u * v < 0:
        return True
    return (
        (s == 0 and between(a, b, p))
        or (t == 0 and between(a, b, q))
        or (u == 0 and between(p, q, a))
        or (v == 0 and between(p, q, b))
    )


def edges(poly):
    return zip(poly, poly[1:] + poly[:1])


def inside(p, poly):
    """Strict odd-even inclusion. An exact touch is not strictly inside."""
    hits = 0
    for a, b in edges(poly):
        d = turn(a, b, p)
        if d == 0 and between(a, b, p):
            return False
        up = a[1] * p[2] <= p[1] * a[2]
        down = b[1] * p[2] <= p[1] * b[2]
        if up != down and up == (d > 0):
            hits += 1
    return hits % 2 == 1


def contained(area, outline):
    # The outline can be concave. Just testing vertices is insufficient.
    if not area or not inside(area[0], outline):
        return False
    return not any(touch(p, q, a, b) for p, q in edges(area) for a, b in edges(outline))


def first(test, lower=-1, limit=2048):
    """First integer index where a monotone predicate succeeds."""
    high = max(1, lower + 1)
    while not test(high):
        lower = high
        if high >= limit:
            raise ValueError('No threshold found inside search range')
        high = min(2 * high, limit)
    while lower + 1 < high:
        mid = (high + lower) // 2
        if test(mid):
            high = mid
        else:
            lower = mid
    return high
