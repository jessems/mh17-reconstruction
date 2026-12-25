"""Transfer the July opening pattern to three timber-jig photos, projectively.

Run at project root with OpenCV and NumPy, after scripts/left-bridge.py.
The control correspondences and candidate readings are manual. No annotation,
camera orientation, or published conclusion supplies a constraint.
"""

from pathlib import Path
import base64, csv, hashlib, itertools, json, os
import numpy as np
import cv2 as cv

cv.setNumThreads(1)
root = Path(os.environ.get('MH17_RESEARCH', 'research'))
out = Path("evidence/jig-transfer")
out.mkdir(exist_ok=True)
views = ["nlr64", "nlr96", "u20"]
files = {
    "J012": Path("evidence/aircraft/J012.jpg"),
    "nlr64": root / "left-bridge/nlr64.jpeg",
    "nlr96": root / "left-bridge/nlr96.jpeg",
    "u20": root / "outside/u20.jpg",
}
source = {
    r["id"]: r["sha256"]
    for r in csv.DictReader(Path("evidence/left-bridge/inventory.csv").open())
}
source["J012"] = "91dcbdfaa485719c6540f091d1369ff3e8a711b4c01c7cd8eb69bb2a8ffc7de2"
for k, path in files.items():
    assert hashlib.sha256(path.read_bytes()).hexdigest() == source[k]

# Approximate centres recorded on first inspection, before fitting.
names = ["P10", "below", "P11"]
initial = {
    "nlr64": [[696, 260], [711, 298], [768, 282]],
    "nlr96": [[463, 342], [470, 358], [499, 351]],
    "u20": [[1082, 409], [1092, 421], [1104, 412]],
}
# J012, nlr64, nlr96, u20. The cross-head screws are counted outward
# from the conspicuous chip. The first screw is skipped.
data = {
    "chip": [1052, 545, 535, 181, 391, 312, 1022, 390],
    "bolt2": [1137, 508, 611, 168, 426, 305, 1040, 380],
    "bolt3": [1187, 486, 655, 157, 447, 300, 1050, 373],
    "bolt4": [1235, 463, 700, 147, 467, 294, 1061, 366],
    "bolt5": [1282, 441, 745, 137, 487, 290, 1072, 361],
    "bolt6": [1326, 421, 786, 127, 507, 285, 1081, 355],
    "scoop tip": [1150, 583, 610, 223, 424, 328, 1051, 400],
    "upper dark": [1392, 535, 824, 226, 524, 326, 1113, 387],
    "upper tear": [1408, 430, 853, 149, 544, 293, 1105, 359],
    "left": [1164, 658, 608, 282, 425, 354, 1061, 423],
    "split": [1257, 741, 669, 367, 450, 390, 1089, 445],
    "split2": [1282, 754, 684, 375, 459, 391, 1095, 449],
    "right": [1427, 695, 829, 362, 532, 389, 1134, 438],
    "bottom": [1350, 809, 737, 428, 485, 418, 1119, 462],
    "rightup": [1470, 652, 874, 333, 551, 379, 1140, 422],
    "middle": [1269, 553, 714, 220, 459, 329, 1085, 389],
}


