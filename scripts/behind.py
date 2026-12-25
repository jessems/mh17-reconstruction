"""Reproduce two independent photographic checks. Run from the project root."""
import argparse
import csv
import hashlib
import io
import json
import zipfile
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

cv.setNumThreads(1)
E = Path("evidence/behind")
data = json.loads(Path("src/behind.json").read_text())
front = json.loads(Path("evidence/aircraft/cameras.json").read_text())["panel"]
views = {name: np.array(c["M"]) for name, c in front.items()}
focal = front["J012"]["focal"] / 2
radial = front["J012"]["k"]
principal = np.array([512, 288])
scale = 4.5
rear = list(data["rear"])
offset = np.array(list(data["rear"].values()))[:, :2]
controls, check = data["controls"], data["holdout"]
picks = data["readings"]
names = ["P10", "Below P10", "P11"]


def write_table(name, header, rows):
    with (E / name).open("w", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(header.split())
        for row in rows:
            writer.writerow([round(float(x), 5) if isinstance(x, (float, np.floating)) else x for x in row])


def validate(archive):
    for row in csv.DictReader((E / "sources.csv").read_text().splitlines()):
        file = E / row["file"]
        assert hashlib.sha256(file.read_bytes()).hexdigest() == row["sha256"], file
        if archive and file.stem in rear:
            with zipfile.ZipFile(archive) as z:
                raw = z.read(row["source_file"])
            assert hashlib.sha256(raw).hexdigest() == row["source_sha256"]
            original = Image.open(io.BytesIO(raw))
            assert original.size == (4608, 2592)
            assert original.getexif().get_ifd(34665)[41989] == 23
            assert np.array_equal(original.crop(data["rear"][file.stem]), Image.open(file))


def norm(x):
    return np.linalg.norm(x, axis=-1)


def warp(h, points):
    return cv.perspectiveTransform(np.asarray(points, float)[None], h)[0]


def correspondences(one, two, ratio, tolerance, mask=None, limit=0):
    def features(im):
        key, desc = cv.SIFT_create(limit, contrastThreshold=.008 if mask is not None else .04).detectAndCompute(im, None)
        return np.float32([p.pt for p in key]), np.sqrt(desc / (desc.sum(1, keepdims=True) + 1e-9))
    a, b = features(one), features(two)
    candidates = cv.BFMatcher().knnMatch(a[1], b[1], k=2)
    rows = [[*a[0][i.queryIdx], *b[0][i.trainIdx], i.distance / j.distance]
            for i, j in candidates if i.distance < ratio * j.distance
            and (mask is None or mask[tuple(np.int32(a[0][i.queryIdx])[::-1])])]
    rows = np.unique(np.array(rows).round(2), axis=0)
    h, valid = cv.findHomography(rows[:, :2], rows[:, 2:4], cv.RANSAC, tolerance)
    return rows[valid.ravel() > 0], h, len(rows)


def verify_matches():
    for contrast in [0, 1]:
        images = [cv.imread(str(E / (n + ".png")), 0) for n in rear]
        if contrast:
            images = [cv.createCLAHE(2, (8, 8)).apply(im) for im in images]
        mask = np.zeros_like(images[0])
        cv.fillPoly(mask, [np.int32(data["bandMask"])], 1)
        pairs, _, count = correspondences(*images, .8, 4, mask)
        fixed = np.loadtxt(E / f"rail{contrast}.csv", delimiter=",", skiprows=1)
        print(f"Band {contrast} retained {len(pairs)} of {count} matches")
        np.testing.assert_allclose(pairs, fixed, atol=.0001)


def rays(x, f):
    q = (np.asarray(x) - principal) / f
    u = q
    for _ in range(10):
        u = q / (1 + radial * (u*u).sum(-1, keepdims=True))
    return u


def project(camera, xyz, f):
    v = xyz @ camera[:, :3].T + camera[:, 3]
    assert np.all(v[..., 2] > 0)
    u = v[..., :2] / v[..., 2:]
    return principal + f * u * (1 + radial * (u*u).sum(-1, keepdims=True))


def triangulate(readings):
    ids = [j for j in readings if j in views]
    cams = np.array([views[j] for j in ids])
    obs = np.array([readings[j] for j in ids])
    a = (cams[:, :2] - rays(obs, focal)[:, :, None] * cams[:, 2:]).reshape(-1, 4)
    init = np.linalg.lstsq(a[:, :3], -a[:, 3], rcond=None)[0]
    fit = least_squares(lambda x: np.ravel([project(p, x, focal) - y for p, y in zip(cams, obs)]), init)
    return fit.x, norm(fit.fun.reshape(-1, 2)).max()


def openings():
    d = json.loads(Path("src/cockpit-damage.json").read_text())
    def tip(key):
        obs = {n: (np.array(x) + off[:2] + .5) / scale for (n, off), x in zip(d["views"].items(), d["tests"][key])}
        return triangulate(obs)[0]
    return np.array([(tip(t + "Left") + tip(t + "Right")) / 2 for t in ["top", "below", "narrow"]])


def pose(xyz, obs, f, loss):
    ok, rot, t = cv.solvePnP(xyz, rays(obs, f).copy(), np.eye(3), None, flags=cv.SOLVEPNP_SQPNP)
    assert ok
    def matrix(z):
        return np.column_stack([Rotation.from_rotvec(z[:3]).as_matrix(), z[3:]])
    def errors(z):
        return (project(matrix(z), xyz, f) - obs).ravel()
    return matrix(least_squares(errors, np.r_[rot.ravel(), t.ravel()], loss=loss, f_scale=3).x)


def solve(landmarks, targets, used, mult=1, loss="soft_l1", contrast=1):
    f = focal * mult
    cameras = [pose(np.array([landmarks[i][0] for i in used]),
                    np.array([picks[i][n] for i in used]), f, loss) for n in rear]

    def crops(points):
        return np.array([project(p, points, f) * scale - .5 - z for p, z in zip(cameras, offset)])

    projected = crops(targets)
    pairs = np.loadtxt(E / f"rail{contrast}.csv", delimiter=",", skiprows=1)
    pairs = np.unique(pairs[:, :4], axis=0).reshape(-1, 2, 2)
    h = cv.findHomography(pairs[:, 0], pairs[:, 1], 0)[0]
    transfer = warp(h, projected[0])
    heads = np.array(data["heads"])
    head_miss = norm(warp(h, heads[0]) - heads[1])
    hull = cv.convexHull(np.float32(pairs[:, 0]))
    support = [cv.pointPolygonTest(hull, tuple(x), True) for x in projected[0]]
    # Linear stereo triangulation of the strip only. Test signed order along each sightline.
    uv = rays((pairs + offset + .5) / scale, f)
    xyz = cv.triangulatePoints(*cameras, uv[:, 0].T.copy(), uv[:, 1].T.copy()).T
    xyz = xyz[:, :3] / xyz[:, 3:]
    centre = xyz.mean(0)
    normal = np.linalg.svd(xyz - centre, full_matrices=False)[2][-1]
    cam_xyz = np.array([-p[:, :3].T @ p[:, 3] for p in cameras])
    depth_cam = (cam_xyz - centre) @ normal
    depth_target = (targets - centre) @ normal
    fraction = depth_cam[:, None] / (depth_cam[:, None] - depth_target)
    between = np.all((fraction > 0) & (fraction < 1), axis=0)
    stereo_error = norm(crops(xyz) - pairs.transpose(1, 0, 2))
    errors = []
    for i in controls + [check]:
        measured = np.array([picks[i][n] for n in rear]) * scale - .5 - offset
        predicted = crops(landmarks[i][0])
        errors.append([i, landmarks[i][1], *norm(predicted - measured),
                       *(predicted - measured).ravel()])
    return dict(centres=projected, transfer=transfer, delta=transfer-projected[1],
                support=support, fraction=fraction, between=between, heads=heads,
                headErrors=head_miss, stereoMedian=np.median(stereo_error), stereoMax=stereo_error.max(),
                matches=len(pairs), errors=errors, cameras=np.array(cameras), H=h)


def field():
    targets = openings()
    landmarks = {i: triangulate(picks[i]) for i in controls + [check]}
    base = solve(landmarks, targets, controls)
    write_table("registration.csv", "feature front_max_1024px J058_miss J075_miss J058_dx J058_dy J075_dx J075_dy", base["errors"])
    cases = []
    def trial(label, used, mult=1, loss="soft_l1", contrast=1):
        b = solve(landmarks, targets, used, mult, loss, contrast)
        for j, n in enumerate(names):
            cases.append([label, mult, len(used), n, *b["centres"][:, j].ravel(), *b["transfer"][j],
                          *b["delta"][j], norm(b["delta"][j]), b["support"][j],
                          *b["fraction"][:, j], int(b["between"][j]), np.median(b["headErrors"]), b["stereoMedian"]])
    for label, subset in [("all", controls), ("front_error_under_4", [i for i in controls if landmarks[i][1] < 4]),
                          ("first_ten", controls[:10])]:
        for mult in [1, .9, .95, 1.05, 1.1]:
            trial(label, subset, mult)
    for name in controls:
        trial("omit_" + name, [i for i in controls if i != name])
    trial("linear", controls, loss="linear")
    trial("include_fold", controls + [check])
    trial("raw_contrast", controls, contrast=0)
    write_table("sensitivity.csv", "fit rear_focal_multiplier n opening J058_x J058_y J075_x J075_y band_x band_y dx dy separation J058_hull_margin J058_fraction J075_fraction between_both head_median stereo_median", cases)
    print("Reversal or ambiguity", [(r[0], r[1], r[3]) for r in cases if not r[-3]])
    print("Rear errors, median and max", np.percentile([r[2:4] for r in base["errors"][:-1]], [50, 100], axis=0))
    return base


def crops():
    def load(name, key):
        x, y, r, b = data[key]
        return cv.imread(str(E / name))[y:b, x:r]
    return (load("gal7.jpg", "channel")[::-1, ::-1].copy(), load("om146.jpg", "loose"),
            load("gal6.jpg", "secondChannel")[::-1, ::-1].copy())


def surface():
    left, right = np.split(np.array(data["pairs"], float), 2, axis=1)
    a, b, second = crops()
    sample = np.zeros(a.shape[:2], np.uint8)
    cv.circle(sample, (237, 201), 85, 1, -1)
    g = [cv.cvtColor(img, cv.COLOR_BGR2GRAY) for img in [a, second]]
    pairs, _, count = correspondences(*g, .78, 2, sample)
    unique = np.unique(pairs[:, :4], axis=0)
    reference = cv.findHomography(unique[:, :2], unique[:, 2:], 0)[0]
    features = {}
    for channel in ["red_minus_blue", "grey"]:
        def filtered(image, s, t):
            raw = (image[:, :, 2].astype(np.float32) - image[:, :, 0].astype(np.float32)
                   if channel == "red_minus_blue" else cv.cvtColor(image, cv.COLOR_BGR2GRAY).astype(np.float32))
            return cv.GaussianBlur(raw, (0, 0), s) - cv.GaussianBlur(raw, (0, 0), t)
        features[channel] = filtered(a, .65, 4), filtered(b, 1.15, 7), filtered(second, .65, 4)
    rows = []
    def compare(label, model, h, hold):
        for radius in [11, 16, 20]:
            mask = np.zeros(a.shape[:2], np.uint8)
            cv.fillPoly(mask, [np.int32(data["colourMask"])], 1)
            for x, y in left.astype(int):
                cv.circle(mask, (x, y), radius, 0, -1)
            for channel, (u, loose, other) in features.items():
                v = other if label == "second_channel" else loose
                z = cv.warpPerspective(v, np.linalg.inv(h), u.shape[::-1])
                corr = cv.matchTemplate(z, u[110:290, 120:340].copy(), cv.TM_CCORR_NORMED,
                                        mask=mask[110:290, 120:340].copy())
                window = corr[35:186, 45:196]
                assert window.shape == (151, 151) and np.isfinite(window).all()
                best_y, best_x = np.array(np.unravel_index(window.argmax(), window.shape)) - 75
                value = window[75, 75]
                rows.append([label, model, radius, channel, mask.sum(), np.median(hold) if len(hold) else "",
                             hold.max() if len(hold) else "", value, (window >= value).sum(), window.max(), best_x, best_y])

    cases = {"six": np.array(data["fitPairs"])-1, "four": [0, 2, 6, 8], "nine": range(9), "all": range(12)}
    for label, subset in cases.items():
        for model in ["projective", "affine"]:
            if model == "projective":
                h = cv.findHomography(left[subset], right[subset], 0)[0]
            else:
                m = np.linalg.lstsq(np.c_[left[subset], np.ones(len(subset))], right[subset], rcond=None)[0]
                h = np.vstack([m.T, [0, 0, 1]])
            prediction = warp(h, left)
            miss = norm(prediction - right)
            hold = np.delete(miss, subset)
            if label == "six" and model == "projective":
                main = dict(predicted=prediction, misses=miss, H=h)
                write_table("spots.csv", "pair role channel_x channel_y loose_x loose_y predicted_x predicted_y miss",
                            [[i+1, "fit" if i in subset else "check", *x, *right[i], *prediction[i], miss[i]]
                             for i, x in enumerate(left)])
            compare(label, model, h, hold)
    compare("second_channel", "projective", reference, [])
    main["reference"] = dict(H=reference, candidates=count, retained=len(pairs), pairs=unique,
                             predicted=warp(reference, left))
    write_table("surface.csv", "pairs model mask_radius channel pixels check_median check_max corr equal_or_better best_corr best_dx best_dy", rows)
    # Screen for a copy of the same exposure, independently of the colour test.
    photos = [cv.imread(str(E / n), 0) for n in ("gal6.jpg", "om144.jpg")]
    pairs, h, count = correspondences(*photos, .7, 2, limit=2600)
    residual = norm(warp(h, pairs[:, :2]) - pairs[:, 2:4])
    main["repeat"] = dict(candidates=count, inliers=len(pairs), distinct=len(np.unique(pairs[:, :4], axis=0)), median=np.median(residual), H=h,
                          extent=np.ptp(pairs[:, :2], axis=0), sourceSize=list(photos[0].shape[::-1]))
    return main


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--archive", type=Path, help="Optional July 23 archive for native crop checks")
    cli.add_argument("--verify-matches", action="store_true", help="Compare local OpenCV output to saved RootSIFT pairs")
    args = cli.parse_args()
    validate(args.archive)
    if args.verify_matches:
        verify_matches()
    results = dict(openings=names, field=field(), surface=surface())
    def serial(value):
        return value.tolist() if isinstance(value, np.ndarray) else value.item()
    (E / "results.json").write_text(json.dumps(results, default=serial, indent=2, allow_nan=False) + "\n")
