from pathlib import Path
import csv, json, hashlib
import cv2 as cv
import numpy as np
from scipy.spatial import cKDTree


def read(p):
    return json.loads(Path(p + ".json").read_text())


t = read("evidence/trace/model")
d = read("src/cockpit-damage")
V = list(d["views"])
off = d["views"]
u = t["unit"]
B = np.array(t["basis"])
center = np.array(t["center"])
f = t["f"]
k = t["k"]
principal = np.array([2304, 1296]) - 0.5


def camera(n):
    m = np.array(t["camera"][n])
    return np.c_[u * m[:, :3] @ B, m[:, :3] @ center + m[:, 3]]


def project(n, X):
    M = camera(n)
    q = X @ M[:, :3].T + M[:, 3]
    h = q[..., :2] / q[..., 2:]
    return h * (1 + k * (h * h).sum(-1, keepdims=True)) * f + principal - off[n][:2]


def layers(n, P, Z):
    M = camera(n)
    q = (P + off[n][:2] - principal) / f
    r = q.copy()
    for _ in range(10):
        r = q / (1 + k * (r * r).sum(-1, keepdims=True))
    eye = -np.linalg.solve(M[:, :3], M[:, 3])
    rays = np.c_[r, np.ones(len(r))] @ np.linalg.inv(M[:, :3]).T
    return (
        eye + rays[:, None, :] * ((Z[None, :] - eye[2]) / rays[:, 2, None])[..., None]
    )


def path(n):
    A = np.array(d["outlines"][n]["top"])[: dict(J007=9, J012=8, J015=7)[n]]
    dist = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]
    return np.c_[[np.interp(np.linspace(0, dist[-1], 401), dist, q) for q in A.T]].T


def refine(n, Q):
    im = cv.imread("evidence/cockpit/" + n + ".png", 0).astype(np.float32)
    P = np.gradient(Q, axis=0)
    P = P[:, ::-1] * [-1, 1] / np.linalg.norm(P, axis=1)[:, None]
    steps = np.arange(-7, 7.1, 0.25)
    xy = np.float32(Q[:, None] + P[:, None] * steps[None, :, None])
    arr = cv.remap(cv.GaussianBlur(im, (0, 0), 1.3), xy, None, cv.INTER_LINEAR)
    diff = arr[:, :-8] - arr[:, 8:]
    best = diff.argmax(1)
    return xy[np.arange(len(xy)), best + 4], diff.max(1)


Q = {n: path(n) for n in V}
R = {n: refine(n, Q[n]) for n in V}
Z = np.arange(-0.65, 0.651, 0.0025)


def scan(n, Q):
    P = Q[n][::10]
    X = layers(n, P, Z)
    assert np.max(abs(project(n, X) - P[:, None])) < 1e-4
    errors = []
    for m in V:
        if m == n:
            continue
        p = project(m, X)
        e = cKDTree(Q[m]).query(p)[0]
        errors.append(e)
    return X, np.max(errors, axis=0)


out = Path("evidence/lip-top")
out.mkdir(exist_ok=True)


def table(name, header, rows):
    with (out / (name + ".csv")).open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(rows)


# Confirm that the overlaps are the same original pixels as the hashed smaller crops.
src = read("src/p10-readings")["crops"]
for row in csv.DictReader(open("evidence/p10/sources.csv")):
    n = row["view"]
    path = Path("evidence/p10") / (n + ".png")
    assert hashlib.sha256(path.read_bytes()).hexdigest() == row["sha256"]
    if n in V:
        x, y, x1, y1 = np.array(src[n]) - np.tile(off[n][:2], 2)
        assert np.array_equal(
            cv.imread("evidence/cockpit/" + n + ".png")[y:y1, x:x1],
            cv.imread(str(path)),
        )
    else:
        off[n] = src[n]
