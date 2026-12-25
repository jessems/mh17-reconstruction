"""Project the fitted P10 upper boundary into the two July rear cameras."""

import csv
import hashlib
import itertools
import json
from pathlib import Path

import cv2 as cv
import numpy as np
from scipy.optimize import LinearConstraint, minimize
from scipy.spatial import ConvexHull

cv.setNumThreads(1)
out = Path("evidence/arc-back")
out.mkdir(exist_ok=True)
base = Path("evidence/behind")


def read(path):
    return json.loads(Path(path + ".json").read_text())


def save(name, header, rows):
    with (out / (name + ".csv")).open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(rows)


poses = read("evidence/rearline/model")
t = read("evidence/trace/model")
src = read("src/behind")
views = ["J058", "J075"]
offset = np.array([src["rear"][n][:2] for n in views])
with (base / "sources.csv").open() as f:
    hashes = {r["file"]: r["sha256"] for r in csv.DictReader(f)}
for n in views:
    assert (
        hashlib.sha256((base / (n + ".png")).read_bytes()).hexdigest()
        == hashes[n + ".png"]
    )
rays = np.array(read("evidence/five/viewer")["rays"]["0"])[24:39]
height = np.array(read("evidence/five/joint")["0"][0])
points = rays[:, 0] + height[:, None] * (rays[:, 1] - rays[:, 0])
world = points @ np.array(t["basis"]).T * t["unit"] + t["center"]
pairs = np.unique(
    np.loadtxt(base / "rail1.csv", delimiter=",", skiprows=1)[:, :4], axis=0
).reshape(-1, 2, 2)
H = cv.findHomography(pairs[:, 0], pairs[:, 1], 0)[0]
hulls = [cv.convexHull(np.float32(pairs[:, j])) for j in range(2)]


def project(p, X):
    uv = []
    for camera, off in zip(np.array(p["cameras"]), offset):
        q = X @ camera[:, :3].T + camera[:, 3]
        v = q[:, :2] / q[:, 2:]
        uv.append(
            (
                v * p["focal"] * (1 + poses["radial"] * (v * v).sum(-1, keepdims=True))
                + [512, 288]
            )
            * 4.5
            - 0.5
            - off
        )
    return np.array(uv)


def triangulate(p, pairs):
    q = ((pairs + offset + 0.5) / 4.5 - [512, 288]) / p["focal"]
    v = q
    for _ in range(10):
        v = q / (1 + poses["radial"] * (v * v).sum(-1, keepdims=True))
    cameras = np.array(p["cameras"])
    xyz = cv.triangulatePoints(*cameras, v[:, 0].T.copy(), v[:, 1].T.copy()).T
    xyz = xyz[:, :3] / xyz[:, 3:]
    return xyz


def fractions(p, X):
    xyz = triangulate(p, pairs)
    cameras = np.array(p["cameras"])
    C = xyz.mean(0)
    basis = np.linalg.svd(xyz - C, full_matrices=False)[2]
    normal = basis[-1]
    eyes = np.array([-a[:, :3].T @ a[:, 3] for a in cameras])
    z = (eyes - C) @ normal
    s = z[:, None] / (z[:, None] - (X - C) @ normal)
    crossing = eyes[:, None] + s[:, :, None] * (X - eyes[:, None])
    hull = cv.convexHull(np.float32((xyz - C) @ basis[:2].T / t["unit"]))
    uv = (crossing - C) @ basis[:2].T / t["unit"]
    margin = np.array(
        [[cv.pointPolygonTest(hull, tuple(v), True) for v in side] for side in uv]
    )
    return s, margin, (xyz - t["center"]) @ np.array(t["basis"]) / t["unit"]


