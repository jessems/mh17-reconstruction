# MH17 | Does the grey pattern cross the diagonal?

[Open Surface marks in 3D](aircraft.html#texture) · [Standalone viewer](texture.html) · [Photograph register](evidence/texture/sources.csv) · [Discrepancies PHOTO-77 through PHOTO-80](INCONSISTENCIES.md)

[Follow the same diagonal into two reverse views](REARLINE.md) · [Rotate the sightlines](aircraft.html#rearline)

**The lower mark can be identified from four angles. The short diagonal cannot be followed reliably through all four.** A single tilted surface can reproduce the larger pattern near the lower corner of the opening. A separate fold exactly at the dark line is unnecessary to explain those matches. The photographs still allow curvature, overlapping layers and a partly hidden break.

This tests a small region of one roadside panel, conditional on its [identification with the cockpit](COCKPIT.md). It adds no measurement of when the shape developed, which way anything travelled, or what produced the original damage. No published damage interpretation entered the camera, surface or texture calculations.

## What to look for

In the [viewer](texture.html), choose **Locate** to see the gap with green leaves visible through it. The test area lies just below the pale corner labelled F in the [edge study](EDGE-DEPTH.md). Switch to **3D** and drag to see the separate photo tiles. **Profile** looks along the panel. The blue grid is a local reference. The tile positions are hypotheses. Open spaces between tiles have no assigned material.

1. Choose **Lower mark** and **Starting plane**. Find the two dark lobes beside round mark S. Their narrow waist and pointed lower end recur when the other photos are aligned to J007. Switch on **Original angles** to see how much the perspective changes.
2. Choose **Pale interval**. The centre sample between the two grey areas is lighter than the samples above and below it in all four main photographs. A continuous grey streak would have been a particularly useful marker. Here the colour is interrupted.
3. Choose **Crossing**. With **Starting plane**, 60 nearby shifts match the box at least as well on average. Choose **Best for patch** to change the depth, then **One plane for six** to try a common surface. Inspect the magnified line below the photos. Turn off **Boxes** to remove the guides. Select **J012 only** and **Rival** to see a location that fits better there.
4. Keep **One plane for six** and choose **Upper mark**. That plane fails near the irregular rim. The display includes this failed test to show where the fit ceases to be reliable.

The **Offset** control varies the intercept of a plane parallel to the starting one. In the common-plane example the dots show the remeasured scores at the selected box centre's offset. Tilting a plane changes the mapping of the entire box, so the dots can fall off the parallel-plane curves. The green and orange scores compare patterns, with −1 for reversed contrast, 0 for zero linear correlation and 1 for a perfect positive correlation. These scores have no probability interpretation.

## The fine line and its surroundings give different answers

The most useful check separates the **short diagonal itself** from the other detail inside its 29 × 29 pixel box. On the common plane the whole box has a three-view mean correlation of 0.577. The best competing displacement reaches 0.485. Yet at the line, light and dark do not appear in the same order in all four images.

| Photo | First side | Centre | Second side | Darker side minus centre |
|---|---:|---:|---:|---:|
| [J007](evidence/edge-depth/J007.png) | 137.1 | 110.8 | 153.0 | +26.4 |
| [J012](evidence/edge-depth/J012.png) | 129.0 | 130.7 | 122.3 | −8.3 |
| [J015](evidence/edge-depth/J015.png) | 103.1 | 67.8 | 101.3 | +33.5 |
| [J014](evidence/edge-depth/J014.png) | 101.7 | 103.2 | 139.3 | −1.5 |

Positive requires the line to be darker than **both** sides. A shadow or highlight can change with the camera. A real scratch can be unresolved in another view. This test asks whether the photos provide a stable dark trace. Failure cannot establish a separation.

I marked the short diagonal from (335, 466) to (345, 474) in the native J007 crop. It is only about 13 pixels long. Of 21 equally spaced stations I used the middle 15. At each, I sampled on the line and one J007 pixel either side, then compared their mean with two flanking strips at perpendicular distances of 3 and 4 pixels. Each sample travelled along its J007 viewing ray to the test plane and from there into the other images. The table uses image grey levels from 0 to 255, averaged over each strip.

* None of the 161 parallel offsets makes the original line darker than both sides in all four images. This also holds with 21 or 11 stations and each of five choices of flanking distance.
* I shifted each endpoint independently by −2, 0 or +2 pixels along both axes. Of the 81 combinations, 65 retain a darker centre in J007. Seven give a positive contrast in all views at some offset. The **largest** minimum contrast anywhere in that search is 1.97 grey levels. None gives four positive contrasts on the illustrated common plane.
* This is a finite search at fixed orientation plus one alternative tilt. The samples overlap, some have been interpolated from very few target pixels, and different points on the line may actually sit at different depths.

[Line readings](evidence/texture/diagonal.csv) · [Flanks and endpoint trimming](evidence/texture/widths.csv) · [All 81 endpoint trials](evidence/texture/perturb.csv)

## How much of the pattern can a single plane explain?

I fitted the starting plane through F, a dark spot to its left and round mark S below it, using J007 and J015. The dark spot is the older point named `hole`. Its name makes no statement about penetration. I projected the J007 patches onto that plane and then into the other three photos. J012 and J014 did not set those three starting positions. All four cameras come from a shared photographic fit. All images were visible when choosing candidate features.

| Region | Starting score | Best offset | Best score | One plane for six | Best nearby on that plane |
|---|---:|---:|---:|---:|---:|
| Lower two-lobed mark | 0.842 | −0.0050 | 0.845 | 0.831 | 0.373 |
| Pale interval | 0.716 | +0.0250 | 0.756 | 0.782 | 0.461 |
| Pointed end above interval | 0.534 | +0.0425 | 0.837 | 0.822 | 0.551 |
| Edge below diagonal | 0.394 | +0.0400 | 0.734 | 0.749 | 0.653 |
| Crossing | 0.360 | +0.0575 | 0.585 | 0.577 | 0.485 |
| Upper dot | 0.558 | +0.0525 | 0.698 | 0.691 | 0.352 |
| Upper mark near rim, outside six | 0.545 | −0.0100 | 0.573 | −0.144 | 0.548 |

Each entry is a mean of three comparisons against J007. Best offset optimizes each row separately **only among parallel planes**. The common alternative can score higher when it improves the local orientation. Overlapping boxes share pixels. The six boxes were chosen during exploration, and the same photos were used to evaluate them.

**Local orientation.** The starting plane slopes away from the cameras toward the right by 19.4° in the local horizontal section. Fitting the three landmarks with all four views gives 19.8°. Six alternative camera fits give 19.0° to 19.7° using the starting pair. This angle describes a slope across the [G, D, E, S frame](JOINS.md) on the photographed panel. The crease angle and the aircraft attitude remain unknown.

**What the landmark positions permit.** Taking the four readings of each point with a ±4 native pixel allowance per axis, a plane through the ten local marks can slope from 12.36° to 25.70°. A plane through G, D, E and S ranges from −1.77° to +1.65°. The panel at large and the smaller patch cannot both lie in one flat plane at this setting. Omitting the dark spot from the seven-point lower group widens its interval to −0.25° through 33.82°. The dark spot supplies important lateral separation. These are conditional geometric bounds with fixed cameras.

**Why two different depths do not establish another bend.** On the starting plane, the crossing prefers a shift of +0.0575 and the lower mark prefers −0.0050 reference spacings. But a slightly different plane can pass through both preferred centres and all ten allowed landmark regions at ±4 pixels. This fails at ±2.5 pixels. No plane fits the exact six peak centres with the ten landmarks at ±2.5, ±4 or ±6 pixels.

To test a less exacting match, I kept the contiguous range of sampled offsets within 0.025 correlation units of each peak and connected its two outer positions on the corresponding J007 ray. One plane can meet all six resulting segments and the ten allowed landmark regions at ±4 pixels. I took the least crosswise slope among these solutions (20.26°) and reprojected **every pixel** in each box on that new plane to obtain the last two columns. Every one of the six outperforms its nearby alternatives on the three-view mean. J012 alone has 20 alternatives that equal or beat the crossing. The 0.025 allowance is exploratory. With 0.01 the six-centre test fails at ±4 and passes at ±6. The stricter ±2.5 pixel setting fails even with a 0.05 score allowance.

The original 13 candidate details are retained alongside earlier landmarks. With F, the dark spot and S added to all 13, the upper pick `cap` has no common location at ±4. Its largest radial miss is 6.49 pixels. At ±2.5 the far end of the diagonal, `tip`, also fails. A plane through all 16 is geometrically possible at ±6. This is a weaker statement than registering the observed texture. Names in [the new picks](src/texture.json) refer to this small patch only.

[Landmark fits and omitted-view errors](evidence/texture/marks.csv) · [Plane ranges and omissions](evidence/texture/planes.csv) · [Extreme examples](evidence/texture/witnesses.csv) · [Single-plane tests](evidence/texture/single.csv) · [Positions attaining fits](evidence/texture/contacts.csv) · [Reprojected scores](evidence/texture/reprojected.csv)

## Reproduction and checks

**Source pixels.** I used the [July 23 Flickr archive](FLICKR.md) by Jeroen Akkermans, verified the eight original JPEG digests and matched every crop against its decoded 4608 × 2592 source. The main viewer tiles preserve the RGB samples losslessly. Aligned views use bilinear interpolation. The overview uses a compressed display copy. [Photograph names and links](evidence/aircraft/images.csv) and [crop coordinates and hashes](evidence/texture/sources.csv) identify the files.

**Coordinates.** The local x axis runs approximately to the right in J007 and y down. Positive z points toward the cameras. One unit is the median of three adjacent round-mark separations on the sill row. No millimetre scale is assumed. The plane equation is `p x + q y + z = h`. The displayed slope is arctan(p). The depth sweep adds −0.20 to +0.20 to h in increments of 0.0025, which describes a shift along local z. The distance along each camera ray depends on its direction. The photo positions use the [panel cameras](evidence/aircraft/cameras.json) including radial distortion. The [geometry file](evidence/texture/model.json) stores the local basis, transform and source tiles.

**Geometric bounds.** I used the same corner-ray approximation as the [previous study](JOINS.md). Four undistorted corner rays per pixel box bound a viewing cone. Their intersection across cameras gives the allowed region of each mark. A plane meets a region when its vertices straddle or touch that plane. Three noncollinear regions rule out a vertical plane. Within each fixed set of vertex signs the allowed coefficients form a bounded polyhedron. I enumerated planes through triples of vertices, allowing several contacts within one region, and checked every region before retaining the minimum and maximum crosswise slopes. Reprojecting the saved examples into the original photos checks the rounding and distortion approximation. [Per-point offsets](evidence/texture/offsets.csv)

**Texture controls.** I subtracted the mean of each grey patch and divided the dot product by the product of the two vector lengths. A control keeps the same J007 template and shifts the target sampling grid by an integer displacement of length 20 through 40 J007 pixels. There are 3,780 such displacements. Some overlap the original patch. Their scores are correlated. For the joint comparison each rival must use the same displacement and depth in all three target photos. Optimizing both position and depth for the rival gives a best average of 0.488 at the crossing versus 0.585 at the chosen position. For the lower mark the corresponding scores are 0.527 and 0.845. A single camera can compensate for a wrong position by changing depth more easily than three cameras can.

**Checks against overfitting.** When two target photos select the depth and the third is scored at that depth, the crossing beats nearby shifts in J015 and J014. In J012 it scores 0.547 against 0.582. This holds only the depth choice out of the test photo. The camera fit, feature selection and some anchors share information. Resizing the crossing box to 75% and 125% moves its best offset to +0.0650 and +0.0350. Six alternative lens and pose fits move it from +0.0375 to +0.0975. The lower mark stays between −0.0250 and −0.0025 in those fits. The data do not justify reporting the sampled offsets as precise depth measurements.

**Other views.** In [J008](evidence/joins/J008.png) the interval looks darker than its neighbours at the predicted positions. The oblique view compresses the lower box to about seven pixels across and the line of sight may meet other material. [J010](evidence/edge-depth/J010.png) favours the crossing at the starting depth but its footprint spans only about 10 by 6 pixels. [J013](evidence/edge-depth/J013.png) and [J060](evidence/edge-depth/J060.png) are similar views with only about three pixels across the projected crossing. These remain in the tables. I did not count them as four further resolved observations.

[Initial comparisons and projected sizes](evidence/texture/scores.csv) · [Joint comparisons](evidence/texture/joint.csv) · [Moving windows](evidence/texture/scan.csv) · [Pale interval](evidence/texture/pale.csv) · [Depth sweep](evidence/texture/depth.csv) · [Best matches and rivals](evidence/texture/best.csv) · [Withheld depth tests](evidence/texture/predict.csv) · [Camera checks](evidence/texture/refits.csv) · [Scale and depth sensitivity](evidence/texture/sensitivity.csv)

Run from the project root with Python, NumPy, SciPy, Pillow with WebP support, Node and ImageMagick. Without the optional archive argument, the program checks the existing PNG digests.

```sh
W="${MH17_RESEARCH:-research}"
OPENBLAS_NUM_THREADS=1 python scripts/texture.py --archive "$W/flickr/reserve/2014-07-23-site-verified-members.zip"
node scripts/build.mjs
node scripts/inline.mjs
node scripts/check-texture.mjs
```

The next discriminating observation would be a closer oblique view that resolves both sides of the diagonal and the upper edge together. A matching irregularity on the reverse face would help separate a surface colour change from an actual split.
