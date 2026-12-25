"""Test a dark speck above the previously measured pale corner inside P10."""

from pathlib import Path
import csv, json, hashlib
import cv2 as cv
import numpy as np
from scipy.optimize import least_squares, linprog

cv.setNumThreads(1)
out = Path("evidence/rear-p10")
out.mkdir(exist_ok=True)


def table(name, columns, rows):
    with (out / (name + ".csv")).open("w", newline="") as fp:
        w = csv.writer(fp, lineterminator="\n")
        w.writerow(columns.split())
        w.writerows(rows)


def read(p):
    return json.loads(Path(p + ".json").read_text())


t = read("evidence/trace/model")
jig = read("evidence/jig-tips/model")["views"]
data = read("src/p10-readings")
off = data["crops"]
d = read("src/cockpit-damage")
u = t["unit"]
B = np.array(t["basis"])
center = np.array(t["center"])
f = t["f"]
k = t["k"]
principal = np.array([2304, 1296]) - 0.5
source = {r["view"]: r for r in csv.DictReader(Path("evidence/p10/sources.csv").open())}
images = {}
for n in off:
    fn = Path("evidence/p10") / (n + ".png")
    assert hashlib.sha256(fn.read_bytes()).hexdigest() == source[n]["sha256"]
    images[n] = cv.imread(str(fn), 0).astype(float)
for n in jig:
    images[n] = cv.imread("evidence/jig-tips/" + n + ".png", 0).astype(float)


def camera(n):
    m = np.array(t["camera"][n])
    return np.c_[u * m[:, :3] @ B, m[:, :3] @ center + m[:, 3]]


def project(n, x):
    if n in jig:
        q = np.array(jig[n]["camera"]) @ np.r_[x, 1]
        return q[:2] / q[2] - jig[n]["box"][:2]
    v = camera(n) @ np.r_[x, 1]
    a = v[:2] / v[2]
    return a * f * (1 + k * a @ a) + principal - off[n][:2]


def fit(obs):
    fun = lambda x: np.hstack([project(n, x) - a for n, a in obs.items()])
    best = least_squares(fun, [-0.9, -0.4, -0.3])
    return best.x, np.linalg.norm(best.fun.reshape(-1, 2), axis=1)


# Intersect the convex hulls of the undistorted pixel boxes.
def depth(obs, b):
    mat = []
    for n, xy in obs.items():
        m = camera(n)
        q = (
            xy
            + b * np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]])
            + off[n][:2]
            - principal
        ) / f
        r = q.copy()
        for _ in range(10):
            r = q / (1 + k * (r * r).sum(1, keepdims=True))
        a = np.c_[r, np.ones(4)]
        mat.extend(-np.cross(a, np.roll(a, -1, axis=0)) @ m)
        mat.append(-m[2])
    Q = np.array(mat)
    vals = []
    for sign in [1, -1]:
        sol = linprog([0, 0, sign], Q[:, :3], -Q[:, 3], bounds=(None, None))
        if not sol.success:
            assert sol.status == 2
            return [None, None]
        vals.append(sol.x[2])
    return vals


def peaks(I, s):
    score = cv.GaussianBlur(I, (0, 0), s * 3) - cv.GaussianBlur(I, (0, 0), s)
    y, x = np.where((cv.dilate(score, np.ones((5, 5))) == score) & (score > 0))
    return np.c_[x, y], score[y, x]


def nearest(n, xy, s, cut=0):
    z, r = peaks(images[n], s)
    ok = r >= cut
    if not ok.any():
        return None, None, None
    v = z[ok]
    scores = r[ok]
    dist = np.linalg.norm(v - xy, axis=1)
    idx = dist.argmin()
    return v[idx], scores[idx], dist[idx]


# The first two locations were selected by inspection, then centred on a
# difference-of-Gaussians peak in each crop. No target enters the camera fits.
pick = {"J007": np.array([83, 56]), "J012": np.array([52, 42])}
A = dict(zip(data["views"][:3], np.array(data["marks"]["A"][:3])))
x, miss = fit(pick)
corner, _ = fit(A)
assert abs(corner[2] + 0.2513825) < 1e-5
table(
    "depth",
    "box_halfwidth_px S_min S_max A_min A_max",
    [
        [b, *depth(pick, b), *depth(A, b)]
        for b in [0.5, 1.0, 1.5, 2.5, 4.0, 6.0, 8.0, 10.0]
    ],
)
records = []
for s in [1, 1.25, 1.5, 1.75, 2, 2.25, 2.5, 3]:
    p = [nearest(n, a, s) for n, a in pick.items()]
    if all(d <= 4 for _, _, d in p):
        loc, err = fit({n: f[0] for n, f in zip(pick, p)})
        records.append(
            [s, *[v for point, score, _ in p for v in [*point, score]], *loc, *err]
        )
    else:
        records.append(
            [
                s,
                *[
                    v
                    for point, score, d0 in p
                    for v in ([*point, score] if d0 <= 4 else [""] * 3)
                ],
                *[""] * 5,
            ]
        )
