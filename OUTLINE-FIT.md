# MH17 | Which outlines predict another view?

**[Fit the shape and origin together](profile-origin.html)** · [Methods and hardware sources](PROFILE-ORIGIN.md) · [Aircraft workspace](aircraft.html#profiles). Compare shared-point and parallel predictions, including size and shape controls.

[Compare candidate shapes](outline-fit.html) · [Earlier circular cut test](OPENING-SHAPE.md) · [Bearing fit](JOINT.md) · [PHOTO-167](INCONSISTENCIES.md)

**Ellipses and rounded slots both describe these selected outlines fairly well. The photographs do not identify the shape of an object.** An ellipse could result from an angled circular cut, an oval section, or deformation. We have no independently measured path or undeformed edge for these marks.

## A test with reusable templates

Imagine laying a transparent template over two tracings, turning it and changing its proportions until it covers both as closely as possible. Freeze those choices and compare with the third tracing. Rotate which view is left out, giving every site three scores. The viewer shows the scores of all nine families. A larger score means a closer match between the areas enclosed by the curves. It is not the probability of identifying an object.

We used the original [17 panel sites](PREDICTION.md), each with a manual trace in J007, J012 and J015. These are selected marks on one detached piece, including possible tears. The same physical opening appears in three photographs. This is a check of agreement across views with shared geometry, not 51 separate events.

| Profile | Proportions chosen separately per site | Proportions learned from other sites |
|---|---:|---:|
| Ellipse | 79.1% | 76.6% |
| Rounded slot | 78.2% | 75.8% |
| Rectangle | 75.2% | 72.8% |
| Diamond | 74.2% | 72.3% |
| Trapezoid | 74.1% | 72.3% |
| Triangle | 68.9% | 68.6% |
| Waisted | 67.5% | 65.3% |
| Square | 61.0% | 61.0% |
| Circle | 59.8% | 59.8% |

These are mean scores under the 31-site point in the frontal placement. A circle or square has no adjustable aspect ratio. Flexible families have an advantage. Direct pairs of observed outlines overlap by 78.9% on average. A smooth shape can outperform individual noisy tracings. This comparison is a reference for variation across photographs, not an upper bound.

### P10

The best ellipse has proportions 2.25 to 1 before the modelled projection in all three trials. This grid value describes a fitted template. It gives no physical dimensions. Its mean score is 81.1%, compared with 79.0% for a diamond, 61.7% for a circle and 80.3% between the observed traces themselves.

| View left out of shape fitting | Ellipse | Diamond |
|---|---:|---:|
| [J007](evidence/cockpit/J007.png) | 86.2% | 82.4% |
| [J012](evidence/cockpit/J012.png) | 83.2% | 77.8% |
| [J015](evidence/cockpit/J015.png) | 73.7% | 76.8% |

That change in ranking matters. The raised strip, uncertain [continuity](CONTINUITY.md) and changing silhouettes complicate the manual outline. Treating the entire perimeter as the imprint of a single solid object is an unverified assumption.

## How the calculation works

1. Intersect the camera rays from each traced vertex with the baseline local plane through the mapped site. Centre each polygon at its area centroid and divide coordinates by the square root of area. This deliberately removes position and size, including those of the test trace. We predict shape alone.
2. Treat each template as a cross-section swept along a straight line through an ideal thin sheet. Rotate it in its transverse plane. Stretch by 1 / |**d** · **n**| along the projected bearing as in the [round test](OPENING-SHAPE.md), with unit direction **d** and unit sheet normal **n**. Remove the resulting area scale uniformly. Profiles are defined relative to the bearing so a free rotation covers their orientation about the path. No folding, material loss, tearing, fracture or motion model enters this step.
3. Try rotations in 5° steps over a symmetry period. Aspect ratios run from 1 to 4.5 in steps of 0.25, including reciprocals for the trapezoid, triangle and waisted shape. The rounded slot is a rectangle with semicircular ends. The trapezoid's narrow end is 40% of the wide end. The waisted profile has 55% of its end width at midspan. These illustrative choices cover a small set of possible shapes. The circle and ellipse use 96 polygon vertices.
4. Maximize mean intersection area divided by union area on the two training views, scoring each view separately before averaging. Test the chosen profile on the omitted view. For the second column of results, select a single ratio per family by averaging over the other 16 sites after allowing each its own rotation. Fit only rotation at the test site using two photos. The interactive overlays show the first comparison. Every reported number weights sites equally.
5. The main bearing fit already uses the panel axes, including axes from the omitted photos. As checks, repeat with no directional stretch and with the point fitted excluding the entire panel. The ellipse and rounded slot score 78.8% and 78.2% with no stretch, and 78.9% and 78.3% with the panel excluded. Their similar performance under these changes gives little support for any particular origin. All tests reuse the photo calibration and site geometry.

A useful next observation would be a matched mark in a second layer at a measured separation. It could constrain the path independent of the silhouette. Tracing both faces without displaying the templates would help quantify how much the result depends on boundary selection.

## Files

[Aggregate comparisons](evidence/outline-fit/summary.csv) · [Individual predictions](evidence/outline-fit/views.csv) · [Shared proportions](evidence/outline-fit/shared.csv) · [Photo repeatability](evidence/outline-fit/repeat.csv) · [Overlay coordinates](evidence/outline-fit/data.json)

From the project root, use the earlier prediction environment with NumPy, SciPy, OpenCV and Shapely 2.1.2. The inputs include the joint viewer and the prior round-test table. Run `python scripts/outline-fit.py`, `python scripts/outline-view.py` and `node scripts/check-outline.mjs`. The compact viewer contains three openings and the full version all 17.
