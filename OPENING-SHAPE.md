# MH17 | Does the bearing fit explain the shape of P10?

[Follow-up comparing nine shape families](OUTLINE-FIT.md) · [Try the shapes](outline-fit.html)

[Compare three openings](opening-shape.html) · [Native J007](evidence/cockpit/J007.png) · [J012](evidence/cockpit/J012.png) · [J015](evidence/cockpit/J015.png) · [Sources](evidence/p10/sources.csv) · [Discrepancy PHOTO-166](INCONSISTENCIES.md)

**A direction that matches the long axis can still miss the shape.** In J012 the [joint point](JOINT.md) predicts P10's orientation within 0.13°. A circular cylinder along the same line would make an ideal elliptical section only 1.06 times as long as wide. The traced opening in that photograph measures 2.39 times as long as wide after perspective correction. This discrepancy is independent of the diameter chosen.

> **Later result:** a [corrected fit](PANEL-PLACE.md) puts the panel at 0.54 m per July unit, between the two sizes used here. The ratios of length to width do not change.

## What the photographs show

P10 has a broad end and a narrower extension. A raised bright strip crosses part of the visible area. The [depth test](P10.md) and [continuity check](CONTINUITY.md) leave open whether the strip joins the sheet. A [mottled patch](REAR-P10.md) also remains unidentified. The nearby lower opening has a more regular outline and P11 is narrower. The three openings have similar orientations with surviving material between them. See the [original comparison](CAUSE.md). These features are consistent with separate strikes, but the photos alone cannot establish their count or identify a foreign object.

| Visible outline | Greatest span | Minimum width | Span / width | Half-turn overlap |
|---|---:|---:|---:|---:|
| P10 | 41–47 mm | 19–22 mm | 1.90–2.46 | 61–75% |
| Below P10 | 22–27 mm | 9–11 mm | 2.24–2.60 | 85–93% |
| P11 | 27–29 mm | 7–9 mm | 2.96–3.95 | 84–95% |

Each column gives its own range over three views on the baseline plane. Dimensions use the nominal scale of the frontal reconstruction. Retaining the earlier scale increases all lengths by about 25%. The ratios and overlap do not depend on that global scale. These are measurements of traced damage rather than of the striking objects. They include uncertain edges, folded material and possible occlusions. They give no reliable upper or lower bound on the size of an object.

For each hand trace I intersected camera rays with a local plane at the mapped site. I measured the greatest distance between vertices and the smallest distance between two parallel lines enclosing all vertices. To check symmetry I centred each polygon on its area centroid, rotated it 180°, and divided the shared area by the union area on a 1001 × 1001 grid. An ideal ellipse or rectangle would score 100%. The result measures lack of central symmetry and cannot uniquely distinguish different symmetric shapes.

## A deliberately simple geometric test

Assume a straight path, circular swept cross-section, flat sheet of negligible thickness and a clean, complete cut with no subsequent deformation. Let **d** be the unit path vector and **n** the sheet normal. The diameter perpendicular to the tilt stays unchanged. The diameter along the tilt stretches by the reciprocal of the absolute cosine of the angle to the normal. Thus the predicted ratio is 1 / |**d** · **n**|. A normal cut gives 1. The viewer sets the ellipse width equal to the observed width for illustration. Neither the width nor the ratio was used in fitting the point.

I compared the [original 17](PREDICTION.md) sites across three photographs, with the baseline surface normals and three alternative normals estimated from the nearby 3D samples at radii 0.085, 0.13 and 0.18 in July reconstruction units. Within each fit I kept its point fixed as the local sheet normal changed. This isolates the effect of the surface choice. The same photos contributed to the angle fit. This is a geometric consistency check with correlated measurements, not an independent validation experiment.

* For each of the 17 sites, the smallest measured ratio across the 12 readings exceeded the largest predicted ratio for the frontal 31-site point across the four plane choices.
* For 13 sites that inequality still held when I expanded the predicted range to three panel placements and three fits per placement. Those fits used all 31 sites, the original 17 alone or the nine off-panel sites alone. The four exceptions were H1, E01, E05 and E06. Overlapping ranges alone do not establish a match.
* For P10 the expanded predictions ranged from 1.05 to 1.18. The smallest observed ratio was 1.90. The difference also persists for the two immediate neighbours.

These tests challenge the combination of fitted path and clean circular cut. The shape could reflect an irregular or elongated object, an oblique path different from the fitted one, local tearing and bending, or material obscuring part of the opening. No unique object shape, composition, speed or direction of travel follows. A matched second contact on a layer of known spacing could constrain the path separately from the outline. That would make the shape test more informative.

[Per-site comparisons](evidence/opening-shape/summary.csv) · [204 measured contours including plane variations](evidence/opening-shape/measurements.csv) · [612 model predictions](evidence/opening-shape/round-test.csv) · [Centred traces](evidence/opening-shape/outlines.json)

Run `python scripts/opening-shape.py` from the project root with the existing joint and prediction outputs and NumPy, OpenCV and SciPy. The [script](scripts/opening-shape.py) reuses the original trace vertices and the photo crops embedded in joint.html. The [viewer template](src/opening-shape.html) switches among the three source views. No published trajectory or object classification enters the calculation.
