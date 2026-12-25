"""Look for other views of the whole sheet. A candidate still needs inspection.

Reads all 311 original files or their registered 1024-pixel working JPEGs.
No networking or photo downloads. Keeps four sets of descriptors in memory.
"""

import argparse
import csv
from hashlib import sha256
from pathlib import Path
import sys

import cv2 as cv
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import photos
from record import ensure_folder, ROOT

REFERENCES = ('J012', 'J075', 'J015', 'J014')
cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)


def features(data):
    # This uses the complete reduction, including the surroundings.
    im = cv.imdecode(np.frombuffer(data, np.uint8), cv.IMREAD_GRAYSCALE)
    sift = cv.SIFT_create(nfeatures=1900, contrastThreshold=0.035)
    ps, a = sift.detectAndCompute(im, None)
    if a is None:
        return np.empty((0, 2), np.float32), np.empty((0, 128), np.float32)
    return np.float32([p.pt for p in ps]), np.sqrt(
        a / np.maximum(1.0, np.sum(a, axis=1, keepdims=True))
    )


def match(a, b):
    p, x = a
    q, y = b
    if not len(x) or len(y) < 2:
        return 0, 0, 0, 0
    matches = cv.BFMatcher(cv.NORM_L2).knnMatch(x, y, k=2)
    good = [i for i, j in matches if i.distance < 0.78 * j.distance]
    if len(good) < 6:
        return len(good), 0, 0, 0
    src = p[[j.queryIdx for j in good]]
    dst = q[[j.trainIdx for j in good]]
    h, ok = cv.findHomography(src, dst, cv.RANSAC, 4, maxIters=500, confidence=0.995)
    if h is None:
        return len(good), 0, 0, 0
    use = ok.ravel() > 0
    return (
        len(good),
        int(np.sum(ok)),
        round(cv.contourArea(cv.convexHull(src[use]))),
        round(cv.contourArea(cv.convexHull(dst[use]))),
    )


def working(rows, originals, reduced):
    if originals:
        for r, data in photos.originals(originals, rows):
            yield r['id'], photos.reduced(r, data)
            del data
    else:
        for k, r in rows.items():
            data = (reduced / r['analysis_path']).read_bytes()
            if sha256(data).hexdigest() != r['analysis_sha256']:
                raise ValueError('Unknown working version of ' + k)
            yield k, data


def survey(originals, reduced):
    catalog = photos.catalogue()
    ref = {k: features(d) for k, d in working(photos.select(catalog, REFERENCES), originals, reduced)}
    others = {k: v for k, v in catalog.items() if k not in ref}

    def observations():
        for k in REFERENCES:
            yield k, ref[k]
        for k, d in working(others, originals, reduced):
            yield k, features(d)

    rows = []
    for i, (k, desc) in enumerate(observations(), 1):
        for v in REFERENCES:
            if k == v:
                continue
            raw, model, first, second = match(ref[v], desc)
            rows.append(
                dict(
                    reference=v,
                    photo=k,
                    matched=raw,
                    inliers=model,
                    reference_hull_px2=first,
                    photo_hull_px2=second,
                    review=int(model >= 9 and min(first, second) > 500),
                )
            )
        if i % 25 == 0:
            print(i, 'of', len(catalog), 'whole photographs searched', flush=True)
    return sorted(rows, key=lambda r: (r['photo'], REFERENCES.index(r['reference'])))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        '--originals', nargs='+', type=Path, help='All three albums as ZIPs, folders or files'
    )
    mode.add_argument('--reduced', type=Path, help='Path to flickr/ produced by photos.py --reduced')
    p.add_argument('--out', type=Path, default=Path('rerun/later-search'))
    p.add_argument(
        '--check', action='store_true', help='Compare every cell with the supplied search table'
    )
    args = p.parse_args()
    ensure_folder(
        args.out,
        [ROOT / d for d in ('evidence', 'src', 'reproduction', 'scripts', 'assets', 'project')],
    )
    args.out.mkdir(parents=True, exist_ok=True)
    dst = args.out / 'search.csv'
    if dst.exists() or dst.is_symlink():
        p.error('Choose a fresh --out directory.')
    rows = survey(args.originals, args.reduced)
    photos.write_csv(dst, rows)
    hits = sorted({r['photo'] for r in rows if r['review']})
    print(len(rows), 'pairs.', len(hits), 'candidate frames, including references.', *hits)
    if args.check:
        with (ROOT / 'evidence/later-search/search.csv').open(encoding='utf8') as f:
            gold = list(csv.DictReader(f))
        if len(gold) != len(rows):
            p.error('Pair count differs. Inspect ' + str(dst))
        diffs = [
            (r['reference'], r['photo'])
            for r, g in zip(rows, gold)
            if {k: str(v) for k, v in r.items()} != g
        ]
        if diffs:
            p.error(f'{len(diffs)} pairs differ. First difference {diffs[0]}. Inspect {dst}')
        print('All pair results match the registered table.')


if __name__ == '__main__':
    main()
