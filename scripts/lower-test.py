"""Compare the J008-held-out lower profile against a local skin fit."""

import numpy as np, cv2 as cv, csv, json
from pathlib import Path

out = Path("evidence/lower-test")
out.mkdir(exist_ok=True)
skin = json.load(open("evidence/skin-map/model.json"))
T = json.load(open("evidence/trace/model.json"))
origins = {
    r["view"]: np.array([int(r["x"]), int(r["y"])])
    for r in csv.DictReader(open("evidence/rear-lower/sources.csv"))
}


def camera(k):
    m = np.array(T["camera"][k])
    return np.c_[
        T["unit"] * m[:, :3] @ np.array(T["basis"]),
        m[:, :3] @ np.array(T["center"]) + m[:, 3],
    ]


def project(k, x):
    m = camera(k)
    v = x @ m[:, :3].T + m[:, 3]
    u = v[:, :2] / v[:, 2:]
    return (
        [2303.5, 1295.5]
        - origins[k]
        + T["f"] * u * (1 + T["k"] * (u * u).sum(-1, keepdims=True))
    )


def reconstruct(xy, z):
    m = camera("J007")
    a = np.linalg.inv(m[:, :3])
    eye = -a @ m[:, 3]
    u = (xy + origins["J007"] - [2303.5, 1295.5]) / T["f"]
    v = u
    for _ in range(10):
        v = u / (1 + T["k"] * (v * v).sum(-1, keepdims=True))
    d = np.c_[v, np.ones(len(v))] @ a.T
    return eye + (z[:, None] - eye[2]) * d / d[:, 2:]


def plane(A, point, rad=1.25, degree=1, skip=0.25):
    r = A - point
    dist = np.linalg.norm(r[:, :2], axis=1)
    use = (dist <= rad) & (dist >= skip)
    x, y, z = r[use].T
    if len(z) < 8:
        return None
    X = np.c_[np.ones(len(x)), x, y]
    if degree == 2:
        X = np.c_[X, x * x, x * y, y * y]
    w = np.exp(-2 * (dist[use] / rad) ** 2)
    a = w
    for _ in range(4):
        b = np.linalg.lstsq(X * a[:, None], z * a, rcond=None)[0]
        a = w / np.sqrt(1 + ((X @ b - z) / 0.04) ** 2)
    margin = cv.pointPolygonTest(cv.convexHull(np.float32(X[:, 1:3])), (0.0, 0.0), True)
    return [-b[0], np.median(abs(X @ b - z)), margin, dist[use].min(), len(z)]


def save(n, h, rows):
    with open(out / (n + ".csv"), "w", newline="") as stream:
        w = csv.writer(stream, lineterminator="\n")
        w.writerow(h.split())
        w.writerows(rows)


height = np.load("evidence/skin-map/depth.npz")["height"]
x0, y0, pitch, scale = skin["grid"]
y, x = np.indices(height.shape)
good = (height != -32768) & (y % 3 == 0) & (x % 3 == 0)
cloud = np.c_[x0 + pitch * x[good], y0 + pitch * y[good], height[good] * scale]


def readings(name, threshold):
    return [
        r
        for r in csv.DictReader(open("evidence/lip-lower/" + name + ".csv"))
        if r["threshold"] == str(threshold) and r.get("withheld", "J008") == "J008"
    ]


def extract(rows, keys):
    return np.array([[float(r[k]) for k in keys.split()] for r in rows])


