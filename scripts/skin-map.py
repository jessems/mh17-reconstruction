"""Dense exterior texture check on the July sill. Run from project root."""

from pathlib import Path
import json, numpy as np, csv, zipfile, cv2 as cv, hashlib

cv.setNumThreads(1)
t = json.load(open("evidence/trace/model.json"))
src = json.load(open("src/cockpit-damage.json"))
views = ["J007", "J012", "J015", "J014"]
import argparse, os

root = Path(os.environ.get('MH17_RESEARCH', 'research'))
cli = argparse.ArgumentParser()
cli.add_argument(
    "--archive",
    type=Path,
    default=next((root / "flickr/reserve").glob("2014-07-23-site-*.zip"),
                 root / "flickr/reserve/2014-07-23-site-verified-members.zip"),
)
args = cli.parse_args()
out = root / "skin-map"
out.mkdir(exist_ok=True, parents=True)
dest = Path("evidence/skin-map")
dest.mkdir(exist_ok=True)


def save(name, head, rows):
    with (dest / (name + ".csv")).open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head.split())
        for row in rows:
            assert len(row) == len(head.split())
            w.writerow(row)


def project(n, X):
    m = np.array(t["camera"][n])
    A = m[:, :3] @ np.array(t["basis"]) * t["unit"]
    o = m[:, :3] @ t["center"] + m[:, 3]
    q = X @ A.T + o
    v = q[..., :2] / q[..., 2:]
    return v * t["f"] * (1 + t["k"] * (v * v).sum(-1, keepdims=True)) + [2303.5, 1295.5]


lo = np.array([-2.5, -1.8])
hi = np.array([3.9, 3])
corners = np.array(
    [[x, y, z] for x in [lo[0], hi[0]] for y in [lo[1], hi[1]] for z in [-0.55, 0.55]]
)


def extract(photos):
    index = {r["view"]: r for r in csv.DictReader(open("evidence/trace/sources.csv"))}
    data = {}
    with zipfile.ZipFile(args.archive) as z:
        for n in photos:
            e = index[n]
            raw = z.read(e["original"])
            assert hashlib.sha256(raw).hexdigest() == e["original_sha256"]
            im = cv.imdecode(np.frombuffer(raw, np.uint8), cv.IMREAD_COLOR)
            coords = project(n, corners)
            x, y = np.floor(coords.min(0)).astype(int) - 10
            r, b = np.ceil(coords.max(0)).astype(int) + 10
            x = max(0, x)
            y = max(0, y)
            r = min(4608, r)
            b = min(2592, b)
            file = out / (n + ".png")
            cv.imwrite(str(file), im[y:b, x:r])
            print(n, x, y, r, b)
            data[n] = [int(a) for a in (x, y, r, b)]
            sources.append(
                [
                    n,
                    e["original"],
                    e["original_sha256"],
                    x,
                    y,
                    r,
                    b,
                    hashlib.sha256(file.read_bytes()).hexdigest(),
                ]
            )
            if n in views:
                (dest / file.name).write_bytes(file.read_bytes())
    return data


sources = []
bounds = extract(views)
extra = extract(["J008", "J010", "J013", "J060"])
save(
    "sources", "view filename source_sha256 left top right bottom crop_sha256", sources
)
images = [cv.imread(str(out / (n + ".png")), 0).astype(np.float32) for n in views]
S = 50
Y, X = np.mgrid[:240, :320] / S
XYZ = np.dstack([X + lo[0], Y + lo[1], X * 0])
Mat = {}
for n in views:
    m = np.array(t["camera"][n])
    Mat[n] = np.c_[
        m[:, :3] @ np.array(t["basis"]) * t["unit"], m[:, :3] @ t["center"] + m[:, 3]
    ].astype(np.float32)


