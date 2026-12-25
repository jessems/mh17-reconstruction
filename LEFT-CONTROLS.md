# Checking the oblique camera against the mounted cockpit

Changing how we place the side camera explains much of the earlier disagreement. **The three selected marks still miss by about 6–10 pixels** in the front photographs. This is a camera consistency test. A photographic sightline gives no direction of travel through the skin.

> **Later check.** The [red-strip comparison](RED-STRIP.md) places the old “red to blue at rim” readings at different points along the paint boundary. This study retains its original controls. The effect on its estimates remains open.

## Held-out test

I used the working copies [H03](evidence/aircraft/H03.jpg), [H12](evidence/aircraft/H12.jpg) and [H16](evidence/aircraft/H16.jpg). I chose 21 tentative matches by eye on the glass, frame above the glass, rail, lower fragments and paint transitions at the nose. All marks from the sill dataset stayed out of the fit. The lower glass ends adjoin the sill and may share local damage. Omitting the entire glass group is one check on that dependence.

For each H03 pick, project the full ray through that pixel into each front photograph. Measure the shortest distance from the recorded front pick to this line, in pixels of that front working image. The [previous result](evidence/sightlines/offsets.csv) uses the uncorrected line distances in rows labelled `none`. Both columns for each photograph use that same measure.

| Mark | H12 previous | H12 new | H16 previous | H16 new |
|---|---:|---:|---:|---:|
| P10 | 57.75 | 6.43 | 71.87 | 5.98 |
| below | 56.99 | 8.91 | 71.99 | 7.95 |
| P11 | 58.43 | 9.72 | 72.51 | 9.95 |

All three fall on the same side of their respective lines in each view. These are nearby marks and the cameras share calibration, so the six numbers are correlated. Even a zero miss would only establish pairwise geometric compatibility. The other [held-out marks](evidence/left-controls/held-out.csv) include failures in both directions. For example, H16 misses `edge` by 39 px and `large` by 36 px on opposite sides.

## Procedure and limits

1. Hold the [existing front cameras](evidence/aircraft/cameras.json) fixed in the mounted nose frame. Take H03 as a centred pinhole camera, square pixels, zero distortion. No aircraft symmetry or assumed panel plane enters this fit. Fixed front cameras, static mounting and shared feature identities are assumptions.
2. For each of six trial H03 focal lengths, initialize the camera from an oblique view and minimize distances to the two front lines with a robust loss. Then jointly refine its six pose parameters and one free 3D point per control against all three image readings, using soft L1 loss at a 3 px scale per component. The lowest control cost was at 3000 px. The 5000 px trial was close. This grid and local optimization cannot establish the actual lens or a unique pose.
3. Read the [panel measurements](evidence/cockpit-state/model.json) independently, dividing X16 by 2.88 for the H16 working resolution. Test every available triplet, including disputed picks. Signs in the CSV follow the cross product of the projected H03 camera centre with the projected ray direction.
4. Across the six focal trials the three target misses range from 6.0 to 17.9 px. Refitting at 3000 px with any single group absent gives 1.0–15.4 px. Dropping glass and frame together gives small target errors but fails to predict those omitted controls by a median 21.9 and 26.0 px. These ranges describe sensitivity, with no confidence level attached.

## Inconsistencies retained

Four of the [manual matches](evidence/left-controls/controls.csv) miss a front line by over 15 px. They are the aft upstand tip, middle and lower yellow rail marks and the bottom bend of the blue spur. The last misses by 57.5 and 70.4 px. The repeated fasteners and the changing outlines of overlapping pieces make mistaken matches plausible. The primary fit keeps all four. Excluding them after the fact changes the target distances by less than 0.4 px. See the [full refits](evidence/left-controls/sensitivity.csv).

The remaining errors exceed the in-fit median control distances of 2.45 and 3.64 px. The [diagnostic projection](evidence/left-controls/diagnostic-camera.json) should stay separate from the aircraft model. A worthwhile next check is an independent identification of the failed controls from a third angle, especially the blue bend.

Run `python scripts/left-controls.py` with NumPy, SciPy and OpenCV to regenerate the tables and projection.