rims = []
sweep = []
normals = []
totals = []
for threshold in (60, 80, 100):
    rows = readings("held", threshold)
    source = extract(rows, "x7 y7")
    withheld = reconstruct(source, extract(rows, "z").ravel())
    full = extract(readings("profiles", threshold), "x y z")
    assert np.allclose(project("J007", withheld), source)
    uv = project("J008", withheld)
    if threshold == 80:
        assert np.allclose(
            uv + origins["J008"] - skin["bounds"]["J008"][:2], skin["lowTest"]
        )
        assert np.allclose(full, skin["regions"]["lower"]["points"])
    im = cv.imread("evidence/rear-lower/J008.png", 0)
    _, cc = cv.connectedComponents((im < threshold).astype("uint8"))
    iy, ix = np.where(cc == cc[56, 72])
    edge = np.array([[ix[iy == j].max() + 0.5, j] for j in np.unique(iy)])
    for offset in [
        [0.0, 0.0],
        [-6.5, -1.5],
        skin["translation"],
        [-8.0, 0.0],
        [-6.5, -0.5],
        [-5.5, -2.25],
    ]:
        pred = uv + offset
        assert pred[:, 1].min() >= edge[0, 1] and pred[:, 1].max() <= edge[-1, 1]
        dx = pred[:, 0] - np.interp(pred[:, 1], edge[:, 1], edge[:, 0])
        distance = np.linalg.norm(pred[:, None] - edge, axis=-1).min(1)
        # Minimum distance to the polyline, signed positive to the right at that row.
        # Segment interiors are normal projections. Corners use the nearest vertex.
        for radius in [0, 2, 4, 6]:
            curve = edge.astype(float).copy()
            if radius:
                curve[:, 0] = np.convolve(
                    edge[:, 0], np.ones(2 * radius + 1) / (2 * radius + 1), mode="same"
                )
                curve = curve[radius:-radius]
            assert pred[:, 1].min() >= curve[0, 1] and pred[:, 1].max() <= curve[-1, 1]
            delta = np.diff(curve, axis=0)
            rel = pred[:, None] - curve[None, :-1]
            t = np.clip((rel * delta).sum(2) / (delta * delta).sum(1), 0, 1)
            feet = curve[None, :-1] + t[:, :, None] * delta
            r = np.linalg.norm(pred[:, None] - feet, axis=2)
            k = np.argmin(r, axis=1)
            sign = np.sign(pred[:, 0] - np.interp(pred[:, 1], curve[:, 1], curve[:, 0]))
            signed = sign * r.min(1)
            assert np.all(k > 0) and np.all(k < len(delta) - 1)
            for j, row in enumerate(source):
                normals.append(
                    [
                        threshold,
                        *offset,
                        radius,
                        *row,
                        *pred[j],
                        *feet[j, k[j]],
                        signed[j],
                    ]
                )
            totals.append(
                [
                    threshold,
                    *offset,
                    radius,
                    np.median(signed),
                    np.median(abs(signed)),
                    np.sum(signed > 0),
                    np.min(signed),
                    np.max(signed),
                    np.median(signed[:12]),
                    np.median(signed[12:]),
                ]
            )
        for j, row in enumerate(source):
            rims.append(
                [threshold, *offset, *row, *withheld[j], *pred[j], dx[j], distance[j]]
            )
        print(
            threshold,
            offset,
            "signed",
            np.median(dx),
            sum(dx > 0),
            "distance",
            np.median(distance),
        )
    for name, Q in [("all", full), ("held", withheld)]:
        for r, d in [(1, 1), (1.25, 1), (1.5, 1), (1.5, 2)]:
            val = np.array([plane(cloud, q, r, d, 0.35) for q in Q])
            m = np.median(Q, axis=0)
            v = plane(cloud, m, r, d, 0.35)
            sweep.append(
                [
                    threshold,
                    name,
                    r,
                    d,
                    *m,
                    v[0],
                    v[2],
                    np.min(val[:, 0]),
                    np.median(val[:, 0]),
                    np.max(val[:, 0]),
                    sum(val[:, 0] > 0),
                    sum(val[:, 2] >= 0),
                ]
            )
            if r == 1.25:
                print(
                    name,
                    m,
                    v[0],
                    val[:, 0].min(),
                    np.median(val[:, 0]),
                    val[:, 0].max(),
                )
save("residuals", "threshold dx dy x7 y7 x y z u8 v8 signed_horizontal nearest", rims)
save(
    "profiles",
    "threshold fit radius degree x y z median_point_offset median_hull_margin min row_median max positive inside",
    sweep,
)

save(
    "normals",
    "threshold dx dy smoothing x7 y7 predicted_x predicted_y nearest_x nearest_y signed_px",
    normals,
)
save(
    "summary",
    "threshold dx dy smoothing median median_abs positive low high first12 last11",
    totals,
)

# Refit the same discrete right-boundary estimator as lip-lower.py.
from scipy.spatial import cKDTree

display = json.load(open("evidence/lip-lower/model.json"))
Q = np.array(display["J007"]["source"])
depths = np.arange(-80, 81) / 200
rays = reconstruct(np.tile(Q, (len(depths), 1)), np.repeat(depths, len(Q)))