def grid(n, z):
    a = Mat[n]
    y, x = np.ogrid[:240, :320]
    u, w, d = [
        (x.astype("f") / S + lo[0].astype("f")) * i
        + (y.astype("f") / S + lo[1].astype("f")) * j
        + k * np.float32(z)
        + p
        for i, j, k, p in a
    ]
    u /= d
    w /= d
    b = t["f"] * (1 + t["k"] * (u * u + w * w))
    return np.dstack(
        [u * b + (2303.5 - bounds[n][0]), w * b + (1295.5 - bounds[n][1])]
    ).astype("f")


def warp(n, z, im):
    return cv.remap(im, grid(n, z), None, cv.INTER_LINEAR)


pairs = [(0, 2), (1, 3), (0, 3), (1, 2), (0, 1), (2, 3)]


def run(size):
    def blur(im):
        return cv.blur(im, (size, size))

    zs = np.arange(-40, 41) / 100
    res = []
    for z in zs:
        ims = [warp(n, z, im) for n, im in zip(views, images)]
        mean = [blur(im) for im in ims]
        std = [
            np.sqrt(np.maximum(0, blur(im * im) - mu * mu) + 2**2)
            for im, mu in zip(ims, mean)
        ]
        res.append(
            np.array(
                [
                    (blur(ims[i] * ims[j]) - mean[i] * mean[j]) / (std[i] * std[j])
                    for i, j in pairs
                ]
            )
        )
    vals = np.stack(res)
    ids = vals.argmax(0)
    heights = zs[ids]
    strength = vals.max(0)
    rival = np.maximum.reduce(
        [np.where(abs(i - ids) > 8, val, -1) for i, val in enumerate(vals)]
    )
    np.savez(out / f"m{size}.npz", h=heights, s=strength, d=strength - rival)


# extra masks manually cover J014 openings
hidden = [
    [[68, 148], [79, 125], [84, 103], [94, 101], [107, 161], [106, 182], [91, 174]],
    [[79, 196], [96, 190], [102, 220], [93, 226], [82, 218]],
    [[149, 172], [161, 170], [180, 218], [156, 221], [148, 202]],
]


def masks():
    ms = []
    for n, im in zip(views, images):
        imask = np.ones(im.shape, np.uint8)
        p = (
            [
                np.array(poly) + np.array(src["views"][n][:2]) - bounds[n][:2]
                for poly in src["outlines"][n].values()
            ]
            if n != "J014"
            else [np.array(h) for h in hidden]
        )
        for a in p:
            cv.fillPoly(imask, [np.int32(a)], 0)
        ms.append(cv.distanceTransform(imask, cv.DIST_L2, 5))
    return ms


def safe():
    ms = masks()
    return np.stack(
        [
            np.minimum.reduce(
                [
                    cv.remap(im, grid(n, z), None, cv.INTER_NEAREST)
                    for n, im in zip(views, ms)
                ]
            )
            for z in np.arange(-40, 41) / 100
        ]
    )


def select(external, w=15, p=0, cut=0.55, g=0.08, d=0.05, margin=4):
    b = np.load(out / f"m{w}.npz")
    hz, sc, diff = [b[k][p * 2 : p * 2 + 2] for k in ["h", "s", "d"]]
    valid = (
        (sc.min(0) >= cut)
        & (diff.min(0) >= g)
        & (abs(hz[0] - hz[1]) <= d + 1e-7)
        & (abs(hz).max(0) < 0.4)
    )
    y, x = np.indices(valid.shape)
    for z in hz:
        valid &= external[np.int32(np.rint(z * 100)) + 40, y, x] > margin
    return hz.mean(0), valid, hz


def targets():
    m = json.load(open("evidence/lip-top/model.json"))["gradient"]
    a = np.array(m["xyz"])[m["focus"]]
    b = np.array(
        [
            [float(r[k]) for k in "xyz"]
            for r in csv.DictReader(open("evidence/lip-lower/profiles.csv"))
            if r["threshold"] == "80"
        ]
    )
    v = json.load(open("evidence/lip-slot/model.json"))["profiles"]["0.0"]
    tips = np.array(t["tips"][2])[:, :2]
    u = tips[1] - tips[0]
    u /= np.linalg.norm(u)
    P = np.array(v["points"])
    P[:, :2] = P[:, :2] @ np.array([u, u[::-1] * [-1, 1]]) + tips.mean(0)
    return dict(P10=a, lower=b, upper11=P[:1], lower11=P[1:])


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


