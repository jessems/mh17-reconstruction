"""Inspect the apparent lower mark and narrow slot in three timber-jig photographs.
Run scripts/left-bridge.py first if PDF image extracts are missing.
"""
import csv
import hashlib
import itertools
import json
import os
from pathlib import Path

import cv2 as cv
import numpy as np
from scipy.spatial.distance import cdist

root = Path(__file__).resolve().parents[1]
archive = Path(os.environ.get('MH17_RESEARCH', 'research'))
out = root / "evidence/jig-rims"
out.mkdir(exist_ok=True)
sources = {
    row["id"]: row for row in csv.DictReader((root / "evidence/left-bridge/inventory.csv").read_text().splitlines())
}

# Manual source-image readings. Positions are approximate seed pixels within
# the visible patterns, without assuming that the dark area fills a physical rim.
views = {
    "nlr64": ((644, 211, 164, 120), [(695, 260), (711, 298), (768, 282)]),
    "nlr96": ((438, 316, 82, 60), [(463, 342), (470, 358), (498, 350)]),
    "u20": ((1054, 385, 82, 60), [(1081, 409), (1092, 421), (1104, 412)]),
}
features = ["P10", "below", "P11"]


def save_csv(name, header, rows):
    with (out / (name + ".csv")).open("w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(rows)


def transect(gray, a, b):
    # One nearest-pixel sample per column or row along the longer dimension.
    n = int(np.abs(b - a).max())
    xy = np.rint(np.linspace(a, b, n + 1)).astype(int)
    return xy, gray[xy[:, 1], xy[:, 0]]


def same(i, j):
    return bool(i and i == j)


def join_level(gray, pts, connectivity):
    # The first integer threshold t such that both seed pixels lie
    # in the same connected set of pixels whose 8-bit gray is < t.
    lo, hi = 0, 256
    while hi - lo > 1:
        t = (lo + hi) // 2
        _, labels = cv.connectedComponents((gray < t).astype(np.uint8), connectivity=connectivity)
        a, b = labels[pts[:, 1], pts[:, 0]]
        if same(a, b):
            hi = t
        else:
            lo = t
    return hi


def run():
    levels, profiles, shifts, models = [], [], [], {}
    for key, ((x, y, w, h), coordinates) in views.items():
        f = archive / ("outside/u20.jpg" if key == "u20" else f"left-bridge/{key}.jpeg")
        source = sources[key]
        assert hashlib.sha256(f.read_bytes()).hexdigest() == source["sha256"]
        color = cv.imread(str(f))
        gray = cv.imread(str(f), cv.IMREAD_GRAYSCALE)
        assert gray.shape == (int(source["height"]), int(source["width"]))
        pixels = gray[y : y + h, x : x + w]
        png = out / f"{key}.png"
        patch = color[y : y + h, x : x + w]
        assert cv.imwrite(str(png), patch)
        assert np.array_equal(cv.imread(str(png)), patch)
        pts = np.array(coordinates) - [x, y]
        a, b = pts[1:]
        xy, profile = transect(pixels, a, b)
        for i, ((col, row), val) in enumerate(zip(xy, profile)):
            profiles.append([key, i, col + x, row + y, val])
        result = {
            "source": source["source"], "page": source["pages"], "sha256": source["sha256"],
            "box": [x,y,w,h],
            "obs": dict(zip(features, coordinates)),
            "levels": dict(zip(features, pixels[pts[:,1],pts[:,0]].tolist())),
            "spacing": float(np.linalg.norm(a-b)),
            "joinThreshold": {},
            "cut100": {},
            "profile": profile.tolist()
        }
        models[key] = result
        for connectivity in (4, 8):
            first = join_level(pixels, pts[1:], connectivity)
            result["joinThreshold"][str(connectivity)] = first
            for t in range(50, 181, 10):
                _, labels, stats, _ = cv.connectedComponentsWithStats(
                    (pixels < t).astype(np.uint8), connectivity=connectivity
                )
                p, low, slot = labels[pts[:, 1], pts[:, 0]]
                areas = [int(stats[c,cv.CC_STAT_AREA]) if c else 0 for c in [p,low,slot]]
                gap = ""
                status = "missing"
                if low and slot:
                    if same(low, slot):
                        status, gap = "joined", 0
                    else:
                        status = "separate"
                        gap = float(cdist(np.argwhere(labels == low), np.argwhere(labels == slot)).min())
                assert (status == "joined") == (t >= first)
                levels.append([key, connectivity, t, *areas, status, gap, int(same(p,low)), int(same(p,slot))])
                if t == 100 and connectivity == 8:
                    assert status == "separate"
                    result["cut100"] = dict(areas=dict(zip(features, areas)), nearest=gap)
        # Sweep the full 3 by 3 neighbourhood of each seed, even when the
        # new position falls outside the dark area. Retain every result.
        offsets = list(itertools.product((-1,0,1),repeat=2))
        for da, db in itertools.product(offsets, repeat=2):
            _, g = transect(pixels, a + da, b + db)
            n = len(g)-1
            middle = g[(n+2)//3 : (2*n)//3+1]
            dif = float(np.median(middle)) - max(int(g[0]), int(g[-1]))
            shifts.append([key, *da, *db, g[0], g[-1], len(middle), min(middle), np.median(middle), dif])
        print(key, result["spacing"],result["cut100"],result["joinThreshold"],
              sum(r[-1] > 0 for r in shifts[-81:]), min(r[-1] for r in shifts[-81:]),
              shifts[-41])
    save_csv("thresholds", "view connectivity threshold P10_area below_area P11_area lower_P11 nearest_gap P10_joins_lower P10_joins_P11", levels)
    save_csv("profiles", "view sample source_x source_y gray", profiles)
    save_csv("offsets", "view lower_dx lower_dy P11_dx P11_dy lower_gray P11_gray n_middle min_middle median_middle excess_over_brighter_endpoint", shifts)
    (out/"model.json").write_text(json.dumps(models, indent=2, allow_nan=False)+"\n")


if __name__ == "__main__":
    run()
