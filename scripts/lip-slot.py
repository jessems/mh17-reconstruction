"""Compare the apparent P11 silhouette to nearby masked exterior texture."""

from scipy.optimize import least_squares
import csv, json, hashlib, cv2 as cv
import numpy as np
from pathlib import Path

cv.setNumThreads(1)
read = lambda n: json.loads(Path(n + ".json").read_text())
t = read("evidence/trace/model")
d = read("src/cockpit-damage")
tr = read("src/trace")["photos"]
views = ["J007", "J012", "J015", "J014"]
P = read("src/p11-readings")
boxes = {**d["views"], **P["additionalCrops"]}
p = np.array(t["tips"][2])[:, :2]
center = p.mean(axis=0)
u = np.diff(p, axis=0)[0]
u /= np.linalg.norm(u)
R = np.array([u, u[::-1] * [-1, 1]])
poly = {n: np.array(d["outlines"][n]["narrow"]) for n in views[:3]}
poly["J014"] = (
    np.array(tr["J014"]["outline"])
    + tr["J014"]["box"][:2]
    - np.array(boxes["J014"][:2])
)


def rays(n, uv):
    M = np.array(t["camera"][n])
    q = (uv + np.array(boxes[n][:2]) + 0.5 - [2304, 1296]) / t["f"]
    w = q.copy()
    for _ in range(10):
        w = q / (1 + t["k"] * (w * w).sum(-1, keepdims=True))
    a = (
        np.concatenate([w, np.ones_like(w[..., :1])], axis=-1)
        @ M[:, :3]
        @ np.array(t["basis"])
    )
    eye = (-M[:, :3].T @ M[:, 3] - t["center"]) @ np.array(t["basis"]) / t["unit"]
    return eye, a / a[..., 2:]


def slots(X):
    return np.concatenate([(X[..., :2] - center) @ R.T, X[..., 2:]], axis=-1)


def section(n, station, Z):
    e, v = rays(n, poly[n])
    Q = slots(e + v[None] * (Z[:, None, None] - e[2]))
    S = Q[:, :, 0] - station
    D = Q[:, :, 1]
    w = np.roll(S, -1, axis=1)
    val = np.where(S * w <= 0, D - S * (np.roll(D, -1, axis=1) - D) / (w - S), np.nan)
    return np.column_stack(
        (
            np.ma.masked_invalid(val).min(1).filled(np.nan),
            np.ma.masked_invalid(val).max(1).filled(np.nan),
        )
    )


Z = np.arange(-0.32, 0.321, 0.001)


def project(n, W):
    M = np.array(t["camera"][n])
    X = np.concatenate([W[..., :2] @ R + center, W[..., 2:]], axis=-1)
    q = (X @ np.array(t["basis"]).T * t["unit"] + t["center"]) @ M[:, :3].T + M[:, 3]
    w = q[..., :2] / q[..., 2:]
    return (
        w * (1 + t["k"] * (w * w).sum(-1, keepdims=True)) * t["f"]
        + [2303.5, 1295.5]
        - boxes[n][:2]
    )


images = {
    n: cv.imread(
        ("evidence/cockpit/" if n != "J014" else "evidence/p11/") + n + ".png", 0
    ).astype("float32")
    for n in views
}


