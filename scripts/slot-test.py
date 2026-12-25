"""Check J008 silhouette of P11 using four registrations and frozen profiles."""

import csv
import hashlib
import json
from pathlib import Path

import cv2 as cv
import numpy as np
from scipy.ndimage import gaussian_filter1d

cv.setNumThreads(1)
out = Path("evidence/slot-test")
out.mkdir(exist_ok=True)


def load(name):
    return json.loads((Path("evidence") / name / "model.json").read_text())


t = load("trace")
src = load("lip-slot")
reg = load("skin-map")
with Path("evidence/p11/sources.csv").open() as sources:
    info = next(r for r in csv.DictReader(sources) if r["id"] == "J008")
photo = Path(info["file"])
assert hashlib.sha256(photo.read_bytes()).hexdigest() == info["crop_sha256"]
crop = np.array([int(info[k]) for k in ["x0", "y0"]])
im = cv.imread(str(photo), 0).astype(np.float32)
M = np.array(t["camera"]["J008"])


def project(P):
    q = (P @ np.array(t["basis"]).T * t["unit"] + t["center"]) @ M[:, :3].T + M[:, 3]
    v = q[..., :2] / q[..., 2:]
    return (
        v * t["f"] * (1 + t["k"] * (v * v).sum(-1, keepdims=True))
        + [2303.5, 1295.5]
        - crop
    )


keys = sorted(src["profiles"], key=float)
P = np.array([src["profiles"][k]["points"] for k in keys])
P[:, :, :2] = P[:, :, :2] @ src["basis"] + src["center"]
ref = P.copy()
ref[:, :, 2] = np.array([src["profiles"][k]["surface"] for k in keys])
raw = project(P)
for j, key in enumerate(["upper11", "lower11"]):
    assert np.allclose(
        raw[3, j],
        np.array(reg["regions"][key]["projected"]["J008"][0])
        + reg["bounds"]["J008"][:2]
        - crop,
    )
shift = np.array(reg["translation"])
uv = raw + shift
# Probe upper and lower edges separately along one common normal.
u = (uv[-1] - uv[0]).mean(0)
u /= np.linalg.norm(u)
normal = u[::-1] * [-1, 1]
steps = np.arange(-20, 20.01, 0.125)
grid = uv[:, :, None, :] + steps[None, None, :, None] * normal
vals = cv.remap(
    im, np.float32(grid.reshape(-1, len(steps), 2)), None, cv.INTER_LINEAR
).reshape(*grid.shape[:-1])
rows = []
overlays = {}
for sigma in [0.8, 1.3, 2.0]:
    smooth = gaussian_filter1d(vals, sigma / 0.125, axis=-1)
    gradient = np.gradient(smooth, 0.125, axis=-1) * np.array([-1, 1])[None, :, None]
    search = np.where(abs(steps) <= 14, gradient, -np.inf)
    idx = search.argmax(-1)
    obs = uv + steps[idx, None] * normal
    if sigma == 1.3:
        overlays = {
            "raw": raw.tolist(),
            "aligned": uv.tolist(),
            "observed": obs.tolist(),
            "local": (project(ref) + shift).tolist(),
            "normal": normal.tolist(),
            "stations": keys,
        }
    for i, k in enumerate(keys):
        for j, label in enumerate(["upper", "lower"]):
            offsets = [
                (obs[i, j] - a[i, j]) @ normal for a in [raw, uv, project(ref) + shift]
            ]
            rows.append(
                [
                    sigma,
                    k,
                    label,
                    *raw[i, j],
                    *uv[i, j],
                    *obs[i, j],
                    *offsets,
                    gradient[i, j, idx[i, j]],
                ]
            )
with (out / "edges.csv").open("w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(
        [
            "sigma",
            "station",
            "edge",
            "raw_x",
            "raw_y",
            "aligned_x",
            "aligned_y",
            "peak_x",
            "peak_y",
            "miss_raw",
            "miss_aligned",
            "miss_local",
            "gradient",
        ]
    )
    w.writerows(rows)
(out / "model.json").write_text(json.dumps(overlays, indent=2) + "\n")
print(normal)
for r in rows[14:28]:
    print(r[1], r[2], np.round(r[9:], 2))

deltas = [[0, 0], [-6.5, -2], [-6.5, -0.5], [-8, 0]]
hypotheses = {"3d": raw, "plane": project(ref)}
origin = np.array([97, 76])


def cross(edge, pos):
    x = (edge - origin) @ u
    assert np.all(np.diff(x, axis=0) > 0)
    return np.stack(
        [
            np.interp(
                pos[..., j],
                x[:, j],
                (edge[:, j] - origin) @ normal,
                left=np.nan,
                right=np.nan,
            )
            for j in range(2)
        ],
        axis=-1,
    )


fixed = (uv - origin) @ u
common = np.logical_and.reduce(
    [np.isfinite(cross(e + d, fixed)) for d in deltas for e in hypotheses.values()]
)


def save(name, header, rows):
    with (out / (name + ".csv")).open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(rows)


variants = []
for i, sigma in enumerate([0.8, 1.3, 2.0]):
    obs = np.array([r[7:9] for r in rows[14 * i : 14 * (i + 1)]]).reshape(7, 2, 2)
    for d in deltas:
        for k, e in hypotheses.items():
            a = np.abs((obs - e - d) @ normal)
            b = np.abs((obs - origin) @ normal - cross(e + d, fixed))
            variants.append(
                [
                    sigma,
                    *d,
                    k,
                    np.median(a),
                    np.isfinite(b).sum(),
                    common.sum(),
                    np.median(b[common]),
                ]
            )
            if sigma == 1.3:
                print(d, k, np.round(variants[-1][4:], 2))