def hull_gap(samples):
    hull = ConvexHull(samples).equations
    A = np.column_stack([hull[:, :3], np.zeros(len(hull))])
    constraints = LinearConstraint(A, -np.inf, -hull[:, 3])
    start = np.r_[samples.mean(0), 0.5]
    results = []
    for j, (a, b) in enumerate(itertools.pairwise(points)):
        M = np.column_stack([np.eye(3), a - b])

        def loss(x, M=M, a=a):
            r = M @ x - a
            return r @ r, 2 * r @ M

        sol = minimize(
            loss,
            start,
            jac=True,
            constraints=constraints,
            method="SLSQP",
            bounds=[(None, None)] * 3 + [(0, 1)],
            tol=1e-11,
        )
        assert sol.success and (A @ sol.x + hull[:, 3]).max() < 1e-7
        # The separating axis certifies that the solver found the nearest distance.
        delta = M @ sol.x - a
        depth = np.linalg.norm(delta)
        n = delta / depth
        assert abs((samples @ n).min() - max(a @ n, b @ n) - depth) < 1e-5
        results.append((np.sqrt(sol.fun), 24 + j + sol.x[3]))
    return min(results)


rows = []
dist = []
for p in poses["poses"]:
    uv = project(p, world)
    s, margin, samples = fractions(p, world)
    D = np.diff(points, axis=0)
    W = samples[:, None] - points[:-1]
    alpha = np.clip((W * D).sum(-1) / (D * D).sum(-1), 0, 1)
    diff = W - alpha[:, :, None] * D
    sep = np.linalg.norm(diff, axis=-1)
    r, j = np.unravel_index(sep.argmin(), sep.shape)
    rz = samples[:, 2]
    dist.append(
        [
            p["name"],
            r,
            24 + j + alpha[r, j],
            sep[r, j],
            *diff[r, j],
            rz.min(),
            np.median(rz),
            rz.max(),
            height.min() - rz.max(),
            *hull_gap(samples),
        ]
    )
    transfer = cv.perspectiveTransform(uv[0][None], H)[0]
    for i in range(15):
        margins = [
            cv.pointPolygonTest(h, tuple(v), True) for h, v in zip(hulls, uv[:, i])
        ]
        rows.append(
            [
                p["name"],
                i + 24,
                *uv[:, i].ravel(),
                *margins,
                *s[:, i],
                *transfer[i],
                np.linalg.norm(transfer[i] - uv[1, i]),
                *margin[:, i],
            ]
        )
save(
    "projections",
    "fit station x58 y58 x75 y75 hull58 hull75 fraction58 fraction75 strip_x75 strip_y75 separation planar_hull58 planar_hull75",
    rows,
)

save(
    "nearest",
    "fit pair_index station distance dx dy dz min_strip_h median_strip_h max_strip_h depth_interval_gap convex_gap convex_station",
    dist,
)
# Search a wider patch without requiring strip parallax.
windows = [[470, 440, 1040, 980], [270, 300, 710, 670]]
images = [
    cv.imread(str(base / (n + ".png")), 0)[y:b, x:r]
    for n, (x, y, r, b) in zip(views, windows)
]


def extract(im, scale, contrast):
    im = cv.resize(im, None, fx=scale, fy=scale, interpolation=cv.INTER_AREA)
    if contrast:
        im = cv.createCLAHE(3, (8, 8)).apply(im)
    kp, desc = cv.SIFT_create(contrastThreshold=0.004).detectAndCompute(im, None)
    return (np.array([p.pt for p in kp]) + 0.5) / scale - 0.5, np.sqrt(
        desc / (desc.sum(1, keepdims=True) + 1e-8)
    )


def best(a, b):
    return {
        m.queryIdx: (m.trainIdx, m.distance / n.distance)
        for m, n in cv.BFMatcher().knnMatch(a, b, k=2)
        if m.distance < 0.8 * n.distance
    }


pool = []
for scale in [1, 0.75, 0.5]:
    for c in [0, 1]:
        (a1, d1), (a2, d2) = [extract(im, scale, c) for im in images]
        fw, bw = best(d1, d2), best(d2, d1)
        for i, (j, r) in fw.items():
            if j in bw and bw[j][0] == i:
                pool.append(
                    (
                        max(r, bw[j][1]),
                        scale,
                        c,
                        np.stack([a1[i] + windows[0][:2], a2[j] + windows[1][:2]]),
                    )
                )


