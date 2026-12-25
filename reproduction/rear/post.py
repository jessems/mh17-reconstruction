"""Locate the visible face of the post without using any aircraft landmarks.

First match texture in two unscaled windows by one plane map. Then use the
rear cameras (fitted without any post texture) to compare the depths.
"""

from hashlib import sha256
from io import BytesIO
from pathlib import Path

from PIL import Image
import cv2 as cv
import numpy as np

import photos
from layers import cameras as geo

HERE = Path(__file__).resolve().parent


def native(spec, originals):
    if originals:
        records = photos.select(photos.catalogue(), spec['rear'])
        for r, raw in photos.originals(originals, records):
            v = r['id']
            with Image.open(BytesIO(raw)) as full:
                photo = full.crop(tuple(spec['texture'][v]['ltrb'])).convert('L')
            yield v, photo
    else:
        for v in spec['rear']:
            with Image.open(HERE / 'photos' / ('post-' + v + '.png')) as saved:
                yield v, saved.convert('L')


def candidates(spec, view, image, step):
    crop = spec['texture'][view]
    x, y, r, b = crop['ltrb']
    if image.size != (r - x, b - y) or sha256(image.tobytes()).hexdigest() != crop['grey_sha256']:
        raise ValueError('Changed native texture in ' + view)
    if step > 1:
        image = image.resize((image.width // step, image.height // step), Image.Resampling.LANCZOS)
    factor = np.array([r - x, b - y]) / image.size
    polygon = np.asarray(spec['post_interiors'][view]) * 4.5
    vertices = np.rint((polygon - [x, y]) / factor).astype('int32')
    mask = cv.fillPoly(np.zeros((image.height, image.width), 'uint8'), [vertices], 255)
    sift = cv.SIFT_create(contrastThreshold=0.01)
    keys, vectors = sift.detectAndCompute(np.asarray(image), mask)
    if len(keys) < 4:
        raise ValueError('Too few post features')
    points = (np.array([p.pt for p in keys]) + 0.5) * factor + [x, y]
    rooted = np.sqrt(vectors / (vectors.sum(1, keepdims=True) + 1e-9))
    return points / 4.5, rooted


def matched(spec, images):
    strict = None
    for step, levels in [(1, [0.80, 0.70, 0.90]), (2, [0.80])]:
        (a, u), (b, v) = [candidates(spec, s, images[s], step) for s in spec['rear']]
        matcher = cv.BFMatcher()
        back = matcher.knnMatch(v, u, k=1)
        pairs = []
        for first, other in matcher.knnMatch(u, v, k=2):
            i, j = first.queryIdx, first.trainIdx
            if back[j][0].trainIdx == i and other.distance > 0:
                pairs.append([*a[i], *b[j], first.distance / other.distance])
        unique = np.unique(np.round(pairs, 6), axis=0)
        for ratio in levels:
            # The descriptor ratio is a screening rule, not a probability.
            trial = ('native' if step == 1 else 'half') + '-' + str(round(100 * ratio))
            p = unique[unique[:, 4] < ratio]
            if len(p) < 6:
                raise ValueError('Insufficient match candidates')
            cv.setRNGSeed(17)
            H, mask = cv.findHomography(p[:, :2], p[:, 2:4], cv.RANSAC, 1.2)
            if H is None or mask.sum() < 6:
                raise ValueError('No stable post map')
            if trial == 'native-80':
                strict = H.copy()
            if trial == 'native-90':
                # Planned after the loose run produced a much worse consensus.
                # Keep that run and score an already available alternative map.
                transfer = np.c_[p[:, :2], np.ones(len(p))] @ strict.T
                dist = np.linalg.norm(transfer[:, :2] / transfer[:, 2:] - p[:, 2:4], axis=1)
                yield (
                    'reuse-90',
                    strict,
                    [
                        dict(
                            trial='reuse-90',
                            u=x[0],
                            v=x[1],
                            x=x[2],
                            y=x[3],
                            ratio=x[4],
                            used=int(e <= 1.2),
                            miss_px=e,
                        )
                        for x, e in zip(p, dist, strict=True)
                    ],
                )
            forward = np.c_[p[:, :2], np.ones(len(p))] @ H.T
            gap = np.linalg.norm(forward[:, :2] / forward[:, 2:] - p[:, 2:4], axis=1)
            yield (
                trial,
                H,
                [
                    dict(
                        trial=trial, u=x[0], v=x[1], x=x[2], y=x[3], ratio=x[4], used=int(m), miss_px=e
                    )
                    for x, m, e in zip(p, mask.ravel(), gap, strict=True)
                ],
            )


def triangulate(cameras, pairs):
    """Closest point to both sight lines. No requirement of flatness or order."""
    R = np.array([c['R'][0] for c in cameras])
    t = np.array([c['t'][0] for c in cameras])
    eye = -np.einsum('vij,vi->vj', R, t)
    rays = np.stack(
        [geo.rays(pairs[:, i], c['centre'], c['f'], c['k']) @ R[i] for i, c in enumerate(cameras)],
        axis=1,
    )
    perp = np.eye(3) - rays[:, :, :, None] * rays[:, :, None, :]
    points = np.linalg.solve(perp.sum(1), np.einsum('pvij,vj->pi', perp, eye)[:, :, None])[:, :, 0]
    if np.min(points @ R[:, 2].T + t[:, 2]) <= 0:
        raise ValueError('Texture behind a camera')
    mid = points.mean(0)
    _, singular, basis = np.linalg.svd(points - mid, full_matrices=False)
    normal = basis[-1]
    if normal @ (eye.mean(0) - mid) < 0:
        normal = -normal
    preds = np.stack([geo.project(c, points)[:, 0] for c in cameras], axis=1)
    error = np.linalg.norm(preds - pairs, axis=-1)
    return eye, mid, normal, error, singular[-1] / singular[1]


def plane(spec, run, cameras, points, match, rows):
    pairs = np.asarray([[r['u'], r['v'], r['x'], r['y']] for r in rows if r['used']])
    # SIFT can assign several orientations to a single location.
    xy = np.unique(pairs, axis=0).reshape(-1, 2, 2)
    eye, mid, normal, error, thin = triangulate(cameras, xy)
    # Parameter t on eye + t*(destination-eye), no physical scale required.
    dest = np.asarray([p['xyz'] for p in points])
    ratios = ((mid - eye) @ normal)[:, None] / ((dest[None] - eye[:, None]) @ normal)
    result = []
    for i, v in enumerate(spec['rear']):
        test = [ratios[i, j] for j, p in enumerate(points) if p['point'] in ('U', 'G', 'D', 'T02')]
        result.append(
            dict(
                run=run,
                view=v,
                texture=match,
                candidates=len(rows),
                matches=len(pairs),
                positions=len(xy),
                median_px=np.median(error[:, i]),
                max_px=error[:, i].max(),
                thickness_ratio=thin,
                min_T02=min(test),
                max_T02=max(test),
            )
        )
    return result, ratios, dict(centre=mid, normal=normal, eyes=eye)


def prepare(spec, originals):
    pictures = dict(native(spec, originals))
    return {k: (H, r) for k, H, r in matched(spec, pictures)}