table(
    "scales",
    "sigma J007_x J007_y J007_score J012_x J012_y J012_score x y depth miss_J007 miss_J012",
    records,
)
rows = []
for n in images:
    p = project(n, x)
    r, val, dist = nearest(n, p, 1.5, 10)
    within = ""
    if n in d["views"]:
        outline = (
            np.array(d["outlines"][n]["top"]) + d["views"][n][:2] - np.array(off[n][:2])
        )
        within = cv.pointPolygonTest(np.float32(outline), tuple(p), True)
    o = off[n][:2] if n in off else jig[n]["box"][:2]
    rows.append([n, *p, *o, within, *r, val, dist])
table(
    "views",
    "view crop_x crop_y offset_x offset_y inside_rim_px nearest_x nearest_y peak_score distance_px",
    rows,
)
# Repeat across all positive dark peaks of the second crop. The choice of
# the outlined area and cutoff is a search condition, not calibrated evidence.
rows = []
n = "J012"
outline = np.array(d["outlines"][n]["top"]) + d["views"][n][:2] - np.array(off[n][:2])
for s in [1.0, 1.5, 2.0]:
    pts, intens = peaks(images[n], s)
    for y, score in zip(pts, intens):
        inside = cv.pointPolygonTest(np.float32(outline), tuple(map(float, y)), True)
        if score < 5 or inside < 0:
            continue
        q, e = fit({"J007": pick["J007"], "J012": y})
        rows.append([s, *y, score, inside, *q, *e])
table(
    "alternatives",
    "sigma J012_x J012_y score inside_rim_px x y depth miss_J007 miss_J012",
    rows,
)
(out / "model.json").write_text(
    json.dumps(
        dict(
            speck=x.tolist(),
            corner=corner.tolist(),
            miss=miss.tolist(),
            predictions={n: project(n, x).tolist() for n in images},
        ),
        indent=2,
    )
    + "\n"
)


# Constrain both candidates to the prior least-squares depth of A.
def same_depth(xy):
    q = np.r_[xy, corner[2]]
    return np.hstack([project(n, q) - a for n, a in pick.items()])


common = least_squares(same_depth, x[:2])
q = np.r_[common.x, corner[2]]
table(
    "same-depth",
    "x y depth miss_J007 miss_J012 J015_x J015_y",
    [[*q, *np.linalg.norm(common.fun.reshape(-1, 2), axis=1), *project("J015", q)]],
)
# Native photographs plus a vector overlay, with no interpolation in the data.
import base64

svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 398" width="1160" height="398"><rect width="1160" height="398" fill="#0b1a26"/><g font-family="sans-serif" fill="#e7f2f5">'
]
for i, (n, left, top) in enumerate(
    [("J007", 32, 29), ("J012", 2, 2), ("J015", 37, 5), ("nlr64", 7, 33)]
):
    ox = 15 + i * 286
    path = Path("evidence") / ("jig-tips" if n in jig else "p10") / (n + ".png")
    img = base64.b64encode(path.read_bytes()).decode()
    h, w = images[n].shape
    svg.append(
        f'<text x="{ox}" y="29" font-size="20">{n} · {"pair" if i < 2 else "prediction"}</text><svg x="{ox}" y="46" width="270" height="216" viewBox="{left} {top} 100 80" overflow="hidden"><image width="{w}" height="{h}" href="data:image/png;base64,{img}"/>'
    )
    for c, pos in [("#ffb65c", x), ("#55ffcc", corner)]:
        a, b = project(n, pos) + 0.5
        svg.append(
            f'<circle cx="{a}" cy="{b}" r="5.5" stroke="#172737" fill="none" stroke-width="1.35"/><circle cx="{a}" cy="{b}" r="5.5" stroke="{c}" fill="none" stroke-width=".75"/>'
        )
    svg.append("</svg>")
svg.extend(
    [
        '<text x="15" y="299" fill="#ffb65c" font-size="18">Orange · possible speck S from J007 and J012</text>',
        '<text x="575" y="299" fill="#55ffcc" font-size="18">Green · earlier corner A from three July views</text>',
        '<text x="15" y="337" font-size="17">Circles show projections. The J015 speck prediction falls outside the visible opening. Both jig predictions assume a fixed patch.</text>',
        '<text x="15" y="370" font-size="15">J007, J012, J015 · Jeroen Akkermans, July 2014     /     nlr64 · archived image 64     /     Each window spans 100 × 80 source pixels.</text></g></svg>',
    ]
)
(out / "comparison.svg").write_text("".join(svg))