def held(Q):
    checks = []
    summary = []
    shots = list(extra)
    tiles = [cv.imread(str(out / (n + ".png")), 0).astype("f") for n in shots]
    M = np.array(t["camera"]["J007"])
    eye = (-M[:, :3].T @ M[:, 3] - t["center"]) @ np.array(t["basis"]) / t["unit"]
    # Hold a J007 sample window fixed while moving it along the rays.
    P = (
        Q[:, None, :]
        + np.array([[i / 50, j / 50, 0.0] for j in range(-7, 8) for i in range(-7, 8)])[
            None
        ]
    )

    def sample(n, A, im, b):
        cm = project(n, A) - b[:2]
        valid = np.all((cm >= 0) & (cm < np.array(im.shape[::-1]) - 1), axis=(1, 2))
        z = cv.remap(im, cm.astype("f"), None, cv.INTER_LINEAR)
        z[~valid] = np.nan
        z -= z.mean(1)[:, None]
        return z / np.sqrt((z * z).sum(1)[:, None] + 1e-8)

    master = sample("J007", P, images[0], bounds["J007"])
    for n, im in zip(shots, tiles):
        stat = []
        for depth in [0, Q[:, 2], -Q[:, 2]]:
            q = eye + (P - eye) * (
                (np.broadcast_to(depth, (len(P),))[:, None, None] - eye[2])
                / (P[:, :, 2:] - eye[2])
            )
            tile = sample(n, q, im, extra[n])
            stat.append((tile * master).sum(1))
        u = np.stack(stat).T
        for i, (pt, scores) in enumerate(zip(Q, u)):
            if np.isfinite(scores).all():
                checks.append([n, i, *pt, *scores])
        for group, idx in [
            ("all", Q[:, 0] > -9),
            ("high", Q[:, 2] > 0.12),
            ("bottom", (Q[:, 1] > 2.2)),
            ("low", Q[:, 2] < -0.06),
        ]:
            idx &= np.isfinite(u).all(1)
            summary.append(
                [
                    n,
                    group,
                    idx.sum(),
                    *np.median(u[idx], 0),
                    (u[idx, 1] > u[idx, 0]).sum(),
                ]
            )
    save("held", "view sample x y z flat estimated opposite", checks)
    save("checks", "view region count flat estimated opposite improved", summary)


