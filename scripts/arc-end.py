"""Inspect P10 near station 38. All coordinates are native crop pixels."""

import hashlib, json, csv
from pathlib import Path
import cv2 as cv
import numpy as np

cv.setNumThreads(1)
base = Path("evidence/skin-map")
dest = Path("evidence/arc-end")
dest.mkdir(exist_ok=True)
m = json.loads((base / "model.json").read_text())
t = json.loads(Path("evidence/trace/model.json").read_text())


def save(name, cols, rows):
    with (dest / (name + ".csv")).open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cols.split())
        for row in rows:
            assert len(row) == len(cols.split())
            w.writerow(row)


def project(n, X):
    a = np.array(t["camera"][n])
    q = X @ (a[:, :3] @ np.array(t["basis"]) * t["unit"]).T + (
        a[:, :3] @ t["center"] + a[:, 3]
    )
    v = q[..., :2] / q[..., 2:]
    return (
        v * t["f"] * (1 + t["k"] * (v * v).sum(-1, keepdims=True))
        + [2303.5, 1295.5]
        - np.array(m["bounds"][n][:2])
    )


ims = {}
for row in csv.DictReader((base / "sources.csv").open()):
    n = row["view"]
    if n in m["bounds"]:
        file = base / (n + ".png")
        assert hashlib.sha256(file.read_bytes()).hexdigest() == row["crop_sha256"]
        ims[n] = cv.imread(str(file), 0).astype("f")
five = Path("evidence/five")
texture = next(
    r
    for r in csv.DictReader(open(five / "predictions.csv"))
    if r["size"] == "12"
    and r["cut"] == "0.6"
    and r["model"] == "affine"
    and r["edge"] == "P10"
)
delta = np.array([texture["dx"], texture["dy"]], float)
rays = np.array(json.load(open(five / "viewer.json"))["rays"]["0"])
pt = rays[38, 0] + 0.202 * (rays[38, 1] - rays[38, 0])
for n in ims:
    x, y = project(n, pt) + (delta if n == "J008" else 0)
    a, b = round(x) - 45, round(y) - 30
    q = cv.imread(str(base / (n + ".png")))[b : b + 95, a : a + 90]
    print(n, x, y)
    cv.imwrite(
        str(dest / (n + ".png")),
        cv.resize(q, None, fx=5, fy=5, interpolation=cv.INTER_NEAREST),
    )


def offset(n):
    return delta if n == "J008" else np.zeros(2)


rows = []
picks = []
names = ["J007", "J012", "J015", "J014", "J008"]
for n in names:
    x, y = np.rint(project(n, pt) + offset(n)).astype(int)
    for i in range(-5, 23):
        levels = ims[n][y + i, x - 11 : x + 8]
        rows.append(
            [
                n,
                x,
                y,
                i,
                y + i,
                int(np.min(levels)),
                np.argmin(levels) - 11 + x,
                *levels.astype(int),
            ]
        )
    for threshold in (70, 75, 80, 85, 90, 95, 100):
        yy, xx = np.where(ims[n][y : y + 23, x - 11 : x + 8] < threshold)
        row = yy.max()
        xs = xx[yy == row] + x - 11
        picks.append([n, threshold, np.mean(xs), y + row, np.min(xs), np.max(xs), row])
save(
    "strips",
    "view originx originy dy y minimum minx "
    + " ".join("i%+d" % i for i in range(-11, 8)),
    rows,
)
save("tips", "view threshold x y first last dy", picks)
from scipy.optimize import least_squares


def xy(n, P):
    return project(n, P) + offset(n)


def fit(which, coords):
    def error(P):
        return np.array([xy(n, P) - coords[n] for n in which]).ravel()

    r = least_squares(error, pt)
    assert r.success
    return r.x


table = []
predictions = []
for threshold in (70, 75, 80, 85, 90, 95, 100):
    obs = {r[0]: np.array(r[2:4]) for r in picks if r[1] == threshold}
    for subset in (names[:2], names[:3], names[:4], names):
        point = fit(subset, obs)
        dif = np.array([xy(n, point) - obs[n] for n in names])
        error = np.linalg.norm(dif, axis=1)
        rms = np.sqrt(np.mean(error[: len(subset)] ** 2))
        table.append(
            [threshold, len(subset), *point, rms, *error, *xy("J008", point), *dif[-1]]
        )
        for i, n in enumerate(names):
            predictions.append(
                [threshold, len(subset), n, *xy(n, point), *obs[n], *dif[i], error[i]]
            )
