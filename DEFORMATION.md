# MH17 | What changes when the sheet can bend?

[Compare the photographs and 3D fits](deform.html) · [Workspace](aircraft.html#deform) · [Earlier profile test](PROFILE-ORIGIN.md) · [Discrepancies PHOTO-171 to PHOTO-173](INCONSISTENCIES.md)

**A short part of P10's upper boundary stands about 4 mm above the nearby sheet at the frontal scale.** Pairs of photos predict the same boundary in a third view much more closely when it can rise above the plane. This gives us a reason to distrust the flat outline as an imprint of the object. The images do not establish whether this boundary is attached to the sheet, when it moved or what moved it.

> **Later result:** a [corrected fit](PANEL-PLACE.md) puts the panel at 0.54 m per July unit, between the two sizes used here. P10's raised edge is about 4.5 mm at that size.

A [fresh check using 13 round centres](RIM-CHECK.md) starts again from the photographs. It agrees about the direction of the offset. It cannot independently establish a height in millimetres.

## A height test that can fail

Use the [July photographs](evidence/p10/sources.csv) by Jeroen Akkermans. In the viewer, select a starting image and a test image. The remaining image determines the height with the starting image. The dashed line predicts the rim on the profile study's original plane. The solid line allows one height for the selected arc. Toggle both off to inspect the pixels.

| Start | Fit with | Predict | Height over local sheet | Flat error | Raised error |
|---|---|---|---:|---:|---:|
| J012 | J015 | [J007](evidence/p10/J007.png) | 4.04 mm | 4.41 px | 0.26 px |
| J015 | J012 | [J007](evidence/p10/J007.png) | 4.13 mm | 13.74 px | 0.55 px |
| J007 | J015 | [J012](evidence/p10/J012.png) | 4.24 mm | 2.70 px | 0.29 px |
| J015 | J007 | [J012](evidence/p10/J012.png) | 4.26 mm | 11.16 px | 0.56 px |
| J007 | J012 | [J015](evidence/p10/J015.png) | 4.08 mm | 7.70 px | 0.74 px |
| J012 | J007 | [J015](evidence/p10/J015.png) | 3.98 mm | 10.46 px | 1.09 px |

For each starting view I sampled nine positions at 60–80% of the distance along its [manual upper trace](src/cockpit-damage.json), retaining the [earlier segment choice](LIP-TOP.md). I intersected the camera rays with parallel planes and selected the height minimizing mean distance to the second photo's upper trace. I then projected those nine points into the omitted view. Each error is the median distance in native pixels to the nearest point on the omitted polyline. The [pair tests](evidence/deform/pair-test.csv) also include a plane fixed at the [local sheet estimate](SKIN-MAP.md). Its errors span 3.98 to 18.42 px. Height is measured along the common reference normal. At the earlier scale the same 3D result is about 5 mm.

I checked the [brightness difference](evidence/deform/contrast.csv) on opposite sides of each predicted line in the original crop. The probe stayed centred on the prediction. I used three blur widths and three sampling distances, in pixels. The raised prediction had the larger median signed contrast in all 54 combinations against both flat alternatives. The six ordered comparisons reuse three photos, shared cameras and a segment identified after looking at the views. The contrasts are correlated. Subpixel agreement with a hand trace does not imply subpixel physical accuracy.

### Why a raised edge changes the measured opening

The camera sees the rim along a slanted ray. Intersecting that ray with the sheet plane places a raised feature in a different lateral position for each camera. On nine fixed transverse sections the median spread of the three traced positions was 3.79 nominal mm. Subtracting the predicted displacement of the previously reconstructed raised arc reduces that spread to 0.70 mm. This calculation reuses the arc geometry. It is a diagnostic of the effect's size. See [the apparent displacements](evidence/deform/parallax.csv) and a [separate two-view depth test per station](evidence/deform/edge-transfer.csv).

Only this short section has that height check. I did not apply it to the entire perimeter or assume the other 16 marks have the same geometry. The [earlier oblique camera discrepancy](FIVE.md) and [unresolved attachment](CONTINUITY.md) still matter.

## Can a simple change of outline rescue a common origin?

This second experiment is separate from the rim measurement. It uses the [same hardware proxies and shape controls](PROFILE-ORIGIN.md), with a single extra rule shared by all sites. These are geometrical changes to a visible outline. We have no measured material properties, original thickness distribution, impact conditions or sequence of folds that would justify a fracture simulation.

For each family and pair of training photographs I refitted the point or parallel direction, profile choices, orientations and the shared rule. The score is the overlap area divided by the union area in the third photograph. The table averages 51 omitted-view scores. The viewer lets you switch between the clean and selected predictions on each individual omitted photograph, including the corresponding 3D fit.

| Template set | Clean | Extension or narrowing allowed | Uniform visible-size test |
|---|---:|---:|---:|
| 9N314M | 71.1% | 70.6% | 71.1% |
| 9N314 | 71.9% | 72.0% | 71.9% |
| Three plain boxes | 71.7% | 71.5% | 71.7% |
| Three small disks | 64.8% | 64.9% | 64.8% |
| 20 mm circle | 46.0% | 49.4% | 57.3% |
| 23 mm circle | 41.0% | 43.5% | 56.7% |
| 25 mm circle | 37.7% | 39.5% | 56.9% |
| 27 mm circle | 34.5% | 35.6% | 57.3% |
| 30 mm circle | 30.1% | 30.5% | 57.0% |

The 9N314M set and box control remain close. In the [repeat search](evidence/deform/repeat/summary.csv), their respective scores with distortion allowed are 70.5% and 72.5%. The choice between these families cannot establish a particular object. Mixed sets can choose a different element at each site. Comparing them with one uniform calibre gives the mixed sets more freedom.

With the frontal 9N314M set, allowing distortion yields 70.6% for a finite point and 70.3% for parallel paths. The selected finite point lies 1.81, 50.34 and 3.37 nominal metres from the group centre when J007, J012 and J015 are omitted in turn. A shared distance remains unresolved. The earlier scale changes the score for this set to 68.1% and the three boxes to 68.1%.

### What the rules mean

Let θ be the acute angle from the fitted path to the local sheet normal. Define a length factor of 1 + k sin²θ. The extra effect vanishes at normal incidence, where the projected direction has no preferred orientation. The common coefficient k takes the trial values 0, 0.25, 0.5 or 1. The grid is exploratory.

* **Extension** multiplies the dimension along the projected path by that factor. It leaves the transverse dimension unchanged.
* **Constant area** uses the same extension and divides the transverse dimension by the factor. This keeps the projected opening area constant. No conservation law requires the area of a real opening to stay fixed.
* **Extension or narrowing** selects the better training fit from those families, including the original cut.
* **Reduced visible size** is a separate sensitivity control. It scales both dimensions to 100%, 85%, 70%, 55% or 40%. At frontal scale the 20 mm trial selects 55% in each omission, effectively an 11 mm section. This is indistinguishable from fitting a smaller diameter. No image measurement shows that much closure around all the holes.

Scores use exact polygon clipping after approximate search, with near-duplicate vertices removed at a numerical tolerance of 10⁻⁹ mm. The fitting code centres outlines using their area centroids. As in the previous study, calibration and site estimates are fixed, and the omitted views are of the same selected features. Holding out one view checks transfer between photographs. It does not test performance on newly discovered damage.

## A bound that does not depend on the origin

A clean plane cut by a circular cylinder contains a disk of its diameter. Adding a tear without obscuring any of that cut cannot reduce its minimum width. Put the entire trace in the narrowest strip that contains it. The largest possible area of a disk within that strip occurs when the strip runs through its centre. Even if the rest of the trace fills that strip, part of a wider disk must be missing from view.

For each site I used the **widest** minimum-width measurement across three views and four surface choices, making the bound conservative within those trials. For width w and diameter D, set r = min(1, w/D). Integrating the circular strip gives a missing fraction of at least 1 − 2(arcsin r + r√(1 − r²))/π. The [bounds](evidence/deform/strip-bounds.csv) do not depend on alignment of the measured and predicted centres.

For 20 mm the median lower bound is 22.5% of the disk area at frontal scale or 8.3% at the earlier scale. For 30 mm the corresponding values are 45.8% and 33.5%. This is conditional on the assumed intact disk. The photographs cannot tell us that material actually closed over it. A smaller object, hidden edges, incomplete penetration, deformation or a different cause can invalidate that premise.

## Reproduction

[Summary](evidence/deform/summary.csv) · [Rule selections](evidence/deform/selected.csv) · [All candidate fits](evidence/deform/fits.csv) · [Site details](evidence/deform/sites.csv) · [Second search](evidence/deform/repeat/selected.csv)

Run from the project root with the [profile study dependencies](PROFILE-ORIGIN.md). The full page includes a comparison of withheld outlines and the 3D model. The compact page contains the rim check.

```sh
python scripts/deform-arc.py
python scripts/deform.py
python scripts/deform.py --repeat
python scripts/check-deform.py
python scripts/deform-view.py
node scripts/check-deform.mjs
node scripts/check-deform.mjs --full
node scripts/build.mjs
```

The independent check projects each template along its selected path in 3D, applies the deformation in the local plane and recomputes the polygon scores and rule selections. It agreed within 0.000001 for 197,472 comparisons across the two searches. During verification I corrected near-coincident vertices in edge-on prism projections and rebuilt the earlier profile comparison as well. In the primary deformation run this changed mean scores by at most 0.05 percentage points.