def save(name, header, rows):
    with (out / (name + ".csv")).open("w", newline="") as file:
        w = csv.writer(file, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(rows)


def project(A, H):
    p = np.c_[A, np.ones(len(A))] @ H.T
    return p[:, :2] / p[:, 2:]


def fit(U, V, affine):
    if affine:
        return np.vstack(
            [
                np.linalg.lstsq(np.c_[U, np.ones(len(U))], V, rcond=None)[0].T,
                [0.0, 0.0, 1.0],
            ]
        )
    return cv.findHomography(U, V, 0)[0]


def dist(a, b):
    return np.linalg.norm(a - b, axis=1)


panel = json.loads(Path("evidence/cockpit-state/model.json").read_text())["panel"]
targets = np.array([panel[k]["obs"]["J012"] for k in names])
controls = np.array(list(data.values()), float).reshape(-1, 4, 2)
U = controls[:, 0]
ids = np.arange(len(U))
labels = list(data)
output = {}
transfers, checks, assignments = [], [], []
save(
    "controls",
    "label J012_u J012_v nlr64_u nlr64_v nlr96_u nlr96_v u20_u u20_v",
    [[k, *v] for k, v in data.items()],
)
for i, k in enumerate(views, 1):
    V = controls[:, i]
    obs = np.array(initial[k])
    families = {"all": ids, "affine": ids, "skin": ids[6:], "no_lower": np.r_[0:10, 15]}
    families.update({"omit_" + n: np.delete(ids, j) for j, n in enumerate(labels)})
    for tag, used in families.items():
        H = fit(U[used], V[used], tag == "affine")
        pred = project(targets, H)
        cp = project(U, H)
        # Reject a horizon crossing. Report interpolation separately for every trial.
        dd = np.c_[U, np.ones(len(U))] @ H[2]
        assert np.all(dd * dd[0] > 0)
        inside = [
            int(
                cv.pointPolygonTest(
                    cv.convexHull(U[used].astype("float32")), tuple(t), False
                )
                >= 0
            )
            for t in targets
        ]
        if tag == "all":
            assert all(inside)
            output[k] = {
                "matrix": H.tolist(),
                "controlCount": len(used),
                "targets": {
                    n: dict(
                        J012=t.tolist(),
                        predicted=p.tolist(),
                        observed=q.tolist(),
                        miss=float(np.linalg.norm(p - q)),
                    )
                    for n, t, p, q in zip(names, targets, pred, obs)
                },
            }
        scores = sorted(
            (
                np.sqrt(np.mean(dist(pred, obs[list(perm)]) ** 2)),
                " ".join(names[m] for m in perm),
            )
            for perm in itertools.permutations(range(3))
        )
        assignments.extend(
            [k, tag, j, order, score] for j, (score, order) in enumerate(scores, 1)
        )
        for n, p, q, e, in_hull in zip(names, pred, obs, dist(pred, obs), inside):
            transfers.append([k, tag, n, *p, *q, e, in_hull])
        for j, (n, p, q, e) in enumerate(zip(labels, cp, V, dist(cp, V))):
            checks.append([k, tag, n, int(j in used), *p, *q, e])

(out / "fit.json").write_text(json.dumps(output, indent=2, allow_nan=False) + "\n")
save(
    "predictions",
    "view trial mark predicted_u predicted_v observed_u observed_v radial_error in_hull",
    transfers,
)
save(
    "checks",
    "view trial mark included predicted_u predicted_v observed_u observed_v radial_error",
    checks,
)
save("assignments", "view trial rank assignment rms_radial", assignments)


# A control audit with native pixels from the actual source crops. Pixel centres
# use integer camera coordinates and half-integer SVG image coordinates.
def audit():
    items = [
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1340" height="1260" viewBox="0 0 1340 1260">',
        "<title>MH17 | July panel and timber support photographs</title>",
        '<rect width="1340" height="1260" fill="#0a1721"/>',
        '<g font-family="DejaVu Sans,sans-serif" fill="#f3faff">',
        '<text x="20" y="36" font-size="24" font-weight="bold">Which points place the openings?</text>',
        '<text x="20" y="67" font-size="16">Numbered controls follow controls.csv in order. Pink 16 is disputed. White circles are readings. Amber crosses are predictions from J012.</text>',
    ]
    for i, (k, x, y, w, h, label) in enumerate(
        [
            ("J012", 970, 330, 640, 520, "July reference · Jeroen Akkermans"),
            ("nlr64", 450, 59, 512, 416, "Timber supports · PDF raster 64"),
            ("nlr96", 310, 232, 272, 221, "Timber supports · PDF raster 96"),
            ("u20", 984, 321, 192, 156, "Timber supports · archive image u20"),
        ]
    ):
        scale = 640 / w
        assert scale * h == 520
        raw = cv.imread(str(files[k]))[y : y + h, x : x + w]
        assert raw.shape[:2] == (h, w)
        png = base64.b64encode(cv.imencode(".png", raw)[1]).decode()

        def pos(p):
            q = (np.array(p) - [x, y] + 0.5) * scale
            assert 0 < q[0] < 640 and 0 < q[1] < 520
            return q

        items.append(
            f'<g transform="translate({20 + 660 * (i % 2)} {112 + 569 * (i // 2)})"><text y="-10" font-size="18" font-weight="bold">{k}　/　{label}</text>'
        )
        items.append(
            f'<image width="640" height="520" xlink:href="data:image/png;base64,{png}"/>'
        )
        for j, pair in enumerate(controls[:, i], 1):
            a, b = pos(pair)
            color = "#ff96b9" if j == 16 else "#67ffe2"
            dx, dy = {11: (-15, 15), 12: (16, 12), 8: (13, -18), 16: (0, -20)}.get(
                j, (0, -18)
            )
            items.append(
                f'<circle cx="{a}" cy="{b}" r="4" fill="none" stroke="#0b1824" stroke-width="4"/>'
            )
            items.append(
                f'<circle cx="{a}" cy="{b}" r="4" fill="none" stroke="{color}" stroke-width="2"/>'
            )
            items.append(
                f'<circle cx="{a + dx}" cy="{b + dy}" r="10" fill="#102330" stroke="{color}" stroke-width="1"/>'
            )
            items.append(
                f'<text x="{a + dx}" y="{b + dy + 4.2}" font-size="12" font-weight="bold" fill="{color}" text-anchor="middle">{j}</text>'
            )
        for j, n in enumerate(names):
            a, b = pos(targets[j] if not i else initial[k][j])
            for c, z in [("#12202d", 4), ("#ffffff", 2)]:
                items.append(
                    f'<circle cx="{a}" cy="{b}" r="9" stroke="{c}" stroke-width="{z}" fill="none"/>'
                )
            if i:
                a, b = pos(output[k]["targets"][n]["predicted"])
                for c, z in [("#12202d", 4), ("#ffc656", 2)]:
                    items.append(
                        f'<path d="M{a - 5} {b - 5}l10 10 M{a - 5} {b + 5}l10 -10" stroke="{c}" stroke-width="{z}"/>'
                    )
            else:
                items.append(
                    f'<text x="{a + 14}" y="{b + 5}" font-size="13" font-weight="bold" fill="#101d2c" stroke="white" stroke-width="3" paint-order="stroke">{n}</text>'
                )
        items.append("</g>")
    items.append(
        '<text x="20" y="1236" font-size="15">Native crops at different display scales. Numbered points are approximate. Comparison limited to the metal around the three openings.</text></g></svg>'
    )
    (out / "controls.svg").write_text("\n".join(items) + "\n")


audit()

# Independent check against the separate rim study after the fits were fixed.
# Limit connected components to those native crops at the same threshold.
rim = json.loads(Path("evidence/jig-rims/model.json").read_text())
rows = []
for k in views:
    ref = rim[k]
    assert ref["sha256"] == source[k]
    x, y, w, h = ref["box"]
    raw = cv.imread(str(files[k]), cv.IMREAD_GRAYSCALE)[y : y + h, x : x + w]
    _, label = cv.connectedComponents((raw < 100).astype("uint8"), connectivity=8)
    for n, v in output[k]["targets"].items():
        a = np.array(v["predicted"])
        b = np.array(ref["obs"][n])
        xu, yu = np.rint(a).astype(int) - [x, y]
        xv, yv = b - [x, y]
        assert raw[yv, xv] == ref["levels"][n]
        group = label[yv, xv]
        match = int(group == label[yu, xu]) if group else ""
        nearest = (
            float(
                np.min(
                    np.linalg.norm(
                        np.argwhere(label == group)[:, ::-1] + [x, y] - a, axis=1
                    )
                )
            )
            if group
            else ""
        )
        rows.append(
            [
                k,
                n,
                *b,
                *a,
                np.linalg.norm(a - b),
                raw[yv, xv],
                raw[yu, xu],
                match,
                nearest,
            ]
        )
save(
    "rim-check",
    "view mark rim_u rim_v pred_u pred_v miss rim_gray pred_gray same_component nearest_component_pixel",
    rows,
)
