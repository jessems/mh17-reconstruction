# MH17 | What the timber-jig views add to the cockpit reconstruction

**[Check for a second contact](aircraft.html#rearpath)** · [Interactive photos and 3D lines](rear-path.html) · [Evidence and calculations](REAR-PATH.md). A line joining two dark marks passes through P10 in the main model. Three fastener centres also pass the same test. No opening has a verified second contact.

[Interactive comparison](sightlines.html) · [Aircraft workspace](aircraft.html#sightlines) · [Numbered landmarks](evidence/jig-transfer/controls.svg) · [Discrepancies PHOTO-109 to PHOTO-114](INCONSISTENCIES.md)

**The photographs distinguish three marks, including the two that overlap in the AP readings. They cannot locate a common physical source.** The clearest evidence of that limitation is on the same photograph. Two tracings of the smaller opening below P10 cover much of the same area, yet their long axes differ by nearly 11°. A line drawn through that opening depends strongly on which edge we trace.

In the viewer, choose **Timber jig → Compare outlines**. Switch between **All A** and **All B**, then change just **Below P10**. **Test all 18 axes** combines these readings with the July measurements. **Three jig photos** checks the proposed identities. **July panel in 3D** lets you tilt the measured tips and compare their projections against two later images.

## Identify the marks before measuring a direction

| Native detail, close view 64 | Wider view 96 | Oblique view u20 |
|---|---|---|
| ![Three openings below the sill](evidence/jig-rims/nlr64.png) | ![Second view of the panel](evidence/jig-rims/nlr96.png) | ![Oblique view of the three marks](evidence/jig-rims/u20.png) |

1. **Visible separation.** A lighter band separates the smaller mark from the narrow slot to its right in all three images. In the close view, their centres are about 59 pixels apart. The nearest pixels of the two dark regions are about 42 pixels apart at a grey threshold of 100. [Rim inspection and threshold sensitivity](JIG-RIMS.md).
2. **Correspondence.** A separate alignment using 16 other landmarks from the July photo J012 ranks the original three labels first among all six ways to pair them in all 60 trials. Seven of nine predicted centres fall in their respective dark regions. In image 96 the P11 prediction misses by 4.06 px and P10 is too light for this test. The trials reuse photographs and controls. [Transfers and failed controls](JIG-TRANSFER.md).
3. **Depth.** The two closer photos show different foreground and background alignments. A local flat map fitted outside the group already predicts all three approximate centres within 0.91 px in image 96. Removing one distant patch changes the inferred image-line direction by about 18°. [Stereo tests](JIG-GEOMETRY.md).

These views show the piece on timber supports. The later display uses a different arrangement. I only transferred features on this piece. The two readings in the [AP photo](SIDE-BUNDLE.md) remain 4.12 native pixels apart in one dark patch. Seeing two separate marks here does not tell us which pixels to assign to them there.

## Does the July shape predict the tips?

I used [13 circular reference marks in the July model](evidence/trace/model.json) and recorded their apparent centres and the six tips in [the new photographs](src/jig-tips.json). Eleven controls were readable enough to try in image 96. Several of the impressions are faint. I chose the correspondences by inspection and excluded all six tips from each alignment. The two additional tracings were made separately, using the same source and known feature labels. This was an internal consistency test, without a blind external observer.

The first test fits a projective map from the July reference plane to each image. It uses the in-plane coordinates of the reconstructed 3D tips. The following errors are in image 64 pixels and the angle differences are measured in that image.

| Opening | First tip | Second tip | Midpoint | Difference in bearing |
|---|---:|---:|---:|---:|
| P10 | 2.12 | 0.26 | 1.09 | −2.01° |
| Below P10 | 5.79 | 4.05 | 1.95 | −21.57° |
| P11 | 1.90 | 1.99 | 1.88 | −0.37° |

The two errors at the lower opening partly cancel at its midpoint. The leftmost visible edge, the end of the dark spur and the end of the long axis are different choices. Leaving out each circular control in turn keeps the lower angle difference between −22.05° and −21.26°. This discrepancy alone cannot establish physical deformation. [Tip predictions](evidence/jig-tips/predictions.csv) · [Control errors](evidence/jig-tips/controls.csv).

The second test compares pinhole camera fits with the July depths retained and with the entire patch flattened before fitting. Both assume centred principal point, equal pixel scales, no distortion and a rigid local patch. The focal lengths range from 0.6 to 10 times each image width. I started from a spatial pose and both planar solutions where available and refined the camera against the controls only. The [tip RMS errors](evidence/jig-tips/perspective.csv) in image 64 are 2.90–2.98 px with relief and 3.02–3.09 px flattened. In image 96 the ranges overlap and the ranking changes. The viewer uses one image width as an illustrative focal length. The 3D points retain the July reconstruction's scale. No new absolute depth or aircraft position follows.

## Two traces of the same pixels

I transferred both outlines back to the July reference plane using the same 13 controls. For each filled outline I measured its centre and the direction of greatest spread of its area. The overlap is intersection divided by union using the native image coordinates, sampled on a grid 16 times finer in each direction. This is a numerical integration choice. It adds no photographic detail.

| Opening | Overlap | A | B | Absolute change |
|---|---:|---:|---:|---:|
| P10 | 81% | 42.25° | 42.08° | 0.17° |
| Below P10 | 76% | 35.02° | 45.98° | 10.96° |
| P11 | 85% | 47.82° | 45.44° | 2.38° |

The upper-left spur of the lower mark is especially difficult to place. Across all control omissions its bearing is 34.22–35.60° for A and 45.34–46.39° for B. That gap is larger than the variation from changing one alignment point. The [eight combinations](evidence/jig-tips/variants.csv) change one or more contours while holding the other readings fixed. Under the illustrative 1° allowance, all four combinations using A for the lower mark admit a crossing and all four using B fail. With all 13 one-control omissions added, the counts are 55 of 56 and 0 of 56. [All 112 fits](evidence/jig-tips/turns.csv) · [Overlap](evidence/jig-tips/rims.csv) · [July comparisons](evidence/jig-tips/overlap.csv).

## Requiring all readings to agree

The [earlier plane construction](ORIGIN.md) supplies three axes from July tip pairs and nine from whole outlines in three July photographs. A and B contribute six more, giving **18 measurements of three openings**. Each uses its own centre. Holding the lines fixed and minimizing the sum of squared perpendicular misses gives the white cross in **Compare outlines**. It lies at +7.71 spacings for A and −4.38 for B in their own mean-axis frames. The corresponding RMS misses are 0.053 and 0.678 spacing. B gives a much poorer approximation to one crossing.

**Test all 18 axes** asks a different question. What is the smallest angular allowance that lets every line pass through one point? All distances in this test use the same July tip centroid and mean direction. One unit is the median spacing between adjacent reference marks in the upper row. Positive values run toward P11. This sign convention says nothing about travel direction.

At each possible position along that direction, a line allowed to turn by ±ε covers a transverse interval. I intersected these intervals for all selected readings. I then decreased ε to the threshold where a common crossing first becomes feasible. A white cross marks that solution. The plot shows the original lines unchanged. Shading marks permitted positions along the horizontal axis. I also checked the interval calculation directly at quarter-spacing steps between −200 and +200 for every tabulated allowance.

| Readings combined | Minimum allowance | Position at that threshold |
|---|---:|---:|
| Nine whole-rim readings from July | 5.56° | +24.75 |
| July rims plus A | 5.79° | +10.71 |
| July rims plus B | 5.56° | +24.75 |
| All 15 whole-rim readings | 5.79° | +10.71 |
| All 18 including the July tips | 5.93° | +11.65 |

Three readings set the last threshold, the July P11 tip axis, P10 in J015 and the lower opening in A. Removing A shifts the minimum-turn position to +24.75. [Every group and limiting axis](evidence/jig-tips/joint.csv).

| Trial allowance per line | Permitted positions with all 18 readings |
|---|---|
| 5.9° | None |
| 6° | +11.38 to +12.14 |
| 6.5° | +9.89 to +17.73 |
| 7° | +9.09 to +31.80 |
| 7.5° | +8.41 to +134.16 |
| 8° | At or below −142.94, or at or above +7.84 |

At about 7.68° parallel bearings become possible. Beyond that, intersections can be arbitrarily distant on either side. Dropping each jig control in turn moves the minimum allowance from 5.78° to 6.19°. Omitting s4, l3 or m2 individually eliminates the 6° solution. [Ranges](evidence/jig-tips/ranges.csv) · [Omissions](evidence/jig-tips/omit-control.csv).

**The narrow interval at 6° is conditional on that choice.** There is no measured angular uncertainty that singles out 6°. It also remains unverified that an opening's long axis follows any physical path. The new evidence improves identification of the panel while leaving the existing aircraft placement and proposed origin provisional. A more discriminating observation would be an independently located second contact behind one identifiable rim.

## Reproduce

The images come from the [local archive inventory](evidence/left-bridge/inventory.csv), including JPEG objects 64 and 96 of the archived NLR PDF. The analysis uses source pixels only. No interpretation or marked direction in a report is a constraint. Follow [the archive screen](LEFT-BRIDGE.md) if the extracted images are missing. The scripts use the existing July reconstruction, NumPy, SciPy, OpenCV, Node and ImageMagick.

    python3 scripts/jig-rims.py
    python3 scripts/jig-transfer.py
    python3 scripts/jig-geometry.py
    python3 scripts/jig-tips.py
    node scripts/jig-origin.mjs
    node scripts/build.mjs
    node scripts/check-sightlines.mjs