# Run each partition of four cameras into disjoint pairs. Match quality
# and mask conditions are applied after finding each pair's best depth.
clear = safe()
y, x = np.indices(XYZ.shape[:2])
anchors = targets()
model = dict(
    bounds=bounds,
    polys=t["polys"]["J007"],
    regions={},
    reference=t["points"],
    partitions=[],
)
controls = []
sections = []
sensitivity = []
reference = []
rims = []
for w in (15, 9, 21):
    run(w)
    external = np.array(
        [
            cv.erode(
                a,
                np.ones((w, w), np.uint8),
                borderType=cv.BORDER_CONSTANT,
                borderValue=0,
            )
            for a in clear
        ]
    )
    for p in range(3):
        for margin in [4, 2, 7]:
            z, valid, hz = select(external, w, p, margin=margin)
            grid3 = np.dstack([XYZ[:, :, :2], z])
            fitgrid = grid3[valid & (x % 3 == 0) & (y % 3 == 0)]
            main = (w, p, margin) == (15, 0, 4)
            if margin == 4 and w == 15:
                model["partitions"].append(int(valid.sum()))
            for y0 in [-1.3, 2.45]:
                for shift in [-0.1, 0, 0.1]:
                    xx = np.array([-1.5, 1, 3.35]) + shift
                    med = []
                    counts = []
                    for x0 in xx:
                        region = z[
                            (abs(XYZ[:, :, 0] - x0) < 0.20)
                            & (abs(XYZ[:, :, 1] - y0) < 0.2)
                            & valid
                        ]
                        med.append(np.median(region) if len(region) else None)
                        counts.append(len(region))
                    sag = (
                        med[1] - np.interp(xx[1], xx[::2], med[::2])
                        if min(counts) > 0
                        else None
                    )
                    sections.append([w, p, margin, y0, shift, *counts, *med, sag])
            for k, Q in anchors.items():
                q = np.median(Q, axis=0)
                for rad, degree in [(1.0, 1), (1.25, 1), (1.5, 1), (1.5, 2)]:
                    vals = plane(fitgrid, q, rad, degree, 0.35)
                    sensitivity.append(
                        [w, p, margin, k, rad, degree, *q, *(vals or [None] * 5)]
                    )
                    if main and (rad, degree) == (1.25, 1):
                        assert vals[2] > 0
                        projections = {
                            n: (project(n, Q) - bounds[n][:2]).tolist() for n in views
                        }
                        model["regions"][k] = dict(
                            points=Q.tolist(),
                            median=q.tolist(),
                            projected=projections,
                            residual=vals[0],
                            surface=q[2] - vals[0],
                        )
                        for j, pt in enumerate(Q):
                            s = plane(fitgrid, pt, rad, degree, 0.35)
                            rims.append([k, j, *pt, *(s or [None] * 5)])
            if not main:
                continue
            sampled = grid3[valid & (x % 10 == 5) & (y % 10 == 5)]
            held(sampled)
            for j, q in enumerate(sampled):
                fit = plane(fitgrid, q, 1.25, 1, 0.35)
                if fit:
                    controls.append([j, *q, *fit])
            for k in src["controls"]:
                pt = np.array(t["points"][k])
                a = z[(np.linalg.norm(XYZ[:, :, :2] - pt[:2], axis=2) <= 0.12) & valid]
                reference.append(
                    [
                        k,
                        *pt,
                        len(a),
                        np.median(a) if len(a) else None,
                        np.median(a) - pt[2] if len(a) else None,
                    ]
                )
            # All retained heights are on a 0.005 spacing grid. -32768 marks no estimate.
            np.savez_compressed(
                dest / "depth.npz",
                height=np.where(valid, np.rint(200 * z), -32768).astype("i2"),
                pairHeights=np.int8(np.rint(100 * hz)),
            )
            rows, cols = np.nonzero(valid & (x % 2 == 0) & (y % 2 == 0))
            q = grid3[rows, cols]
            uv = project("J007", q) - bounds["J007"][:2]
            gray = cv.remap(
                images[0], uv[:, None].astype("f"), None, cv.INTER_LINEAR
            ).ravel()
            model["cloud"] = (
                np.column_stack((cols, rows, np.rint(200 * q[:, 2]), np.rint(gray)))
                .astype(int)
                .tolist()
            )
            model["grid"] = [*lo, 1 / S, 1 / 200]
            model["profiles"] = []
            for y0 in [-1.3, 2.45]:
                row = []
                for x0 in np.arange(-2.3, 3.81, 0.1):
                    use = (
                        valid
                        & (abs(XYZ[:, :, 0] - x0) < 0.05)
                        & (abs(XYZ[:, :, 1] - y0) < 0.2)
                    )
                    row.append(
                        [
                            round(float(x0), 2),
                            float(np.median(z[use])) if use.any() else None,
                        ]
                    )
                model["profiles"].append(row)

save(
    "sections",
    "window pairing margin y shift nleft nmid nright left mid right rise",
    sections,
)
save(
    "surfaces",
    "window pairing margin name radius degree x y z residual median_abs_error hull_margin nearest count",
    sensitivity,
)
save(
    "rims", "name index x y z residual median_abs_error hull_margin nearest count", rims
)
save(
    "controls",
    "index x y z residual median_abs_error hull_margin nearest count",
    controls,
)
save("reference", "name x y z count median difference", reference)