save("fits", "threshold views x y z rms J007 J012 J015 J014 J008 u8 v8 dx8 dy8", table)
save(
    "predicted",
    "threshold views view u v measured_x measured_y dx dy error",
    predictions,
)

from scipy.spatial import cKDTree

A = np.array(t["camera"]["J007"])
eye = (-A[:, :3].T @ A[:, 3] - t["center"]) @ np.array(t["basis"]) / t["unit"]


def rays_at(pixel):
    v = (pixel + np.array(m["bounds"]["J007"][:2]) - [2303.5, 1295.5]) / t["f"]
    q = v.copy()
    for _ in range(8):
        q = v / (1 + t["k"] * (q * q).sum(1, keepdims=True))
    ray = np.c_[q, np.ones(len(q))] @ np.linalg.inv(A[:, :3] @ np.array(t["basis"])).T
    return ray / ray[:, 2:]


height = np.load(base / "depth.npz")["height"]
yy, xx = np.indices(height.shape)
cloud = np.stack([xx * 0.02 - 2.5, yy * 0.02 - 1.8, height / 200], axis=-1)[
    ::3, ::3
].reshape(-1, 3)
cloud = cloud[cloud[:, 2] > -1]


def local(q):
    dist = np.linalg.norm(cloud[:, :2] - q[:2], axis=1)
    use = (dist <= 1.25) & (dist >= 0.35)
    x, y, z = (cloud[use] - q).T
    X = np.c_[np.ones(len(z)), x, y]
    W = np.exp(-2 * (dist[use] / 1.25) ** 2)
    w = W
    for _ in range(4):
        b = np.linalg.lstsq(X * w[:, None], z * w, rcond=None)[0]
        w = W / np.sqrt(1 + ((X @ b - z) / 0.04) ** 2)
    return b


anchor = eye + rays_at(np.array([[380.5, 428]]))[0] * (0.15 - eye[2])
b = local(anchor)


def difference(points):
    vec = (points - eye) / (points[:, 2:] - eye[2])
    return (points[:, 2] - anchor[2] - b[0] - (points[:, :2] - anchor[:2]) @ b[1:]) / (
        1 - vec[:, :2] @ b[1:]
    )


def boundary(n, threshold, above=0):
    x, y = np.rint(xy(n, pt)).astype(int)
    X, Y = np.meshgrid(np.arange(x - 11, x + 8), np.arange(y - above, y + 23))
    mask = ims[n][Y, X] < threshold
    p = np.c_[X[mask], Y[mask]]
    crossings = []
    for delta_xy in ([1, 0], [-1, 0], [0, 1], [0, -1]):
        q = p + delta_xy
        a = ims[n][p[:, 1], p[:, 0]]
        c = ims[n][q[:, 1], q[:, 0]]
        keep = c >= threshold
        crossings.extend(
            p[keep]
            + np.array(delta_xy)
            * ((threshold - a[keep]) / (c[keep] - a[keep]))[:, None]
        )
    return np.array(crossings), Y[mask].max()


solutions = []
best = []
for threshold in (70, 75, 80, 85):
    for span in (3, 6, 23):
        curves = {}
        for n in names:
            line, ymax = boundary(n, threshold)
            curves[n] = line[line[:, 1] >= ymax - span + 0.5]
        curve = curves["J007"]
        u, v = np.meshgrid(
            *[
                np.arange(np.floor(a) - 4, np.ceil(c) + 4.1, 0.5)
                for a, c in zip(curve.min(0), curve.max(0))
            ]
        )
        pixels = np.c_[u.ravel(), v.ravel()]
        pixels = pixels[cKDTree(curve).query(pixels)[0] <= 4]
        points = (
            eye
            + rays_at(pixels)[None]
            * (np.arange(-80, 161)[:, None, None] / 200 - eye[2])
        ).reshape(-1, 3)
        errors = np.zeros((len(points), 0))
        for n in names:
            dist = cKDTree(curves[n]).query(xy(n, points))[0]
            keep = dist <= 4
            points = points[keep]
            errors = np.c_[errors[keep], dist[keep]]
        if len(points) == 0:
            continue
        gap = difference(points)
        worst = errors.max(1)
        i = worst.argmin()
        best.append(
            [
                threshold,
                span,
                *points[i],
                gap[i],
                worst[i],
                *errors[i],
                *xy("J007", points[i]),
            ]
        )
        for tol in (1, 1.5, 2, 2.5, 3, 4):
            keep = worst <= tol
            if not keep.any():
                continue
            cand = points[keep]
            delta_z = gap[keep]
            solutions.append(
                [
                    threshold,
                    span,
                    tol,
                    len(cand),
                    *cand.min(0),
                    *cand.max(0),
                    delta_z.min(),
                    delta_z.max(),
                    min(abs(delta_z)),
                ]
            )