def costs(key, shift=(0.0, 0.0)):
    tree = cKDTree(display[key]["edge"])
    return tree.query(project(key, rays) + shift)[0].reshape(len(depths), len(Q))


train = np.stack([costs(k) for k in ("J012", "J015", "J014")]).max(0)
j = np.arange(len(Q))
grid = rays.reshape(len(depths), len(Q), 3)
hold = train.argmin(0)
initial = np.maximum(train, costs("J008")).argmin(0)
assert np.allclose(
    grid[hold, j], reconstruct(Q, extract(readings("held", 80), "z").ravel())
)
assert np.allclose(grid[initial, j], extract(readings("profiles", 80), "x y z"))
refits, details = [], []
for offset in [(0.0, 0.0), (-6.5, -2.0), (-8.0, 0.0), (-6.5, -0.5), (-5.5, -2.25)]:
    oblique = costs("J008", offset)
    joint = np.maximum(train, oblique)
    fit = joint.argmin(0)
    assert np.all((fit > 0) & (fit < len(depths) - 1))
    for label, ids in [("four", hold), ("old", initial), ("refit", fit)]:
        X = grid[ids, j]
        center = np.median(X, axis=0)
        relative = [plane(cloud, p, 1.25, 1, 0.35)[0] for p in X]
        obs = np.c_[train[ids, j], oblique[ids, j], joint[ids, j]]
        refits.append(
            [
                *offset,
                label,
                center[2],
                plane(cloud, center, 1.25, 1, 0.35)[0],
                min(relative),
                max(relative),
                *np.median(obs, axis=0),
                obs[:, 2].max(),
                np.median(np.abs(depths[ids] - depths[hold])),
                sum(ids == hold),
            ]
        )
        for i in j:
            details.append([*offset, label, *Q[i], *X[i], relative[i], *obs[i]])
save(
    "refits",
    "dx dy fit z offset min_offset max_offset training_px J008_px joint_px worst_px abs_dz_vs_four same_z",
    refits,
)
save("refit_rows", "dx dy fit x7 y7 x y z offset training_px J008_px joint_px", details)

# Additional test cameras on native crops. Preserve the same J007 rays.
import hashlib, os

root = Path(os.environ.get('MH17_RESEARCH', 'research'))
sources = {r["view"]: r for r in csv.DictReader(open("evidence/skin-map/sources.csv"))}
near = grid[np.maximum(train, costs("J008", (-8.0, 0.0))).argmin(0), j]
local = near.copy()
for step in range(5):
    residual = np.array([plane(cloud, p, 1.25, 1, 0.35)[0] for p in local])
    local = reconstruct(Q, local[:, 2] - residual)
print("surface residual", max(abs(residual)))
other = ["J010", "J013", "J060"]
native, brightness = [], []
for view in other:
    r = sources[view]
    origins[view] = np.array([int(r["left"]), int(r["top"])])
    tile = root / "skin-map" / (view + ".png")
    if not tile.exists():
        tile = out / tile.name
    assert hashlib.sha256(tile.read_bytes()).hexdigest() == r["crop_sha256"]
    if tile != out / tile.name:
        (out / tile.name).write_bytes(tile.read_bytes())
    im = cv.imread(str(tile), 0)
    uv = project(view, near)
    sheet = project(view, local)
    sep = np.linalg.norm(uv - sheet, axis=1)

    def cross(poly, y):
        u, v = poly[:-1], poly[1:]
        keep = (u[:, 1] > y) != (v[:, 1] > y)
        a, b = u[keep], v[keep]
        return np.median(
            a[:, 0] + (y - a[:, 1]) * (b[:, 0] - a[:, 0]) / (b[:, 1] - a[:, 1])
        )

    first = int(np.ceil(max(uv[:, 1].min(), sheet[:, 1].min())))
    last = int(np.floor(min(uv[:, 1].max(), sheet[:, 1].max())))
    for row in range(first, last + 1):
        raised, flat = cross(uv, row), cross(sheet, row)
        x = np.arange(
            int(np.floor(min(raised, flat))) - 4, int(np.ceil(max(raised, flat))) + 4
        )
        grad = im[row, x + 1].astype(float) - im[row, x]
        peak = x[np.argmax(grad)] + 0.5
        brightness.append(
            [
                view,
                row,
                raised,
                flat,
                peak,
                grad.max(),
                abs(peak - raised),
                abs(peak - flat),
                int(im[row, x[0] : x[-1] + 2].min()),
            ]
        )
    b = np.array([p[1:] for p in brightness if p[0] == view])
    scores = [
        np.median(np.abs(b[:, 3, None] - b[:, 1:3] - shift), axis=0)
        for shift in (0, -1, 1)
    ]
    native.append(
        [
            view,
            first,
            last,
            sep.min(),
            np.median(sep),
            sep.max(),
            np.ptp(uv[:, 1]),
            np.median(b[:, 4]),
            *np.ravel(scores),
        ]
    )
    print(native[-1])
