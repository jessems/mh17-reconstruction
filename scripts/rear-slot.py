"""Test sightlines through the green part of P11 in a fourth July exposure."""

from pathlib import Path
import csv
import hashlib
import json
import cv2 as cv
import numpy as np
from PIL import Image
import p11 as geom

out = Path("evidence/rear-slot")
out.mkdir(exist_ok=True)
src, dst = "J015", "J014"
records = {r["id"]: r for r in csv.DictReader(open("evidence/p11/sources.csv"))}
for view in (src, dst):
    assert (
        hashlib.sha256(geom.source(view).read_bytes()).hexdigest()
        == records[view]["crop_sha256"]
    )
v = json.loads(Path("src/trace.json").read_text())["photos"][dst]
poly = np.int32(v["outline"]) + np.int32(v["box"][:2]) - np.int32(geom.boxes[dst][:2])
trace = json.loads(Path("evidence/trace/model.json").read_text())


def save(name, fields, rows):
    with open(out / (name + ".csv"), "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(fields.split())
        for row in rows:
            assert len(row) == len(fields.split())
            writer.writerow(
                [
                    round(float(a), 7) if isinstance(a, (float, np.floating)) else a
                    for a in row
                ]
            )


def distance(uv):
    return np.array([cv.pointPolygonTest(poly, tuple(p), True) for p in uv])


# The rim endpoints are extrapolated from the first three photos only.
tips = []
for name in ["narrowLeft", "narrowRight"]:
    point = (
        np.array(trace["center"])
        + np.array(trace["basis"]) @ trace["points"][name] * trace["unit"]
    )
    uv = geom.crop_pixel(dst, point)
    i = np.argmin(np.linalg.norm(poly - uv, axis=1))
    tips.append([name, *uv, *poly[i], np.linalg.norm(poly[i] - uv), distance([uv])[0]])
save(
    "rim",
    "tip x y nearest_vertex_x nearest_vertex_y vertex_distance signed_distance_inside",
    tips,
)

rows = []
sets = {}
for n, outline in [(src, geom.outline[src]), (dst, poly)]:
    rgb = np.asarray(Image.open(geom.source(n)), np.int16)
    green = rgb[:, :, 1] - np.maximum(rgb[:, :, 0], rgb[:, :, 2])
    region = cv.fillPoly(np.zeros_like(green, np.uint8), [np.int32(outline)], 1)
    for edge in [0, 1, 2, 3]:
        interior = cv.erode(region, np.ones((2 * edge + 1,) * 2, np.uint8)) > 0
        rows.append(
            [
                n,
                edge,
                interior.sum(),
                green[interior].max(),
                *[np.sum(interior & (green >= cut)) for cut in (4, 8, 12, 16)],
            ]
        )
        for cut in (4, 8, 12, 16):
            sets[n, edge, cut] = np.argwhere(interior & (green >= cut))[:, ::-1]
save("colour", "view margin pixels max_green ge4 ge8 ge12 ge16", rows)


def points(samples, d, center=geom.origin, normal=geom.normal):
    eye = geom.eye(src)
    rays = (
        np.c_[
            geom.rear.rays(geom.frame(src, samples), geom.rear.focal),
            np.ones(len(samples)),
        ]
        @ geom.rear.views[src][:, :3]
    )
    assert np.all((rays @ normal) < 0)
    return (
        eye
        + rays * ((center - eye) @ normal - d * geom.unit) / (rays @ normal)[:, None]
    )


sample = sets[src, 2, 8]
assert len(sample) == 271 and len(sets[dst, 0, 8]) == 0
profile = []
model = dict(
    points=sample.tolist(), source=geom.outline[src], target=poly.tolist(), views={}
)
for d in [
    -0.2,
    -0.1,
    0,
    0.05,
    0.1,
    0.15,
    0.2,
    0.25,
    0.3,
    0.35,
    0.4,
    0.45,
    0.5,
    0.55,
    0.6,
    0.75,
    1,
]:
    xyz = points(sample, d)
    assert np.max(np.abs(geom.crop_pixel(src, xyz) - sample)) < 0.0001
    uv = geom.crop_pixel(dst, xyz)
    dist = distance(uv)
    profile.append([d, *[sum(dist >= p) for p in (2, 0, -2.5, -4)], dist.max()])
    if d in [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6]:
        model["views"][str(d)] = np.c_[uv, dist].round(4).tolist()
save(
    "depth",
    "behind_spacings inside_by_2 inside within_2_5 within_4 best_inside_distance_px",
    profile,
)
(out / "pixels.json").write_text(
    json.dumps(model, allow_nan=False, separators=(",", ":")) + "\n"
)

# A convex enclosure fills concavities and gaps among the green pixels.
# It therefore permits extra candidate pairs when deriving upper bounds.
bounds = []
for width in [0, 1, 2.5, 4, 6]:
    for name, region in [
        ("whole", geom.outline[src]),
        ("green", sample),
        ("green4", sets[src, 2, 4]),
        ("green12", sets[src, 2, 12]),
        ("green16", sets[src, 2, 16]),
    ]:
        cones = geom.constraints({src: region, dst: poly}, width)
        bound = geom.furthest(cones)
        variants = []
        for omit in geom.anchors:
            a = np.array([p for k, p in geom.anchors.items() if k != omit])
            c = a.mean(0)
            normal = np.linalg.svd(a - c, full_matrices=False)[2][-1]
            normal *= np.sign(normal @ geom.normal)
            variants.append(geom.furthest(cones, normal, c))
        bounds.append([width, name, bound, min(variants), max(variants)])
save("bounds", "each_axis_px J015_region max_behind drop_one_low drop_one_high", bounds)

# Check whether the original two pale highlights could align with the bright
# left edge or dark interior in J014 without choosing a pixel from J014.
rows = []
for i in (0, 1):
    obs = {n: geom.peaks[n][i] for n in ("J007", "J012")}
    xyz, _ = geom.point(obs)
    uv = geom.crop_pixel(dst, xyz)
    q = np.int32(np.rint(uv))
    rgb = Image.open(geom.source(dst)).getpixel(tuple(q))
    rows.append([i + 1, *uv, distance([uv])[0], *rgb])
save("spots", "pair predicted_x predicted_y signed_distance_inside R G B", rows)

# If the adjacent area were a neutral colour reference for a three-channel
# gain correction, would that change the negative green result in J014?
rows = []
for n, outline in [(src, geom.outline[src]), (dst, poly)]:
    image = np.float64(Image.open(geom.source(n)))
    region = cv.fillPoly(np.zeros(image.shape[:2], np.uint8), [np.int32(outline)], 1)
    dstmap = cv.distanceTransform(1 - region, cv.DIST_L2, cv.DIST_MASK_PRECISE)
    inside = cv.erode(region, np.ones((5, 5), np.uint8)) > 0
    for a, b in [(3, 8), (5, 12), (10, 20)]:
        ring = image[(dstmap > a) & (dstmap <= b)]
        med = np.median(ring, axis=0)
        corrected = image[inside] * med[1] / med
        excess = corrected[:, 1] - np.maximum(corrected[:, 0], corrected[:, 2])
        rows.append(
            [
                n,
                a,
                b,
                len(ring),
                *med,
                excess.max(),
                np.sum(excess >= 4),
                np.sum(excess >= 8),
            ]
        )
save(
    "gains",
    "view ring_inner ring_outer n median_r median_g median_b max_green ge4 ge8",
    rows,
)
