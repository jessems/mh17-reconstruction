# MH17 | Could a flat sheet explain the P10 edge?

**With the earlier centre readings, a flat sheet needs a larger error allowance to fit the edge in all six comparisons.** [Changing how we locate the centres](CENTRES.md) reduces this to five of six using ellipses and four of six using crop middles. This makes ordinary perspective an incomplete explanation at the accuracy of the marks. The calculation cannot decide whether the visible boundary belongs to a projecting lip, another layer or a shadow.

[Try the two fits](index.html#/story/perspective) · [All six pairs](evidence/perspective-check/pairs.csv) · [Rerun the calculation](index.html#/reproduce/perspective)

## What would a flat sheet look like?

Imagine copying the pattern onto a flat card. Tilt the card and photograph it again. Some gaps shrink, while others grow. The whole card still has to follow one rule of perspective. A feature on a bent lip can move differently. A shadow or a changing silhouette can also move differently.

The [simpler triangle test](RIM-CHECK.md) treats a small triangle as if it stretches evenly between photographs. An oblique view of a flat card can violate that assumption. Here we let the plane change perspective freely. The test uses no camera poses, lens lengths, aircraft dimensions, fitted surface, proposed path or published accident interpretation.

Start with [J012](evidence/cockpit/J012.png). Cover the dark area at P10. Locate the 13 round marks around it in [J015](evidence/cockpit/J015.png). Imagine drawing a small square around each centre. How small can all the squares be while a single change of perspective still lands every centre inside its square?

Now uncover P10. We require the same map to carry nine points along the upper edge into the second view. Each point can touch **anywhere** along the measured line. We allow the same horizontal and vertical error as for a round mark. We can even move the map to help the edge, provided every mark still fits. How much larger do the squares need to be?

## What changed

The allowance below is measured from the centre to a side of a square in the **second photograph**. An allowance of 5 pixels accepts up to 5 pixels of error horizontally and up to 5 vertically. It describes a fit to these images. It is not an estimate of camera precision. The starting positions stay fixed. Reversing the photos changes both the fixed positions and the size of a pixel on the metal.

| From | Into | 13 marks alone | Same marks plus the edge | Extra allowance | Replace one mark with a single edge point, extra |
|---|---|---:|---:|---:|---:|
| J007 | J012 | 1.6 px | 2.4 px | 0.8 px | 0.3–0.5 px |
| J007 | J015 | 3.5 px | 6.4 px | 2.9 px | 1.9–2.5 px |
| J012 | J007 | 2.6 px | 4.0 px | 1.4 px | 0.5–0.9 px |
| J012 | J015 | 5.0 px | 8.2 px | 3.2 px | 2.0–2.7 px |
| J015 | J007 | 7.2 px | 10.9 px | 3.7 px | 0.2–1.2 px |
| J015 | J012 | 5.3 px | 8.6 px | 3.3 px | 0.9–1.8 px |

The search tests tenths of a pixel. For J012 to J015, a single map fits all 13 centres at 5.0 pixels and none fits them at 4.9. With all nine points added, one map works at 8.2 and none works at 8.1. The true minimum lies between the last failing and first passing steps. We report differences between those first passing steps. The decimal place describes the steps we tried.

The **last column** addresses a counting problem. Adding nine more tests can only make a fit harder. So take one of the 13 marks away and replace it with just the middle point of the edge. Each comparison now uses 13 positions. The replacement can slide anywhere along the measured line. The ordinary mark must match its own centre. Every one of the [78 replacements](evidence/perspective-check/swaps.csv) still needs a larger allowance. The smallest change is only 0.2 pixel.

We kept nine edge points while omitting each mark in turn and repeated the main measurement with six other cutoffs for darkness. We also tried omitting groups, including four difficult marks in J015, both lower rows, each of those choices together with s1, and each of the four rows by itself. All 48 group omissions still require extra room with the earlier readings.

The size of that difference matters. Remove both lower rows and it falls from 3.2 to 1.3 pixels for J012 to J015. For J007 to J012 it falls to just 0.1 pixel, a single step of the search. Without those rows the marks no longer surround the edge. We have to extend the plane beyond the marks to make the prediction. Leaving out a group and moving the centres that remain are different tests.

[All 246 trials](evidence/perspective-check/trials.csv) include the 6 original pairs, 36 cutoff changes, 78 individual omissions, 48 group omissions and 78 replacements. These are repeated calculations on **three exposures**. They do not supply a probability. In a [second reading](CENTRES.md), only 46 of the 78 replacements require more room. The strong one-for-one result depends on how the marks were placed.

## Follow one point

[Choose J012 to J015 and point 5](index.html#/story/perspective). The selected starting point is (367.000, 282.406). Coordinates are in the supplied crops, with zero at the centre of the top left pixel. The gold dots show one possible map. The cyan line was measured in J015. Switch to **All marks** to see which centres had to move.

| Fit shown | Predicted point in J015 | Smallest square radius reaching the cyan line |
|---|---|---:|
| Fit marks | (336.55, 287.47) | 14.40 px |
| Include edge | (329.81, 296.21) | 7.10 px |

There are many possible maps. The pink outline surrounds every position the point can take if all 13 marks have to fit within 5 pixels. It may also contain unattainable positions. Even with that advantage the point needs at least **12.609 pixels** to reach the line. The other eight points also fail individually at 5 pixels. [Bounds at all 54 starting points](evidence/perspective-check/stations.csv).

To see one step of the bound, take the number `y − 2x` at each position. The marks constrain it to at most −379.811 for this projected point. Consider the short segment of the measured edge from (323, 304.016) to (324, 306.280). Its values run from −341.984 to −341.720. Even the closer end is 37.827 away on this scale. Moving horizontally and vertically by at most one pixel can change `y − 2x` by at most three. Divide 37.827 by three to get 12.609. This is the segment with the smallest lower bound after testing all segments in 16 directions. The checker below verifies those constraints.

This is a different question from the [16.37-pixel miss](RIM-CHECK.md). That number is a Euclidean distance for one triangle rule. Here we seek the best possible fit over a family of maps, measure error separately along each coordinate and require the same map for all the marks.

## Which physical claims survive?

- **Supported for this patch.** If we accept an ideal pinhole image of a locally flat sheet, the edge and the ordinary marks are harder to reconcile than the marks among themselves. Perspective within a triangle is insufficient at the accuracy that fits the marks.
- **Still possible.** A flat sheet can reproduce both sets of readings if we tolerate the larger discrepancies in the table. The surrounding marks themselves require several pixels of slack. Lens distortion, an uneven surface, rounded fastener heads, inaccurate centres and changing light can all contribute. The proof applies to the supplied readings. It cannot bound the unknown errors in both photographs.
- **Physical interpretation.** [Three-view depth fitting](RIM-CHECK.md) favours a boundary projecting towards the close cameras. The flat-card test does not determine the side or height of a bend. The photographs cannot by themselves distinguish one attached lip from another piece behind it, date the change to flight or tell which object made it.

The tested arc had already attracted attention. The [13 centres](reproduction/rim/marks.csv) were read in earlier work, and the [windows](reproduction/rim/design.json) were chosen on known photographs. Keeping the edge out of the preliminary fit prevents a circular prediction. It cannot turn the image selection into a blind test. A new reader can [record fresh centre positions](read-centres.html) before inspecting the overlays and [rerun this test](CENTRES.md).

## Check the calculation

One command with standard Python 3.11 checks the geometry and the tables from the saved coordinates. It requires no solver, numerical packages, earlier aircraft model or internet connection.

```sh
python reproduction/rim/check_perspective.py evidence/perspective-check
```

To start from the three native crops, install the three packages, build all the fits again and compare the tables. The check reads the images a second way. It computes the blur one row and one column at a time, finds connected pixels by flood fill and interpolates the threshold crossings. Both methods use Pillow to decode the images and convert to grey.

```sh
python -m pip install -r reproduction/requirements-core.txt
python reproduction/rim/check_perspective.py evidence/perspective-check --images
python reproduction/run.py perspective --check
python reproduction/compare.py rerun/perspective/run.json
```

Add `--originals path/to/photos` to the run command to start at the three original JPEGs. To replace the readings, copy `design.json` and `marks.csv` from `reproduction/rim/` into a new directory, change the centres and pass `--readings my-marks --work my-test`. Keep a record of each reading. See [the replication guide](REPRODUCE.md) for the names and checksums.

## How the bounds are verified

The [fitting program](reproduction/rim/perspective.py) uses a planar projective transformation, also called a homography. Coordinates are rounded to the nearest thousandth of a pixel before fitting. The result is conditional on those rounded coordinates and on drawing a straight segment between adjacent measured edge pixels.

Write a point relative to a chosen origin as `(x,y)`. Its new coordinates are `(U/W, V/W)`, with `U = ax + by + c`, `V = dx + ey + f` and `W = gx + hy + 1`. All points must remain in front of the camera, so W must be positive. Every observed centre must land in its permitted square. For example, `U/W ≤ 340` becomes `U − 340W ≤ 0`. With a fixed allowance this is a linear inequality on the eight coefficients.

1. **Show a fit.** Save the nine integer matrix entries for one example. The [checker](reproduction/rim/check_perspective.py) verifies a nonzero determinant, the sign of every denominator, all the centre errors and the exact distance from each projected point to the closest segment in the square measure. The scale of 100 pixels and the first included centre are coordinate conventions.
2. **Show the smaller allowance fails.** Add the inequalities with nonnegative integer weights. When the coefficients cancel and the result says zero is less than a negative number, no map can satisfy them all. The solver proposes weights. The checker only multiplies and adds integers to test the contradiction.
3. **Allow a bend in the measured line.** A projected point could reach any segment. First let it fall anywhere inside a tight convex outline of the whole target curve, enlarged by the allowed square. If a candidate reaches only the empty space between segments, split the range into two and test both. A failure requires contradictions covering both halves, recursively. The checker verifies that no segment was dropped. There is no demand that consecutive points reach the same part of the line.
4. **Check one station against every possible fit.** Put the origin at that point. Its prediction is now `(c,f)`. Positive sums of the centre inequalities bound projections of this position along 16 directions. Their intersection gives the outer limit in pink. The pointwise lower bound takes the easiest segment to reach after applying all of these constraints.

The [coordinates and examples](evidence/perspective-check/envelopes.json) and [integer weights](evidence/perspective-check/certificates.json) are separate files. The second program checks 492 example maps, 1,365 contradiction sums and 864 directional bounds. The weights can be much larger than the exact integer range in a browser. Read them with Python integers. The browser uses only the coordinates, limits and example maps.

The source photographs are [J007](https://www.flickr.com/photos/jeroenakkermans/14726319534/), [J012](https://www.flickr.com/photos/jeroenakkermans/14542021030/) and [J015](https://www.flickr.com/photos/jeroenakkermans/14542234227/) by Jeroen Akkermans, [CC BY-NC-SA 2.0](https://creativecommons.org/licenses/by-nc-sa/2.0/). We cropped the frames at native resolution and added removable overlays.
