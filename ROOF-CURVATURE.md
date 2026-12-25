# MH17 | Does the roof get in the way?

**All seven lines from the first point cut through the fitted roof near the gouges. From the refitted point only two do, by 1.3 and 4.1 mm. The photographs cannot settle gaps that small.**

[Choose a point and gouge in 3D](index.html#/story/roof-curvature) · [Locate the patch](GREY-SKIN.md) · [Read all the distances](evidence/roof-curvature/paths.csv)

The [first point](NEAR-POINT.md) and [refitted point](STEEP-VIEW.md) came from small marks on the roadside panel. Both predict the slopes of the seven roof gouges to about 8° on average. A line can have the right slope and still come from behind the metal. To test that, we kept both points fixed and estimated the roof shape from photographs of 9M-MRD taken before the crash. We used no published detonation positions.

## Where the lines cross the skin

We followed each straight line from the gouge towards the proposed point. Below zero the line runs inside the fitted surface. The table gives the deepest vertical dip, then the distance along the line from the gouge to that dip. A dash means the line stayed above the surface after leaving the mark.

| Gouge | First point | Distance from mark | Refit | Distance from mark |
|---|---:|---:|---:|---:|
| A | 5.4 mm | 13.5 cm | — | — |
| B | 5.9 mm | 14.0 cm | — | — |
| C | 3.6 mm | 11.1 cm | — | — |
| H | 9.0 mm | 17.6 cm | — | — |
| I | 22.5 mm | 27.3 cm | 1.3 mm | 6.7 cm |
| J | 12.9 mm | 20.7 cm | — | — |
| K | 31.2 mm | 32.0 cm | 4.1 mm | 12.0 cm |

**The obstruction is near the gouges.** By the time the lines cross the aircraft centreline they are all above the roof, by 8–29 mm for the first point and 89–98 mm for the refit. A check at the centreline alone would miss every crossing.

![The remaining lines to K above the windscreen in two intact views](evidence/roof-curvature/forward.png)

*K gives the smallest gap in both photographs. Gold traces the forward part of the line to the first point, blue to the refit. White follows the outline. N13 by Masakatsu Ukon and Z97 by Aero Icarus.*

At 1.80 m aft of the nose, the lines are at least 187 mm above the fitted cap. For the rest of each line we switched to a different check. We projected the segment over the windscreen and nose onto the left and right views. Every segment lies above the traced silhouette by at least 5.4 pixels in N13 and 19.7 in Z97. With correct cameras, just one such view would exclude the aircraft from that part of the line. The smaller margin is comparable with the camera and outline errors.

We also tested the full length of each line against the 7,473 triangles in the [other 12 displayed pieces](evidence/roof-curvature/other-parts.csv), including the roadside panel in its measured pose. None intersects another piece. The assembly has gaps, so that test alone cannot establish a clear path.

This tests a smooth, continuous, intact skin and straight lines. It cannot establish the shape at the instant of damage, the order of any breaks, a direction of travel or a common cause. A dip measures a geometric conflict with that model. It says nothing about penetration depth.

## What the side views measure

![Four intact roof outlines in gold with the prediction from the other three views in blue](evidence/roof-curvature/outlines.png)

*Gold dots follow the measured edge. Blue shows the roof predicted with this outline omitted. The labels give mean absolute vertical misses in original pixels. N13 by Masakatsu Ukon. Z98, Z03 and Z97 by Aero Icarus.*

We kept the [whole-aircraft cameras](WHOLE.md) and measured 217 positions at three-pixel intervals. We used the strongest upward change in brightness from the background to the aircraft in a narrow band around the roof. Neighbouring pixels share blur and every reading in one photo shares the same camera error. These are four outlines. The 217 columns are not independent checks.

| Omitted outline | Curved roof | Straight fore to aft |
|---|---:|---:|
| [N13](evidence/roof-curvature/N13-nose.png) | 4.6 px | 4.5 px |
| [Z98](evidence/roof-curvature/Z98-nose.png) | 3.2 px | 4.0 px |
| [Z03](evidence/airframe/Z03-nose.png) | 7.0 px | 7.3 px |
| [Z97](evidence/airframe/Z97-nose.png) | 2.2 px | 3.7 px |

The curved model has a small advantage, 4.3 versus 4.9 pixels averaged over the four views. In N13 the straight control does just as well. The errors mostly have a common sign within each photograph. These fits reuse earlier camera and window placements. We withheld only the outline of each photograph. [Individual readings](evidence/roof-curvature/outlines.csv) · [Checks](evidence/roof-curvature/withheld.csv)

Near the gouges the outlines mostly see the crown. In the main fit none of the sightlines touches the roof more than 31 cm off centre. Even the innermost gouge is 32 cm off centre. So the side photographs alone give little leverage on the curvature across the roof. With no other constraints, the fitted surface misses the top window corners by 38 cm on average.

We used the six [upper window corners](evidence/airframe/cockpit.json) as approximate height references. The average difference there falls to **60 mm**. Those corners came from the mounted cockpit, placed partly with Z03 and Z97. The gaps include the distance from the edge of a window to the outer skin as well as errors in the model. They do not give a calibrated uncertainty for a gouge.

## A separate view across the roof

![An arc in the roof and five sets of window corners seen from above in Hong Kong](evidence/roof-curvature/front.png)

*HKG, Aero Icarus, 5 August 2012. Gold marks the readings. Blue shows the unshifted prediction assuming a seam at a constant distance aft of the nose. The crop is enlarged and contrast adjusted. [Unmarked crop](evidence/roof-curvature/HKG-nose.png)*

We oriented this fifth camera on 20 window corners, mirroring the right windows for the left side. We left the faint seam above them out of the fit. The root mean square corner miss was 6.3 pixels. Focal length is poorly constrained.

Across 135 pixels the ends of the arc sit **21.9 pixels** lower than its middle, measured with a quadratic that allows for tilt. A flat transverse section at a constant distance aft predicts zero. The fit to the four outlines alone predicts 6.3 pixels. The main fit predicts 23.6 pixels, though the line sits 5.4 pixels too high on average.

The seam itself may bend rearwards towards the sides. The [two endpoints](evidence/roof-curvature/mounted-seam.csv) of the N007 seam transferred via N012 and D590 to the [mounted roof](GREY-SKIN.md) suggest such a bend. Extending that bend symmetrically across the roof reduces the predicted drop to **17.6 pixels**. Leaving one window out at a time gives 23.2–24.1 pixels for the straight seam and 17.3–18.2 for the bent one. The choice of seam matters more than which window we leave out. We cannot confirm that the faint arc is exactly the same seam or that its shape survived recovery.

[Camera trials](evidence/roof-curvature/front-camera.csv) · [Seam predictions and errors](evidence/roof-curvature/seam.csv)

## How stable is the answer?

| Change | Lines below the roof from the first point | From the refit |
|---|---:|---:|
| Main fit | 7 | 2 |
| Omit each outline | 7 | 2–3 |
| Keep only the 1.3 m stretch around the gouges | 7 | 2 |
| Change how sharply the sides turn down | 7 | 1–3 |
| Use only the three forward window corners | 7 | 7 |
| Change the cockpit placement 13 ways | 7 | 2–7 |
| Allow each image to shift vertically | 4 | 0 |

The last trial removes the mean height error separately in each image. This lets the window corners set the height. It takes shifts of up to 12 pixels, and the roof drops about 14 cm at the crown. That is a large change. It shows how much the first result relies on the camera alignment. Dropping all the window constraints can also make both points appear clear, but then the model badly misses the windows and the arc.

Changing the panel photographs can move the refitted point even more. Leave out J009 and none of the seven lines dips below the main roof. Leave out J015 and all seven do. The mean errors in the projected gouge angles are still just 7.6° and 8.1°. **The angles alone cannot decide which side of the metal the point lies on.**

[Roof parameters](evidence/roof-curvature/shapes.csv) · [All roof trials](evidence/roof-curvature/results.csv) · [Cockpit placements](evidence/roof-curvature/placement.csv) · [Panel refits](evidence/roof-curvature/panel.csv)

## Reproduce the test

Coordinates are metres aft, right and up. Write X = x − 2.5. The smooth model uses z = a + bX + cX² − dy²(1 + ey²). The main fit gives a = 1.663, b = 0.517, c = −0.105, d = 0.458 and e = 0. We tried e = −0.065 and +0.25 as shape checks. The fore-to-aft control sets c = 0.

For each image column we find the camera ray tangent to the cap. The solver uses a first-order vertical pixel correction and a soft L1 loss with a two-pixel scale. The reported errors use the converged image positions. A metre of window height error is weighted as 125 pixels. Halving or doubling this weight leaves the main counts unchanged. For the fifth camera we tried six focal lengths and kept the smallest corner error. The bent seam uses x = 2.441 + 0.146y² from the two transferred positions.

We keep each [gouge’s](evidence/grey-skin/model.json) aft and right coordinates, shift it 11–17 mm down to the main fit and rotate its axis by the shortest turn between normals. The exact minimum of the vertical gap along the line comes from its stationary points and endpoints. The script also checks 501 samples per segment. For the forward part we compare every projected outline vertex and both ends of the segment. The 3D grid shows the fitted region. Gold dashes are an overlay and remain visible through the model.

Use Python with NumPy, SciPy and OpenCV from the project root. The [readings](src/roof-curvature.json), [camera matrices](evidence/airframe/fits.json) and original-resolution crops are included.

```sh
OPENBLAS_NUM_THREADS=1 python scripts/roof-curvature.py
node scripts/hub.mjs
node scripts/check-hub.mjs
```

[Calculation](scripts/roof-curvature.py) · [Side photograph sources and credits](WHOLE.md) · [HKG original by Aero Icarus](https://commons.wikimedia.org/wiki/File:Malaysia_Airlines_Boeing_777-200ER%3B_9M-MRD@HKG%3B05.08.2012_671fd_%288008537448%29.jpg). The five photographs and their cropped, enlarged or marked versions here carry [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/).
