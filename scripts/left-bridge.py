"""Screen embedded and press images for an additional bridge between mounted views."""
import csv, gzip, hashlib, os, re, sys
from pathlib import Path
import numpy as np
import cv2 as cv

R = Path(os.environ.get('MH17_RESEARCH', 'research'))
scratch = R/'left-bridge'
out = Path(__file__).resolve().parents[1]/'evidence/left-bridge'
for folder in (scratch, out):
    folder.mkdir(parents=True, exist_ok=True)
cv.setNumThreads(1)
try:
    import pymupdf as fitz
except ImportError:
    sys.path.append(str(next((R/'.venv/lib').glob('python*/site-packages'))))
    import pymupdf as fitz


def assets():
    for p in sorted((R/'outside').glob('*.jpg')):
        if re.fullmatch(r'\d+|a\d+|av|(?:i|out)\d+_\d+|(?:mm?|u|x)\d+|mq|up|uu', p.stem):
            yield p.stem, p, str(p.relative_to(R)), ''
    for p in sorted((R/'outside/nos-front').glob('NOS??.webp')):
        yield p.stem, p, str(p.relative_to(R)), ''
    for f in ('dsb', 'app', 'nlr', 'tno'):
        with fitz.open(R/(f+'.pdf')) as doc:
            refs = {}
            for page in doc:
                for it in page.get_images():
                    refs.setdefault(it[0], set()).add(page.number+1)
            for xref, pages in sorted(refs.items()):
                im = doc.extract_image(xref)
                label = f + str(xref)
                p = scratch/(label+'.'+im['ext'])
                p.write_bytes(im['image'])
                yield label, p, f+'.pdf#xref='+str(xref), ' '.join(map(str, sorted(pages)))


def write(name, data):
    with (out/name).open('w', newline='') as dest:
        w = csv.DictWriter(dest, fieldnames=list(data[0]))
        w.writeheader()
        w.writerows(data)


