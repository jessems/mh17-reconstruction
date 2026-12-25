"""Measure an apparent edge inside the opening below P10. Run at project root."""

import argparse, csv, io, hashlib, zipfile
from pathlib import Path
import numpy as np
import cv2 as cv
from PIL import Image
from scipy.optimize import linprog
import p11 as g
import behind as rear

cv.setNumThreads(1)
out = Path("evidence/rear-lower")
out.mkdir(exist_ok=True)
cli = argparse.ArgumentParser(description=__doc__)
cli.add_argument("--archive", type=Path)
args = cli.parse_args()


def table(key, header, rows):
    with (out / (key + ".csv")).open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(rows)


lower = rear.openings()[1]
offset = {
    n: np.int32(np.round(g.crop_pixel(n, lower) + g.boxes[n][:2])) - [80, 54]
    for n in g.boxes
}


def obs(n, p):
    return np.array(p) + offset[n] - g.boxes[n][:2]


sources = []
if not args.archive:
    saved = {
        r["view"]: r["crop_sha256"]
        for r in csv.DictReader((out / "sources.csv").open())
    }
for n, xy in offset.items():
    c = rear.front[n]
    dest = out / (n + ".png")
    box = [*xy, *(xy + [160, 108])]
    if args.archive:
        with zipfile.ZipFile(args.archive) as z:
            raw = z.read(c["source"])
        assert hashlib.sha256(raw).hexdigest() == c["sourceHash"]
        with Image.open(io.BytesIO(raw)) as im:
            im.crop(box).save(dest)
    digest = hashlib.sha256(dest.read_bytes()).hexdigest()
    if not args.archive:
        assert digest == saved[n]
    sources.append([n, c["source"], c["sourceHash"], *box, digest])
table("sources", "view original original_sha256 x y right bottom crop_sha256", sources)
imgs = {n: cv.imread(str(out / (n + ".png")), 0) for n in g.boxes}
# Approximate lines selected by eye in native crops, (row,column).
seed = {
    "J007": [[40, 71], [66, 50]],
    "J012": [[46, 64], [63, 58]],
    "J015": [[50, 94], [60, 80]],
}


def rim(n, step=2, width=4):
    im = imgs[n].astype(float)
    start, end = seed[n]
    values = []
    for y in range(start[0], end[0] + 1):
        x = int(np.rint(np.interp(y, [start[0], end[0]], [start[1], end[1]])))
        choices = np.arange(x - width, x + width + 1)
        contrast = im[y, choices - step] - im[y, choices + step]
        values.append([choices[contrast.argmax()], y, contrast.max()])
    return np.array(values)


def limits(h, axis=g.normal, base=g.origin):
    hi = g.furthest(h, axis, base)
    return (None, None) if hi is None else (-g.furthest(h, -axis, base), hi)


def plane(xyz):
    center = xyz.mean(0)
    axis = np.linalg.svd(xyz - center, full_matrices=False)[2][-1]
    return axis * np.sign(g.normal @ axis), center


edge = {n: obs(n, rim(n)[:, :2]) for n in seed}
aperture = {n: g.damage["outlines"][n]["below"] for n in seed}
table("readings", "view x y contrast", [[n, *p] for n in seed for p in rim(n)])
subsets = [*g.combinations(seed, 2), tuple(seed)]
rows = []
for ids in subsets:
    for kind, points in [("aperture", aperture), ("edge", edge)]:
        for pad in [0.25, 1, 2.5, 4, 6, 8, 10]:
            h = g.constraints({n: points[n] for n in ids}, pad)
            rows.append(["+".join(ids), kind, pad, *limits(h)])
table("regions", "views region pad_px min_behind max_behind", rows)
near = sorted(g.anchors, key=lambda k: g.norm(g.anchors[k] - lower))
planes = {"all": (g.normal, g.origin)}
for k in near:
    planes["omit_" + k] = plane(np.array([v for n, v in g.anchors.items() if k != n]))
for j in [5, 7, 9]:
    planes["nearest_" + str(j)] = plane(np.array([g.anchors[k] for k in near[:j]]))
