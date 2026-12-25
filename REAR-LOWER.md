# MH17 | Is the pale edge below P10 on a second surface?

**The edge may sit just behind the reference plane. The photos do not establish a second contact.** In 32 of 33 rear camera fits the measured strip lies outside the region where the three front views could see the same point through this opening. An unmeasured surface, folded material at the rim or a changing silhouette all remain possible.

## Where to look

In J007 follow the diagonal boundary between the pale patch at left and the dark interior at right. It runs from about (69, 40) down to (50, 66). J012 shows a steeper boundary. In J015 a light band crosses the opening. J008 shows little of the pale area, which could be due to occlusion or lighting. Only the first three images enter the edge fit.

| [J007](evidence/cockpit/J007.png) | [J012](evidence/cockpit/J012.png) | [J015](evidence/cockpit/J015.png) | [J008](evidence/rear-lower/J008.png) |
|---|---|---|---|
| ![Pale edge at left](evidence/rear-lower/J007.png) | ![Steeper pale edge](evidence/rear-lower/J012.png) | ![Light diagonal band](evidence/rear-lower/J015.png) | ![Largely dark interior](evidence/rear-lower/J008.png) |

These are original-pixel crops of Jeroen Akkermans' July 23 photographs. The [crop register](evidence/rear-lower/sources.csv) includes the source file hashes, crop bounds and four additional comparison views. The [front camera register](evidence/aircraft/images.csv) links to the photographs. I used only photographs and earlier image-based camera and point measurements.

## Can a point on that edge have the same depth as the surrounding sheet?

I selected a search segment by eye in each image. For each row I searched four pixels to either side and took the largest drop in grey level from two pixels left to two pixels right. The [recorded coordinates and contrasts](evidence/rear-lower/readings.csv) use the upper left pixel centre of each crop as (0, 0).

For each J007 row I let its reading move within a square, projected the square through the camera, and intersected it with cones through the expanded J012 and J015 boundaries. Each of those two boundaries is enclosed by a convex polygon, so points between sampled edges can be admitted. I required no fixed endpoint pairing or common ordering. Each feasible point might represent a different part of the edge. These checks use the [P11 camera geometry](P11.md). Positive depth runs behind the plane of 13 circular reference marks. One spacing is the median of the three distances between neighbours in the upper row.

| Allowed shift per coordinate | J007 rows admitting a common point | Rows requiring positive depth | Rows admitting the reference plane |
|---|---:|---:|---:|
| 1 px | 20 of 27 | 20 | 0 |
| 2.5 px | 25 of 27 | 25 | 0 |
| 4 px | 27 of 27 | 4 | 23 |
| 6 px | 27 of 27 | 0 | 27 |

The [per-row bounds](evidence/rear-lower/sections.csv) span 0.009 to 0.239 spacings at ±2.5 px. Removing reference mark l1 makes five rows admit zero depth at that allowance. At ±4 px the bounds span −0.039 to +0.273. The [sensitivity tests](evidence/rear-lower/sensitivity.csv) vary the plane, contrast sample spacing and search window. These are overlapping image samples and trial allowances. An earlier lower-opening endpoint required 4.57 px to reconcile all three photos. The selected band need not track the same feature across views.

## Could the visible strip be the common feature?

I also tested the [whole opening](src/cockpit-damage.json), replacing each edge with the convex enclosure of its traced aperture. At ±4 px the three front views can share a point up to 0.495 spacings behind the plane. This [visibility bound](evidence/rear-lower/regions.csv) allows clear sightlines and says nothing about what each camera sees separately.

For each [rear-camera fit](BEHIND.md) I triangulated the strip matches from J058 and J075. To test the enclosed volume, I asked whether any nonnegative weights summing to one could combine those 3D samples into a point inside all selected front cones. I also tested whether an unlimited best-fitting plane through the strip samples could meet the same region. Either test permits locations where there may be no metal.

Both tests miss in 32 fits. Only the fit using nine controls and 10% longer rear focal lengths admits overlap. Its median strip reprojection error is 6.39 native pixels, compared with 1.21 for the main fit. The result holds for every pair and the triple, for the edge and aperture, at ±2.5, ±4 and ±6 px. [All 792 checks](evidence/rear-lower/strip.csv) share the same photographs. A positive test cannot identify a strike. A negative test cannot rule out a feature hidden from one or more cameras.

## Reproduction

Run `python3 scripts/rear-lower.py` from the project root with NumPy, SciPy, OpenCV and Pillow. Add `--archive /path/to/July23.zip` to verify and re-extract the eight native crops. The [script](scripts/rear-lower.py) uses the existing camera fits, checks each stored image hash and verifies that allowing greater pixel errors never shrinks a depth interval.
