# MH17 | Does the rim of P11 rise above the nearby sheet?

**[Inspect the P10 edge in five photographs](aircraft.html#arc)** · [Standalone 3D comparison](arc-check.html) · [Five rounds of checks](FIVE.md). Four photos support a common boundary along part of the J007 trace. Individual photos also contain competing edges. The lower opening and P11 remain ambiguous.

[Compare all three openings with the local surface](SKIN-MAP.md) · [Interactive photo and alignment checks](skin-map.html). The original camera fits below are preserved for comparison.

**The surrounding slope accounts for about three quarters of the apparent height difference across the centre of P11.** The remaining difference can change sign with the chosen photo or brightness boundary. The pictures do not establish a direction of metal displacement.

| [J007](evidence/cockpit/J007.png) | [J012](evidence/cockpit/J012.png) | [J015](evidence/cockpit/J015.png) | [J014](evidence/p11/J014.png) |
|---|---|---|---|
| ![First view](evidence/p11/J007.png) | ![Second view](evidence/p11/J012.png) | ![Green background](evidence/p11/J015.png) | ![Narrow side view](evidence/p11/J014.png) |

These are July photographs by Jeroen Akkermans. The first three thumbnails show smaller windows within the measurement crops. [Sources and hashes](evidence/p11/sources.csv).

## Compare two reference surfaces

One unit is the median adjacent spacing of the first four circular reference marks in the [July model](evidence/trace/model.json). Positive height runs toward the front cameras. The upper and lower sides are the long edges as seen in J007. The numbers below use the section halfway between the projected tips.

| Apparent height | Upper | Lower | Lower minus upper |
|---|---:|---:|---:|
| Relative to the plane through 13 surrounding marks | +0.075 | +0.135 | +0.060 |
| Predicted local surface above that plane | +0.063 | +0.108 | +0.045 |
| Remaining offset from local surface | +0.012 | +0.027 | +0.015 |

When the two edges are projected back into all four photographs, the largest distance to the hand-drawn outline is 2.35 native pixels. Setting both heights to the local surface instead gives a largest miss of 2.23 pixels. That comparison fixes the two in-plane coordinates. The apparent extra height therefore does little to resolve the disagreement between photographs. [All projections](evidence/lip-slot/projection.csv).

## What changes the result?

* [Omit a photograph from the edge fit](evidence/lip-slot/sections.csv). Keeping the exterior fit fixed but dropping J007 changes the remaining difference to −0.003. Omitting J012 gives +0.038.
* Use the local dark-to-light transitions instead of the traced silhouettes. The four-view differences range from −0.001 to +0.024 for grey cutoffs 75, 100, 125 and 150. A bright lip, a shadow or the changing [green detail](REAR-SLOT.md) can shift that transition.
* [Change the outside surface](evidence/lip-slot/sensitivity.csv). With the four-view traced edges fixed, 36 plane and quadratic fits give −0.029 to +0.036 for the upper offset and −0.005 to +0.043 for the lower. Their paired differences remain positive, +0.007 to +0.025. The sign change above comes from the edge readings. These checks share observations and give no statistical confidence level.

## Reproduce the measurement

I used the [three outlines](src/cockpit-damage.json) and the [fourth trace](src/trace.json) at seven sections along P11. At each trial height from −0.32 to +0.32 in steps of 0.005 spacing, intersect the corrected camera rays through the outline vertices with a parallel plane, then intersect that polygon with the section. Choose the height minimizing the spread in each edge's transverse position across the cameras. The separate intensity test samples every 0.002 spacing across the section and picks the entering and leaving dark boundaries nearest −0.14 and +0.14 respectively. These are exploratory search settings. A changing silhouette may represent different pieces of the rim in different photographs.

For the [outside texture](evidence/lip-slot/texture.csv), hold a J007 grid fixed and move the other images over trial depths from −0.20 to +0.27. Compare 17 × 17 resampled windows by normalized correlation. Exclude the opening plus a two-pixel margin in every contributing image. Require average correlation over 0.65, individual scores over 0.44 and an advantage over competing depths of more than 0.04 beyond 0.045 spacing. The windows overlap. The main [robust plane](evidence/lip-slot/models.csv) uses 63 upper and 26 lower patches within 0.47 spacing along the slot and 0.30–0.90 across, weighting each side equally before applying a soft L1 loss. The centre lies in a gap between the samples. Local bending inside that gap is unresolved. None of these measurements gives the sheet's original shape or a direction of travel.

Run [scripts/lip-slot.py](scripts/lip-slot.py) from the project root with NumPy, SciPy and OpenCV. The [model](evidence/lip-slot/model.json) includes measured sections and image projections. The script checks source hashes and projection round trips.
