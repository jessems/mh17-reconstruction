"""Independent texture tests of the J008 offset. All coordinates are native crop pixels."""

import hashlib, json, csv
from pathlib import Path
import cv2 as cv
import numpy as np

cv.setNumThreads(1)
base = Path("evidence/skin-map")
dest = Path("evidence/five")
dest.mkdir(exist_ok=True)
m = json.loads((base / "model.json").read_text())
t = json.loads(Path("evidence/trace/model.json").read_text())


def save(name, cols, rows):
    with (dest / (name + ".csv")).open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cols.split())
        for row in rows:
            assert len(row) == len(cols.split())
            w.writerow(row)


def project(n, X):
    a = np.array(t["camera"][n])
    q = X @ (a[:, :3] @ np.array(t["basis"]) * t["unit"]).T + (
        a[:, :3] @ t["center"] + a[:, 3]
    )
    v = q[..., :2] / q[..., 2:]
    return (
        v * t["f"] * (1 + t["k"] * (v * v).sum(-1, keepdims=True))
        + [2303.5, 1295.5]
        - np.array(m["bounds"][n][:2])
    )


ims = {}
for row in csv.DictReader((base / "sources.csv").open()):
    n = row["view"]
    if n in m["bounds"]:
        file = base / (n + ".png")
        assert hashlib.sha256(file.read_bytes()).hexdigest() == row["crop_sha256"]
        ims[n] = cv.imread(str(file), 0).astype("f")
H = np.load(base / "depth.npz")["height"]
origin = np.array(m["regions"]["P10"]["median"][:2])
# Disjoint rectangular tiles. All retained points within each tile use their own depth.
y, x = np.indices(H.shape)
xyz = np.stack([x * 0.02 - 2.5, y * 0.02 - 1.8, H / 200], axis=-1)


