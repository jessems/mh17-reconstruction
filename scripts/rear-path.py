"""Test a conditional continuation, from the 18-reading fit to a sampled rear strip.
Run from repository root. Units are July row spacings, never metres.
"""

import csv, hashlib, itertools
from types import SimpleNamespace
from pathlib import Path
import json, numpy as np, cv2 as cv
from scipy.spatial import ConvexHull
from scipy.optimize import linprog


def read(name):
    return json.loads(Path(name + ".json").read_text())


rear = read("evidence/rearline/model")
trace = read("evidence/trace/model")
orig = read("evidence/jig-tips/joint")
offset = np.array(list(read("src/behind")["rear"].values()))[:, :2]
out = Path("evidence/rear-path")
out.mkdir(exist_ok=True)
for row in csv.DictReader(open("evidence/behind/sources.csv")):
    if row["file"] in ["J058.png", "J075.png"]:
        assert (
            hashlib.sha256(
                (Path("evidence/behind") / row["file"]).read_bytes()
            ).hexdigest()
            == row["sha256"]
        )


def save(name, header, rows):
    with (out / (name + ".csv")).open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header.split())
        for row in rows:
            assert len(row) == len(header.split())
            w.writerow(row)


def pairs(tag):
    return np.unique(
        np.loadtxt("evidence/behind/" + tag + ".csv", delimiter=",", skiprows=1)[:, :4],
        axis=0,
    ).reshape(-1, 2, 2)


def stereo(p, uv):
    q = ((uv + offset + 0.5) / 4.5 - [512, 288]) / p["focal"]
    u = q
    for _ in range(10):
        u = q / (1 + rear["radial"] * (u * u).sum(-1, keepdims=True))
    xyz = cv.triangulatePoints(
        *np.array(p["cameras"]), u[:, 0].T.copy(), u[:, 1].T.copy()
    ).T
    world = xyz[:, :3] / xyz[:, 3:]
    return (world - trace["center"]) @ np.array(trace["basis"]) / trace["unit"]


t = trace["axes"][0]
a = np.radians(t["angles"])
r = np.arctan2(np.sin(a).sum(), np.cos(a).sum())
rot = np.array([[np.cos(r), np.sin(r)], [-np.sin(r), np.cos(r)]])
c = np.array(t["C"])
tip = np.c_[c, np.zeros(3)]
s = np.array([orig["groups"]["all"][k] for k in ("x", "y")]) @ rot + c.mean(0)


def photo(p, Q):
    world = Q @ np.array(trace["basis"]).T * trace["unit"] + trace["center"]
    v = np.c_[world, np.ones(len(Q))] @ np.asarray(p["cameras"]).transpose(0, 2, 1)
    z = v[:, :, :2] / v[:, :, 2:]
    return (
        (
            z * (1 + rear["radial"] * (z * z).sum(2, keepdims=True)) * p["focal"]
            + [512, 288]
        )
        * 4.5
        - 0.5
    ) - offset[:, None, :]


def plane(xyz):
    m = xyz.mean(0)
    N = np.linalg.svd(xyz - m, full_matrices=False)[2][-1]
    return m, N if N[2] >= 0 else -N


def hit(S, C, m, N):
    d = C - S
    u = ((m - C) @ N) / (d @ N)
    return C + u[:, None] * d


def flat(xyz):
    m, n = plane(xyz)
    A = np.linalg.svd(xyz - m, full_matrices=False)[2][:2]
    eq = ConvexHull((xyz - m) @ A.T).equations
    g = eq[:, :2] @ A
    return SimpleNamespace(
        equations=np.vstack(
            [np.c_[g, eq[:, 2] - g @ m], np.r_[n, -n @ m], np.r_[-n, n @ m]]
        )
    )


# For a facet n.R<=b, let R=C+(C-S)/k. The inequality becomes linear
# in trial source depth and k. Test each opening separately then intersect.
def interval(h, C, xy):
    n = h.equations[:, :3]
    b = -h.equations[:, 3]
    A = np.c_[-n[:, 2], n @ C - b]
    B = n @ (np.r_[xy, 0] - C)
    limits = []
    for d in [1, -1]:
        ans = linprog([d, 0], A, B, bounds=[(0, None), (1e-8, None)], method="highs")
        if ans.status == 2:
            return None
        if ans.status == 3:
            limits.append(np.inf)
            continue
        assert ans.success
        z, k = ans.x
        assert max(n @ (C + (C - np.r_[xy, z]) / k) - b) < 1e-5
        limits.append(z)
    return limits