save(
    "other",
    "view first last min_sep median_sep max_sep span_y median_rise raised skin raised_left skin_left raised_right skin_right",
    native,
)
save(
    "gradients",
    "view y raised_x skin_x peak_x rise raised_error skin_error min_level",
    brightness,
)
exterior = extract(
    [
        r
        for r in csv.DictReader(open("evidence/skin-map/held.csv"))
        if r["view"] == "J010"
    ],
    "x y z",
)
d = np.linalg.norm(exterior[:, :2] - np.median(near, axis=0)[:2], axis=1)
use = (d > 0.75) & (d <= 2)
exterior, d = exterior[use], d[use]
pts = exterior[:, None, :] + np.array(
    [[i / 50, k / 50, 0] for i in range(-7, 8) for k in range(-7, 8)]
)


def samples(view):
    return project(view, pts.reshape(-1, 3)).reshape(len(exterior), -1, 2)


def patches(im, coords):
    tile = cv.remap(im, coords.astype("f"), None, cv.INTER_LINEAR)
    tile -= tile.mean(1)[:, None]
    return tile / np.sqrt((tile * tile).sum(1)[:, None] + 1e-8)


master = patches(
    cv.imread("evidence/skin-map/J007.png", 0).astype("f"),
    samples("J007") + origins["J007"] - skin["bounds"]["J007"][:2],
)
shifts = np.array([[a / 4, b / 4] for a in range(-8, 9) for b in range(-8, 9)])
alignments, aligned = [], []
for view in other:
    im = cv.imread(str(out / (view + ".png")), 0).astype("f")
    uv, sheet = project(view, near), project(view, local)
    coords = samples(view)
    valid = np.all((coords >= 2) & (coords < np.array(im.shape[::-1]) - 3), axis=(1, 2))
    valid &= cKDTree(np.vstack((uv, sheet))).query(coords)[0].min(axis=1) > 7
    scores = np.array(
        [(master * patches(im, coords + shift)).sum(1) for shift in shifts]
    )
    for radius in (1.25, 1.5, 2):
        keep = valid & (d <= radius)
        for method in ("median", "mean"):
            objective = getattr(np, method)(scores[:, keep], axis=1)
            best = objective.argmax()
            dx, dy = shifts[best]
            alignments.append(
                [
                    view,
                    radius,
                    method,
                    sum(keep),
                    dx,
                    dy,
                    objective[len(shifts) // 2],
                    objective[best],
                ]
            )
            obs = []
            for row in range(
                int(np.ceil(max(uv[:, 1].min(), sheet[:, 1].min()) + dy)),
                int(np.floor(min(uv[:, 1].max(), sheet[:, 1].max()) + dy)) + 1,
            ):
                raised, flat = cross(uv, row - dy) + dx, cross(sheet, row - dy) + dx
                x = np.arange(
                    int(np.floor(min(raised, flat))) - 4,
                    int(np.ceil(max(raised, flat))) + 4,
                )
                grad = im[row, x + 1] - im[row, x]
                peak = x[np.argmax(grad)] + 0.5
                aligned.append(
                    [
                        view,
                        radius,
                        method,
                        row,
                        raised,
                        flat,
                        peak,
                        grad.max(),
                        abs(peak - raised),
                        abs(peak - flat),
                    ]
                )
                obs.append([abs(peak - raised), abs(peak - flat)])
            alignments[-1].extend([len(obs), *np.median(obs, axis=0)])
save(
    "alignment",
    "view radius method n dx dy before after rows raised_error skin_error",
    alignments,
)
save(
    "aligned",
    "view radius method y raised_x skin_x peak_x rise raised_error skin_error",
    aligned,
)