def contact():
    images, rows = {}, []
    for label, p, source, pages in assets():
        im = cv.imread(str(p), cv.IMREAD_REDUCED_COLOR_2)
        full = cv.imread(str(p), cv.IMREAD_GRAYSCALE)
        h, w = full.shape if full is not None else (0, 0)
        rows.append(dict(id=label, source=source, pages=pages, width=w, height=h,
                         sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
        if full is None:
            continue
        images[label] = p
        i = len(images)-1
        tile = 8*8
        if i%tile == 0:
            sheet = np.full((8*109, 8*149, 3), 38, np.uint8)
        y, x = (i%tile//8)*109, (i%8)*149
        scale = min(146/im.shape[1], 89/im.shape[0])
        thumb = cv.resize(im, None, fx=scale, fy=scale, interpolation=cv.INTER_AREA)
        sheet[y:y+len(thumb), x:x+thumb.shape[1]] = thumb
        cv.putText(sheet, label, (x+3, y+103), cv.FONT_HERSHEY_SIMPLEX, .45, (255,)*3)
        if i%tile == tile-1:
            cv.imwrite(str(scratch/f'contact{i//tile}.jpg'), sheet)
    cv.imwrite(str(scratch/f'contact{i//tile}.jpg'), sheet)
    write('inventory.csv', rows)
    print('decoded', len(images), 'of', len(rows), flush=True)
    return images


sift = cv.SIFT_create(nfeatures=1200, contrastThreshold=.02)


def describe(p):
    im = cv.imread(str(p), cv.IMREAD_GRAYSCALE)
    s = min(1., 800/max(im.shape))
    im = cv.resize(im, None, fx=s, fy=s, interpolation=cv.INTER_AREA)
    kp, d = sift.detectAndCompute(im, None)
    if d is None:
        return im, None, None
    return im, np.float32([k.pt for k in kp]), np.sqrt(d/(d.sum(axis=1,keepdims=True)+1.e-8))


def compare(query, ref):
    im, xy, d = query
    base, uv, matcher = ref
    score = dict(pairs=0, homography=0, similarity=0, overlap_pct='', gray_corr='')
    if d is None:
        return score
    pairs = [a for a,b in matcher.knnMatch(d, k=2) if a.distance < .76*b.distance]
    used, seen, p, q = set(), set(), [], []
    for a in sorted(pairs, key=lambda a:a.distance):
        u, v = xy[a.queryIdx], uv[a.trainIdx]
        k, l = tuple(np.rint(u)), tuple(np.rint(v))
        if k in used or l in seen:
            continue
        used.add(k)
        seen.add(l)
        p.append(u)
        q.append(v)
    score['pairs'] = len(p)
    if len(p) < 6:
        return score
    p, q = np.array(p), np.array(q)
    H, mask = cv.findHomography(p, q, cv.USAC_MAGSAC, 3)
    if H is not None:
        score['homography'] = int(mask.sum())
    A, mask = cv.estimateAffinePartial2D(p, q, ransacReprojThreshold=2)
    if A is None:
        return score
    score['similarity'] = int(mask.sum())
    if score['similarity'] >= 8:
        target = base.shape[::-1]
        common = cv.warpAffine(np.ones_like(im), A, target) > 0
        warped = cv.warpAffine(im, A, target)
        if common.any() and np.std(warped[common]) and np.std(base[common]):
            score.update(overlap_pct=round(100*common.mean(),2),
                         gray_corr=round(np.corrcoef(warped[common],base[common])[0,1],5))
    return score


def detail():
    # Reopen the gzip payload missed by the first decoder, and check the
    # jig, panel and front exposures at native archived working resolution.
    extra = scratch/'out1_9.jpg'
    extra.write_bytes(gzip.decompress((R/'outside/out1_9.jpg').read_bytes()))
    photos = {'u20': R/'outside/u20.jpg',
              'nlr64': scratch/'nlr64.jpeg', 'nlr96': scratch/'nlr96.jpeg',
              'tno9': scratch/'tno9.jpeg', 'nlr75': scratch/'nlr75.jpeg',
              'out1_9': extra, 'H03': R/'outside/i0_3.jpg',
              'J012': out.parent/'aircraft/J012.jpg', 'H12': R/'outside/i1_2.jpg',
              'H16': out.parent/'aircraft/H16.jpg'}
    cv.setRNGSeed(117)
    detector = cv.SIFT_create(nfeatures=10500, contrastThreshold=.015)
    imgs, rows = {}, []
    for key, path in photos.items():
        im = cv.imread(str(path), 0)
        kp, d = detector.detectAndCompute(im, None)
        d = np.sqrt(d/(d.sum(axis=1,keepdims=True)+1.e-8))
        m = cv.FlannBasedMatcher(dict(algorithm=1, trees=5), dict(checks=85))
        m.add([d])
        m.train()
        imgs[key] = (im, np.float32([k.pt for k in kp]), d, m)
    for key in ('u20','nlr64','nlr96','tno9','nlr75','out1_9'):
        for label in ('H03','H12','H16','J012','nlr96','tno9'):
            if key == label:
                continue
            base, uv, _, m = imgs[label]
            rows.append(dict(id=key, reference=label, **compare(imgs[key][:3], (base,uv,m))))
    write('detail.csv', rows)


if __name__ == '__main__':
    if '--detail' in sys.argv:
        detail()
        sys.exit(0)
    images = contact()
    anchors, result = {}, []
    cv.setRNGSeed(117)
    for label, key in [('H03','i0_3'), ('H12','i1_2'), ('H16','i1_6')]:
        im, uv, d = describe(images[key])
        matcher = cv.FlannBasedMatcher(dict(algorithm=1, trees=4), dict(checks=48))
        matcher.add([d])
        matcher.train()
        anchors[label] = im, uv, matcher
    for key, p in images.items():
        query = describe(p)
        for label, ref in anchors.items():
            result.append(dict(id=key, reference=label, **compare(query, ref)))
    write('matches.csv', result)
    detail()
