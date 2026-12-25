import cv2 as cv, numpy as np, json, csv
from pathlib import Path
from scipy.spatial import cKDTree

T = json.load(open("evidence/trace/model.json"))
src = {r["view"]: r for r in csv.DictReader(open("evidence/rear-lower/sources.csv"))}
seeds = {
    "J007": (109, 62),
    "J012": (94, 56),
    "J015": (95, 67),
    "J008": (72, 56),
    "J014": (85, 64),
}


def edge(k, t):
    g = cv.imread("evidence/rear-lower/" + k + ".png", 0)
    x, y = seeds[k]
    _, a = cv.connectedComponents((g < t).astype(np.uint8))
    if a[y, x] == 0:
        return np.empty((0, 2))
    yy, xx = np.where(a == a[y, x])
    return np.array([(max(xx[yy == q]) + 0.5, q) for q in np.unique(yy)])


def P(k):
    m = np.array(T["camera"][k])
    return np.c_[
        T["unit"] * m[:, :3] @ np.array(T["basis"]),
        m[:, :3] @ np.array(T["center"]) + m[:, 3],
    ]


def c(k):
    return np.array([2303.5, 1295.5]) - [int(src[k][n]) for n in "xy"]


def project(k, x):
    m = P(k)
    v = x @ m[:, :3].T + m[:, 3]
    u = v[..., :2] / v[..., 2:]
    return c(k) + T["f"] * u * (1 + T["k"] * (u * u).sum(-1, keepdims=True))


def invert(k, xy, z):
    m = P(k)
    a = np.linalg.inv(m[:, :3])
    eye = -a @ m[:, 3]
    u = (xy - c(k)) / T["f"]
    v = u
    for _ in range(10):
        v = u / (1 + T["k"] * (v * v).sum(-1, keepdims=True))
    d = np.c_[v, np.ones(len(v))] @ a.T
    return eye + (z[:, None, None] - eye[2]) * d[None, :, :] / d[None, :, 2:]


from scipy.optimize import linprog
from scipy.spatial import ConvexHull


def cones(k, xy, b):
    a = np.array(xy)[:, None, :] + np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]]) * b
    u = (a.reshape(-1, 2) - c(k)) / T["f"]
    v = u
    for _ in range(10):
        v = u / (1 + T["k"] * (v * v).sum(-1, keepdims=True))
    m = P(k)
    return np.vstack([ConvexHull(v).equations @ m, -m[2]])


def solve(Q, n=np.array([0, 0, 1.0])):
    vals = []
    for sign in [1, -1]:
        res = linprog(n * sign, Q[:, :3], -Q[:, 3], bounds=(None, None))
        if res.status == 2:
            return None
        assert res.success
        vals.append(res.x)
    return vals


import hashlib, itertools

out = Path("evidence/lip-lower")
out.mkdir(exist_ok=True)
for k in seeds:
    assert (
        hashlib.sha256(
            Path("evidence/rear-lower/" + k + ".png").read_bytes()
        ).hexdigest()
        == src[k]["crop_sha256"]
    )