# Test whether moving the whole J008 projection by the apparent edge miss
# also improves matching exterior patches, using the same grid as the checks.
def shift_test():
    data = json.load(open("evidence/lip-top/model.json"))["gradient"]
    observed = {}
    for row in csv.DictReader(open("evidence/p10/sources.csv")):
        n = row["view"]
        if n not in ("J008", "J014"):
            continue
        if n == "J008":
            bounds[n] = extra[n]
            (dest / "J008.png").write_bytes((out / "J008.png").read_bytes())
            for r in model["regions"].values():
                r["projected"][n] = (
                    project(n, np.array(r["points"])) - bounds[n][:2]
                ).tolist()
        shift = np.array([int(row["x0"]), int(row["y0"])]) - bounds[n][:2]
        q = data["views"][n]
        assert np.allclose(
            np.array(q["pred"])[data["focus"]] + shift,
            model["regions"]["P10"]["projected"][n],
            atol=0.001,
        )
        observed[n] = (np.array(q["observed"]) + shift).tolist()
    model["observed"] = observed
    delta = np.median(
        np.array(observed["J008"]) - model["regions"]["P10"]["projected"]["J008"],
        axis=0,
    )
    Q = sampled
    P = (
        Q[:, None, :]
        + np.array([[i / 50, j / 50, 0.0] for j in range(-7, 8) for i in range(-7, 8)])[
            None
        ]
    )

    def score(n, offsets):
        im = cv.imread(str(out / (n + ".png")), 0).astype("f")
        grid = project(n, P) - bounds[n][:2] + offsets
        valid = np.all((grid >= 0) & (grid < np.array(im.shape[::-1]) - 1), axis=(1, 2))
        tile = cv.remap(im, grid.astype("f"), None, cv.INTER_LINEAR)
        tile[~valid] = np.nan
        tile -= tile.mean(1)[:, None]
        return tile / np.sqrt((tile * tile).sum(1)[:, None] + 1e-8)

    master = score("J007", 0)
    multipliers = np.arange(-2, 2.01, 0.25)
    scores = np.array([(master * score("J008", delta * k)).sum(1) for k in multipliers])
    dist = np.linalg.norm(Q[:, :2] - model["regions"]["P10"]["median"][:2], axis=1)
    rows = []
    for rad in (1, 1.25, 1.5, 2, 10):
        keep = (dist <= rad) & np.isfinite(scores).all(0)
        for factor, v in zip(multipliers, scores):
            rows.append(
                [
                    rad,
                    factor,
                    *(factor * delta),
                    keep.sum(),
                    np.median(v[keep]),
                    v[keep].mean(),
                    (v[keep] > scores[8, keep]).sum(),
                ]
            )
    save("shift", "radius multiplier dx dy count median mean improved", rows)

    # Estimate translation using only the extrapolated exterior texture.
    # Use a common footprint for every translation and both depth hypotheses.
    im = cv.imread(str(out / "J008.png"), 0).astype("f")
    M = np.array(t["camera"]["J007"])
    eye = (-M[:, :3].T @ M[:, 3] - t["center"]) @ np.array(t["basis"]) / t["unit"]

    def flatten(P, z=0):
        return eye + (P - eye) * ((z - eye[2]) / (P[..., 2:] - eye[2]))

    def uv(P):
        return project("J008", P) - bounds["J008"][:2]

    G = np.stack([uv(P), uv(flatten(P))])
    keep = np.all((G >= 10) & (G < np.array(im.shape[::-1]) - 11), axis=(0, 2, 3))
    G = G[:, keep].astype("f")

    def corr(grid):
        tiles = cv.remap(im, grid, None, cv.INTER_LINEAR)
        tiles -= tiles.mean(1)[:, None]
        return (tiles * master[keep]).sum(1) / np.sqrt((tiles * tiles).sum(1) + 1e-8)

    shifts = np.array(
        [[i / 2, j / 2] for j in range(-20, 21) for i in range(-20, 21)], dtype="f"
    )
    response = np.array([[corr(grid + offset) for offset in shifts] for grid in G])
    zero = np.where((shifts == 0).all(1))[0][0]
    inner = dist[keep] <= 1.25
    # Compare P10 normal distances and the held-out lower edge after mapping.
    arc = np.array(model["regions"]["P10"]["points"])
    peaks = np.array(observed["J008"])
    normals = uv(arc) - peaks
    normals /= np.linalg.norm(normals, axis=1)[:, None]

    def miss(points, offset):
        return np.median(np.abs(((uv(points) + offset - peaks) * normals).sum(1)))

    src8 = next(
        row
        for row in csv.DictReader(open("evidence/rear-lower/sources.csv"))
        if row["view"] == "J008"
    )
    edge = (
        np.array(json.load(open("evidence/lip-lower/model.json"))["J008"]["edge"])
        + [int(src8["x"]), int(src8["y"])]
        - bounds["J008"][:2]
    )
    lower = np.array(model["regions"]["lower"]["points"])
    rows = [
        r
        for r in csv.DictReader(open("evidence/lip-lower/held.csv"))
        if r["withheld"] == "J008" and r["threshold"] == "80"
    ]
    lower = flatten(lower, np.array([float(r["z"]) for r in rows])[:, None])

    def lowmiss(offset):
        return np.min(
            np.linalg.norm(uv(lower)[:, None] + offset - edge[None], axis=-1), axis=1
        )

    assert np.allclose(
        lowmiss(0), [float(r["withheld_miss_px"]) for r in rows], atol=0.001
    )

    def recheck(offset, sigma):
        # Re-read contrast with the probe centred on the translated prediction.
        steps = np.arange(-17, 17.1, 0.25)
        xy = uv(arc)[:, None] + offset + steps[None, :, None] * normals[:, None]
        tile = cv.remap(
            cv.GaussianBlur(im, (0, 0), sigma), xy.astype("f"), None, cv.INTER_LINEAR
        )
        diff = tile[:, 16:] - tile[:, :-16]
        best = steps[8:-8][diff.argmax(1)]
        return best, diff[:, 60], uv(arc) + offset + best[:, None] * normals

    results = []
    trials = []
    for rad in (1.25, 1.5, 2):
        train = dist[keep] > rad
        for name, grid in zip(["estimated", "flat"], response):
            for method, fn in [
                ("mean", np.mean),
                ("median", np.median),
                ("fixed", np.mean),
            ]:
                scores = fn(grid[:, train], axis=1)
                idx = zero if method == "fixed" else scores.argmax()
                offset = shifts[idx]
                results.append(
                    [
                        rad,
                        name,
                        method,
                        *offset,
                        train.sum(),
                        scores[idx],
                        inner.sum(),
                        np.median(grid[idx, inner]),
                        grid[idx, inner].mean(),
                        (grid[idx, inner] > grid[zero, inner]).sum(),
                        miss(arc, offset),
                        miss(flatten(arc, model["regions"]["P10"]["surface"]), offset),
                        np.median(lowmiss(offset)),
                        np.median(abs(recheck(offset, 1.3)[0])),
                    ]
                )
                if rad == 1.5 and name == "estimated" and method in ("mean", "fixed"):
                    if method == "mean":
                        model["translation"] = offset.tolist()
                        model["shiftPeaks"] = recheck(offset, 1.3)[2].tolist()
                        model["lowTest"] = uv(lower).tolist()
                        model["lowEdge"] = edge.tolist()
                    for sigma in [0.8, 1.3, 2]:
                        steps, contrast, xy = recheck(offset, sigma)
                        for j in range(9):
                            trials.append(
                                [
                                    method,
                                    sigma,
                                    j + 24,
                                    *offset,
                                    steps[j],
                                    contrast[j],
                                    *xy[j],
                                ]
                            )
    save("reread", "alignment sigma index dx dy normal_shift contrast x y", trials)
    save(
        "registration",
        "exclude depth objective dx dy training train_score tested test_median test_mean improved P10_normal P10_local_normal lower_dist P10_reread",
        results,
    )


shift_test()

(dest / "model.json").write_text(
    json.dumps(model, allow_nan=False, separators=(",", ":")) + "\n"
)
