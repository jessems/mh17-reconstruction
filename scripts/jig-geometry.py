"""Check overlap and depth sensitivity for two pairs of jig photographs."""

import csv, hashlib, os
from pathlib import Path
import cv2 as cv
import numpy as np

cv.setNumThreads(1)
base = Path(os.environ.get('MH17_RESEARCH', 'research'))
evidence = Path(__file__).resolve().parents[1] / "evidence"
out = evidence / "jig-geometry"
out.mkdir(exist_ok=True)
with (evidence / "left-bridge/inventory.csv").open() as f:
    hashes = {r["id"]: r["sha256"] for r in csv.DictReader(f)}


def table(name, header, rows):
    with (out / (name + ".csv")).open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(rows)


def desc(k):
    path = (
        base / "left-bridge" / (k + ".jpeg") if k != "u20" else base / "outside/u20.jpg"
    )
    assert hashlib.sha256(path.read_bytes()).hexdigest() == hashes[k]
    img = cv.imread(str(path), 0)
    sift = cv.SIFT_create(nfeatures=10500, contrastThreshold=0.015)
    p, d = sift.detectAndCompute(img, None)
    d = np.sqrt(d / (d.sum(axis=1, keepdims=True) + 1e-8))
    p = np.float32([x.pt for x in p])
    return p, d


def pairs(u, v, ratio=0.78):
    b = cv.BFMatcher()
    p, d = desc(u)
    q, e = desc(v)
    f = b.knnMatch(d, e, k=2)
    g = b.knnMatch(e, d, k=2)
    valid = sorted(
        [
            (a.distance / l.distance, a.queryIdx, a.trainIdx)
            for a, l in f
            if a.distance < l.distance * ratio
            and g[a.trainIdx][0].trainIdx == a.queryIdx
        ],
        key=lambda t: t[0],
    )
    out = []
    for r, i, j in valid:
        if any(
            np.linalg.norm(p[i] - a) < 3 or np.linalg.norm(q[j] - b) < 1.5
            for a, b in out
        ):
            continue
        out.append((p[i], q[j]))
    return np.array(out).transpose(1, 0, 2)


def transf(M, p):
    xp = np.c_[p, np.ones(len(p))] @ M.T
    return xp[:, :2] / xp[:, 2:]


def norm(x):
    return np.linalg.norm(x, axis=1)


def epi(F, p, q):
    L = np.c_[p, np.ones(len(p))] @ F.T
    return np.sum(L * np.c_[q, np.ones(len(q))], 1) / norm(L[:, :2])


def box(p, x, y, r, b):
    return (p[:, 0] > x) & (p[:, 0] < r) & (p[:, 1] > y) & (p[:, 1] < b)


def global_match(a, b):
    p, q = pairs(a, b)
    H, mask = cv.findHomography(p, q, cv.USAC_MAGSAC, 3)
    d = norm(transf(H, p) - q)
    use = mask.ravel() > 0
    print(
        a,
        b,
        len(p),
        use.sum(),
        p[use].min(0),
        p[use].max(0),
        q[use].min(0),
        q[use].max(0),
    )
    table(
        a + "-" + b,
        "x1 y1 x2 y2 global_error_px kept",
        [[*u, *v, e, int(ok)] for u, v, e, ok in zip(p, q, d, use)],
    )
    return p, q, H


global_match("u20", "tno9")
p, q, H = global_match("nlr64", "nlr96")
# These are independent approximate centre readings used only as checks.
target = np.array([[695.0, 260], [710, 297], [769, 282]])
obs = np.array([[463.0, 342], [470, 358], [499, 351]])
names = ["P10", "below", "P11"]
far = box(p, 275, 65, 330, 129) & box(q, 420, 200, 480, 245)
test = box(p, 650, 230, 800, 325)
train = ~test & ~box(q, 447, 327, 515, 369)
bounds = [
    (500, 105, 940, 380),
    (500, 160, 940, 380),
    (570, 160, 870, 365),
    (570, 180, 870, 355),
    (545, 180, 890, 330),
    (550, 200, 900, 338),
    (600, 180, 850, 346),
    (600, 210, 850, 346),
    (620, 215, 850, 335),
    (540, 110, 840, 330),
    (510, 160, 870, 355),
    (400, 100, 995, 550),
]
sol = []
for i, bb in enumerate(bounds):
    ids = box(p, *bb) & train
    h, m = cv.findHomography(p[ids], q[ids], cv.USAC_MAGSAC, 2)
    uv = transf(h, target)
    dif = norm(uv - obs)
    residual = norm(transf(h, p) - q)
    sol.append(
        [
            i,
            *bb,
            ids.sum(),
            m.sum(),
            np.median(residual[test]),
            *uv.ravel(),
            *dif,
            *h.ravel(),
        ]
    )
    if i == 0:
        sel = np.zeros(len(p), bool)
        sel[ids] = m.ravel().astype(bool)
        table(
            "features",
            "i x1 y1 x2 y2 in_training accepted_training holdout far_patch predicted_x predicted_y error_px",
            [
                [j, *u, *v, int(ids[j]), int(sel[j]), int(test[j]), int(far[j]), *w, e]
                for j, (u, v, w, e) in enumerate(zip(p, q, transf(h, p), residual))
            ],
        )
        print(
            "held", np.sort(residual[test]), "patch", norm(transf(H, p[far]) - q[far])
        )
        table(
            "targets",
            "mark x1 y1 x2 y2 predicted_x predicted_y error_px",
            [[n, *u, *v, *w, e] for n, u, v, w, e in zip(names, target, obs, uv, dif)],
        )
table(
    "planes",
    "id left top right bottom pairs inliers held_median P10_x P10_y below_x below_y P11_x P11_y P10_error below_error P11_error h00 h01 h02 h10 h11 h12 h20 h21 h22",
    sol,
)
trials = []
for exclude in (False, True):
    keep = train & ~far if exclude else train
    for seed in range(40):
        ids = np.random.default_rng(seed).permutation(np.flatnonzero(keep))
        F, mask = cv.findFundamentalMat(p[ids], q[ids], cv.USAC_MAGSAC, 1.5)
        lines = np.c_[target, np.ones(len(target))] @ F.T
        angle = (np.degrees(np.arctan2(-lines[:, 0], lines[:, 1])) + 90) % 180 - 90
        err = abs(epi(F, p, q))
        trials.append(
            [
                int(exclude),
                seed,
                len(ids),
                mask.sum(),
                np.median(err[far]),
                np.median(err[test]),
                *angle,
                *abs(epi(F, target, obs)),
                *F.ravel(),
            ]
        )
    print("median", np.median(np.array(trials[-40:])[:, :12], axis=0))
table(
    "stereo",
    "exclude_patch seed candidates inliers patch_line_median held_line_median P10_angle below_angle P11_angle P10_line below_line P11_line f00 f01 f02 f10 f11 f12 f20 f21 f22",
    trials,
)