def tiles(size):
    h, w = H.shape
    P = (
        xyz[: h // size * size, : w // size * size]
        .reshape(h // size, size, w // size, size, 3)
        .transpose(0, 2, 1, 3, 4)
        .reshape(-1, size * size, 3)
    )
    keep = P[..., 2] > -1
    P[..., 2] = np.where(keep, P[..., 2], 0)
    q = project("J008", P)
    ok = ((q > 11) & (q < np.array(ims["J008"].shape[::-1]) - 12)).all(-1)
    use = (keep.sum(1) >= 0.6 * size**2) & (ok | ~keep).all(1)
    return P[use], keep[use]


def sample(n, q, mask):
    p = cv.remap(ims[n], q.astype("f"), None, cv.INTER_LINEAR)
    p = (p - (p * mask).sum(-1, keepdims=True) / mask.sum(-1, keepdims=True)) * mask
    return p / np.sqrt((p * p).sum(-1, keepdims=True) + 1e-9)


def calculate(size):
    P, mask = tiles(size)
    refs = [n for n in ims if n != "J008"]
    target = np.stack([sample(n, project(n, P), mask) for n in refs])
    uv = project("J008", P).astype("f")
    ctr = P[:, :, :2].mean(1)
    shifts = np.array(
        [(x / 2, y / 2) for x in range(-20, 21) for y in range(-20, 21)], dtype="f"
    )
    scores = np.array([(target * sample("J008", uv + s, mask)).sum(-1) for s in shifts])
    return refs, ctr, shifts, scores


def first():
    rows = []
    for size in [16, 12, 20]:
        refs, ctr, shifts, scores = calculate(size)
        d = np.linalg.norm(ctr - origin, axis=1)
        # Include only complete tiles beyond the split radius.
        r = size * 0.02 / np.sqrt(2)
        fit = d > 1.5 + r
        test = d < 1.25 - r
        fixed = np.where((shifts == m["translation"]).all(1))[0][0]
        for n, A in zip(refs + ["joint"], [*scores.transpose(1, 0, 2), scores.mean(1)]):
            for tag, use in [
                ("far", fit),
                ("near", test),
                ("all", np.ones(len(d), bool)),
            ]:
                k = A[:, use].mean(1).argmax()
                rows.append(
                    [
                        size,
                        n,
                        tag,
                        use.sum(),
                        *shifts[k],
                        A[k, use].mean(),
                        A[fixed, test].mean(),
                        A[k, test].mean(),
                        (A[k, test] > A[fixed, test]).sum(),
                    ]
                )
    save(
        "tiles", "size view fit count dx dy fit_score near_old near_new improved", rows
    )


def second():
    # Estimate a spatially varying correction from the peak for each tile.
    # Keep the same candidates for comparison of predictors on untouched tiles.
    from scipy.optimize import least_squares

    rows = []
    projected = []
    held = []
    for size in [12, 16, 20]:
        refs, ctr, shifts, rc = calculate(size)
        joint = rc.mean(1)
        d = np.linalg.norm(ctr - origin, axis=1)
        r = size * 0.02 / np.sqrt(2)
        far = d > 1.5 + r
        near = d < 1.25 - r
        picks = shifts[joint.argmax(0)]
        P, mask = tiles(size)
        uv = (project("J008", P) * mask[..., None]).sum(1) / mask.sum(1, keepdims=True)

        def design(p):
            return np.column_stack([np.ones(len(p)), (p - [300, 300]) / 200])

        X = design(uv)
        for cut in [0, 0.6, 0.75]:
            good = (joint.max(0) >= cut) & (abs(picks) < 10).all(1)
            for name, p in [("shift", 1), ("affine", 3)]:

                def fit(use):
                    A = X[use & good, :p]
                    b = picks[use & good]
                    return least_squares(
                        lambda v: (A @ v.reshape(p, 2) - b).ravel(),
                        np.zeros(p * 2),
                        loss="soft_l1",
                        f_scale=1.0,
                    ).x.reshape(p, 2)

                B = fit(far)
                pred = X[:, :p] @ B
                # Also test transfer in four contiguous quadrants, one held out at a time.
                labels = (ctr[:, 0] > 0.7) * 2 + (ctr[:, 1] > 0.6)
                block = np.zeros_like(pred)
                for j in range(4):
                    use = labels == j
                    block[use] = X[use, :p] @ fit(~use)

                def evaluate(U):
                    i = ((shifts[:, None] - U) ** 2).sum(-1).argmin(0)
                    return joint[i, np.arange(len(i))]

                a = evaluate(pred)
                b = evaluate(block)
                for k, v in m["regions"].items():
                    pt = np.median(v["projected"]["J008"], axis=0)
                    correction = (design(pt[None])[:, :p] @ B)[0]
                    projected.append([size, cut, name, k, *correction])
                rows.append(
                    [
                        size,
                        cut,
                        name,
                        (far & good).sum(),
                        near.sum(),
                        a[near].mean(),
                        b.mean(),
                        np.median(np.linalg.norm(block[good] - picks[good], axis=1)),
                    ]
                )
                if size == 12 and cut == 0.6:
                    for i in range(len(ctr)):
                        held.append(
                            [
                                i,
                                *ctr[i],
                                *uv[i],
                                int(far[i]),
                                int(near[i]),
                                int(good[i]),
                                *picks[i],
                                joint[:, i].max(),
                                name,
                                *pred[i],
                                a[i],
                                *block[i],
                                b[i],
                            ]
                        )
    save(
        "transfer",
        "size cut model used near near_score quadrant_score quadrant_median_pixel",
        rows,
    )
    save("predictions", "size cut model edge dx dy", projected)
    save(
        "blocks",
        "tile x y u v far near good dx dy peak model fitted_x fitted_y score held_x held_y held_score",
        held,
    )


M = np.array(t["camera"]["J007"])
eye = (-M[:, :3].T @ M[:, 3] - t["center"]) @ np.array(t["basis"]) / t["unit"]
arc = np.array(m["regions"]["P10"]["points"])


def layers(P, z):
    return eye + (P[:, None] - eye) * (
        (z[None, :, None] - eye[2]) / (P[:, None, 2:] - eye[2])
    )


def offsets():
    yield "nominal", np.zeros(2)
    yield "previous", np.array(m["translation"])
    marks = np.array(
        [
            [r["dx"], r["dy"]]
            for r in csv.DictReader(open("evidence/mark-fit/centres.csv"))
            if r["dx"]
        ],
        float,
    )
    yield "marks", np.median(marks, 0)
    for row in csv.DictReader((dest / "tiles.csv").open()):
        if row["size"] == "12" and row["view"] == "joint":
            yield row["fit"], np.array([row["dx"], row["dy"]], float)
    for row in csv.DictReader((dest / "predictions.csv").open()):
        if (
            row["size"] == "12"
            and row["cut"] == "0.6"
            and row["model"] == "affine"
            and row["edge"] == "P10"
        ):
            yield "affine", np.array([row["dx"], row["dy"]], float)


def sweep(n, P, z, offset, sigma, sign):
    q = project(n, layers(P, z)) + offset
    step = np.gradient(q, axis=1)
    step /= np.linalg.norm(step, axis=2, keepdims=True)

    def read(uv):
        return cv.remap(
            cv.GaussianBlur(ims[n], (0, 0), sigma),
            uv.astype("f"),
            None,
            cv.INTER_LINEAR,
        )

    assert np.all((q > 2) & (q < np.array(ims[n].shape[::-1]) - 3))
    return sign * (read(q + 2 * step) - read(q - 2 * step)), q


def third():
    z = np.arange(-100, 501) * 0.001
    rows = []
    data = {}
    summary = []
    for n, sign in [("J008", 1), ("J014", -1), ("J012", 1), ("J015", -1)]:
        for name, off in offsets() if n == "J008" else [("nominal", np.zeros(2))]:
            for sigma in [0.8, 1.3, 2]:
                score, proj = sweep(n, arc, z, off, sigma, sign)
                k = score.argmax(1)
                best = z[k]
                summary.append(
                    [
                        n,
                        name,
                        *off,
                        sigma,
                        *np.percentile(best, [0, 50, 100]),
                        np.median(score.max(1)),
                        np.median(score[:, 200]),
                        np.median(score[:, 360]),
                    ]
                )
                for i, j in enumerate(k):
                    rival = score[i, abs(z - best[i]) > 0.05].max()
                    rows.append(
                        [
                            n,
                            name,
                            sigma,
                            24 + i,
                            best[i],
                            *proj[i, j],
                            score[i, j],
                            rival,
                            arc[i, 2],
                        ]
                    )
                if sigma == 1.3:
                    data[n + "_" + name] = dict(
                        offset=off.tolist(),
                        pixels=proj[np.arange(len(k)), k].tolist(),
                        height=best.tolist(),
                        profile=np.median(score, axis=0)[::5].round(2).tolist(),
                    )
    save(
        "sweep",
        "view alignment dx dy sigma min_z median_z max_z contrast at100 at260",
        summary,
    )
    save(
        "picks",
        "view alignment sigma station z u v contrast alternative initial_z",
        rows,
    )
    (dest / "profiles.json").write_text(json.dumps(data, separators=(",", ":")) + "\n")


def surface(P):
    # Intersect the J007 ray with a robust local plane instead of moving straight down in z.
    a = xyz[::3, ::3].reshape(-1, 3)
    a = a[a[:, 2] > -1]
    result = []
    for q in P:
        dist = np.linalg.norm(a[:, :2] - q[:2], axis=1)
        select = (dist <= 1.25) & (dist >= 0.35)
        x, y, z = (a[select] - q).T
        X = np.c_[np.ones(len(z)), x, y]
        W = np.exp(-2 * (dist[select] / 1.25) ** 2)
        w = W
        for _ in range(4):
            b = np.linalg.lstsq(X * w[:, None], z * w, rcond=None)[0]
            w = W / np.sqrt(1 + ((X @ b - z) / 0.04) ** 2)
        vec = (q - eye) / (q[2] - eye[2])
        depth = q[2] + b[0] / (1 - vec[:2] @ b[1:])
        footprint = cv.convexHull(np.float32(X[:, 1:]))
        margin = cv.pointPolygonTest(footprint, tuple(vec[:2] * (depth - q[2])), True)
        result.append([depth, margin])
    return np.array(result)


def fourth():
    z = np.arange(-100, 501) * 0.001
    P = np.array(json.load(open("evidence/lip-top/model.json"))["gradient"]["xyz"])
    local = surface(P)
    rows = []
    groups = []
    plot = {}
    for name in ["nominal", "previous", "marks", "far", "near", "affine"]:
        off = dict(offsets())[name]
        for sigma in [0.8, 1.3, 2]:
            scores = []
            heights = []
            for n in ["J008", "J012", "J015", "J014"]:
                score, proj = sweep(
                    n, P, z, off if n == "J008" else np.zeros(2), sigma, 1
                )
                mag = np.abs(score)
                heights.append(z[mag.argmax(1)])
                scores.append(score[np.arange(len(P)), mag.argmax(1)])

            a, b, c, d = heights
            spread = np.ptp(heights[:3], axis=0)
            strength = np.min(np.abs(scores[:3]), axis=0)
            ok = (spread <= 0.06) & (strength >= 40)
            mid = np.median(heights[:3], axis=0)
            for i, (plane, margin) in enumerate(local):
                rows.append(
                    [
                        name,
                        sigma,
                        i,
                        P[i, 2],
                        plane,
                        margin,
                        a[i],
                        b[i],
                        c[i],
                        d[i],
                        spread[i],
                        strength[i],
                        *np.array(scores)[:, i],
                        int(ok[i]),
                    ]
                )
            for lo, hi in [(0, 23), (24, 32), (33, 40), (0, 40)]:
                s = slice(lo, hi + 1)
                groups.append(
                    [
                        name,
                        sigma,
                        lo,
                        hi,
                        ok[s].sum(),
                        np.median(spread[s]),
                        np.median(a[s]),
                        np.median(b[s]),
                        np.median(c[s]),
                        np.median(d[s]),
                        np.median(mid[s] - local[s, 0]),
                    ]
                )
            if sigma == 1.3:
                plot[name] = (
                    np.array([*heights, local[:, 0], local[:, 1], strength, spread])
                    .round(4)
                    .tolist()
                )
    save(
        "arc",
        "alignment sigma station prior_z local_z margin J008 J012 J015 J014 spread strength score8 score12 score15 score14 pass",
        rows,
    )
    save(
        "segments",
        "alignment sigma first last pass_count spread J008 J012 J015 J014 median_gap",
        groups,
    )
    (dest / "arc.json").write_text(json.dumps(plot, separators=(",", ":")) + "\n")


def move_pixels(P, norm, offset):
    xy = project("J007", P) + norm * offset
    a = np.array(t["camera"]["J007"])
    v = (xy + np.array(m["bounds"]["J007"][:2]) - [2303.5, 1295.5]) / t["f"]
    q = v.copy()
    for _ in range(8):
        q = v / (1 + t["k"] * (q * q).sum(1, keepdims=True))
    ray = np.c_[q, np.ones(len(P))] @ np.linalg.inv(a[:, :3] @ np.array(t["basis"])).T
    return eye + ray * ((P[:, 2:] - eye[2]) / ray[:, 2:])


def fifth(prefix=""):
    z = np.arange(-400, 801) * 0.001 if prefix else np.arange(-100, 501) * 0.001
    P = np.array(json.load(open("evidence/lip-top/model.json"))["gradient"]["xyz"])
    normal = np.gradient(project("J007", P), axis=0)[:, ::-1] * [-1, 1]
    normal /= np.linalg.norm(normal, axis=1, keepdims=True)
    rows = []
    samples = []
    data = {}
    for delta in [0, -1, 1, -2, 2, -4, 4, -8, 8, -12, 12]:
        pts = move_pixels(P, normal, delta)
        for sigma in [0.8, 1.3, 2]:
            other = []
            for n in ["J012", "J015", "J014"]:
                s, _ = sweep(n, pts, z, np.zeros(2), sigma, 1)
                other.append(z[abs(s).argmax(1)])
            for name, shift in offsets():
                score, _ = sweep("J008", pts, z, shift, sigma, 1)
                depths = np.array([z[abs(score).argmax(1)], *other])
                spread = np.ptp(depths, axis=0)
                for lo, hi in [(0, 40), (24, 32), (33, 38), (0, 23)]:
                    cut = slice(lo, hi + 1)
                    a = depths[:, cut]
                    rows.append(
                        [
                            name,
                            sigma,
                            delta,
                            lo,
                            hi,
                            np.median(spread[cut]),
                            (spread[cut] <= 0.06).sum(),
                            np.median(a[:, 0]),
                            np.median(a[:, -1]),
                            (np.diff(a, axis=1) < 0).sum(),
                        ]
                    )
                if name == "affine" and sigma == 1.3:
                    data[str(delta)] = depths.round(4).tolist()
                    for i in range(41):
                        samples.append(
                            [
                                delta,
                                i,
                                *project("J007", pts)[i],
                                *depths[:, i],
                                spread[i],
                            ]
                        )
    save(
        prefix + "displaced",
        "alignment sigma offset first last median_spread within060 first_z last_z descending",
        rows,
    )
    save(prefix + "checks", "offset index u v J008 J012 J015 J014 spread", samples)
    (dest / (prefix + "shifts.json")).write_text(
        json.dumps(data, separators=(",", ":")) + "\n"
    )


def viewer():
    P = np.array(json.load(open("evidence/lip-top/model.json"))["gradient"]["xyz"])
    normal = np.gradient(project("J007", P), axis=0)[:, ::-1] * [-1, 1]
    normal /= np.linalg.norm(normal, axis=1, keepdims=True)
    rays = {}
    for delta in [0, -1, 1, -2, 2, -4, 4, -8, 8, -12, 12]:
        pts = move_pixels(P, normal, delta)
        rays[str(delta)] = layers(pts, np.array([0, 1])).round(7).tolist()
    model = dict(
        rays=rays, offsets={n: off.tolist() for n, off in offsets()}, bounds=m["bounds"]
    )
    (dest / "viewer.json").write_text(json.dumps(model, separators=(",", ":")) + "\n")


def agreement():
    # A height must have the expected signed contrast in every other view.
    # Keep the weakest response and report alternatives instead of hiding rival edges.
    P = np.array(json.load(open("evidence/lip-top/model.json"))["gradient"]["xyz"])[
        24:39
    ]
    z = np.arange(-400, 801) * 0.001
    rows = []
    peaks = []
    data = {}
    for delta in [0, -1, 1, -2, 2, -4, 4, -8, 8, -12, 12]:
        ray = np.array(
            json.loads((dest / "viewer.json").read_text())["rays"][str(delta)]
        )[24:39]
        pts = ray[:, 0]
        for sigma in [0.8, 1.3, 2]:
            other = [
                sweep(n, pts, z, np.zeros(2), sigma, sgn)[0]
                for n, sgn in [("J012", 1), ("J015", -1), ("J014", -1)]
            ]
            for tag, off in offsets():
                scores = np.stack([sweep("J008", pts, z, off, sigma, 1)[0], *other])
                weakest = scores.min(0)
                i = np.arange(15)
                idx = weakest.argmax(1)
                peak = weakest[i, idx]
                rival = np.where(abs(z - z[idx, None]) > 0.06, weakest, -np.inf).max(1)
                for lo, hi in [(24, 32), (33, 38), (24, 38)]:
                    s = slice(lo - 24, hi - 23)
                    rows.append(
                        [
                            tag,
                            sigma,
                            delta,
                            lo,
                            hi,
                            np.median(z[idx[s]]),
                            np.median(peak[s]),
                            np.median(rival[s]),
                            (peak[s] >= 40).sum(),
                            (rival[s] >= 40).sum(),
                        ]
                    )
                if tag == "affine" and sigma == 1.3:
                    data[str(delta)] = [
                        z[idx].tolist(),
                        peak.round(2).tolist(),
                        rival.round(2).tolist(),
                    ]
                    for j, k in enumerate(idx):
                        peaks.append(
                            [delta, j + 24, z[k], peak[j], rival[j], *scores[:, j, k]]
                        )
    save(
        "agreement",
        "alignment sigma offset first last median_z median_contrast median_rival passes rivals",
        rows,
    )
    save("joint", "offset station z contrast rival J008 J012 J015 J014", peaks)
    (dest / "joint.json").write_text(json.dumps(data, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    first()
    second()
    third()
    fourth()
    fifth()
    fifth("wide-")
    viewer()
    agreement()