def tab(name, fields, rows):
    with open(out / (name + ".csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(fields.split())
        w.writerows(rows)


held = []
records = []
fits = []
curves = []
other = []
ref = []
ctrl = list(json.load(open("src/cockpit-damage.json"))["controls"])
V = np.array([T["points"][k] for k in ctrl])
for t in [60, 80, 100]:
    E = {k: edge(k, t) for k in seeds}
    o = E["J007"]
    o = o[(o[:, 1] >= 56) & (o[:, 1] <= 78)]
    assert len(o) == 23
    z = np.arange(-80, 81) / 200
    X = invert("J007", o, z)
    D = np.array([cKDTree(E[k]).query(project(k, X))[0] for k in list(seeds)[1:]])
    d = D.max(0)
    indices = d.argmin(0)
    xi = X[indices, np.arange(len(o))]
    for j, q in enumerate(o):
        fits.append([t, *q, *xi[j], d[80, j], d[indices[j], j], *D[:, indices[j], j]])
    for j, k in enumerate(list(seeds)[1:]):
        keep = np.delete(D, j, axis=0)
        idx = keep.max(0).argmin(0)
        for h, obs in enumerate(o):
            held.append([t, k, *obs, z[idx[h]], D[j, 80, h], D[j, idx[h], h]])
    if t == 80:
        display = {
            k: dict(
                edge=E[k].tolist(),
                flat=project(k, X[80]).tolist(),
                fit=project(k, xi).tolist(),
            )
            for k in seeds
        }
        display["J007"]["source"] = o.tolist()
        (out / "model.json").write_text(json.dumps(display, indent=1) + "\n")
    for b in [2.5, 4, 6, 8]:
        H = {k: cones(k, E[k], b) for k in list(seeds)[1:]}
        H["J007"] = cones("J007", o, b)
        for skip in ["none", *list(seeds)[1:]]:
            Q = np.vstack([r for k, r in H.items() if k != skip])
            sol = solve(Q)
            other.append([t, b, skip, *([q[2] for q in sol] if sol else [None, None])])
        Q = np.vstack(list(H.values()))
        for p in o:
            sol = solve(np.vstack([Q, cones("J007", [p], b)]))
            records.append([t, b, *p, *([q[2] for q in sol] if sol else [None, None])])
        if t != 80:
            continue
        checks = [("all", V)] + [
            ("minus_" + k, np.delete(V, i, 0)) for i, k in enumerate(ctrl)
        ]
        for ids in itertools.combinations(range(len(ctrl)), 3):
            A = V[list(ids)]
            if abs(np.linalg.det(np.c_[A[:, :2], np.ones(3)])) < 0.01:
                continue
            weights = np.linalg.solve(
                np.c_[A[:, :2], np.ones(3)].T, np.c_[xi[:, :2], np.ones(len(xi))].T
            )
            if weights.min() >= 0:
                checks.append(("-".join(ctrl[i] for i in ids), A))
        for name, A in checks:
            a = A.mean(0)
            n = np.linalg.svd(A - a)[2][-1]
            n *= np.sign(n[2])
            sol = solve(Q, n)
            curves.append([b, name, *a, *n, *[(q - a) @ n for q in sol]])
tab("rows", "threshold allowance x7 y7 zmin zmax", records)
tab(
    "profiles",
    "threshold x7 y7 x y z sheet_max_px best_max_px miss12 miss15 miss08 miss14",
    fits,
)
tab(
    "controls",
    "allowance reference cx cy cz nx ny nz min_relative max_relative",
    curves,
)
tab("omissions", "threshold allowance omit zmin zmax", other)
tab("held", "threshold withheld x7 y7 z training_plane_miss_px withheld_miss_px", held)
import base64

svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="980" height="542" viewBox="0 0 980 542"><rect width="980" height="542" fill="#10202e"/><g font-family="sans-serif" fill="#f0f7ff" font-size="16">'
]
for i, k in enumerate(seeds):
    x, y = 14 + i % 3 * 322, 14 + i // 3 * 252
    image = base64.b64encode(
        Path("evidence/rear-lower/" + k + ".png").read_bytes()
    ).decode()
    svg.append(
        f'<text x="{x}" y="{y + 17}">{k}</text><g transform="translate({x},{y + 25}) scale(1.92)"><image width="160" height="108" href="data:image/png;base64,{image}"/>'
    )
    for name, color in [("edge", "#fff"), ("flat", "#ffbf47"), ("fit", "#38fde0")]:
        if i == 0 and name == "flat":
            continue
        pts = " ".join(f"{u + 0.5:.2f},{v + 0.5:.2f}" for u, v in display[k][name])
        for w, col in [(1.85, "#10202e"), (0.86, color)]:
            svg.append(
                f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="{w}"/>'
            )
    svg.append("</g>")
svg.append(
    '<text x="660" y="320">Below P10 · right edge</text><text x="660" y="360">White · dark region boundary</text><text fill="#ffbf47" x="660" y="392">Amber · zero depth</text><text fill="#38fde0" x="660" y="424">Teal · fitted depth from J007</text><text x="660" y="468" font-size="13">Photos by Jeroen Akkermans, July 2014</text></g></svg>'
)
(out / "overlay.svg").write_text("".join(svg))
