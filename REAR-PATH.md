# MH17 | Can a cockpit opening be paired with a second contact?

**[Compare the edges with the surrounding sheet](aircraft.html#skinmap)** · [Rotate the surface and inspect five photos](skin-map.html) · [Measurements and limits](SKIN-MAP.md). The upper arc of P10 stands out after accounting for local curvature. Aligning J008 by exterior texture reduces two edge discrepancies. Neither measurement establishes a trajectory.

[Inspect the photographs and 3D lines](rear-path.html) · [Aircraft workspace](aircraft.html#rearpath) · [Discrepancies PHOTO-115 through PHOTO-120](INCONSISTENCIES.md)

**No verified second contact emerged.** The strongest apparent match is also a useful check on the method. A line joining two small dark marks intersects the plane of the outer sheet inside all three traced outlines of P10. Three round fastener centres and 23 of 82 rear texture points pass the same test. Several give a much clearer crossing. A line can pass through an opening by coincidence.

The results below use Jeroen Akkermans’ July photographs, prior photo-based camera solutions and our measurements of the timber-jig photos. No published interpretation or annotated flight direction enters the calculation. The reference plane and unit come from the [July reconstruction](TRACE.md). One spacing is the median of three adjacent distances between four circular reference marks. Positive depth faces the July front cameras. All results describe the photographed assembly, whose shape and alignment before separation are unknown.

## What can the front cameras actually see?

| Opening | New measurement | Remaining ambiguity |
|---|---|---|
| [Wide P10](REAR-P10.md) | A speck on a pale patch fits two photos with misses of 0.63 and 0.92 native pixels. Its estimated depth is 0.33 spacing behind the plane. | Three candidate matches are possible within 3 px. The speck could be texture on the same patch. The predicted position falls 6.87 px outside the J015 rim. |
| [Below P10](REAR-LOWER.md) | At ±2.5 px, 25 of 27 sampled rows of a pale edge have a common three-view position. All 25 require some depth. | At ±4 px, 23 of 27 rows allow zero depth. The shared viewing region misses the measured rear strip in 32 of 33 camera fits. |
| [Narrow P11](REAR-SLOT.md) | The green test selects 271 interior pixels in J015 and none in the entire J014 trace. | Half a spacing behind the sheet, none of the 271 projects inside the J014 trace. A 2.5 px allowance there admits eight. Occlusion can explain the absent colour. |

The camera rays in these checks are lines of sight. A point hidden from a camera could still be reached from a different direction.

## One apparent match and its controls

I inspected [J058](evidence/behind/J058.png) and [J075](evidence/behind/J075.png) at native resolution around the projected paths. I selected a small dark spot next to a round head, at (684, 819) and (477, 577) in these crops. The spot was selected after seeing the projected region. This is an exploratory comparison. Its appearance does not identify a hole.

* **Is it the same spot?** The main rear cameras triangulate the two readings with misses of 0.046 and 0.031 px. These small residuals measure consistency, not reading precision. The 82-match strip transformation predicts the second reading within 0.60 px. Excluding matches within 50 px of either reading leaves 71 matches and a 1.03 px miss. The spot appears to move with the strip. [Transfer tests](evidence/rear-path/transfer.csv) · [Stereo points](evidence/rear-path/marks.csv).
* **Does the line cross P10?** Let F be the speck seen through the opening and Q the rear point. Continue the line to depth zero at F − Fz (Q − F) / (Qz − Fz). Project that crossing into each original camera, including its lens distortion. The crossing is 16.67, 14.87 and **0.057 px inside** the J007, J012 and J015 outlines. This is a different point from the speck, which is outside the J015 outline in projection. [Original P10 tracings](src/cockpit-damage.json).
* **How stable is it?** The proposed pair passes in 20 of 32 rear camera placements. Moving each of the four rear pixel coordinates independently by −1, 0 or +1 gives 52 passes in 81 trials. Moving the trial intersection plane just 0.005 spacing behind the reference plane changes the last margin from +0.057 to −0.049 px. Both are smaller than the uncertainty in hand tracing. The two other front matches at the chosen blur fail the three-outline test in the main fit. [Pixel shifts](evidence/rear-path/pixel-shift.csv) · [Plane shifts](evidence/rear-path/plane-shift.csv) · [Alternative front matches](evidence/rear-path/alternatives.csv).
* **How specific is the crossing?** Keep F fixed. Repeat with all nine round heads and with the original strip texture pairs. Heads 3, 4 and 5 pass. Head 4 has a minimum margin of 19.28 px. The two sets of texture pairs give 23 of 82 and 17 of 76 passes. They overlap, cluster on visible features and share camera fits. These counts are comparisons, not false-positive probabilities. [All crossings](evidence/rear-path/pair-test.csv). The table starts the texture indices at zero. The viewer starts them at one.

In **Test a pair**, the white contours are hand readings. The amber cross is the calculated intersection. The white ring in each rear photo is the selected endpoint. The model connects the two candidate points to the sheet without assigning travel direction. It does not reconstruct the material inside the apparent passage.

## A separate check using all 18 axis readings

The previous test permits the intersection to fall anywhere inside the opening. Here I require a line through the July tip midpoint of one opening and a selected point on the rear strip. I extend it to the front side of the reference plane and allow any positive height. I ask whether its projected points can also satisfy the [18 measured axes](JIG-TIPS.md) within a common angular allowance. Those axes are repeated shape readings of just three openings. The test assumes straight paths and a shared origin for comparison.

| Rear point and opening tested separately | Minimum allowance in main camera fit |
|---|---:|
| Dark spot through P10 | 12.90° |
| Dark spot through lower opening | 17.17° |
| Dark spot through P11 | 18.62° |
| Round head 1 through lower opening | 6.27° |
| Round head 4 through P11 | 6.39° |

The unconstrained 18-axis fit requires 5.935°. At an illustrative 6.5°, none of the 32 rear fits admits the dark spot through any midpoint. At least one round head works in 22 fits. At 8° the counts are 3 and 30. These tests allow a different common point for each candidate. They do not show that two heads fit simultaneously. The allowance is a sensitivity setting chosen after inspecting the data. [All 960 comparisons](evidence/rear-path/controls.csv). A blank minimum means it was outside the 20° search or the minimum was not evaluated for that camera variant.

## Could the three paths reach the measured strip at all?

In **Three openings** the projected point is fixed at the earlier minimum-turn solution for 18 axes, +11.65 spacings along the reference direction and −0.14 across. I vary only height above the sheet. Each of the three straight lines goes from that trial point through its own tip midpoint in the reference plane. The photo crosses show the intersections with the fitted rear plane, including where that plane extends beyond the measurements. The bars indicate when each intersection lies inside the footprint of the samples.

| Rear coverage estimate | Shared heights in main fit | Camera fits with overlap |
|---|---:|---:|
| 82 contrast-enhanced matches, fitted plane | 6.05–7.10 | 25 of 32 |
| 76 original-contrast matches, fitted plane | None | 8 of 32 |
| 82 matches, filled 3D enclosure | 6.09–7.16 | 25 of 32 |
| 76 matches, filled 3D enclosure | None | 9 of 32 |

In four placements some measured points cross the front reference plane. Restricting the calculation to the 28 fits with all samples behind that plane gives 23 and 6 overlaps for the two flat footprints. The 76-point filled enclosure misses a common interval by just 0.0019 spacing. Changing from planar midpoints to their July 3D depths admits a small interval even there. [Camera trials](evidence/rear-path/bounds.csv) · [Centre and projected-point sensitivity](evidence/rear-path/centres.csv) · [Predicted locations](evidence/rear-path/routes.csv).

**These intervals measure coverage.** They fill empty space between sampled points. The edges of this coverage depend on texture, framing and matching choices. Neither endpoint is a measured physical boundary or a source estimate. The prior aircraft placement and proposed axes are unchanged.

## Reproduction and checks

For each [rear camera pair](evidence/rearline/model.json), undistort the two pixel readings, triangulate and convert to the [front reference frame](evidence/trace/model.json). The main texture coordinates reproduce the earlier [strip sample table](evidence/trace-contact/samples.csv). For the flat test, project the samples to a least-squares plane and enclose them with a convex polygon. For the filled test use their 3D convex hull. For opening C and trial source S, any point beyond the opening is R = C + (C − S)/k for k positive. Substituting this in each facet inequality and multiplying by k leaves a linear constraint on k and the height of S. Intersect the three height intervals. The separate mark test intersects the allowed bearing intervals along a line with fixed rear endpoint, splitting where the projected line passes each axis centre's longitudinal coordinate.

Run from the project root with Python, NumPy, SciPy, OpenCV, Pillow, ImageMagick and Node. The new viewer uses compressed crops. Calculations use the saved native measurements and source images.

    python3 scripts/rear-p10.py
    python3 scripts/rear-lower.py
    python3 scripts/rear-slot.py
    python3 scripts/rear-path.py
    node scripts/build.mjs
    node scripts/check-rear-path.mjs

[Source register](evidence/behind/sources.csv) · [Solver](scripts/rear-path.py) · [3D data](evidence/rear-path/model.json) · [Viewer checks](scripts/check-rear-path.mjs)