rows = []
details = []
for step, width in [(2, 4), (1, 4), (3, 4), (2, 3), (2, 5)]:
    traces = {n: obs(n, rim(n, step, width)[:, :2]) for n in seed}
    for pad in [1, 2.5, 4, 6]:
        boxes = [g.constraints(dict(traces, J007=[p]), pad) for p in traces["J007"]]
        for label, pars in planes.items():
            if label != "all" and ((step, width) != (2, 4) or pad not in [2.5, 4]):
                continue
            # One LP per row for each alternate plane. Bounds are deliberately permissive.
            result = [limits(h, *pars) for h in boxes]
            if label == "all" and (step, width) == (2, 4):
                details.extend(
                    [[pad, *p, *r] for p, r in zip(rim("J007")[:, :2], result)]
                )
            feasible = [r for r in result if r[0] is not None]
            rows.append(
                [
                    step,
                    width,
                    pad,
                    label,
                    len(feasible),
                    sum(a > 0 for a, b in feasible),
                    sum(a <= 0 <= b for a, b in feasible),
                    min((a for a, b in feasible), default=None),
                    max((b for a, b in feasible), default=None),
                ]
            )
table("sections", "pad_px x y min_behind max_behind", details)
table(
    "sensitivity",
    "contrast_offset window pad_px plane feasible strictly_behind includes_zero min_behind max_behind",
    rows,
)


# A possible common point in the convex enclosure of measured strip texture.
# Each candidate is a convex combination of 3D texture samples.
def inside(h, xyz):
    m = ((xyz - g.origin) / g.unit) @ h[:, :3].T + h[:, 3]
    test = linprog(
        np.zeros(len(m)),
        m.T,
        np.zeros(len(h)),
        np.ones((1, len(m))),
        [1],
        method="highs",
    )
    assert test.status in (0, 2)
    return int(test.success)


lm = {i: rear.triangulate(rear.picks[i]) for i in rear.controls + [rear.check]}
checks = {
    (key, w, ids): g.constraints({n: q[n] for n in ids}, w)
    for key, q in [("edge", edge), ("aperture", aperture)]
    for w in [2.5, 4, 6]
    for ids in subsets
}
rows = []
for trial in csv.DictReader((rear.E / "sensitivity.csv").open()):
    if trial["opening"] != "Below P10":
        continue
    label, f = trial["fit"], float(trial["rear_focal_multiplier"])
    use = list(rear.controls)
    if label == "front_error_under_4":
        use = [n for n in use if lm[n][1] < 4]
    if label == "first_ten":
        use = use[:10]
    if label == "include_fold":
        use.append(rear.check)
    if label.startswith("omit_"):
        use.remove(label[5:])
    contrast = int(label != "raw_contrast")
    fit = rear.solve(
        lm,
        rear.openings(),
        use,
        f,
        "linear" if label == "linear" else "soft_l1",
        contrast,
    )
    assert abs(fit["stereoMedian"] - float(trial["stereo_median"])) < 0.0001
    samples = np.loadtxt(rear.E / f"rail{contrast}.csv", delimiter=",", skiprows=1)
    pairs = np.unique(samples[:, :4], axis=0).reshape(-1, 2, 2)
    uv = rear.rays((pairs + rear.offset + 0.5) / rear.scale, rear.focal * f)
    pts = cv.triangulatePoints(*fit["cameras"], uv[:, 0].T.copy(), uv[:, 1].T.copy()).T
    xyz = pts[:, :3] / pts[:, 3:]
    normal, center = plane(xyz)
    for (key, w, ids), h in checks.items():
        a, b = limits(h, normal, center)
        rows.append(
            [
                label,
                f,
                len(use),
                fit["stereoMedian"],
                key,
                w,
                "+".join(ids),
                inside(h, xyz),
                int(a <= 0 <= b),
                a,
                b,
            ]
        )
table(
    "strip",
    "fit multiplier controls stereo_median region pad_px views meets_3D_hull meets_infinite_plane min_beyond_strip max_beyond_strip",
    rows,
)

# Cross-check that each smaller feasible region is contained in the larger one.
for file, group in [("regions", ["views", "region"]), ("sections", ["x", "y"])]:
    last = {}
    for r in csv.DictReader((out / (file + ".csv")).open()):
        k = tuple(r[f] for f in group)
        if not r["min_behind"]:
            assert k not in last
            continue
        lo, hi = float(r["min_behind"]), float(r["max_behind"])
        if k in last:
            assert lo <= last[k][0] + 1e-6 and hi >= last[k][1] - 1e-6
        assert lo <= hi + 1e-6
        last[k] = (lo, hi)
assert len(rows) == 33 * 2 * 3 * 4
