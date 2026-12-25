# MH17 | Can the front photographs distinguish the two lower marks?

**[Compare the timber-jig photographs](aircraft.html#sightlines)** · [Test all 18 axes](sightlines.html) · [Findings and measurements](JIG-TIPS.md). Three photos distinguish the two lower marks. Two tracings of the same opening change its bearing by 11°. A common physical origin remains unresolved.

[Inspect the original pixels](sightlines.html) · [Aircraft workspace](aircraft.html#sightlines) · [Discrepancies PHOTO-104 through PHOTO-108](INCONSISTENCIES.md)

**The AP photograph gives weak evidence for two separate positions.** In the side photograph H03 the lower opening and P11 are separated by bright material. In the original AP front photograph the two stored readings lie just 4.12 pixels apart in one dark patch. Giving both the same image position fits the three photographs slightly better than the recorded readings. The data cannot tell us whether the patch conceals two openings, whether one is obscured or whether either reading is misplaced.

The July photographs and H03 still support a distinct group of three openings. I kept the recorded labels for audit and would exclude the two contested AP readings as independent anchors for aircraft placement. The [aircraft and candidate axes](ORIGIN.md) remain conditional. None of the following fits identifies a second contact, direction of travel or common physical origin.

## What is visible?

The [stored readings](src/cockpit-state.json) are apparent feature centres. The table uses each source’s pixels before any scaling for the camera model. The separations cannot be compared as physical distances.

| Photograph | Below P10 | P11 | Separation | Grey levels at the two readings |
|---|---|---|---:|---:|
| [H03, side](evidence/aircraft/H03.jpg) | 659, 321 | 678.5, 315 | 20.40 px | 28, 13 |
| [H12, front](evidence/aircraft/H12.jpg) | 1085.67, 362.33 | 1091.67, 361.67 | 6.04 px | 239, 232 |
| [AP, native X16 crop](evidence/cockpit-state/X16-side.png) | 4139, 1742 | 4135, 1741 | 4.12 px | 7, 47 |

I decoded the images as 8-bit grayscale, rounded to the nearest pixel with ties to even, and checked connected areas darker than 50, 60, 70, 80, 90 and 100. Each test uses edge-sharing neighbours alone, then includes diagonal neighbours. In [all 12 settings per photograph](evidence/side-bundle/pixels.csv), H03 gives separate dark areas, the AP image gives a shared one, and both H12 readings are bright. At threshold 50 with diagonals the AP area contains 51 pixels. Colour, lighting, background, compression and viewing angle all affect these results. The twelve tests reuse the same pixels. Darkness cannot establish an open passage.

## Could the labels be interchanged?

I held the three side labels fixed and tried every ordering in each front view, giving 36 assignments. For each I triangulated the three centres separately and calculated the root mean square of the nine radial reprojection errors. The three targets have no influence on the side-camera fit. The middle column below adds a separate test that gives both disputed AP marks their midpoint. They still have separate 3D positions.

| Side camera from | Stored readings | Shared midpoint | Swapped AP labels |
|---|---:|---:|---:|
| 21 controls outside the panel | 4.40 px | 4.36 px | 4.33 px |
| 9 other marks on the panel | 2.24 px | 2.13 px | 2.04 px |

The swap ranks first and the stored labels second for both cameras. The swap ranks first at all nine trial focal lengths with all nearby controls and in eight of the nine single-control omissions. The improvement is small relative to the residuals. These are correlated fits with uncertain camera positions, so this is insufficient evidence to relabel either point. Even after swapping, predicting P11 from the front pair misses the side view by 108 px or 48 px respectively.

[Outside assignments](evidence/side-bundle/external-assignments.csv) · [Nearby assignments](evidence/side-bundle/assignments.csv) · [Midpoint and side predictions](evidence/side-bundle/unresolved.csv)

## Does the camera discrepancy survive?

Both new fits dispense with the mirrored window corners. I kept the original front cameras fixed and used a centred perspective camera with square pixels and zero distortion for H03. The fits assume the mounted pieces remain stationary between pictures and chosen marks refer to the same features. All errors below use 1200-pixel-wide H03 and H12 and the 1800-pixel-wide H16 working image. The AP readings are divided by 2.88.

* The [21 outside controls](LEFT-CONTROLS.md) include the glass, frame, rail, lower pieces and nose. This is the stronger test of whether the sill can be placed from the rest of the assembly. Four manual matches fit poorly. The earlier distances from the frontal readings to the lines allowed by H03 were 57–73 px. They now measure 6–10 px.
* The [nine nearby controls](evidence/side-bundle/reference.json) are the retained landmarks common to all three views after excluding the three targets. I initialized each control from the front pair, estimated the side camera with SQPnP, then jointly refined its pose and all nine free 3D positions by least squares. The reference focal length of 1200 px equals the image width by choice. Across 600–20,000 px the control RMS varies only between 6.48 and 6.59 px. This is insufficient to calibrate the lens.

The first three columns below ask how much error each coordinate must allow for one 3D point to fit all three readings, using the [same positive-depth feasibility test](SIGHTLINES.md). The last two columns ask how far a point triangulated from the two front readings alone lands from the actual side reading. These are radial errors in H03. Each row uses the original assignments.

| Opening | Window symmetry | Outside fit | Nearby fit | Predict side, outside | Predict side, nearby |
|---|---:|---:|---:|---:|---:|
| P10 | 27.33 | 3.13 | 1.52 | 35.79 | 9.61 |
| Below P10 | 27.41 | 4.34 | 1.06 | 29.41 | 4.84 |
| P11 | 27.69 | 4.77 | 2.79 | 128.32 | 60.32 |

The two front cameras look along similar directions. Small changes in the readings can shift the inferred depth substantially and move the predicted side position by many pixels. Across the nine focal lengths the P11 side miss remains 44–65 px. Leaving out one nearby control at a time at 1200 px gives 41–133 px. These are sensitivity ranges, with no statistical confidence level attached.

A separate shape check compares the P10–P11 spacing to the P10–lower spacing. The July reconstruction gives 1.99. The nearby fit gives 0.90, varying from 0.77 to 2.17 with a single control omitted. This prevents interpreting the difference as measured deformation. The [July panel fit to H03](FIELD-POSE.md) places all three withheld marks within 2.24 px. Flattening that panel gives equally close predictions, leaving depth unresolved.

[Outside fit and all predictions](evidence/side-bundle/external.json) · [All three held-out views](evidence/side-bundle/errors.csv) · [Control omissions and ratios](evidence/side-bundle/stability.csv)

## Next discriminating observation

The [archive search](LEFT-BRIDGE.md) found no additional view that reliably joins the side and front cameras. The most useful remaining check is to trace the rims on the same surviving metal in the timber-jig photographs. Use the panel’s own marks as references because the support and surrounding pieces changed. Look for a visible strip of metal between the two lower marks and an independently identifiable edge for each. No report interpretation or annotated direction enters these measurements.

## Reproduce

Run from the project root with NumPy, SciPy, OpenCV, Node and ImageMagick. The [source register](evidence/cockpit-state/sources.csv) identifies the original AP photograph and crop. The [archive audit](LEFT-BRIDGE.md) uses separate offline inputs.

    python3 scripts/field-pose.py
    python3 scripts/left-controls.py
    python3 scripts/sightlines.py
    python3 scripts/side-bundle.py
    node scripts/build.mjs
    node scripts/check-sightlines.mjs