def common(spans):
    if any(v is None for v in spans):
        return None
    lo = max(v[0] for v in spans)
    hi = min(v[1] for v in spans)
    return [lo, hi] if hi >= lo and hi > 0 else None


def hull(p, tag):
    xyz = stereo(p, pairs(tag))
    return xyz, ConvexHull(xyz), flat(xyz)


def mark_test(center, mark, eps):
    # Project all possible positive-height sources on the line from a
    # stereo point through this centre into the fixed July reference plane.
    # Split where a bearing switches which side of its own centre it uses.
    if mark[2] >= center[2]:
        return None
    x, y = (center[:2] - c.mean(0)) @ rot.T
    dx, dy = (center[:2] - mark[:2]) @ rot.T
    cuts = (
        np.unique(np.r_[0, (lines[:, 0] - x) / dx, np.inf])
        if abs(dx) > 1e-10
        else [0, np.inf]
    )
    slopes = np.tan(np.radians(lines[:, 2, None] + [-eps, eps]))
    for lo, hi in zip(cuts, cuts[1:]):
        if lo < 0:
            continue
        mask = np.where(
            x + dx * (lo + min(1, (hi - lo) / 2)) >= lines[:, 0], 1.0, -1.0
        )[:, None] * [1, -1]
        A = ((y - lines[:, 1, None]) - (x - lines[:, 0, None]) * slopes) * mask
        B = (dy - dx * slopes) * mask
        if np.any((B == 0) & (A < 0)):
            continue
        low = max(lo, (-A[B > 0] / B[B > 0]).max(initial=0.0))
        high = min(hi, (-A[B < 0] / B[B < 0]).min(initial=np.inf))
        if low <= high and high > 0:
            t = low + min(0.1, (high - low) / 2)
            delta = (
                np.degrees(
                    np.arctan2(y + t * dy - lines[:, 1], x + t * dx - lines[:, 0])
                )
                - lines[:, 2]
                + 90
            ) % 180 - 90
            assert abs(delta).max() < eps + 1e-5
            return [low, high]
    return None


def threshold(center, mark):
    if mark_test(center, mark, 20) is None:
        return None
    low, high = 0.0, 20.0
    for _ in range(26):
        mid = (low + high) / 2
        if mark_test(center, mark, mid) is not None:
            high = mid
        else:
            low = mid
    return high


lines = np.vstack(list(orig["fixed"].values()))
names = ["P10", "below", "P11"]
dot = np.array([[684.0, 819.0], [477.0, 577.0]])
features = np.concatenate(
    [dot[None], np.array(read("src/behind")["heads"]).transpose(1, 0, 2)]
)
tags = ["rail1", "rail0"]
bounds = []
controls = []
marks = []
sensitivity = []
footprints = []
routes = []
model = dict(
    xy=s.tolist(),
    centers=tip.tolist(),
    markPixels=features.tolist(),
    families={},
    planes={},
    sections={},
)
for k, v in orig["fixed"].items():
    model["families"][k] = np.c_[
        np.array(v)[:, :2] @ rot + c.mean(0), np.zeros(3)
    ].tolist()
assert np.allclose(model["families"]["tips"], tip)

