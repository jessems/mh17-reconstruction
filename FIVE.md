# MH17 | Which part of P10 repeats across five photographs?

**[Does the P10 edge join the sheet?](aircraft.html#continuity)** · [Compare the shapes](continuity.html) · [Photographs and five rounds of tests](CONTINUITY.md). A dark spot repeats in four photos. The edge descends toward the sheet, but the visible detail stops short of establishing a join.

[Aircraft workspace](aircraft.html#arc) · [Interactive comparison](arc-check.html) · [Original sheet study](SKIN-MAP.md) · [Discrepancies PHOTO-127 through PHOTO-132](INCONSISTENCIES.md)

**A short section of the upper P10 boundary appears to stand above the surrounding sheet and turn back toward it.** On the selected trace, the height supported by four comparison photos runs from +0.264 at station 24 to +0.202 at station 38. The local sheet estimate rises from about +0.087 to +0.129 along the same sightlines. The estimated gap therefore narrows toward the end of this section. Several plausible readings of the photos remain.

One unit is the median spacing of adjacent circular marks in the upper row. Positive height points toward the front cameras, measured from the fitted plane of 13 marks. These are estimates of the photographed shape. No before-event shape is known. A bent lip, an overlap and a silhouette can all give raised visible boundaries. This result supplies no second contact, direction of travel or common origin. The master camera model and 18 aircraft axes are unchanged.

### Inspect a disagreement

In the [viewer](arc-check.html), start at **station 34** in **J014**. Switch the individual search from the wider to the shorter interval. A stronger edge at +0.696 leaves the search and the J014 pick moves to +0.247. The height that fits a brightness transition in all four views stays at +0.237. The gold test always uses the wider interval. Coloured dots use the selected interval and can pick either contrast direction. Set the J007 trace offset to +8 px to see the common result disappear. The white ring follows the best candidate even when it falls below the threshold.

The [J007 anchor](evidence/skin-map/J007.png) and [J008](evidence/skin-map/J008.png), [J012](evidence/skin-map/J012.png), [J015](evidence/skin-map/J015.png) and [J014](evidence/skin-map/J014.png) comparison crops come from Jeroen Akkermans’ original July photographs. The calculations use native pixels. The viewer uses compressed display copies. [Crop coordinates and SHA-256 hashes](evidence/skin-map/sources.csv).

## 1. Check the image alignment using other features

Eleven tentative readings of circular marks in J008 all lie left of the projections by 3.64–9.36 pixels. Projections guided identification. Two further marks could not be used. The median shift is −5.50 horizontally and −2.25 vertically. [Landmark overlay](evidence/mark-fit/marks.svg) · [Measurements](MARK-FIT.md).

I also divided the existing [surface measurements](evidence/skin-map/depth.npz) into non-overlapping tiles. Each retained sample uses its measured depth. For each tile I compared J008 against the other four photos over ±10 pixels in 0.5-pixel steps. At least 60% of samples must have depth and all used J008 samples must remain inside the image. Scores are normalized correlations after subtracting mean brightness, averaged across the four comparisons. The tiles are disjoint in grid coordinates. They share the camera solution and overlapping source windows used to estimate depth.

At 12 × 12 grid samples the 94 distant tiles prefer a common offset of (−6.5, −0.5) pixels. The 13 near P10 prefer (−8, 0). Distances are in the sheet plane. The far group lies outside 1.5 spacings from the original arc centre and the near group inside 1.25, allowing a half diagonal for each tile. [Texture comparisons](evidence/five/tiles.csv).

## 2. Test whether alignment varies across the image

I fitted each tile's best offset as either a constant or a linear function of horizontal and vertical image position with an intercept. For the main run I kept 75 far tiles with peak score at least 0.60 and away from the search boundary. I used robust least squares with a soft L1 loss at one pixel, then scored predictions on the 13 unused near tiles. Mean near correlation rose from 0.668 to 0.771 with the varying correction.

Across three tile sizes and three score cutoffs the varying correction won all nine near comparisons. When holding out entire quadrants it won seven of nine. The [predictions](evidence/five/predictions.csv) give (−6.95, +0.43) pixels at the P10 median image location. For the short arc the viewer and main sweep use this single local estimate. The [tile tests](evidence/five/transfer.csv) and [quadrant predictions](evidence/five/blocks.csv) retain the losses.

The mark measurements give almost the same held-out errors for several camera changes. RMS is 3.98 pixels for a mean shift, 3.93 for rotation and 3.89 for a full pose fit. All are well below the initial 7.25. The data cannot separate the precise camera movement from calibration, reading and surface errors. [Pose tests](evidence/mark-fit/pose.csv).

## 3. Search for the boundary along each sightline

I took nine J007 anchor positions from the [earlier trace](LIP-TOP.md), held their image locations fixed and swept height along each camera ray. At every height I measured the difference between grey levels two native pixels either side of the projection along the direction in which the projection moves. J008 and J012 brighten with increasing depth at this boundary. J014 and J015 have the opposite sign. These signs were selected after inspection.

In the initial −0.100 to +0.500 search, using Gaussian smoothing σ = 1.3 pixels, J008 alone favours median height +0.208 with the original camera. Correcting by the mark median gives +0.238, the far tiles +0.252, the varying fit +0.256 and the near tiles +0.263. J012 and J015 give +0.271 and +0.254. The J014 median changes from +0.260 to +0.385 with stronger smoothing. [Signed sweep](evidence/five/sweep.csv) · [Measurements by station](evidence/five/picks.csv).

## 4. Extend the trace and examine competing edges

I repeated the search over all 41 J007 positions. Because the edge turns, this comparison takes the strongest absolute contrast, allowing either sign. With the varying correction and σ = 1.3 the median spread among J008, J012 and J015 is 0.146 for stations 0–23, 0.015 for 24–32 and 0.010 for 33–40. Agreement over the first part is poor. [Complete trace](evidence/five/arc.csv) · [Sensitivity by section](evidence/five/segments.csv).

**The original upper search limit concealed a competing boundary.** I selected stations 33–38 after seeing their agreement. All six initially gave four heights within 0.060 of each other. Repeating with −0.400 to +0.800 leaves only three. J014 switches at 34 and 35 and J008 at 36. The [short](evidence/five/checks.csv) and [wide](evidence/five/wide-checks.csv) searches are both retained.

The [separate J014 comparison](PEAK-TEST.md) follows two signed transitions through J012 and J015. At moderate smoothing, one clears a 40-grey-level contrast in both photos at all 15 stations. The second clears it at none. This test separates two features visible together in J014. The absolute peak test above can also select a transition of the opposite sign.

| [J014](evidence/peak-test/J014.png) | [J012](evidence/peak-test/J012.png) | [J015](evidence/peak-test/J015.png) |
|---|---|---|
| ![Competing boundaries](evidence/peak-test/J014.png) | ![Both projected into J012](evidence/peak-test/J012.png) | ![Both projected into J015](evidence/peak-test/J015.png) |

## 5. Require agreement and deliberately move the anchor

For each of stations 24–38 I tested heights from −0.400 to +0.800 in 0.001 spacing steps. At each height I kept the weakest of the four signed contrasts. I chose the height with the largest such minimum. A pass requires at least 40 grey levels in every comparison photo. An alternative must be more than 0.060 spacing from the winner. These are exploratory cutoffs. The sampling step does not represent precision.

| Offset normal to the J007 trace | Stations passing out of 15 | Median weakest contrast |
|---|---:|---:|
| −8 px | 0 | 2.5 |
| −4 px | 11 | 48.5 |
| −2 px | 15 | 75.9 |
| 0 px | 15 | 79.0 |
| +2 px | 15 | 69.5 |
| +4 px | 8 | 42.4 |
| +8 px | 0 | 2.2 |

At zero offset the best alternative clears 40 at none of the 15 stations. With σ = 1.3 all six adjusted J008 placements give 15 passes and median heights from +0.237 to +0.255. The original camera gives eight passes. At σ = 2.0 all six adjusted placements give 14 passes. The offset test shows a tolerance band of several pixels. The 15 samples are adjacent and were selected after inspecting the photographs. The tests reuse photos and camera solutions and give no probability of a false match. [All shift tests](evidence/five/agreement.csv) · [Per-photo contrasts](evidence/five/joint.csv) · [Independent peak comparisons](evidence/five/wide-displaced.csv).

The local comparison uses robust planes fitted as in the [sheet study](SKIN-MAP.md), intersected with the J007 rays. At stations 34–36 the intersections fall outside the convex hull of the surrounding samples. Their local sheet estimates rely on extrapolation. The endpoint comparisons at 24 and 38 are inside the hull. The interactive 3D view omits unmatched surface areas. The point heights come from visibility tests, without assuming the metal is contiguous.

### Other openings

* [Right edge below P10](LOWER-TEST.md). The four-view fit without J008 gives +0.074 spacing over local texture. Correcting J008 before refitting all five gives +0.064 to +0.069, compared with +0.034 originally. The additional small view J010 favours a raised edge. J013 and J060 favour the surrounding surface. Those two have nearly identical viewpoints and only four to five pixel rows cover the test.
* [P11](SLOT-TEST.md). The strongest gradients give a width of 19.88 pixels in J008. A fixed grey level of 150 gives 23.72 and a local half-contrast rule gives 16.77. The two model widths are 19.31 and 23.07. The preferred model changes with the boundary definition. Neither width nor slope identifies a physical trajectory.

The next useful observation would be a close view showing a persistent scratch, paint divider or fracture crossing the disputed upper boundary onto an identifiable second face. That could distinguish an attached fold from two overlapping edges.

### Reproduce

With the earlier skin-map and lip studies present, run from the project root with NumPy, SciPy, OpenCV, Node dependencies and ImageMagick. The mark script reads the July ZIP under the research root set by `MH17_RESEARCH`. The [main calculation](scripts/five.py) verifies the five crop hashes. The other lower crops are saved in the project.

```sh
python3 scripts/mark-fit.py
python3 scripts/five.py
python3 scripts/peak-test.py
python3 scripts/lower-test.py
python3 scripts/slot-test.py
node scripts/build.mjs
node scripts/check-arc-check.mjs
```
