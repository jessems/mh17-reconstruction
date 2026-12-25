# MH17 | Can the photographs tell which way the edges bent?

The [comparison at eight other openings](REPEAT.md) repeats the measurement using the same three initial views everywhere. [Inspect the sites in 3D](aircraft.html#repeat). Both studies now identify every calibration sample by its one-based row in the [panel point list](evidence/aircraft/panel-points.json). Zero in the feature ID field denotes a local image search.

[Rotate the points and compare both faces](aircraft.html#depth) · [Standalone viewer](edge-depth.html) · [Native photograph register](evidence/edge-depth/sources.csv) · [Discrepancies PHOTO-66 to PHOTO-68](INCONSISTENCIES.md)

**Two corners of the larger gap sit farther from the outside cameras than nearby surface marks predict.** The upper corner is recessed by about 0.38 row spacings and the lower by about 0.32. The bend in the narrow diagonal next to that gap has no reliable depth sign. I could not match its reverse edge in either rear photograph.

This establishes a feature of the recovered shape. We have no before picture of this patch at a comparable scale, and the surrounding metal may itself have moved. A local fold, a broader depression or a different surface visible beyond the rim could all contribute. The measurements cannot distinguish an inward push on these corners from outward movement of their surroundings. They supply no entry or exit label, trajectory, timing or impact count.

## Where to look

| [J007 · wider view](evidence/aircraft/J007.jpg) | [J015 · wider view](evidence/aircraft/J015.jpg) |
|---|---|
| ![Damaged panel with a hanging dark strip above a gap and a narrow diagonal on the left](evidence/edge-depth/J007.png) | ![The gap from the right, with a bright folded corner on its lower margin](evidence/edge-depth/J015.png) |

In the [viewer](edge-depth.html), choose **Profile** to look along the reference surface. **U** is the upper point of the dark gap just to the right of the hanging strip. **F** is the end of a pale tongue on the lower edge of that same gap. **K** is the bend in the fine line off to the left, between **A** and **B** in the [fracture study](FRACTURES.md). The connecting lines in this test are geometric guides. The viewer leaves missing material open.

I used Jeroen Akkermans’ field photographs of 23 July 2014. I used no report classifications, proposed damage directions, weapon model, intact aircraft geometry or assumptions about who caused the damage. The existing [July camera solution](evidence/aircraft/cameras.json), identification of this assembly and hand selection of corresponding marks are dependencies. Identifying the painted side as the exterior gives the words “outside” and “inward” their meaning. The measured sign is relative to the side where the four cameras stood.

## 1. What changes between views?

I triangulated the selected positions in the originals of [J007](evidence/edge-depth/J007.png), [J012](evidence/edge-depth/J012.png), [J015](evidence/edge-depth/J015.png) and [J014](evidence/edge-depth/J014.png). The fit minimizes squared image distances for each point separately. It assumes the assembly kept its shape between exposures and that each selected mark identifies the same physical feature. Bright edges, shadows and silhouettes can violate the second condition.

I also tested a simpler prediction without the 3D cameras. Four surrounding marks define a flat perspective map between two images. G is the light fleck on the left, D the dark dot above and to the right, E a small mark below and to the right and S the round feature low on the tongue. I mapped the J007 corner readings into the other views and compared the prediction with the actual selections.

| Mark | Largest error with four cameras | Largest error predicting an omitted camera | Flat prediction error in J015 |
|---|---:|---:|---:|
| F · lower corner | 1.83 px | 3.43 px | 27.89 px |
| U · upper corner | 1.26 px | 2.53 px | 34.32 px |
| K · diagonal bend | 1.54 px | 2.85 px | 5.29 px |

Both corners appear farther right in J015 than the flat prediction. Swapping G for a round mark, a notch or the left end of the diagonal preserves that pattern. The flat test uses four exact correspondences and ignores lens distortion. It checks relative parallax. The signed depths below require additional geometry.

[Four-view results, including rejected matches](evidence/edge-depth/fits.csv) · [Every omission](evidence/edge-depth/omissions.csv) · [Flat predictions](evidence/edge-depth/flat.csv)

## 2. Depth relative to three neighbouring marks

Imagine stretching a flat triangle between three nearby marks and checking which side a fourth mark falls on. I used two triangles of the G–D–E–S quadrilateral for the larger gap. The diagonal is near its edge, so I compared K with its own endpoints A and B and the lower mark S. In each main fit the measured point projects inside its triangle. The three main triangles differ. These distances cannot simply be subtracted to infer a separation between the two corners.

Positive points toward the exterior cameras. Negative points away from them. One unit is the median of the three distances between successive round centres r1 to r4 from the [earlier panel measurements](CAUSE.md). There is no millimetre calibration. All bounds below allow **the target and all three reference marks** to move in all four images.

| Mark and triangle | Fitted depth | ±4 px per coordinate | ±6 px | ±8 px |
|---|---:|---:|---:|---:|
| F · GSE | −0.317 | −0.481 to −0.161 | −0.574 to −0.071 | −0.667 to +0.020 |
| U · GED | −0.382 | −0.539 to −0.224 | −0.632 to −0.133 | −0.724 to −0.041 |
| K · ASB | −0.009 | −0.160 to +0.148 | −0.247 to +0.242 | −0.333 to +0.338 |

K can be on either side even at ±2.5 pixels. F reaches zero at the tested ±8 setting and U at ±10. These are deliberate changes in what readings are allowed. They have no assigned probabilities.

**Changing the comparison matters.** Using the other diagonal of the quadrilateral gives −0.313 for F and −0.378 for U. Using B, W and U for F instead gives −0.140 and allows zero at ±4 pixels. W is the notch by the red paint. U is itself recessed, so this last test asks whether F sits back even relative to a triangle that includes another low corner. It cautions against assigning all the relief to a sharply curled lip. The depth of K changes sign as the nearby marks change.

[Triangle weights and omissions](evidence/edge-depth/depths.csv) · [All 72 settings](evidence/edge-depth/bounds.csv) · [3D locations achieving each feasible extreme](evidence/edge-depth/witnesses.csv)

### How the bounds work

The common measurement direction is the normal of the least-squares plane through G, D, E and S, oriented toward J007. All four cameras are on that side. I hold this direction and the row spacing fixed while varying the triangles. For triangle vertices a, b, c, target p, unit direction z and spacing s, the height is

```text
n = (b − a) × (c − a)
h = ((p − a) · n) / (s (z · n))
```

I put a square around each reading, undo radial distortion at its corners and form the convex cone of camera rays through the corrected corners. The intersection for one mark gives a polytope of possible 3D positions. An empty intersection means the proposed readings cannot all fit that allowance. Four settings at ±2.5 pixels have this outcome.

For any one of the four points with the other three fixed, both numerator and denominator are affine functions of its position. The denominator keeps one sign across all vertex combinations in each feasible test. Along any segment the ratio therefore varies monotonically or stays constant. Applying that fact one point at a time lets us bound the height by testing combinations of vertices. The results are extrema for the straight-sided cone model. The corrected sides of a pixel square can be slightly curved. Projecting the saved extremes through the full lens model exceeds the requested per-axis tolerance by less than 0.001 pixel.

## 3. Could the camera fit or the readings explain it?

**Different lenses and poses.** I selected 350 tracks visible in all four photographs from the [panel measurements](evidence/aircraft/panel-points.json). I excluded any track entering one of the four study crops and removed repeated image positions. I kept J007 as the coordinate frame, fixed a translation component for scale and refitted the other poses while re-triangulating the tracks. Each fit uses a shared focal length and radial coefficient. I tried the original lens, focal length changes of ±5% and ±10%, and zero radial distortion at the original focal length. I recomputed the reference direction and the spacing for each fit.

Across these six fits F ranges from −0.325 to −0.310 and U from −0.390 to −0.373. The median error on the outside tracks ranges from 0.56 to 0.80 native pixels. The original lens gives the smallest root mean square error of these trials. The fits start from the same solution, use the same selected tracks and retain the same principal point. They do not test every possible calibration or a mistaken corner identity. The camera variations and reading intervals were tested separately.

**Manual revisions.** The first D and E readings had maximum errors of 9.33 and 4.33 pixels. After looking again with projection guidance these fell to 1.24 and 1.40 pixels. Restoring one or both earlier readings changes either main depth by less than 0.006 spacings. Several lower contour matches failed badly. The revised candidates named `tip`, `step` and `corner` still miss by 23.08, 14.78 and 18.10 pixels. I did not use them to fill in the contour.

**Other photos.** [J010](evidence/edge-depth/J010.png), [J013](evidence/edge-depth/J013.png) and [J060](evidence/edge-depth/J060.png) show approximate corners within 2.4 pixels of the predictions. Their detail is limited and J013 and J060 are very similar. I viewed the projections while choosing these readings, so this is an internal check. I left [J008](evidence/edge-depth/J008.png) unpaired because of occlusion and the oblique angle.

[Camera results](evidence/edge-depth/calibration.csv) · [Track IDs, poses and point coordinates](evidence/edge-depth/calibration.json) · [Revised readings](evidence/edge-depth/revisions.csv) · [Other photographs](evidence/edge-depth/extra.csv)

## 4. Can we see the corresponding edge from behind?

| [J058 · rear context](evidence/behind/J058.png) | [J075 · rear context](evidence/behind/J075.png) |
|---|---|
| ![A strip with round heads above a dark region and two light patches](evidence/edge-depth/J058.png) | ![Same general area four seconds later by the camera clock](evidence/edge-depth/J075.png) |

**I could not confirm a reverse match.** I reused the [rear camera test](BEHIND.md) with the new front points. The lower margin of the strip is a visible boundary. I traced it separately in each rear image and interpolated only between the selected points. In the main fit K projects 24.8 pixels above this boundary in J058 and 32.7 pixels below in J075. The positions are image overlaps. They cannot establish depth order.

| Prediction | J058 | J075 |
|---|---:|---:|
| K in the earlier native rear crop | (558.4, 782.0) | (273.6, 555.8) |
| Length from A to B in the main projection | 56.1 px | 44.3 px |
| Largest change in K over 33 camera settings | 123.7 px | 59.6 px |
| Earlier omitted fold landmark error in the main fit | 70.9 px | 38.0 px |

I tested two small light patches, an alternative pairing for one of them and three points on the pale forked outline below them. For each pair, I first fitted a single 3D point to just the two rear photographs. I then asked how close a point along A–K–B could come to **both** readings. I sampled each straight segment in 100 equal steps and minimized the larger image miss. The segments are search guides. A materially continuous diagonal is unproven.

The long pale tip fits the rear cameras alone within 1.41 pixels in the main fit. Yet the best sampled diagonal position misses that pair by 117.4 pixels in one rear view. Across all six pairings and 33 settings the closest apparent match is 17.04 pixels with a 10% longer rear focal length. Even that pair misses by 13.80 pixels when fitted to the two rear cameras alone. The camera shifts are too large to rule out a hidden match. The six pairs are visual candidates, not a survey of every pixel.

The strongest missing observation is a close side or reverse photograph that shows both rims, the base of the lower tongue and identifiable nearby material on the two faces. That could distinguish a local curl from a wider depression and establish which features are connected. A separate observation of the original shape or damage sequence would still be needed to infer motion.

[Rear projections and boundary tests](evidence/edge-depth/rear.csv) · [All 198 rear pair tests](evidence/edge-depth/pairs.csv) · [3D positions and rear camera matrices](evidence/edge-depth/geometry.json)

## Reproduction

All ten [source crops](evidence/edge-depth/sources.csv) preserve original decoded pixels. The [readings](src/edge-depth.json) use zero-based pixel centres. Front coordinates are in the full JPEGs. Rear coordinates and the two rear viewer boxes refer to the [existing rear crops](src/behind.json). The source register gives every rectangle in full JPEG coordinates, excluding the right and bottom limits. The viewer uses WebP previews.

With the existing project dependencies, run from the project root.

```sh
python scripts/edge-depth.py
node scripts/build.mjs
node scripts/inline.mjs
node scripts/check-edge-depth.mjs
```

Add `--archive /path/to/July23.zip` to the first command to verify the JPEG hashes and compare crops pixel by pixel. The [measurement code](scripts/edge-depth.py) reuses the camera and ray functions in [behind.py](scripts/behind.py) and [p11.py](scripts/p11.py). The [pose refits](scripts/edge_refits.py) take the four-view image coordinates directly. The [independent numerical checks](scripts/check-edge-depth.mjs) reproject the extreme configurations and camera variants and recalculate the rear-pair comparisons. The controls are exercised in a simulated document.
