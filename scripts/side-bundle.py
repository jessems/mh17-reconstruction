"""Predict each mounted-view reading from the other two with all targets
excluded from the side-camera fit. Run at project root. Units are pixels
at working resolution and arbitrary mounted-reconstruction coordinates.
"""

from image_bounds import solve
from pathlib import Path
import numpy as np
import json, csv, itertools
import cv2 as cv
from scipy.optimize import least_squares


def get(s):
    return json.loads(Path(s + ".json").read_text())


panel = get("evidence/cockpit-state/model")["panel"]
cams = get("evidence/aircraft/cameras")["nose"]
targets = ["P10", "below", "P11"]
tags = [
    k
    for k, r in panel.items()
    if r["keep"] and "H12" in r["obs"] and "X16" in r["obs"] and k not in targets
] + targets
tr = np.arange(len(tags) - 3)
te = np.arange(len(tags) - 3, len(tags))
views = ["H03", "H12", "H16"]
o = np.array(
    [
        [r["H03"], r["H12"], np.array(r["X16"]) / 2.88]
        for r in [panel[k]["obs"] for k in tags]
    ]
)


def K(f, size):
    return np.array([[f, 0, size[0] / 2], [0, f, size[1] / 2], [0, 0, 1.0]])


front = np.array(
    [K(cams[k]["focal"], cams[k]["size"]) @ cams[k]["M"] for k in views[1:]]
)


def side(p, f):
    return K(f, [1200, 779]) @ np.c_[cv.Rodrigues(p[:3])[0], p[3:6]]


def homog(x):
    return np.c_[x, np.ones(len(x))]


def project(C, X):
    q = homog(X) @ C.transpose(0, 2, 1)
    return (q[:, :, :2] / q[:, :, 2:]).transpose(1, 0, 2)


def tri(C, U):
    eq = C[None, :, :2] - U[:, :, :, None] * C[None, :, 2:3]
    z = np.linalg.svd(eq.reshape(len(U), -1, 4))[-1][:, -1]
    X = z[:, :3] / z[:, 3:]

    def err(p):
        return (project(C, p.reshape(-1, 3)) - U).ravel()

    result = least_squares(err, X.ravel(), method="lm", max_nfev=100)
    assert result.success, result.message
    return result.x.reshape(-1, 3)


x0 = np.vstack([tri(front, u[None, 1:]) for u in o[tr]])


def run(f, ids=tr, seed=None):
    _, r, t = cv.solvePnP(
        x0[ids].copy(),
        o[ids, 0].copy(),
        K(f, [1200, 779]),
        None,
        flags=cv.SOLVEPNP_SQPNP,
    )
    if seed is not None:
        r, t = seed[:3], seed[3:6]

    def err(p):
        return (
            project(np.stack([side(p, f), *front]), p[6:].reshape(-1, 3)) - o[ids]
        ).ravel()

    guess = np.r_[r.ravel(), t.ravel(), x0[ids].ravel()]
    res = least_squares(
        err, guess, method="lm", x_scale="jac", max_nfev=300, ftol=1e-11
    )
    C = np.stack([side(res.x, f), *front])
    eye = -cv.Rodrigues(res.x[:3])[0].T @ res.x[3:6]
    return C, eye, res


out = Path("evidence/side-bundle")
out.mkdir(exist_ok=True)
assert len(tr) == 9 and all(cams[k]["k"] == 0 for k in views[1:])


