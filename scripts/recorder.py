"""Audit the printed MH17 recorder traces and test timing-order constraints.
Optional argument is a directory containing the original dsb.pdf and app.pdf.
No recordings, fragment speeds or fitted source coordinates enter the image audit.
"""
import csv
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'evidence/cvr'
CHANNELS = ('CAM', 'P1', 'P2', 'OBS')
PDFS = {
    'dsb': (46, [178, 182, 176, 180], '79605157d23898089e134eccf7bd4a3bafe85456a0a1110cf8bba04c0b312066'),
    'app': (50, [176, 170, 172, 174], 'f4382f7cd0b31e4e51f51130f9f45af8be5dcec6d9370d55d873792a5d177a17')
}


def extract(folder):
    import pymupdf
    OUT.mkdir(exist_ok=True, parents=True)
    for pdf, (page, ids, fingerprint) in PDFS.items():
        source = folder / (pdf + '.pdf')
        assert sha256(source.read_bytes()).hexdigest() == fingerprint
        with pymupdf.open(source) as doc:
            assert set(ids) == {im[0] for im in doc[page-1].get_images()}
            for key, ref in zip(CHANNELS, ids):
                im = doc.extract_image(ref)
                assert im['ext'] == 'jpeg'
                (OUT / (pdf + key + '.jpg')).write_bytes(im['image'])


def inspect_plot(pdf, channel):
    file = OUT / (pdf + channel + '.jpg')
    rgb = np.asarray(Image.open(file).convert('RGB'), dtype=float)
    gray = rgb.mean(axis=2)
    # Outer labelled ticks only. The OBS trace touches the middle tick.
    left, right = [int(start + gray[144:149, start:start+18].mean(axis=0).argmin())
                   for start in (55, 252)]
    cursor = int(94 + (gray[44:138, 94:106] > 184).sum(axis=0).argmax())
    assert 194 <= right-left <= 197 and 98 <= cursor <= 103
    return dict(channel=channel, width=rgb.shape[1], height=rgb.shape[0],
                ticks=[left, right], cursor=cursor, ref=(left+right)/2,
                sha256=sha256(file.read_bytes()).hexdigest()), rgb[42:145].max(axis=2)


def marker(data, cutoff=100, centre=93, excursion=40):
    # The same image-space landmark rule on all plots. No attempt to infer
    # voltage or identify the physical onset beneath other channel activity.
    info, ink = data
    cols = np.arange(ink.shape[1])
    region = (cols >= info['ref'] - 25) & (cols < info['ref'] + 5)
    far = np.abs(np.arange(42, 145) - centre) >= excursion
    hits = np.flatnonzero(region & (ink[far] < cutoff).any(axis=0))
    return int(hits[0]) if hits.size else np.nan


def pilot_correlation(data, cutoff, start, end):
    # Diagnostic only. Differences in gain/overprint/cropping can shift this score.
    def line(item):
        meta, ink = item
        dark = ink < cutoff
        midpoint = (dark.argmax(0) + len(ink)-1 - dark[::-1].argmax(0)) * .5
        midpoint[~dark.any(0)] = np.nan
        return midpoint, meta['cursor']

    a, u = line(data[1])
    b, v = line(data[2])
    x = a[u+start:u+end]
    scores = []
    for lag in range(-6, 7):
        y = b[v+start+lag:v+end+lag]
        keep = np.isfinite(x+y)
        assert keep.sum() > 12
        scores.append((np.corrcoef(x[keep], y[keep])[0, 1], lag))
    score, lag = max(scores)
    return lag, round(float(score), 4)


