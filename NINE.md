# MH17 | Testing possible paths through nine openings

**[Wider follow-up](CENSUS.md)** · [Inspect 325 records](census.html) · [Compare 17 sites on the aircraft](expanded.html). The results below preserve the original nine-site baseline.

[Interactive 3D test](nine.html) · [Full workspace](aircraft.html#nine) · [Find the openings](rims.html) · [Data by opening](evidence/nine/summary.csv) · [Discrepancies PHOTO-140 to PHOTO-143](INCONSISTENCIES.md)

**No opening has a verified trajectory.** Under a specific geometric test, P10, P11 and R2 consistently permit a line from the opening to the sampled rear strip. The photographs do not establish that the strip was struck. The common-point and parallel models fit all nine almost equally poorly. Neither the direction of travel nor an origin in space follows from this analysis.

## All traces on the aircraft

[Rotate the aircraft with all traces](convergence.html) · [Full workspace](aircraft.html#convergence) · [Coordinates, gaps and sensitivity runs](evidence/nine/convergence.json) · [Calculation](src/line-fit.mjs)

The cockpit view opens with all 27 July outline axes. **Aircraft** gives the full context. **Panel** separates the nine measured locations. The opening buttons toggle groups of three readings. The menu also offers nine means and the three individual photographs. **Show gaps** connects the white cross to the nearest point on each line. Those connectors are construction guides. Dashed portions of the coloured traces are behind the reference shell. **Edge on** helps separate a screen crossing from a 3D intersection.

**The lines do not converge at a single point.** At zero assumed tilt, the closest point lies about 2.6 cm from the V1 centre, practically on the reference shell. The RMS distance to the 27 lines is 10.15 cm. The farthest line misses by 20.22 cm. The marker is the point minimizing the sum of squared 3D distances. It is neither a measured impact nor an estimate of a detonation position.

### What changes when we allow depth?

| Trial | Metres aft of nose | Metres left | Metres up | RMS gap | Largest gap |
|---|---:|---:|---:|---:|---:|
| All 27 at zero tilt | 3.030 | 1.800 | 0.150 | 10.15 cm | 20.22 cm |
| Common tilt −30° | 3.051 | 1.755 | 0.130 | 13.97 cm | 21.39 cm |
| Common tilt +30° | 3.004 | 1.827 | 0.167 | 14.29 cm | 20.22 cm |
| Each tilt optimized | 2.923 | 1.993 | 0.206 | 10.11 cm | 20.06 cm |

The extra digits describe the calculation at the trial scale. Photographs do not supply that level of physical accuracy. **Fit tilts** moves the point about 22.8 cm while reducing the RMS gap by only 0.39 mm. In this construction its lateral separation from the shell is about 25 cm. The discrepancy is tracked in [PHOTO-144](INCONSISTENCIES.md). This view tests what the unknown tilts can change. It does not supply them as evidence.

The [viewer generator](scripts/convergence.mjs) checks that every origin lies on a fuselage triangle. All readings at one opening use its displayed J007 centroid, keeping the common anchor fixed as the direction changes. The [H03 transform](evidence/origin/sill-fit.json) rotates each July vector and its regional sheet normal into aircraft coordinates. The viewer extends both halves of the line. At zero tilt the line follows the measured regional plane translated to that opening. The window guides conflict with H1 and H2 and are omitted in the panel view. The July scale, registration and imposed contact affect all stated distances.

For a point X and a line through p with unit vector v, the shortest displacement is (I − vvᵀ)(X − p). The sum of these displacements vanishes at the least-squares point. When tilt varies independently, each trace can lie anywhere in the plane spanned by its measured vector and local normal. The calculation replaces the line projector with bbᵀ, where b is the unit normal of that plane. For display it draws a line from the anchor through the projection of the fitted point onto the plane. This permits a different tilt for each photograph of the same opening, making it an optimistic lower bound on the residuals. It cannot create physical depth information.

Run `node scripts/convergence.mjs` after the hole and nine-opening studies. The [checks](scripts/check-convergence.mjs) test anchor geometry, perpendicular residuals, the least-squares condition, camera controls and the saved sensitivity cases.

## What we measured

**[Check the coverage on J007](coverage.html)**. Gold circles locate the nine openings used here. Cyan squares mark 13 more areas selected by eye in that photograph, including torn edges and a pair of marks in red paint. These are examples. Their number depends on how neighbouring features are grouped. No total number of perforations or impacts follows from this selection.

The [coverage generator](scripts/coverage.mjs) reads the [registered July original](evidence/repeat/sources.csv) and verifies its SHA-256 digest. It locates the original three using [panel landmarks](src/cockpit-state.json) and the other six using the average of each [outline’s vertices](src/extra-rims.json) plus its crop offset. The new squares are local to J007. They may overlap landmarks from earlier studies and have no assumed trajectory. Run `node scripts/coverage.mjs` with the July 23 archive or the original J007 JPEG as its optional argument.

I used three July views of each opening, including the [original three](TRACE.md) and [six more](EXTRA-RIMS.md). All nine are on the same detached panel. The analysis stays in the July coordinate system. It does not use report interpretations, assigned causes, aircraft window guides, the trial H03 aircraft placement or a presumed source. The earlier S1 and S2 are the opening below P10 and P11. These 27 readings refer to nine openings.

I corrected each image for the fitted lens distortion, intersected each outline ray with its regional plane through surrounding landmarks and calculated the long axis from the area moments of the filled polygon. The original three use their [archived rectified polygons](evidence/trace/model.json). For the other six I used the existing [regional reference planes](evidence/repeat/geometry.json) and [hand traces](src/extra-rims.json). In-plane unit vectors were aligned in sign before averaging. The tests allow either end of an axis to lead.

[Per-photo axes, aspect ratios, centres and normals](evidence/nine/axes.csv) are in the common July sill frame. One unit is the median spacing of the upper reference marks. Zero degrees follows the reference row, increasing toward the bottom of the panel. The angle column below is the mean vector projected into the sill plane. Spread is the largest angle between readings in the opening's own plane. An opening can have a repeatable long axis even if nearby material hides part of it.

## Can the long axis lead to the strip?

Assume a straight line through the opening centre, with its projection along that long axis. Let its tilt vary freely from grazing the sheet to perpendicular. The possible lines lie in the plane spanned by the long axis and the local surface normal. I intersected this plane with the convex hull of 82 rear texture matches projected onto their best-fitting plane. I kept the portion behind the local sheet. This footprint interpolates gaps between measured features. Its boundary is a limit of the data.

| Opening | Mean axis | Spread | Fits out of 32 | Tilt from sheet if the mean line reaches the strip |
|---|---:|---:|---:|---|
| [P10](nine.html#p10) | 44.2° | 10.7° | 32 | 25.6–54.4° |
| [Below P10](nine.html#below) | 40.9° | 5.8° | 7 | 21.2–30.7° |
| [P11](nine.html#p11) | 48.2° | 4.1° | 32 | 16.3–36.7° |
| [H1](nine.html#h1) | 60.4° | 19.3° | 0 | Misses by at least 44.5° of in-plane turn |
| [H2](nine.html#h2) | 35.0° | 1.8° | 0 | Misses by at least 19.6° |
| [V1](nine.html#v1) | 82.5° | 13.1° | 0 | Misses by at least 25.6° |
| [V2](nine.html#v2) | 54.3° | 5.2° | 0 | Misses by at least 4.9° |
| [R1](nine.html#r1) | 58.5° | 19.1° | 0 | 5.8–11.3° for the mean only |
| [R2](nine.html#r2) | 49.4° | 1.5° | 32 | 3.6–7.8° |

**The last two columns answer different questions.** The count requires each of three separate photo readings to reach some part of the footprint in the same rear camera placement. Each reading uses its own centre and may reach a different endpoint at a different tilt. The last column uses the average centre and direction in the main camera placement only. For misses I minimized the change in tangent direction to the finite patch. The ends of the reachable angle interval follow from the clipped segment endpoints, also checking for an intervening perpendicular. These angles are conditional geometric limits. They are neither estimates of the actual incidence angle nor confidence intervals.

The 32 placements share data. With the **alternative 76-match** footprint the three consistent openings still pass all 32. Below P10 rises from 7 to 19. R1 rises from 0 to 1. H1, H2, V1 and V2 still have no passes. At R1 the average direction alone reaches the main strip in 32 of 32 while J015 never does. V2's mean miss is small relative to the spread of its readings. A miss leaves other surfaces and directions open. [Full table for two footprints, 32 placements and four readings](evidence/nine/angles.csv).

## Is there a distinct second mark?

The [previous rear search](REAR-PATH.md) identified a dark spot and nine fastener centres in J058 and J075. I projected the line from each mean opening centre to each of those ten targets into that opening's local plane. The score is the largest acute angular mismatch to the three observed axes. I excluded targets ahead of the local plane from the comparison. The [2,880 target tests](evidence/nine/targets.csv) preserve those cases with a zero in the last column. Mark 0 is the spot and 1–9 are the heads.

* **P10.** The spot scores 13.34°, just ahead of fastener 3 at 14.07°. A fastener does better in 13 of 32 camera placements. A separate construction joins the visible speck inside P10 to that rear spot. Its projected axis is 31.77° and its tilt is 44.08° under the main fit. It differs from the three outlines by 7.85–18.58°. The earlier projection clears one traced edge by 0.057 pixel. The speck and the spot have no established physical connection.
* **P11.** Fastener 4 scores 2.68° against 18.64° for the spot. The [pale stripe](STRIPE.md) also lacks an independently matched second contact.
* **R2.** A repeatable direction still admits an ordinary fastener. Head 5 scores 1.55° against 7.93° for the spot. A fastener scores better in all 32 placements.
* **Remaining six.** At least one fastener wins for each in the main fit. The controls get nine opportunities to match. This comparison illustrates ambiguity and carries no probability of impact.

## What the reverse photos show

I inspected [J058](evidence/behind/J058.png) and pulled the [wider J075 crop](evidence/nine/J075-wide.png) from the original July archive because H1 and H2 projected past the previous left boundary. The added 280 columns include the concrete post. The script verifies the original JPEG hash and checks every pixel shared with the old crop. [Photograph register](evidence/behind/sources.csv). Both pictures are by Jeroen Akkermans.

I marked the right edge of the post in the wider J075 image at eight heights and interpolated horizontally. The predicted H1 and H2 centres fall on the post side in 32 placements each. The closest H1 prediction is about one pixel from that approximate edge. The counts for V1, V2, R1 and R2 are 20, 31, 18 and 31. These are centre projections only. In J058 and J075 the strip itself can also lie along the sightline. For P11 it does so within the sampled footprint in 17 and 30 placements respectively. Camera registration has [known errors](ARC-BACK.md). A hidden position supplies no evidence for or against a second strike. [Predictions and camera-ray checks](evidence/nine/reverse.csv).

## Does one source explain the directions?

For each opening I held its mean centre fixed. I asked how much the worst angular disagreement with the three long axes must be reduced to admit a common point. A second test uses parallel lines. Each candidate is projected into each **local** plane before measuring the angle. These tests do not require reaching the strip.

| Set | Common point | Parallel |
|---|---:|---:|
| All nine, all 27 readings | 19.97° | 20.10° |
| All nine, nine mean axes | 16.29° | 16.52° |
| Original three, nine July outlines | 5.38° | 6.39° |
| Five with spread ≤6° | 6.96° | 9.27° |

Values are feasible upper bounds within 0.015° of the numerical feasibility boundary. The five-opening subgroup comprises Below P10, P11, H2, V2 and R2. The threshold was chosen after seeing the measurements. Omitting V1 alone lowers the full common-point bound to 16.19°. Separate fits using J007, J012 and J015 give 15.98°, 13.58° and 19.35°. Requiring the common point to lie on the camera-facing side of every local plane gives 20.10° for all readings. Some feasible points are extremely distant or nearly normal to the sheet, making their projections highly sensitive to small normal errors. The small difference between models does not resolve a physical origin.

The earlier [three-opening fit](PROGRESS.md#reading-the-fits) keeps per-view centres and includes other readings in some comparisons. This test uses one average centre per opening when combining views, which explains the different thresholds.

For reproducibility, write a direction as v = X − w c with c the opening centre. Use w ≥ 1 for a finite source X/w or w = 0 for a common parallel direction. For each local axis a and normal n, require |(n × a) · v| ≤ tan(δ) s (a · v), trying both signs s for each opening. Positive projected length is enforced by rescaling. The three axes of an opening span less than 20°, so a consistent sign suffices for the tested tolerances up to 60°. I used linear feasibility with branch pruning and bisected the tolerance. [Fit bounds, examples and residuals](evidence/nine/fits.json) include all omissions. The example coordinates certify numerical feasibility only.

## Reproduction

Run from the repository root using Python with NumPy, SciPy, OpenCV and Pillow. The wider crop is supplied. To re-extract it, run `python scripts/nine-photo.py /path/to/july.zip`. Run [nine.py](scripts/nine.py) then [nine-fit.py](scripts/nine-fit.py) with Python, then `node scripts/build.mjs` and `node scripts/check-nine.mjs`. The latter uses @napi-rs/canvas to exercise the viewer and independently check the numerical examples and intersection endpoints. See [PHOTO-140 to PHOTO-143](INCONSISTENCIES.md).