save(
    "variants",
    "sigma dx dy model median_station_abs supported common median_common_crossing_abs",
    variants,
)


windows = {
    "half": (0, 2, 15, 19),
    "half_inner": (2, 5, 15, 19),
    "half_outer": (0, 2, 13, 16),
}
methods = ["peak", 75, 100, 125, 150, *windows]


def pick(smooth, grad, method):
    picks = []
    for y, g in zip(smooth, grad):
        if method == "peak":
            side = [
                steps[
                    np.where(
                        (steps * sign > 0) & (steps * sign <= 18), sign * g, -np.inf
                    ).argmax()
                ]
                for sign in [-1, 1]
            ]
        else:
            side = []
            for sign in [-1, 1]:
                s = y[::sign][len(y) // 2 :]
                if method in windows:
                    a, b, c, d = windows[method]
                    inner = np.median(s[8 * a : 8 * b + 1])
                    outer = np.median(s[8 * c : 8 * d + 1])
                    if outer <= inner:
                        side.append(np.nan)
                        continue
                    level = (inner + outer) / 2
                else:
                    level = method
                hits = np.flatnonzero(s >= level)
                if not hits.size or hits[0] == 0:
                    side.append(np.nan)
                    continue
                h = hits[0]
                side.append(
                    sign * 0.125 * (h - 1 + (level - s[h - 1]) / (s[h] - s[h - 1]))
                )
        picks.append(side)
    return np.asarray(picks)


positions = np.arange(-2, 9, 2)
both = np.repeat(positions[:, None], 2, axis=1)
pred = {
    tuple(d): np.array(
        [np.diff(cross(e + d, both), axis=-1).ravel() for e in hypotheses.values()]
    )
    for d in deltas
}
assert np.isfinite(list(pred.values())).all()
grid = origin + positions[:, None, None] * u + steps[None, :, None] * normal
val = cv.remap(im, np.float32(grid), None, cv.INTER_LINEAR)
widths = []
summary = []
for sigma in [0.8, 1.3, 2.0]:
    smooth = gaussian_filter1d(val, sigma / 0.125, axis=-1)
    grad = np.gradient(smooth, 0.125, axis=-1)
    for method in methods:
        picks = pick(smooth, grad, method)
        width = np.diff(picks, axis=1).ravel()
        for d, (p, q) in pred.items():
            for j, r in enumerate(positions):
                widths.append([sigma, method, r, *d, *picks[j], width[j], p[j], q[j]])
            valid = np.isfinite(width)
            if valid.any():
                summary.append(
                    [
                        sigma,
                        method,
                        *d,
                        valid.sum(),
                        *[
                            np.median(z[valid])
                            for z in [width, p, q, abs(p - width), abs(q - width)]
                        ],
                    ]
                )
                if d == tuple(shift):
                    print(method, np.round(summary[-1][4:], 2), np.round(width, 2))
save(
    "widths",
    "sigma method position dx dy upper lower width predicted_3d predicted_plane",
    widths,
)
save(
    "width-summary",
    "sigma method dx dy supported median_width median_3d median_plane median_abs_3d median_abs_plane",
    summary,
)


def angle(x, y):
    if len(x) < 4:
        return np.nan
    i, j = np.triu_indices(len(x), k=1)
    slopes = (y[j] - y[i]) / (x[j] - x[i])
    return np.degrees(np.arctan(np.median(slopes)))


angles = []
points = []
for j, (side, start, end) in enumerate([("upper", -31, 8), ("lower", -2, 36)]):
    x = np.arange(start, end + 1)
    xp = np.repeat(x[:, None], 2, axis=1)
    grid = origin + x[:, None, None] * u + steps[None, :, None] * normal
    vals = cv.remap(im, np.float32(grid), None, cv.INTER_LINEAR)
    for sigma in [0.8, 1.3, 2.0]:
        smooth = gaussian_filter1d(vals, sigma / 0.125, axis=-1)
        grad = np.gradient(smooth, 0.125, axis=-1)
        for method in methods:
            yy = pick(smooth, grad, method)[:, j]
            for a, b in zip(x, yy):
                points.append([side, sigma, method, a, b])
            for d in deltas:
                h = [cross(e + d, xp)[:, j] for e in hypotheses.values()]
                assert np.all(np.isfinite(h))
                for a, b in [
                    (start, end),
                    (-2, 8),
                    (start, start + 15),
                    (end - 15, end),
                ]:
                    ok = (x >= a) & (x <= b) & np.isfinite(yy)
                    vals2 = [angle(x[ok], z[ok]) for z in [yy, *h]]
                    angles.append([side, sigma, method, *d, a, b, sum(ok), *vals2])
                    if list(d) == list(shift) and (
                        method == "peak"
                        and (sigma == 1.3 or a == start and b == end)
                        or method in windows
                        and sigma == 1.3
                        and a == start
                        and b == end
                    ):
                        print(side, sigma, method, a, b, ok.sum(), np.round(vals2, 2))
save(
    "directions",
    "side sigma method dx dy start end supported observed_deg projected_3d_deg projected_plane_deg",
    angles,
)
save("direction-samples", "side sigma method position normal_reading", points)
print("image angle", np.degrees(np.arctan2(u[1], u[0])))