def audit():
    # Do the image measurements before applying the reported order as a test.
    traces, trials, correlations = {}, [], []
    for pdf in PDFS:
        data = [inspect_plot(pdf, c) for c in CHANNELS]
        traces[pdf] = [dict(meta, mark=marker((meta, ink))) for meta, ink in data]
        for cut, centre, excursion, registration in product(
                (70, 100, 130), (90, 93, 96), (30, 35, 40, 45, 50), ('ref', 'cursor')):
            marks = [marker(d, cut, centre, excursion) - d[0][registration] for d in data]
            cam, p1, p2, obs = marks
            valid = np.isfinite(marks).all()
            trials.append([pdf, cut, centre, excursion, registration, *marks,
                           p2-p1, obs-p2, int(max(cam, p1) < p2 < obs) if valid else None])
        for cut, (start, end) in product((70, 100, 130), ((-90, 35), (40, 69))):
            correlations.append([pdf, cut, start, end, *pilot_correlation(data, cut, start, end)])
    with (ROOT / 'recorder-markers.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['figure', 'rgb_limit', 'reference_row', 'excursion_px', 'alignment',
                         *[c+'_px' for c in CHANNELS], 'P2_minus_P1_px', 'OBS_minus_P2_px',
                         'matches_reported_groups'])
        writer.writerows(trials)
    with (ROOT / 'recorder-correlation.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['figure', 'rgb_limit', 'from_cursor_px', 'end_exclusive_px',
                         'P2_relative_to_P1_px', 'max_Pearson_r'])
        writer.writerows(correlations)
    for key, rows in traces.items():
        print(key, [(r['channel'],r['ticks'], r['cursor'], r['mark'], r['mark']-r['ref']) for r in rows])
    print('Test cases with reported groups', sum(row[-1] or 0 for row in trials), '/', sum(row[-1] is not None for row in trials), 'complete of', len(trials))
    print('Image correlation', correlations)
    return traces['dsb']


def sources():
    origin = json.loads((ROOT/'src/tracks.json').read_text())['point']
    x, y, z = origin
    # Two opposed controls and an in-cabin mathematical counterexample.
    return dict(six=origin, nlr=[-.25, -3, 3.7], below=[x, y, 2*1.2-z],
                right=[x, -y, z], inside=[3.15, -.1, 1.3])


def test_order(source, b=1., a=.6, h=.6, sx=3., sz=1.2):
    # Uniform, direct propagation and no channel delays, for sensitivity only.
    mics = np.array([[sx,0,sz+h],[sx,-a,sz],[sx,a,sz],[sx+b,0,sz]])
    d = np.linalg.norm(mics - source, axis=1)
    margin = min(d[2] - max(d[:2]), d[3]-d[2])
    x, y, z = source - np.array([sx, 0, sz])
    # The signed squared-distance gaps avoid rounding ties into strict orders.
    algebra = [ -4*a*y, 2*h*z-2*a*y+a*a-h*h, b*b-2*b*x-a*a+2*a*y ]
    squared = d**2
    assert np.allclose(algebra, [squared[2]-squared[i] for i in (1,0)] + [squared[3]-squared[2]], atol=1e-10)
    if abs(margin)<1e-9:
        margin=0.
    return [*d, margin, abs(d[0]-d[1]), int(margin>0)]


def geometry(points):
    trials = []
    for name, source in points.items():
        print(name, 'CAM, P1, P2, OBS, minimum margin, first gap, result', np.round(test_order(source), 4))
        for layout in product((1., .5, .6, .7, .8, 1.2, 1.5), (.6, .5, .7),
                              (.6, .4, .8), (3.,2.5,3.5), (1.2,1.,1.4)):
            result = test_order(source, *layout)
            trials.append([name, *layout, *np.round(result[:-1], 8), result[-1]])
    with (ROOT/'recorder-geometry.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['source', 'OBS_aft_m', 'pilot_half_spacing_m', 'CAM_above_m',
                         'pilot_x_m', 'pilot_z_m', *[c+'_distance_m' for c in CHANNELS],
                         'minimum_margin_m', 'first_group_gap_m', 'order_ok'])
        writer.writerows(trials)


if __name__ == '__main__':
    if len(sys.argv)>1:
        extract(Path(sys.argv[1]))
    images = audit()
    points = sources()
    geometry(points)
    (ROOT/'src/recorder.json').write_text(json.dumps(dict(images=images, sources=points), indent=2)+'\n')