for i, p in enumerate(rear["poses"]):
    track = stereo(p, features)
    reproj = photo(p, track).transpose(1, 0, 2)
    if i == 0:
        model.update(
            cameras=p["cameras"],
            radial=rear["radial"],
            focal=p["focal"],
            offset=offset.tolist(),
            basis=trace["basis"],
            origin=trace["center"],
            unit=trace["unit"],
            marks=track.tolist(),
            polys=trace["polys"]["J012"],
        )
    for j, point in enumerate(track):
        marks.append(
            [i, p["name"], j, *point, *np.linalg.norm(reproj[j] - features[j], axis=1)]
        )
        for k, C in enumerate(tip):
            t = threshold(C, point) if i == 0 else None
            controls.append(
                [
                    i,
                    p["name"],
                    j,
                    names[k],
                    point[2] < 0,
                    t,
                    *[int(mark_test(C, point, e) != None) for e in [6, 6.5, 7, 8, 10]],
                ]
            )
    for tag in tags:
        xyz, volume, patch = hull(p, tag)
        m, n = plane(xyz)
        if i == 0:
            ref = np.array(
                [
                    [float(row[f]) for f in "xyz"]
                    for row in csv.DictReader(
                        open("evidence/trace-contact/samples.csv")
                    )
                    if row["sample"] == tag
                ]
            )
            np.testing.assert_allclose(xyz, ref, atol=1e-7)
            model["planes"][tag] = dict(
                samples=xyz.tolist(), m=m.tolist(), n=n.tolist()
            )
            obs = pairs(tag)
            for radius in [0, 12, 30, 50]:
                use = np.all(np.linalg.norm(obs - dot, axis=2) > radius, axis=1)
                H = cv.findHomography(obs[use, 0], obs[use, 1], 0)[0]
                pred = H @ np.r_[dot[0], 1]
                pred = pred[:2] / pred[2]
                footprints.append(
                    [
                        tag,
                        radius,
                        sum(use),
                        *pred,
                        np.linalg.norm(pred - dot[1]),
                        (track[0] - m) @ n,
                    ]
                )
        for mode, h in [("volume", volume), ("flat", patch)]:
            spans = [interval(h, C, s) for C in tip]
            overlap = common(spans)
            bounds.append(
                [
                    i,
                    p["name"],
                    tag,
                    mode,
                    xyz[:, 2].max(),
                    *sum([v or [None, None] for v in spans], []),
                    *(overlap or [None, None]),
                ]
            )
            if i:
                continue
            model["sections"][tag + "_" + mode] = dict(spans=spans, common=overlap)
            for k, cen in {
                **model["families"],
                "relief": np.array(trace["tips"]).mean(1),
            }.items():
                region = common([interval(h, np.array(C), s) for C in cen])
                sensitivity.append([tag, mode, k, "all", *(region or [None, None])])
            for group, v in orig["groups"].items():
                Z = np.array([v["x"], v["y"]]) @ rot + c.mean(0)
                region = common([interval(h, C, Z) for C in tip])
                if group != "all":
                    sensitivity.append(
                        [tag, mode, "tips", group, *(region or [None, None])]
                    )
        if i == 0:
            for depth in np.round(np.arange(3, 18.01, 0.05), 2):
                targets = hit(np.r_[s, depth], tip, m, n)
                pixels = photo(p, targets)
                for j, (q, obs) in enumerate(zip(targets, pixels.transpose(1, 0, 2))):
                    routes.append(
                        [
                            tag,
                            depth,
                            names[j],
                            *q,
                            *obs.ravel(),
                            np.linalg.norm(xyz - q, axis=1).min(),
                            int(
                                (
                                    q @ patch.equations[:-2, :3].T
                                    + patch.equations[:-2, 3]
                                ).max()
                                <= 1e-8
                            ),
                        ]
                    )
save(
    "bounds",
    "pose name samples model max_z P10_lo P10_hi below_lo below_hi P11_lo P11_hi common_lo common_hi",
    bounds,
)
save("centres", "samples model centers fit common_lo common_hi", sensitivity)
save("marks", "pose name feature x y z miss58 miss75", marks)
save(
    "controls",
    "pose name feature opening behind_plane nominal_min_up_to_20 allowed6 allowed6_5 allowed7 allowed8 allowed10",
    controls,
)
save(
    "transfer",
    "samples exclusion_radius retained predicted58to75_x predicted58to75_y miss75 signed_plane_offset",
    footprints,
)
save(
    "routes",
    "samples depth opening x y z u58 v58 u75 v75 nearest_sample in_footprint",
    routes,
)


# A different question: join a point first seen through P10 and the
# apparent rear spot, without any constraint from the earlier axis fits.
front = read("evidence/rear-p10/model")
cfg = read("src/cockpit-damage")
F = np.array(front["speck"])


def front_projection(name, X):
    M = np.array(trace["camera"][name])
    world = X @ np.array(trace["basis"]).T * trace["unit"] + trace["center"]
    q = world @ M[:, :3].T + M[:, 3]
    assert np.all(q[..., 2] > 0)
    v = q[..., :2] / q[..., 2:]
    return (
        trace["f"] * v * (1 + trace["k"] * (v * v).sum(-1, keepdims=True))
        + [2303.5, 1295.5]
        - cfg["views"][name][:2]
    )


def clearance(X):
    return np.array(
        [
            [
                cv.pointPolygonTest(
                    np.float32(cfg["outlines"][k]["top"]), tuple(uv), True
                )
                for uv in front_projection(k, X)
            ]
            for k in cfg["views"]
        ]
    ).T