save(
    "slide",
    "threshold span tolerance count xmin ymin zmin xmax ymax zmax min_rel max_rel nearest_sheet",
    solutions,
)
save("best", "threshold span x y z relief worst J007 J012 J015 J014 J008 u7 v7", best)


def trace(th):
    im = ims["J007"]
    right = []
    left = []
    for y in range(414, 429):
        xx = np.flatnonzero(im[y, 372:391] < th) + 372
        x = xx.max()
        right.append([x + (th - im[y, x]) / (im[y, x + 1] - im[y, x]), y])
        x = xx.min()
        if y >= 423:
            left.append([x - (th - im[y, x]) / (im[y, x - 1] - im[y, x]), y])
    bottom = [[x, 428 + (th - im[428, x]) / (im[429, x] - im[428, x])] for x in xx]
    return np.array(right + bottom[::-1] + left[::-1])


sensitivity = []
settings = []
tracks = []
correspondence = []
for th in (70, 75, 80, 85, 90):
    path = trace(th)
    grid = np.arange(-400, 801) / 1000
    T = eye + rays_at(path)[:, None, :] * (grid[None, :, None] - eye[2])
    errs = []
    matches = []
    for n in names[1:]:
        line, _ = boundary(n, th, 6)
        d, i = cKDTree(line).query(xy(n, T))
        errs.append(d)
        matches.append(line[i])
    assert n == "J008"
    raw = project(n, T)
    surfaces = np.array([difference(c) for c in T])
    for label, shift in (
        ("affine", delta),
        ("near", [-8, 0]),
        ("far", [-6.5, -0.5]),
        ("marks", [-5.5, -2.25]),
        ("original", [-6.5, -2]),
        ("omit", [0, 0]),
    ):
        losses = np.max(errs[:3], axis=0)
        if label != "omit":
            losses = np.maximum(losses, cKDTree(line).query(raw + shift)[0])
        j = np.arange(len(path))
        k = losses.argmin(1)
        best_errors = losses[j, k]
        sheet = losses[j, np.abs(surfaces).argmin(1)]
        local_best = surfaces[j, k]
        admissible = losses <= 2
        tip = best_errors[14:-5]
        settings.append(
            [
                th,
                label,
                *shift,
                sum(best_errors[:13] <= 2),
                sum(sheet[:13] <= 2),
                best_errors[:13].max(),
                sheet[:13].min(),
                local_best[0],
                local_best[12],
                best_errors[13],
                best_errors[14],
                tip.min(),
                tip.max(),
                sum(tip <= 2),
                len(tip),
            ]
        )
        for i, p in enumerate(path):
            allowed = surfaces[i, admissible[i]]
            sensitivity.append(
                [
                    th,
                    label,
                    i,
                    *p,
                    grid[k[i]],
                    local_best[i],
                    best_errors[i],
                    sheet[i],
                    min(allowed) if len(allowed) else None,
                    max(allowed) if len(allowed) else None,
                ]
            )
    worst = np.max(errs, axis=0)
    for j, p in enumerate(path):
        r = worst[j]
        k = r.argmin()
        rel = difference(T[j])
        choices = []
        for tol in (1, 1.5, 2, 3):
            ok = rel[r <= tol]
            choices.extend([ok.min(), ok.max()] if len(ok) else [None, None])
        tracks.append(
            [th, j, *p, grid[k], rel[k], r[k], r[abs(rel).argmin()], *choices]
        )
        for i, n in enumerate(names[1:]):
            correspondence.append(
                [th, j, n, *xy(n, T[j, k]), *matches[i][j, k], errs[i][j, k]]
            )
save(
    "turn",
    "threshold index x7 y7 z relief worst sheet min1 max1 min15 max15 min2 max2 min3 max3",
    tracks,
)
save("matches", "threshold index view u v near_x near_y distance", correspondence)

save(
    "settings",
    "threshold registration dx dy early_count sheet_count early_max sheet_min rel414 rel426 miss427 miss428 bottom_min bottom_max bottom_count bottom_n",
    settings,
)
save(
    "sensitivity",
    "threshold registration index x7 y7 z relief worst sheet min2 max2",
    sensitivity,
)