def sweep():
    y, x = np.mgrid[-0.96:0.97:0.012, -1.06:1.07:0.012]
    q = np.stack([x, y, np.zeros_like(x)], -1)
    q[:, :, 2] = 0.1
    eye, slope = rays("J007", project("J007", q))
    layers = np.arange(-0.2, 0.275, 0.005)
    sel = np.s_[10:-10:5, 10:-10:5]
    mask = {
        n: cv.erode(
            cv.fillPoly(np.ones_like(im, "uint8"), [np.int32(poly[n])], 0),
            np.ones((5, 5), np.uint8),
        )
        for n, im in images.items()
    }
    res = []
    kernel = np.ones((17, 17), np.uint8)

    def avg(A):
        return cv.blur(A, (17, 17))[sel]

    for z in layers:
        q = slots(eye + slope * (z - eye[2]))
        values = []
        valid = []
        mus = []
        var = []
        for n in views:
            xy = np.float32(project(n, q))
            patch = cv.remap(images[n], xy, None, cv.INTER_LINEAR)
            v = cv.remap(mask[n], xy, None, cv.INTER_NEAREST)
            values.append(patch)
            valid.append(cv.erode(v, kernel)[sel] > 0)
            m = avg(patch)
            mus.append(m)
            var.append(np.maximum(0, avg(patch * patch) - m * m))
        scores = []
        for j in range(1, 4):
            cc = (avg(values[0] * values[j]) - mus[0] * mus[j]) / np.sqrt(
                np.maximum(var[0] * var[j], 1)
            )
            scores.append(
                np.where(valid[0] & valid[j] & (var[0] > 25) & (var[j] > 9), cc, -10)
            )
        res.append(np.stack(scores, -1))
    a = np.array(res)
    for count in (2, 3):
        scores = a[..., :count]
        m = scores.mean(-1)
        idx = m.argmax(0)
        v = layers[idx]
        qv = slots(eye + slope[sel] * (v - eye[2])[..., None])
        feat = np.stack(
            [
                qv[..., 0],
                qv[..., 1],
                v,
                m.max(0),
                np.take_along_axis(scores.min(-1), idx[None], axis=0)[0],
                np.where(abs(layers[:, None, None] - v) > 0.045, m, -10).max(0),
            ],
            -1,
        )
        test = (
            (feat[..., 3] > 0.65)
            & (feat[..., 4] > 0.44)
            & (feat[..., 5] > -1)
            & (feat[..., 3] - feat[..., 5] > 0.04)
            & (v > -0.19)
            & (v < 0.26)
        )
        yield count, feat[test]


def surface(feat, reach=0.9, order=1, side=0.47):
    x, y, z = feat[:, :3].T
    ix = (abs(x) < side) & (abs(y) < reach) & (abs(y) > 0.3)
    A = np.stack([x * 0 + 1, x, y, x * x, x * y, y * y], 1)[:, : 3 * order]
    w = np.where(
        y > 0, 1 / np.sqrt((ix & (y > 0)).sum()), 1 / np.sqrt((ix & (y < 0)).sum())
    ) * np.sqrt(ix.sum() / 2)
    p = least_squares(
        lambda v: ((A @ v - z) * w)[ix],
        np.zeros(A.shape[1]),
        loss="soft_l1",
        f_scale=0.025,
    ).x
    return (
        ix,
        p,
        lambda a, b: sum(v * t for v, t in zip(p, [1, a, b, a * a, a * b, b * b])),
    )


def intensity(n, s, Zs, thresholds):
    Y = np.arange(-0.32, 0.322, 0.002)
    q = np.stack(np.broadcast_arrays(s, Y, Zs[:, None]), -1)
    q = np.float32(project(n, q))
    gray = cv.remap(images[n], q, None, cv.INTER_LINEAR)
    for t in thresholds:
        mask = gray < t
        start = (mask[:, 1:]) & (~mask[:, :-1])
        stop = (~mask[:, 1:]) & mask[:, :-1]
        i = np.nanargmin(np.where(start, abs(Y[1:] + 0.14), 100), axis=1)
        j = np.nanargmin(np.where(stop, abs(Y[1:] - 0.14), 100), axis=1)
        sl = np.where(start.any(1), Y[i] + 0.001, np.nan)
        sr = np.where(stop.any(1), Y[j] + 0.001, np.nan)
        yield np.stack((sl, sr), -1)


Zs = Z[::5]
out = Path("evidence/lip-slot")
out.mkdir(exist_ok=True)