def table(name, header, rows):
    with (out / (name + ".csv")).open("w", newline="") as file:
        w = csv.writer(file, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(rows)


def checkdepth(C, X):
    return (homog(X) @ C[:, 2].T).min() > 1e-6


def lengths(x):
    return np.linalg.norm(x[[0, 0, 1]] - x[[1, 2, 2]], axis=1)


def predict(C, observed):
    # Each target and pair is solved separately. No reading from the
    # predicted view enters its own 3D triangulation.
    predictions = {}
    for j, k in enumerate(views):
        pair = np.delete(np.arange(3), j)
        x = tri(C[pair], observed[None, pair])[0]
        assert checkdepth(C, x[None])
        uv = project(C, x[None])[0, j]
        predictions[k] = dict(
            xyz=x.tolist(), uv=uv.tolist(), miss=float(np.linalg.norm(uv - observed[j]))
        )
    return predictions


def permutations(C):
    # Hold side labels fixed. Cache the 27 distinct triples of readings
    # across the 36 assignments, optimizing each point independently.
    cost = {}
    for i, j, k in itertools.product(range(3), repeat=3):
        obs = o[te[[i, j, k]], range(3)][None]
        x = tri(C, obs)
        assert checkdepth(C, x)
        cost[i, j, k] = np.sum((project(C, x) - obs) ** 2)
    ranking = []
    for a, b in itertools.product(itertools.permutations(range(3)), repeat=2):
        score = np.sqrt(sum(cost[i, j, k] for i, (j, k) in enumerate(zip(a, b))) / 9)
        ranking.append(
            (score, " ".join(targets[j] for j in a), " ".join(targets[k] for k in b))
        )
    return sorted(ranking)


def fit(f, ids):
    # Try a second starting point along the 1200 px solution, scaling
    # its median depth with focal length. Rank using controls alone.
    c, eye, base = run(1200, ids)
    fits = [(c, eye, base)] if f == 1200 else [run(f, ids)]
    if f != 1200:
        z = np.median(homog(base.x[6:].reshape(-1, 3)) @ c[0, 2])
        seed = base.x[:6].copy()
        seed[5] += z * (f / 1200 - 1)
        fits.append(run(f, ids, seed))
    valid = [
        a for a in fits if a[2].success and checkdepth(a[0], a[2].x[6:].reshape(-1, 3))
    ]
    assert valid, (f, ids)
    return min(valid, key=lambda a: a[2].cost)


summary, results, assignments = [], [], []
base = " ".join(targets)
july = lengths(np.array([panel[k]["x"] for k in targets]))
for f, drop in [
    (f, None) for f in [600, 900, 1200, 1800, 2400, 3200, 5000, 9000, 20000]
] + [(1200, i) for i in tr]:
    ids = tr if drop is None else np.delete(tr, drop)
    omit = "none" if drop is None else tags[drop]
    C, eye, res = fit(f, ids)
    ranking = permutations(C)
    for rank, (score, a, b) in enumerate(ranking, 1):
        assignments.append([f, omit, rank, a, b, score])
        if a == b == base:
            original = rank
        if a == base and b == "P10 P11 below":
            swapped = rank
    X = np.vstack([tri(C, o[i : i + 1]) for i in te])
    assert checkdepth(C, X)
    d = lengths(X)
    record = {}
    for i in te:
        bound, h = solve(dict(zip(views, C)), dict(zip(views, o[i])), views)
        pred = predict(C, o[i])
        results.append([f, omit, tags[i], bound, *[v["miss"] for v in pred.values()]])
        record[tags[i]] = dict(bound=bound, xyz=h[:3].tolist(), pred=pred)
    summary.append(
        [
            f,
            omit,
            np.sqrt(2 * res.cost / (3 * len(ids))),
            original,
            swapped,
            *eye,
            *d,
            d[1] / d[0],
            d[2] / d[0],
        ]
    )
    if f == 1200 and drop is None:
        model = dict(
            views=views,
            controls=[tags[i] for i in ids],
            focal=f,
            matrices=dict(zip(views, C.tolist())),
            targets=record,
            julyLengths=july.tolist(),
            fitLengths=d.tolist(),
        )
        (out / "reference.json").write_text(
            json.dumps(model, indent=2, allow_nan=False) + "\n"
        )
table(
    "errors",
    "focal omit target min_halfwidth predict_H03 predict_H12 predict_H16",
    results,
)
table("assignments", "focal omit rank H12_order H16_order rms_radial", assignments)
table(
    "stability",
    "focal omit control_rms original_rank H16_swap_rank eye_x eye_y eye_z P10_lower P10_P11 lower_P11 P10_P11_ratio lower_P11_ratio",
    summary,
)

# Repeat the test with the separate camera fitted outside this panel.
other = get("evidence/left-controls/diagnostic-camera")
C = np.stack([other["H03_projection"], *front])
external = dict(matrices=dict(zip(views, C.tolist())), targets={})
for i in te:
    bound, h = solve(dict(zip(views, C)), dict(zip(views, o[i])), views)
    external["targets"][tags[i]] = dict(
        bound=bound, xyz=h[:3].tolist(), pred=predict(C, o[i])
    )
(out / "external.json").write_text(
    json.dumps(external, indent=2, allow_nan=False) + "\n"
)
table(
    "external-assignments",
    "rank H12_order H16_order rms_radial",
    [[n, a, b, s] for n, (s, a, b) in enumerate(permutations(C), 1)],
)

# Native-resolution intensity test. No resizing or display encoding.
rows = []
for k, filename, offset in [
    ("H03", "aircraft/H03.jpg", (0, 0)),
    ("H12", "aircraft/H12.jpg", (0, 0)),
    ("X16", "cockpit-state/X16-side.png", (3600, 1350)),
]:
    img = cv.imread("evidence/" + filename, cv.IMREAD_GRAYSCALE)
    for t in range(50, 101, 10):
        for conn in [4, 8]:
            _, labels, stats, _ = cv.connectedComponentsWithStats(
                (img < t).astype("uint8"), connectivity=conn
            )
            pair = []
            for name in ["below", "P11"]:
                x, y = np.rint(panel[name]["obs"][k]).astype(int) - offset
                c = labels[y, x]
                pair.append((img[y, x], c, 0 if c == 0 else stats[c, cv.CC_STAT_AREA]))
            rows.append(
                [
                    k,
                    t,
                    conn,
                    *pair[0],
                    *pair[1],
                    int(pair[0][1] > 0 and pair[0][1] == pair[1][1]),
                ]
            )
table(
    "pixels",
    "view threshold connectivity lower_gray lower_component lower_area P11_gray P11_component P11_area shared_dark",
    rows,
)

# Test the sensitivity to treating two AP clicks as a single unresolved
# image location. Re-use the entire camera fit and all other readings.
rows = []
for name, model in [("nearby", model), ("outside", external)]:
    C = np.stack([model["matrices"][k] for k in views])
    for label, s in [("recorded", 1.0), ("coincident", 0.0), ("swapped", -1.0)]:
        u = o[te].copy()
        mid = u[1:, 2].mean(axis=0)
        u[1:, 2] = mid + s * (u[1:, 2] - mid)
        X = np.vstack([tri(C, a[None]) for a in u])
        assert checkdepth(C, X)
        rms = np.linalg.norm(project(C, X) - u) / 3
        errors = [predict(C, a)["H03"]["miss"] for a in u]
        rows.append([name, label, rms, *errors])
table(
    "unresolved", "controls AP_assignment rms_radial side_P10 side_lower side_P11", rows
)
