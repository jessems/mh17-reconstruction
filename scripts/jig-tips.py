"""Test July rim and tip predictions against two jig photographs, holding out all openings."""

from pathlib import Path
import numpy as np
import cv2 as cv
import csv, json, os, hashlib, itertools
from scipy.optimize import least_squares

cv.setNumThreads(1)
base = Path(os.environ.get('MH17_RESEARCH', 'research'))
out = Path("evidence/jig-tips")
out.mkdir(exist_ok=True)
load = lambda p: json.loads(Path(p + ".json").read_text())
trace = load("evidence/trace/model")
data = load("src/jig-tips")
sources = {
    r["id"]: r for r in csv.DictReader(open("evidence/left-bridge/inventory.csv"))
}


def save(name, header, rows):
    with open(out / (name + ".csv"), "w", newline="") as fp:
        w = csv.writer(fp, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(rows)


def project(H, x):
    q = np.c_[x, np.ones(len(x))] @ H.T
    assert np.all(q[:, 2] > 0)
    return q[:, :2] / q[:, 2:]


def angle(x):
    return np.degrees(np.arctan2(x[..., 1], x[..., 0])) % 180


def diff(a, b):
    return (a - b + 90) % 180 - 90


def axis(v):
    ends = v.reshape(3, 2, 2)
    return ends.mean(1), angle(ends[:, 1] - ends[:, 0])


def areas(poly):
    m = cv.moments(np.float32(poly))
    return [m["m10"] / m["m00"], m["m01"] / m["m00"]], np.degrees(
        0.5 * np.arctan2(2 * m["mu11"], m["mu20"] - m["mu02"])
    ) % 180


def crossing(points, angles):
    # Same least-squares convention as scripts/trace.py. No preferred direction of travel.
    a = np.radians(angles)
    u = np.column_stack([np.cos(a), np.sin(a)])
    n = u[:, ::-1] * [-1, 1]
    b = (n * points).sum(1)
    x = np.linalg.lstsq(n, b, rcond=None)[0]
    mean = u.mean(0)
    return [
        (x - np.mean(points, 0)) @ (mean / np.linalg.norm(mean)),
        np.sqrt(np.mean((n @ x - b) ** 2)),
    ]


def iou(a, b):
    # Rasterize at 16 samples per source-pixel edge, with common local offset.
    p = np.vstack([a, b])
    origin = np.floor(p.min(0)) - 1
    size = np.int32((np.ceil(p.max(0)) - origin + 1) * 16)

    def mask(x):
        return cv.fillPoly(
            np.zeros(size[::-1], np.uint8), [np.int32(np.rint((x - origin) * 16))], 1
        )

    m, n = mask(a), mask(b)
    return (m & n).sum() / (m | n).sum()


def perspective(X, Y, shape, f):
    # The July frame is left handed. Reverse z to give OpenCV a right-handed frame.
    K = np.array([[f, 0, shape[0] / 2], [0, f, shape[1] / 2], [0, 0, 1.0]])
    F = np.diag([1.0, 1.0, -1.0])

    def matrix(p):
        return K @ np.c_[cv.Rodrigues(p[:3])[0] @ F, p[3:]]

    def residual(p):
        return (project(matrix(p), X) - Y).ravel()

    poses = []
    for flag in [cv.SOLVEPNP_SQPNP, cv.SOLVEPNP_IPPE]:
        A = X @ F
        if flag == cv.SOLVEPNP_IPPE:
            A[:, 2] = 0
        _, rs, ts, _ = cv.solvePnPGeneric(A, Y, K, None, flags=flag)
        for r, t in zip(rs, ts):
            p = np.r_[r.ravel(), t.ravel()]
            if not np.isfinite(p).all() or p[-1] < 4:
                continue
            fit = least_squares(residual, p, x_scale="jac")
            if fit.success:
                poses.append((fit.cost, matrix(fit.x)))
    return min(poses, key=lambda p: p[0])[1]


names = ["P10", "below", "P11"]
tips = np.array(trace["tips"]).reshape(6, 3)
rings = {k: [np.array(r) for r in a] for k, a in trace["polys"].items()}
model = dict(points=trace["points"], tips=trace["tips"], polys=trace["polys"], views={})
rows = []
camrows = []
overlaps = []
direction = []
controlrows = []
for key, v in data.items():
    imgpath = base / "left-bridge" / (key + ".jpeg")
    assert hashlib.sha256(imgpath.read_bytes()).hexdigest() == sources[key]["sha256"]
    im = cv.imread(str(imgpath))
    h, w = im.shape[:2]
    x, y, cw, ch = v["box"]
    cv.imwrite(str(out / (key + ".png")), im[y : y + ch, x : x + cw])
    ref = list(v["controls"])
    XYZ = np.array([trace["points"][k] for k in ref])
    uv = np.array(list(v["controls"].values()), float)
    observed = np.array(v["tips"]).reshape(6, 2)
    view = model["views"][key] = dict(**v)
    for omit in ["none", *ref]:
        ids = np.array([n != omit for n in ref])
        X, Y = XYZ[ids], uv[ids]
        H = cv.findHomography(X[:, :2], Y, 0)[0]
        pred = project(H, tips[:, :2])
        actual = project(np.linalg.inv(H), observed)
        control = project(H, XYZ[:, :2])
        for k, q, t in zip(ref, control, uv):
            controlrows.append([key, omit, k, *t, *q, np.linalg.norm(q - t)])
        if omit == "none":
            view.update(
                H=H.tolist(),
                pred=pred.reshape(3, 2, 2).tolist(),
                controlPred=control.tolist(),
            )
        for i, n in enumerate(names):
            p = pred[2 * i : 2 * i + 2]
            o = observed[2 * i : 2 * i + 2]
            rows.append(
                [
                    key,
                    omit,
                    n,
                    *np.linalg.norm(p - o, axis=1),
                    np.linalg.norm(p.mean(0) - o.mean(0)),
                    angle(p[1] - p[0]),
                    angle(o[1] - o[0]),
                    diff(angle(o[1] - o[0]), angle(p[1] - p[0])),
                ]
            )
        C, A = axis(actual)
        direction.append([key, omit, "tips", *A, *crossing(C, A)])
        for method in ["rims", "second"]:
            if method not in v:
                continue
            polygons = [project(np.linalg.inv(H), np.array(r)) for r in v[method]]
            C, A = map(np.array, zip(*[areas(poly) for poly in polygons]))
            direction.append([key, omit, method, *A, *crossing(C, A)])
            if omit == "none":
                for j, poly in rings.items():
                    for k, (name, prior, read) in enumerate(
                        zip(names, poly, v[method])
                    ):
                        overlaps.append(
                            [key, j, name, method, iou(project(H, prior), read)]
                        )
        if omit == "none":
            for ratio in [0.6, 1.0, 1.5, 2.0, 4.0, 10.0]:
                for flat in [True, False]:
                    xyz = XYZ.copy()
                    ends = tips.copy()
                    if flat:
                        xyz[:, 2] = 0
                        ends[:, 2] = 0
                    P = perspective(xyz, uv, [w, h], ratio * w)
                    train = project(P, xyz)
                    guess = project(P, ends)
                    rms = lambda a: np.sqrt(np.mean(np.sum(a * a, axis=1)))
                    camrows.append(
                        [
                            key,
                            ratio * w,
                            "flat" if flat else "relief",
                            rms(train - uv),
                            rms(guess - observed),
                            *np.linalg.norm(guess - observed, axis=1),
                        ]
                    )
                    if ratio == 1 and not flat:
                        view.update(
                            camera=P.tolist(), spatial=guess.reshape(3, 2, 2).tolist()
                        )
save(
    "predictions",
    "view omit opening first_px last_px midpoint_px predicted_deg observed_deg difference_deg",
    rows,
)
save(
    "controls",
    "view omit control read_x read_y projected_x projected_y miss_px",
    controlrows,
)
save(
    "perspective",
    "view focal model controls_rms tips_rms P10a P10b lower_a lower_b P11a P11b",
    camrows,
)
save("overlap", "view july opening reading intersection_over_union", overlaps)
save(
    "axes",
    "view omit reading P10_deg lower_deg P11_deg along_spacings rms_spacings",
    direction,
)

# Factorial check. Hold the photograph and map fixed while changing
# the contour choice for one, two or all three openings.
v = model["views"]["nlr64"]
masks = list(itertools.product("AB", repeat=3))
variants = []
margins = []
model["variants"] = {}
for i, n in enumerate(names):
    a, b = v["rims"][i], v["second"][i]

    def nearest(x, y):
        return max(abs(cv.pointPolygonTest(np.float32(y), tuple(p), True)) for p in x)

    margins.append([n, iou(a, b), nearest(a, b), nearest(b, a)])
for omit in ["none", *v["controls"]]:
    idx = [n for n in v["controls"] if n != omit]
    src = np.array([trace["points"][n][:2] for n in idx])
    dst = np.array([v["controls"][n] for n in idx], float)
    H = cv.findHomography(src, dst, 0)[0]
    for combo in masks:
        code = "".join(combo)
        native = [v["rims" if c == "A" else "second"][i] for i, c in enumerate(combo)]
        rings2 = [project(np.linalg.inv(H), np.array(r)) for r in native]
        C, A = map(np.array, zip(*[areas(p) for p in rings2]))
        along, rms = crossing(C, A)
        u = np.column_stack((np.cos(np.radians(A)), np.sin(np.radians(A))))
        normal = u[:, ::-1] * [-1, 1]
        b = (normal * C).sum(1)
        candidate = np.linalg.lstsq(normal, b, rcond=None)[0]
        pair = np.linalg.solve(normal[[0, 2]], b[[0, 2]])
        lowerMiss = abs(pair @ normal[1] - b[1])
        lowerTurn = diff(angle(pair - C[1]), A[1])
        variants.append(
            [
                omit,
                code,
                *A,
                along,
                rms,
                *candidate,
                *pair,
                lowerMiss,
                lowerTurn,
                *C.ravel(),
            ]
        )
        if omit == "none":
            model["variants"][code] = dict(
                C=C.tolist(),
                angles=A.tolist(),
                along=along,
                rms=rms,
                meet=candidate.tolist(),
                pair=pair.tolist(),
                lowerMiss=lowerMiss,
            )
save(
    "variants",
    "omit contours P10_deg lower_deg P11_deg along rms x y pair_x pair_y lower_miss lower_turn_deg P10_x P10_y lower_x lower_y P11_x P11_y",
    variants,
)
save(
    "rims",
    "opening intersection_over_union max_vertex_to_other_px_A max_vertex_to_other_px_B",
    margins,
)
(out / "model.json").write_text(json.dumps(model, indent=2, allow_nan=False) + "\n")
