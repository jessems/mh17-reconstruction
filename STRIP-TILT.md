# MH17 | Does the tilt at the paint corner carry over to R03?

**The local fold predicts all nine nearby details more closely than either tilt taken from farther along the strip. Its median miss in the second field photograph is 4.5 pixels.** We still cannot tell how the sheet sat when the mark formed.

[Compare the photographs](index.html#/story/strip-tilt) · [Check each prediction](evidence/strip-tilt/neighbours.csv) · [Read the original corner study](PAINT-CORNER.md)

R03 is a thin pale mark on a fold of red metal beside the nose ring. We first asked whether a bend at the white/red paint boundary could explain how the mark turned. No additional unmounted side view showing both areas clearly emerged from the search. We could still test two parts of the idea separately.

## Can either tilt predict the mounted paint line?

The **middle** estimate extends a plane through seven details in the middle of the strip. The **corner** estimate fits a plane to twelve details near the white paint using a field photograph and a [later indoor close-up](evidence/paint-corner/D302.jpg). We followed the same paint boundary in the field photograph from the metal lip to the torn edge. We projected those two ends into five views of the mounted cockpit using each estimated plane.

![Two projections of the paint line before and after translating them to the same start](evidence/strip-tilt/display.jpg)

*X16 by Peter Dejong, AP. White follows the visible boundary, gold uses the middle of the strip and cyan uses the corner. On the right, both predictions have moved to the observed start without any rotation or change of length.*

| X16 measurement | Visible | Middle | Corner |
|---|---:|---:|---:|
| Line length in pixels | 55.6 | 33.6 | 62.1 |
| Miss at the lip | — | 24.6 | 30.0 |
| Miss at the tear | — | 7.7 | 23.5 |
| Miss at the tear after aligning the lip | — | 27.8 | 7.9 |

**The corner estimate comes closer in length and direction, but both ends land too far left.** Its position is worse at both ends in X16. Aligning at the lip isolates the difference in length and direction. It cannot validate the location. The left panel shows the original predictions.

The same comparison after alignment favours the corner in [H12](evidence/aircraft/H12.jpg), [D609](evidence/aircraft/D609.jpg) and [D616](evidence/aircraft/D616.jpg). In the side view [H03](evidence/aircraft/H03.jpg), the middle estimate comes closer by less than a pixel. The two D images have short, blurred boundaries. H03 and X16 contributed different details to the earlier placement. The cameras share calibration information. These images provide a check on an unused paint line, with limited independence.

- Fitting both ends in H03 and X16 alone gives a line about 90 mm long. Its direction differs by 4.9° from the corner estimate and 16.3° from the middle one. This fit misses the two ends in H12 by 1.1 and 0.6 pixels. The misses in D609 and D616 reach 8.1 pixels.
- Moving each X16 end column by up to four pixels on a three-by-three grid gives errors after alignment of 5.3 to 15.7 pixels for the corner and 20.5 to 35.8 pixels for the middle. Dropping each placement detail in turn gives 7.5 to 9.1 and 23.6 to 30.1 pixels respectively.
- Across the indoor camera choices with a fit error below one pixel, the corner prediction in X16 spans 53.5 to 75.5 pixels. Both ends can shift substantially. We cannot separate a change in the sheet from an error in the camera or placement.

[Readings and predictions](evidence/strip-tilt/lines.csv) · [Mounted camera pairs](evidence/strip-tilt/display.csv) · [All variations](evidence/strip-tilt/mounted.csv) · [PHOTO-189](INCONSISTENCIES.md)

## Can the same tilt predict the neighbours of R03?

The two photographs by Jeroen Akkermans show the fold from different angles in the field. We asked where a mark seen in [N087](evidence/red-strip/N087.png) should appear in [N088](evidence/red-strip/N088.png). The test uses the centres of the marks alone. R03 itself stays out of the fit.

Simply extending the middle plane predicts the centre of R03 within 2.3 pixels. The local fold gives 1.6 pixels. **That close agreement at one point hides a 30° difference in tilt.** The two fitted planes cross about 1.3 mm from the estimated centre of R03 in this model. Their intersection is a geometric construction. We have no measurement of a physical crease along it.

![Nine observed centres and their predictions using two tilts in N088](evidence/strip-tilt/field.jpg)

*N088 by Jeroen Akkermans. Gold locates R03. Each white circle marks an observed centre. Cyan crosses show predictions made with that detail left out.*

To isolate tilt, we moved all three planes through the average 3D position of the same eight neighbours and predicted the ninth. We repeated this for every neighbour. We also removed each test point from the field camera fit and the recovered-photo pose, refitting both. The **local fold** estimate takes its tilt from the eight remaining centres. The two other estimates keep their tilt from their respective regions.

| Median miss in N088 | Middle | Corner | Local fold |
|---|---:|---:|---:|
| Leave out one at a time | 23.7 px | 34.6 px | 4.5 px |
| Leave out three at a time | 29.4 px | 37.0 px | 5.2 px |

For the second test we split the nine centres into three groups in their original order and fitted the fold on six at a time. The local fit came closest on all nine again. The farthest group, R09 through R11, lies about 25 to 37 mm from R03 in the field model. Leaving that group out gives local errors of 4.0, 7.3 and 12.0 pixels. The worst individual miss when omitting one at a time is 16.7 pixels at R11.

These points sample only part of the fold. They do not locate where the metal starts to turn. The field cameras also matter. Using only background features to orient them increases the local miss at R03 from 1.6 to 18.4 pixels. The estimates of tilt and distance depend on the earlier camera and scale fits.

[Centre and tilt checks](evidence/strip-tilt/centre.csv) · [Single omissions](evidence/strip-tilt/neighbours.csv) · [Group omissions](evidence/strip-tilt/triples.csv) · [Camera changes with all nine centres](evidence/strip-tilt/calibration.csv)

## What this changes

We can use a local plane to describe the fold in the field pair. We cannot carry the corner tilt over to the fold or infer the original bearing of R03 from a match at its centre. The [intact reconstruction](NOSE-CURVE.md) retains its 28.1° error for the refitted point. No new rotation has been applied.

The [rim alignment test](RING-SHIFT.md) finds a similar offset at the nearby metal break. Using seven details on the rim and its fittings to align the two mounted photographs predicts the paint ends and four details on the fold within two H12 pixels.

## Reproduce the measurements

The [input record](src/strip-tilt.json) gives the end columns, tracing bands and image crops. We picked the end columns by eye with the predictions available. We located the steepest rise in red minus the average of green and blue in each column, then fitted a straight line through the [samples](evidence/strip-tilt/samples.csv). On N087 we extended the earlier fitted boundary by ten image rows to the break. Endpoints represent the visible limits of the paint. The rim can hide part of the line in oblique views.

The [script](scripts/strip-tilt.py) uses the [field and display cameras](evidence/red-strip/strip-cameras.json), the [previous control picks](src/paint-corner.json) and the same [indoor camera fit](scripts/corner_camera.py) as the upper corner study. The mounted two-view fit counts one H03 pixel as three X16 pixels, as in the previous placement. Other pairs use equal pixel weights. The model tables use millimetres and pixels. The grouping, lines, and end brackets are exploratory choices.

Run from the project root with NumPy, SciPy, OpenCV and Node.js. The two earlier scripts regenerate the inputs if needed.

```sh
python scripts/red-strip.py
python scripts/paint-corner.py
python scripts/strip-tilt.py
node scripts/build.mjs
node scripts/check-hub.mjs
```

[Field photograph credits](evidence/census/sources.csv) · [X16 crop](evidence/red-strip/X16.png) · [Mounted images and credits](evidence/aircraft/images.csv) · [Viewer measurements](evidence/strip-tilt/model.json)

### Repeat the complete sequence in a separate folder

The [five-step runner](reproduction/ring.py) starts from the saved photographs, control coordinates, field matches, earlier cameras and placement records. It regenerates the red strip, nose curve, paint corner, local tilt and rim comparison without reading those five fitted models. This checks the calculation given the earlier inputs.

```sh
python -m pip install -r reproduction/requirements-geometry.txt
python reproduction/run.py ring --check
```

The result goes to `rerun/ring`. To regenerate the field crops and matches as well, supply the original N087 and N088 files or their album with `--originals`. Add the verified X16 original to `rerun/inputs` with `python reproduction/sources.py X16 --fetch` before that run.