def close(q, other):
    return np.linalg.norm(q - other, axis=-1).min() < 5


kept = []
for r, scale, c, q in sorted(pool, key=lambda z: z[0]):
    if not kept or not close(q, np.array([z[-1] for z in kept])):
        kept.append([r, scale, c, q])
data = np.array([z[-1] for z in kept])
old = np.loadtxt("evidence/rearline/matches.csv", delimiter=",", skiprows=1)[
    :, :4
].reshape(-1, 2, 2)
used = np.concatenate([pairs, old, np.array(src["heads"]).transpose(1, 0, 2)])
local = []
for p in poses["poses"]:
    uv = project(p, world)
    xyz = triangulate(p, data)
    err = np.linalg.norm(project(p, xyz).transpose(1, 0, 2) - data, axis=-1).max(1)
    localp = (xyz - t["center"]) @ np.array(t["basis"]) / t["unit"]
    W = localp[:, None] - points[:-1]
    alpha = np.clip((W * D).sum(-1) / (D * D).sum(-1), 0, 1)
    for i, (r, scale, c, q) in enumerate(kept):
        miss = np.linalg.norm(q[:, None] - uv, axis=-1)
        gap = np.linalg.norm(W[i] - alpha[i, :, None] * D, axis=-1)
        j = miss.max(0).argmin()
        local.append(
            [
                p["name"],
                i,
                r,
                scale,
                c,
                *q.ravel(),
                int(close(q, used)),
                err[i],
                j + 24,
                *miss[:, j],
                miss.max(0).min(),
                *localp[i],
                gap.min(),
            ]
        )
header = "fit id ratio scale contrast x58 y58 x75 y75 used residual station err58 err75 miss x y h gap"
L = np.array([r[1:] for r in local]).reshape(32, len(kept), -1)
valid = (L[:, :, 8] == 0) & (L[:, :, 9] < 2)
index = np.where(valid, L[:, :, 13], np.inf)
fit, feature = np.unravel_index(index.argmin(), index.shape)
print(
    "pool",
    len(pool),
    "kept",
    len(kept),
    "valid",
    valid[0].sum(),
    "closest",
    fit,
    feature,
)
print(
    "closest discrete",
    index.min(),
    "nearest 3D",
    np.where(valid, L[:, :, -1], np.inf).min(),
)
save("texture", header, local[: len(kept)])
save(
    "best", header, [local[i * len(kept) + row.argmin()] for i, row in enumerate(index)]
)
save("candidate", header, local[feature :: len(kept)])
with open("evidence/five/arc.csv") as f:
    heights = np.array(
        [
            float(z["local_z"])
            for z in csv.DictReader(f)
            if z["alignment"] == "nominal"
            and z["sigma"] == "1.3"
            and 24 <= int(z["station"]) <= 38
        ]
    )
sheet = rays[:, 0] + heights[:, None] * (rays[:, 1] - rays[:, 0])
world_sheet = sheet @ np.array(t["basis"]).T * t["unit"] + t["center"]
test = []
for i, p in enumerate(poses["poses"]):
    A = project(p, world)
    B = project(p, world_sheet)
    d = np.linalg.norm(A - B, axis=2)
    q = data[feature]
    for j in range(15):
        test.append(
            [
                p["name"],
                j + 24,
                heights[j],
                *d[:, j],
                *np.linalg.norm(A[:, j] - q, axis=-1),
                *np.linalg.norm(B[:, j] - q, axis=-1),
            ]
        )
    if i in (0, fit):
        print(
            p["name"],
            d.min(1),
            np.median(d, axis=1),
            d.max(1),
            "sheet closest",
            np.linalg.norm(B - q[:, None], axis=2).max(0).min(),
        )
save(
    "discrimination",
    "fit station local_height gap58 gap75 candidate_arc58 candidate_arc75 candidate_sheet58 candidate_sheet75",
    test,
)
