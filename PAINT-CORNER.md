# MH17 | Where does the seam turn?

**The metal lip turns where the white and red paint meet. Two photographs show the turn. The earlier 16° difference cannot tell us how far to rotate R03.**

[Measure the two photos](index.html#/story/paint-corner) · [Check the corner predictions](evidence/paint-corner/corner.csv) · [Return to the nose fit](NOSE-CURVE.md)

The [first comparison](evidence/nose-curve/corners.csv) gave 96.4° on the field sheet and 112.7° on the estimated intact nose. It used different parts of the seam. The field reading used a straight line between two points well down the red stripe. The intact reading used the direction right at the upper corner. That distinction matters because the lip changes direction within the first few centimetres.

The [mounted views and field test](STRIP-TILT.md) check both planes at the paint boundary and at nine details around R03. The local fit on the raised fold predicts those nine details most closely.

## The two photographs

![The same twelve details on the strip, with paint and metal edges traced separately](evidence/paint-corner/pairs.jpg)

*Left, N087 by Jeroen Akkermans. Right, Figure 21 by the Dutch Safety Board. Gold numbers identify the same twelve details. White rings mark camera controls visible in each crop. The gold line follows the paint. Cyan follows the metal lip.*

- [N087](https://www.flickr.com/photos/jeroenakkermans/16658814837/) shows the corner in the field on 12 November 2014. The other view of this strip, [N088](https://www.flickr.com/photos/jeroenakkermans/16678719130/), cuts it off. The [original field study](RED-STRIP.md) used both photographs for points farther down the strip.
- [D302](evidence/paint-corner/D302.jpg) shows the recovered piece indoors. It is the 490 by 489 pixel JPEG embedded in [Dutch Safety Board Figure 21, page 64](https://www.mot.gov.my/en/Documents/MH17.pdf#page=64). The two large adjacent holes, the line of damage across the red paint and the raised fold identify the patch. We use the photograph alone. The ruler covers part of the strip and its distance from the skin is unknown.
- We screened [311 working photographs](evidence/paint-corner/search.csv) from the [three supplied albums](FLICKR.md) and inspected their contact sheets. We found no second usable field angle on this corner. Automatic matching alone would have been a poor filter. It returned 88 consistent matches to N087 itself and only three to the known overlapping N088.

## A test without a 3D model

We marked [twelve details near the corner](src/paint-corner.json) in both photographs. We fitted a single perspective transformation between the marks. We left out the paint line, the lip and their crossing. The crossing is where a line through the white/red transition reaches the outer edge of the metal. Chips of missing paint separate the two in places.

The transformation predicts the crossing in D302 to **1.5 pixels**. Omitting one detail at a time gives misses of **0.9 to 2.3 pixels** at the crossing. The median error at the omitted detail itself is 0.8 pixels. Both images were visible during matching. These are checks on an exploratory fit.

To check the turn, we traced each image separately and mapped the D302 trace into the perspective of N087. Starting at each crossing, move right by the stated number of pixels along the image and draw a straight line back from the lip to the crossing. The angle is between that direction and the paint line running away from the seam.

| Horizontal span in N087 | Field | Recovered, aligned |
|---|---:|---:|
| 35 pixels | 109.5° | 111.9° |
| 105 pixels | 98.0° | 98.9° |
| 280 pixels | 92.3° | 92.4° |

The short and long readings differ by 17.2° in the field image and 19.6° in the aligned close-up. [Leaving out each local mark](evidence/paint-corner/alignment.csv) gives changes of 18.9° to 20.0° in the close-up. A simpler affine alignment gives a change of 19.6° even though it shifts both endpoint angles by about 3°.

These are **angles in a photograph**. Their similarity to the earlier 16° gap does not establish that the entire gap came from the bend. A perspective transformation can align a small patch while hiding changes in its tilt between photographs.

[Edge samples](evidence/paint-corner/traces.csv) · [Changes to the edge readings](evidence/paint-corner/edge-tests.csv) · [Omitted details](evidence/paint-corner/omissions.csv)

## Can we recover the angle on the metal?

We tested two ways of placing the field photograph in space. Both use the same traced paint line and lip. For each length we start at the crossing and take the first point on the lip that far away in a straight line. We use the same length on the [intact seam curve](evidence/nose-curve/seam.csv).

| Chord from corner | Field, middle plane | Field, nearby plane | Intact fit |
|---|---:|---:|---:|
| 10 mm | 113.4° | 126.7° | 112.6° |
| 30 mm | 103.6° | 119.1° | 112.2° |
| 70 mm | 98.9° | 115.7° | 111.5° |
| 100 mm | 98.3° | 114.5° | 111.0° |

- **Middle plane.** We extended the plane through seven details on the middle of the strip, as in the original study. The first centimetre now agrees closely with the intact estimate. But this plane puts the crossing **17.2 pixels** from its observed position in D302.
- **Nearby plane.** We used the twelve local matches and both camera estimates to fit a different plane. Its crossing misses by **3.4 pixels**. That is closer, but it assumes that the sheet held its shape between the field and indoor photos. The local plane also fits the twelve marks less well than the direct image transformation, with root mean square errors of 2.24 and 0.88 pixels respectively.

The 10 mm results on the field sheet differ by 13.2° before rounding. At longer spans even the nearby plane extends beyond the patch used to fit it. Neither plane measures the shape at the time the damage occurred. The direct image match has no depth scale.

**We retain the previous 28.1° error for the refitted point in the distance fit.** The 11.8° error obtained by rotating R03 through the full discrepancy remains a sensitivity test. We have no evidence that the local turn at the lip carried through to R03 on the raised fold. The red band width also remains unresolved. The later close-up stops short of the blue paint.

[Matched lengths](evidence/paint-corner/spans.csv) · [Camera and omission tests](evidence/paint-corner/checks.csv) · [Open discrepancy PHOTO-188](INCONSISTENCIES.md)

## How to check the measurements

1. Trace the strongest rise in red minus green through the white/red boundary. Fit a straight line with a loss that reduces the influence of large residuals. Trace the outer lip separately using brightness along the transition to the background. Interpolate each gradient peak and smooth the lip. The [script](scripts/paint-corner.py) records both search bands. Halving and doubling the smoothing, trimming the paint run and shifting it one pixel in either photograph leave the direct corner miss between 1.4 and 2.1 pixels.
2. Fit a pinhole camera for D302 to 22 [field centres](evidence/red-strip/field.json) away from the upper patch. The picks are exploratory and exclude R03. Assume square pixels and a centred image. Try focal lengths from 500 to 2,000 pixels in steps of 25. The lowest root mean square error is 0.87 pixels at 925. Refit the camera and choose the focal length again after each omission. The median miss on the omitted point is 0.71 pixels.
3. For the nearby plane, vary its position and tilt to minimise the image errors at the twelve local marks with the camera fixed. Across focal lengths with camera errors under one pixel, the middle plane misses the crossing by 13.2 to 23.0 pixels. The nearby plane misses by 0.4 to 6.7 pixels and gives 122.7° to 131.9° over 10 mm. These ranges describe choices in this model. They do not include every possible camera crop, lens distortion or change in the sheet.
4. To test the two planes independently, look for a side view of the unmounted strip showing the corner, the nearby details and the raised fold together. Use the middle of the strip to orient the camera. Then predict the positions of the upper details before fitting them.

Run from the project root with NumPy, SciPy, OpenCV and Node.js. The image hashes and picks are in the [source record](src/paint-corner.json). The [model](evidence/paint-corner/model.json) holds the curves used in the viewer.

```sh
python scripts/paint-corner.py
node scripts/hub.mjs
node scripts/check-hub.mjs
```

The optional [album search](scripts/paint-search.py) takes the Flickr archive directory containing photos.csv and the reduced images as its argument. It checks the working file hashes, matches SIFT features against the field crop at three scales and counts matches consistent with an affine map within five pixels. No search score enters the geometry.

### Repeat the complete sequence in a separate folder

The [five-step runner](reproduction/ring.py) starts from the saved photographs, control coordinates, field matches, earlier cameras and placement records. It regenerates the red strip, nose curve, paint corner, local tilt and rim comparison without reading those five fitted models. This checks the calculation given the earlier inputs.

```sh
python -m pip install -r reproduction/requirements-geometry.txt
python reproduction/run.py ring --check
```

The result goes to `rerun/ring`. To regenerate the field crops and matches as well, supply the original N087 and N088 files or their album with `--originals`. Add the verified X16 original to `rerun/inputs` with `python reproduction/sources.py X16 --fetch` before that run.
