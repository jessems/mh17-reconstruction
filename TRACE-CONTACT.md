# MH17 | Does the P11 stripe reach the fastened strip on the reverse?

[Front stripe](TRACE.md) · [Rear registration](REARLINE.md) · [Strip matching](BEHIND.md) · [Measurements](evidence/trace-contact/patch.csv) · [Analysis code](scripts/trace-contact.py)

**The main straight-line fit misses the sampled rear strip by about 2.29 row spacings.** Even extending the stripe indefinitely in both directions leaves that gap in the model. A different rear camera placement can make them overlap. The photos therefore supply no secure second contact. The result covers the measured regions on the photographed assembly. It cannot rule out another surface, deflection, a different alignment before deformation or a different cause of the stripe.

## A false match in one photograph

In [J075](evidence/behind/J075.png), find the fifth round centre at (350, 477). It lies only 4.53 native pixels from the projected extension. The same part of the line in [J058](evidence/behind/J058.png) misses the corresponding centre by 76.76 pixels. The example uses the 3D line point chosen to minimize the first error. Its position is fixed before checking the second photograph.

| Existing paired feature | Observed in J075 | Projected line point in J075 | Observed in J058 | Same 3D point in J058 |
|---|---|---|---|---|
| Round centre 5 | 350, 477 | 350.63, 481.48 | 550, 655 | 622.03, 681.51 |
| Texture pair 49 | 349.48, 481.62 | 349.48, 481.65 | 545.33, 662.00 | 620.78, 681.66 |

The second row was selected for its exceptionally small first-view miss among the strip matches. That miss is 0.026 px as calculated, well below reliable reading precision. The second-view miss is 77.96 px. Both examples show how parallax can separate a near coincidence. Neither feature is claimed to be damage. The [other comparisons](evidence/trace-contact/parallax.csv) include both choices of first camera. Each search runs from the beginning of the four-view P11 overlap through the far stripe fitting station. All coordinates use the original rear crops, with their top left pixel centre at (0, 0).

## How much separation is actually constrained?

The [P11 line](evidence/trace/model.json) uses the front study's local axes. I used the same reference spacing, the median separation of three adjacent pairs in the nearby row. The [rear cameras](evidence/rearline/model.json) act on world coordinates. I triangulated the two rear readings of each point after correcting lens distortion and then transformed the points into the front reference frame. The transformations use the saved centres, bases and reference lengths. The two studies' local origins and axes differ.

I used three tests of the reconstructed strip.

1. **The measured pairs.** The [82 distinct pairs](evidence/behind/rail1.csv) are common texture positions, with a second [76-pair set](evidence/behind/rail0.csv) measured without local contrast enhancement. The closest individual point in the first set is 2.405 spacings from the line. [All positions and stereo reprojection errors](evidence/trace-contact/samples.csv) are retained.
2. **A generous finite envelope.** Fill every straight segment and triangle between the points, including the empty spaces within their 3D convex hull. Orthogonal projection perpendicular to the stripe reduces minimum distance to a 2D point-to-polygon problem. In the main fit the minimum is 2.286 spacings. It is 2.400 in the second texture set. This is conditional on the actual patch being inside the envelope. Surface bulges outside it and unsampled parts of the assembly remain unconstrained.
3. **The extended plane.** A least-squares plane fitted to the same points intersects the infinite line, but its crossing lies 4.16 spacings beyond the sampled footprint along the plane. The crossing is at station −10.24. Zero is the line's near parametrization station and positive runs toward the far end of the stripe. The segment projecting inside all four P11 outlines lies between −1.18 and −0.49. The orientation convention assigns no direction of physical travel.

For an independent [numerical check of the minimum](evidence/trace-contact/support.csv), join points 35 and 80 of the first sample set. A point 77.25% of the way along that segment is 2.28637 spacings from the stripe at station −5.645. The unit vector from that stripe point toward the segment is (0.037865, −0.307787, −0.950701). Its dot product with the stripe direction is zero. Every measured point lies at least 2.28637 spacings along that vector from the line. Every convex combination must therefore be at least that far away. The segment constructs a point attaining the bound. That point need not represent metal.

I also tested the separate yellow-brown region studied at the [lower corner](REARLINE.md). Its measured edge samples, converted through the shared world frame, give a convex hull that misses by 1.70 spacings in the main fit. All 32 rear fits miss this finite region. The minimum over those placements is only 0.11 spacing. Edge correspondence and the shape between the edges remain assumptions.

## Which direction could reach the strip?

Keeping just the stripe's projected bearing permits many tilts. The plane through the [selected P11 example point](evidence/trace/model.json), the projected stripe direction and the panel normal cuts the strip's envelope. For the main fit all points of that section lie on the negative side along the projected bearing. Their lines from the example point have tilts **+14.21° through +30.58°**. The fitted stripe itself has tilt **−8.57°**, leaving an angular difference of at least 22.78° in this section. The sign describes increasing height toward the front cameras as local x increases. It does not indicate travel.

For a different illustration, start at the midpoint of the two P11 tips and use the opening's long axis as the surface bearing. The corresponding window is +15.74° through +35.51°. [Other conditional windows](evidence/trace-contact/windows.csv) show the effect of changing the rear placement or starting from either end of the shared P11 interval. The calculation intersects the section plane with segments between all sample pairs, which include the hull edges. These angles describe hypothetical lines reaching the entire envelope. No independent feature identifies which point, if any, was struck.

## Camera and stripe sensitivity

| Check | Model result |
|---|---|
| Main rear fit, 90 stripe variants | Gap 2.11–2.44 spacings |
| Omit each of 15 rear landmarks in turn, main stripe | Gap 2.05–2.61 |
| 31 of 32 rear fits, 90 stripe variants apiece | All 2,790 miss, minimum gap 0.43 |
| Nine landmarks and 110% focal length, 90 stripe variants | All 90 intersect the envelope |
| 26 shifts preserving the main rear pair's relative alignment, 90 stripe variants apiece | All 2,340 miss, minimum gap 2.11 |

The [full sensitivity table](evidence/trace-contact/sweep.csv) repeats the [front stripe settings](evidence/trace/sweep.csv) against the saved placements. The 26 shifts were chosen for a different landmark on this panel. They test a specific family of transformations and include a repeat of the main fit. Counts are neither independent observations nor probabilities.

The exception matters. The nine-landmark, 110% focal-length placement also reverses the depth order in the [lower-corner check](evidence/rearline/settings.csv). Its plane crossing at station +1.12 falls within the bright J007 fitting range of +0.34 to +1.26. Its filled envelope spans +0.31 to +1.59 along the line. This placement allows an overlap at the visible stripe itself. It supplies no distinct paired damage point on a deeper surface. The front and rear registration uncertainties should remain explicit.

## Reproduce

Run `python scripts/trace-contact.py` from the project root with the same NumPy, SciPy, Pillow and OpenCV environment as the [front analysis](TRACE.md). The calculation reads frozen photo measurements, camera matrices and regional fits. It verifies the 90 regenerated stripe bearings against their source table, checks line intersections by independent convex half-space tests and writes the linked CSVs. It uses no published reconstruction, diagram lines or causal classifications.