def write(name, header, rows):
    with (out / (name + ".csv")).open("w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header.split())
        for row in rows:
            assert len(row) == len(header.split())
            w.writerow(
                [
                    round(float(x), 8) if isinstance(x, (float, np.floating)) else x
                    for x in row
                ]
            )


for row in csv.DictReader(open("evidence/p11/sources.csv")):
    if row["id"] in views:
        assert (
            hashlib.sha256(Path(row["file"]).read_bytes()).hexdigest()
            == row["crop_sha256"]
        )
models = {}
patches = []
fits = []
rows = []
estimates = []
for count, M in sweep():
    for reach in [0.65, 0.8, 0.9]:
        for side in [0.4, 0.47, 0.6]:
            for order in [1, 2]:
                ix, coeff, fn = surface(M, reach=reach, side=side, order=order)
                num = [((M[ix, 1] * sg) > 0).sum() for sg in [-1, 1]]
                assert min(num) >= 3
                key = (count + 1, reach, side, order)
                models[key] = fn
                Fits = M[ix, 2] - fn(M[ix, 0], M[ix, 1])
                fits.append(
                    [
                        *key,
                        *num,
                        *coeff,
                        *([""] * (6 - len(coeff))),
                        np.median(abs(Fits)),
                        np.max(abs(Fits)),
                    ]
                )
                if key == (4, 0.9, 0.47, 1):
                    main = fn
                    sample = M[ix]
    patches.extend([[count + 1, *row] for row in M])
write("texture", "n_views station across z mean_cc weakest_cc rival_cc", patches)
write(
    "models",
    "n_views reach half_length degree upper_n lower_n offset along across xx xy yy median_abs max_abs",
    fits,
)
details = {}
for station in np.round(np.arange(-0.3, 0.301, 0.1), 2):
    sets = {"outline": np.array([section(n, station, Zs) for n in views])}
    thresholds = [75, 100, 125, 150]
    samples = np.array([list(intensity(n, station, Zs, thresholds)) for n in views])
    for j, label in enumerate(thresholds):
        sets[str(label)] = samples[:, j]
    for method, a in sets.items():
        for omit in [-1, 0, 1, 2, 3]:
            b = a if omit < 0 else np.delete(a, omit, axis=0)
            spread = b.std(0)
            if not np.isfinite(spread).any(0).all():
                continue
            idx = np.nanargmin(spread, 0)
            x = b.mean(0)[idx, [0, 1]]
            z = Zs[idx]
            rough = spread[idx, [0, 1]]
            trend = main(station, x)
            residual = z - trend
            difference = residual[1] - residual[0]
            label = "none" if omit < 0 else views[omit]
            rows.append(
                [station, method, label, *x, *z, *rough, *trend, *residual, difference]
            )
            if station == 0 and method == "outline" and omit == -1:
                for key, fn in models.items():
                    r = z - fn(station, x)
                    estimates.append([*key, *r, r[1] - r[0]])
            if method == "outline" and omit == -1:
                points = np.column_stack((np.repeat(station, 2), x, z))
                details[str(station + 0.0)] = dict(
                    points=points.tolist(),
                    surface=trend.tolist(),
                    projected={n: project(n, points).tolist() for n in views},
                )
write(
    "sections",
    "station method omitted upper_across lower_across upper_z lower_z upper_sd lower_sd upper_reference lower_reference upper_offset lower_offset difference",
    rows,
)
write(
    "sensitivity",
    "n_views reach half_length degree upper_offset lower_offset difference",
    estimates,
)
model = dict(
    profiles=details,
    crops={n: boxes[n] for n in views},
    outline={n: poly[n].tolist() for n in views},
    patches=sample[:, :3].tolist(),
    basis=R.tolist(),
    center=center.tolist(),
)
(out / "model.json").write_text(json.dumps(model, indent=2, allow_nan=False) + "\n")

# Individually verify the distorted image projections back against
# the original polygons, and show the effect of removing local relief.
checks = []
for key, record in details.items():
    measured = np.array(record["points"])
    ref = measured.copy()
    ref[:, 2] = record["surface"]
    for n in views:
        for mode, X in [("edge", measured), ("surface", ref)]:
            uv = project(n, X)
            origin, ray = rays(n, uv)
            back = slots(origin + ray * (X[:, 2:] - origin[2]))
            assert np.max(abs(X - back)) < 1.0e-6
            for j, q in enumerate(uv):
                checks.append(
                    [
                        key,
                        n,
                        ["upper", "lower"][j],
                        mode,
                        *q,
                        cv.pointPolygonTest(np.float32(poly[n]), tuple(q), True),
                    ]
                )
write("projection", "station view side model x y signed_inside_px", checks)