model = {}
ref = np.array([t["points"][n] for n in d["controls"]])
profiles = []
checks = []
sensitivity = []
zone = np.arange(24, 33)
for name, tr in [("manual", Q), ("gradient", {n: R[n][0] for n in V})]:
    for n in V:
        X, E = scan(n, tr)
        best = E.argmin(1)
        pts = X[np.arange(len(X)), best]
        for i, v in enumerate(pts):
            for pad in [2.5, 4, 6, 8]:
                allowed = Z[E[i] <= pad]
                profiles.append(
                    [
                        name,
                        n,
                        i,
                        i / 40,
                        *tr[n][i * 10],
                        *v,
                        E[i, best[i]],
                        E[i, 260],
                        pad,
                        len(allowed),
                        *(allowed[[0, -1]] if len(allowed) else ["", ""]),
                    ]
                )
            if n == "J007":
                for m in [5, 7, 9, 13]:
                    subset = ref[
                        np.argsort(np.linalg.norm(ref[:, :2] - v[:2], axis=1))[:m]
                    ]
                    mean = subset.mean(0)
                    normal = np.linalg.svd(subset - mean)[2][-1]
                    normal *= np.sign(normal[2])
                    delta = (X[i] - mean) @ normal
                    allowed = delta[E[i] <= 4]
                    sensitivity.append(
                        [
                            name,
                            i,
                            m,
                            delta[best[i]],
                            *(
                                [allowed.min(), allowed.max()]
                                if len(allowed)
                                else ["", ""]
                            ),
                        ]
                    )
        if n != "J007":
            continue
        # Check the strongest dark-to-light edge along the normal of the projected
        # zero-depth curve. Compute the normals from the manual reference arc.
        views = {}
        for j in V + ["J014", "J008"]:
            p = project(j, pts)
            flat = project(j, X[:, 260])
            views[j] = dict(pred=p.tolist(), flat=flat.tolist())
            if j in V:
                continue
            im = cv.imread("evidence/p10/" + j + ".png", 0).astype(np.float32)
            p0 = project(j, layers(n, Q[n][::10], np.array([0.0]))[:, 0])
            directions = np.gradient(p0, axis=0)[:, ::-1] * [1, -1]
            directions /= np.linalg.norm(directions, axis=1)[:, None]
            steps = np.arange(-17, 17.1, 0.25)
            for tag, trial in [("relief", p), ("flat", flat)]:
                xy = np.float32(
                    trial[:, None] + directions[:, None] * steps[None, :, None]
                )
                assert xy[zone].min() > 0 and np.all(xy[zone] < im.shape[::-1])
                for sigma in [0.8, 1.3, 2.0]:
                    arr = cv.remap(
                        cv.GaussianBlur(im, (0, 0), sigma), xy, None, cv.INTER_LINEAR
                    )
                    diff = arr[:, 16:] - arr[:, :-16]
                    for radius in [8, 15]:
                        selected = abs(steps[8:-8]) <= radius
                        a = diff[:, selected]
                        displacement = steps[8:-8][selected][a.argmax(1)]
                        actual = trial + directions * displacement[:, None]
                        for i in zone:
                            checks.append(
                                [
                                    name,
                                    j,
                                    tag,
                                    sigma,
                                    radius,
                                    i,
                                    *trial[i],
                                    diff[i, 60],
                                    displacement[i],
                                    a[i].max(),
                                    *actual[i],
                                ]
                            )
                        if radius == 15 and sigma == 1.3 and tag == "relief":
                            views[j]["observed"] = actual[zone].tolist()
        model[name] = dict(xyz=pts.tolist(), focus=zone.tolist(), views=views)
table(
    "profiles",
    "trace anchor index fraction u v x y depth min_miss flat_miss pad count min_depth max_depth",
    profiles,
)
table("planes", "trace index controls best_height min_height max_height", sensitivity)
table(
    "checks",
    "trace view test blur radius index u v contrast_at_prediction signed_shift peak_contrast peak_x peak_y",
    checks,
)
(out / "model.json").write_text(json.dumps(model, indent=1, allow_nan=False) + "\n")
# Display the marked and predicted loci with no changes to source coordinates.
import base64

svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 396" width="1000" height="396"><rect width="100%" height="100%" fill="#142536"/>'
]


def label(x, y, s):
    svg.append(
        f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="17" fill="#f8fafc">{s}</text>'
    )


for l, j in enumerate(["J007", "J014", "J008"]):
    uri = base64.b64encode(Path("evidence/p10/" + j + ".png").read_bytes()).decode()
    x = 10 + l * 330
    w = 320
    h = w * (src[j][3] - src[j][1]) / (src[j][2] - src[j][0])
    label(x, 27, j + (" · reference" if not l else " · omitted from fit"))
    svg.append(
        f'<image href="data:image/png;base64,{uri}" x="{x}" y="42" width="{w}" height="{h}"/>'
    )
    for key, col in [("flat", "#ff9345"), ("pred", "#0affce"), ("observed", "#ff69bd")]:
        coords = model["gradient"]["views"][j]
        if not l and key != "pred":
            continue
        pts = np.array(coords[key])
        if key != "observed":
            pts = pts[zone]
        if not l:
            pts += np.subtract(off[j][:2], src[j][:2])
        xy = (pts + 0.5) * w / (src[j][2] - src[j][0]) + [x, 42]
        s = " ".join(f"{x:.3f},{y:.3f}" for x, y in xy)
        svg.append(
            f'<polyline points="{s}" fill="none" stroke="#152735" stroke-width="4"/><polyline points="{s}" fill="none" stroke="{col}" stroke-width="2.3"/>'
        )
label(
    12,
    343,
    "Teal · fitted arc     Orange · flat prediction     Pink · strongest nearby edge at σ = 1.3 px",
)
label(
    12,
    374,
    "J014 overlaps closely. The J008 edge lies further inside the predicted boundary. Photos by Jeroen Akkermans.",
)
(out / "check.svg").write_text("".join(svg) + "</svg>")