def crossing(f, q, z=0):
    return f + (q - f) * ((z - f[2]) / (q[..., 2:] - f[2]))


def gap(x):
    return [
        cv.pointPolygonTest(np.float32(p[0]), tuple(x[:2]), True)
        for p in trace["polys"].values()
    ]


rings = {k: p[0] for k, p in trace["polys"].items()}
model.update(
    F=F.tolist(),
    rings=rings,
    tests=[],
    outlines=[cfg["outlines"][k]["top"] for k in cfg["views"]],
)
front_crops = read("src/p10-readings")["crops"]
model["speck"] = [
    (np.array(q) + front_crops[k][:2] - np.array(cfg["views"][k][:2])).tolist()
    for k, q in zip(cfg["views"], [[83, 56], [52, 42]])
]
testrows = []
shifts = []
altrows = []
assert list(cfg["views"]) == list(rings)
for i, p in enumerate(rear["poses"]):
    track = stereo(p, features)
    for kind, Q in [
        ("readings", track),
        ("rail1", stereo(p, pairs("rail1"))),
        ("rail0", stereo(p, pairs("rail0"))),
    ]:
        use = np.flatnonzero(Q[:, 2] < F[2])
        good = Q[use]
        X = crossing(F, good)
        # Very shallow intersections outside the field can fall behind a camera.
        for j, q, x in zip(use, good, X):
            g = gap(x)
            if np.linalg.norm(x) < 10:
                dist = clearance(x[None])[0]
            else:
                dist = [None] * 3
            ok = bool(min(g) >= 0)
            angle = np.degrees(np.arctan2(*(q - F)[1::-1])) % 180
            testrows.append([i, kind, j, *x[:2], *g, *dist, int(ok), angle])
            if i == 0 and kind in ("readings", "rail1"):
                model["tests"].append(
                    dict(
                        x=x.tolist(),
                        margins=g,
                        px=list(dist),
                        angle=angle,
                        front=[
                            front_projection(k, x[None])[0].tolist()
                            for k in cfg["views"]
                        ],
                        Q=q.tolist(),
                        rear=(
                            features[j] if kind == "readings" else pairs(kind)[j]
                        ).tolist(),
                    )
                )
            if i == 0 and kind == "readings" and j == 0:
                for z in np.arange(-0.1, 0.10001, 0.005):
                    t1 = crossing(F, q, z)
                    shifts.append([z, *t1[:2], *clearance(t1[None])[0]])
    if track[0, 2] < F[2]:
        for v in csv.DictReader(open("evidence/rear-p10/alternatives.csv")):
            if (
                float(v["sigma"]) != 1.5
                or float(v["depth"]) >= 0
                or max(float(v[k]) for k in ("miss_J007", "miss_J012")) > 3
            ):
                continue
            f = np.array([float(v[name]) for name in ("x", "y", "depth")])
            if f[2] <= track[0, 2]:
                continue
            cr = crossing(f, track[0])
            altrows.append([i, v["J012_x"], v["J012_y"], *f, *cr[:2], *gap(cr)])
save(
    "pair-test",
    "pose set index x y margin7 margin12 margin15 px7 px12 px15 inside angle_deg",
    testrows,
)
save("plane-shift", "z x y px7 px12 px15", shifts)
save(
    "alternatives",
    "pose J012_x J012_y x y z intercept_x intercept_y margin7 margin12 margin15",
    altrows,
)

# Test all 81 integer offsets in [-1,1] per coordinate on the rear mark.
# Retain the independent forward point and main cameras unchanged.
perturb = []
delta = np.array(list(itertools.product(range(-1, 2), repeat=4))).reshape(-1, 2, 2)
trial = stereo(rear["poses"][0], dot + delta)
for change, q in zip(delta, trial):
    x = crossing(F, q)
    g = gap(x)
    perturb.append(
        [
            *change.ravel(),
            *q,
            *g,
            int(min(g) >= 0),
            *[int(mark_test(C, q, 6.5) is not None) for C in tip],
        ]
    )
save(
    "pixel-shift",
    "dx58 dy58 dx75 dy75 x y z margin7 margin12 margin15 inside P10 below P11",
    perturb,
)
(out / "model.json").write_text(json.dumps(model, indent=2, allow_nan=False) + "\n")
