"""Optional archive inventory. Run from the project root with the Flickr directory as argument."""
import csv
from hashlib import sha256
from pathlib import Path
import sys
import cv2 as cv
import numpy as np

folder = Path(sys.argv[1])
labels = {'2014-07-23-site':'J', '2014-07-20-site':'A', '2014-11-cockpit':'N'}
cv.setNumThreads(1)
detector = cv.SIFT_create(nfeatures=2500, contrastThreshold=.018)


def features(image):
    keys, desc = detector.detectAndCompute(cv.cvtColor(image, cv.COLOR_BGR2GRAY), None)
    return np.array([q.pt for q in keys]), np.sqrt(desc/np.maximum(1, desc.sum(1)[:, None])).astype('float32')


crop = cv.imread('evidence/red-strip/N087.png')
points, descriptors = [], []
for factor in [.33, .65, 1]:
    q, d = features(cv.resize(crop, None, fx=factor, fy=factor, interpolation=cv.INTER_AREA))
    points.extend(q/factor)
    descriptors.extend(d)
points = np.array(points)
matcher = cv.FlannBasedMatcher(dict(algorithm=1, trees=4), dict(checks=48))
matcher.add([np.array(descriptors)])
matcher.train()
rows = []
with (folder/'photos.csv').open() as f:
    for record in csv.DictReader(f):
        path = folder/record['analysis_path']
        assert sha256(path.read_bytes()).hexdigest() == record['analysis_sha256']
        label = labels[record['album']] + '%03d' % int(record['position'])
        q, d = features(cv.imread(str(path)))
        matches = [(a.queryIdx, a.trainIdx) for a, b in matcher.knnMatch(d, k=2)
                   if a.distance < .78*b.distance]
        count = 0
        if len(matches) >= 4:
            target, source = np.array(matches).T
            matrix, mask = cv.estimateAffine2D(points[source], q[target], ransacReprojThreshold=5)
            count = int(mask.sum()) if matrix is not None else 0
        rows.append([label, record['flickr_id'], record['analysis_sha256'], len(matches), count])
assert len(set(row[1] for row in rows)) == 311
with Path('evidence/paint-corner/search.csv').open('w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['id', 'flickr', 'working_sha256', 'matches', 'affine_inliers'])
    writer.writerows(rows)
