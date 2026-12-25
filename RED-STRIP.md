# MH17 | Can the red paint distinguish the two points?

**One narrow mark repeats in both photographs, but the two points trade places when we change the tilt of the bent sheet.** We cannot tell when the sheet bent or what made this mark.

[Inspect R03 in 3D](index.html#/story/red-strip) · [Field readings](evidence/red-strip/marks.csv) · [Angle tests](evidence/red-strip/trials.csv)

The [intact nose fit](NOSE-CURVE.md) tests the bend separately, using three paint boundaries and measured distances on the sheet.

The [tilt test](STRIP-TILT.md) moves each proposed plane to the same part of the fold and checks which one predicts the surrounding details.

## What the photographs show

The red paint is on the same strip as the [grey streaks beside the nose ring](RING-STRIP.md). Two photographs by Jeroen Akkermans, [N087](https://www.flickr.com/photos/jeroenakkermans/16658814837/) and [N088](https://www.flickr.com/photos/jeroenakkermans/16678719130/), show the strip from different angles about eight seconds apart. Both originals record 12 November 2014. The torn sheet changes slope across the red paint.

![Blue locates R03 in the field and its estimated position on the mounted nose. Gold marks two nearby details and the paint boundary.](evidence/red-strip/place.jpg)

The blue circle on the right is a prediction. H03 is too distant to read the little mark itself. The gold circles show how to find the same part of the strip in both views.

## Can we find the mark again?

We picked [38 tentative pairs of details](src/red-strip.json) by eye, including possible paint losses, fasteners and changes in paint colour. The pairs help locate the sheet. Counting them as separate impacts would be unjustified.

We left R03 out of the two camera fits, the local surface and the placement on the aircraft. From its centre in N087 and a plane through nine neighbours, we predicted where to look in N088. The prediction missed the selected centre by **1.55 pixels**. The next closest of the other 37 centres was 22.96 pixels away. Gold marks the nine neighbours. Blue marks the starting centre on the left and the prediction on the right.

![The predicted centre falls on the same thin pale patch in N088](evidence/red-strip/pair.png)

We selected R03 after inspecting the pair. This checks the geometry of a proposed match. It was an exploratory test, with both photographs available during selection.

- Leaving each neighbour out of the camera and plane fits in turn gives misses of 1.64 to 2.38 pixels. Using only background matches for the cameras gives 18.40 pixels. The other details on the strip matter.
- R03 lies just beyond the area enclosed by the nine neighbours. An alternative pairing for R01 encloses R03 and gives a 1.35 pixel miss. The [transfer table](evidence/red-strip/transfer.csv) keeps the failed R01 pairing visible.
- Other details can help fit the cameras even when omitted from their own local plane. The transfer errors for those details have a different meaning from the R03 check.

## Which outlines repeat?

The dark-mark rule used on grey paint found a component at both ends of only four pairs. None was elongated in both views. On red paint, dark pixels can follow the rim or the shadow of a pale patch.

We measured how much red each pixel lost relative to its surroundings. We took red minus the mean of green and blue, clipped negative values to zero, smoothed with a one-pixel Gaussian and compared with a 41-pixel local median. We tested five cutoffs from 25% to 45% loss, in steps of five percentage points.

Within 44 pixels of each pick we kept compact regions with 22 to 4,000 pixels, clear of the crop edge. We required a filled area at least 62% of the equivalent ellipse and chose the closest centre within 10 pixels. We mapped the pixel spread and area into the local plane, accounting for the different views.

We chose three checks for a repeatable long mark. The length-to-width ratio must exceed 2.2 in each view, areas must agree within a factor of two and the long axes must agree within 15°. These are screening choices. They give no probability that a mark was made by an impact.

| At 35% loss | R03 | R30 |
|---|---:|---:|
| Length-to-width ratio in N087 | 3.14 | 2.47 |
| Length-to-width ratio in N088 | 3.73 | 2.37 |
| Larger area divided by smaller | 1.06 | 9.06 |
| Angle between axes | 1.1° | 44.1° |

At 35%, 26 pairs yielded regions in both photographs. Only R03 and R30 were long in both. R30 fails the area and angle checks. R26 passes at 25% and 30%, and R13 passes at 45%. **R03 alone passes at all five cutoffs.** Its apparent length is about 6.5 mm in N087 and 7.3 mm in N088 at the fitted scale.

## What each fixed point predicts

Both points came from the roadside panel. The [first point](evidence/small-marks/models.csv) uses the direction fit. The [refitted point](evidence/steep-view/refits.csv) uses all six photographs with the 35° viewing limit. We also kept the earlier parallel direction as a comparison. None was adjusted to R03.

We projected each line onto the local sheet and measured the smaller angle to the mark. Either end of the mark can lead. The viewer draws the individual reading in gold and the prediction in blue. The table compares the predictions with the mean axis of both readings at the 35% cutoff.

| Model | N087 | N088 | Mean axis as found | Mean axis at ring tilt |
|---|---:|---:|---:|---:|
| First point | 25.0° | 23.9° | 24.4° | 8.7° |
| Refitted point | 13.0° | 11.9° | 12.5° | 11.0° |
| Parallel paths | 54.3° | 55.4° | 54.8° | 68.2° |

The last column is a sensitivity test. We rotated the local sheet and the mark together through 30.2° about R03, using the shortest rotation to match the slope of the nearby metal at the ring. We kept the centre fixed. The ring gives a measured neighbouring slope. Whether R03 ever had that slope is unknown. The photographs do not establish the original shape or the order in which the bend and the mark formed.

**How stable is that reversal?** As photographed, the refitted point comes closer at every colour cutoff. Under the hypothetical ring tilt, changing the cutoff from 35% to 25% puts the refitted point slightly ahead again, 9.5° against 10.2°. At 30% the errors are only 0.04° apart. The result at that tilt also changes when either R25 or R26 is left out of the camera, placement and ring fits. The as-found result survives all seven omissions.

Try the five **Loss of red** buttons in the viewer. A lower cutoff includes pixels with a smaller change in colour. Each change redraws the measured line and recalculates the table from the saved readings. The surface and both points stay fixed.

Other choices matter too. The refitted point misses by 12.5° to 14.0° over the five colour cutoffs, by 25.6° using the red channel alone and by 10.5° to 15.4° when omitting one hangar landmark at a time. A wider plane gives 6.0° but misses the second photograph by 6.7 pixels. The earlier side camera gives 18.4°. These variations show the effect of changing assumptions. They give no confidence interval.

A repeatable axis on one piece of paint cannot establish a flight direction, an origin or a cause. The parallel prediction has a larger error in both orientations tested here. That comparison alone cannot show that R03 and the roadside marks share a mechanism.

## A paint boundary used in the earlier placement

The [earlier controls](evidence/left-controls/controls.csv) call one location “red to blue at rim”. The boundary has two ends. Gold shows the earlier readings. Blue shows where the field pair puts the near end, R37, when we leave that detail out of the placement.

![Earlier picks in gold occupy different parts of the red and blue boundary. Blue circles show the predicted near end.](evidence/red-strip/boundary.png)

| View | Earlier x | Predicted x | Start of colour change in pixels |
|---|---:|---:|---:|
| H03 | 161 | 162.8 | 164–165 |
| H12 | 865 | 854.6 | 858–859 |
| X16 | 3461.8 | 3401.9 | 3398–3404 |

For each column we checked for red above and blue below at three contrast levels. The [measured start](evidence/red-strip/boundary.csv) is the first column of the longest continuous run. H12 supplied no red-strip placement controls. Its old reading misses the prediction by 10.4 pixels. The old X16 reading is about 60 pixels from the prediction, beyond the far end of the measured run.

The [oblique camera](LEFT-CONTROLS.md) and [panel comparison](SIDE-CAMERA.md) retain their original inputs. The size of the effect on them remains open under PHOTO-187. A useful next check is to match both ends separately in a third view and repeat the camera comparison.

## Reproduce the measurements

The [script](scripts/red-strip.py) uses NumPy, SciPy and OpenCV. Run from the project root. The first command uses the archived crops and [feature pairs](evidence/red-strip/features.csv). The second rebuilds the offline project page.

```sh
python scripts/red-strip.py
node scripts/hub.mjs
```

To regenerate the crops and feature pairs as well, give the Python script a folder containing N087.jpg, N088.jpg and X16.jpg. It checks the hashes in the [field records](evidence/census/sources.csv) and [hangar records](evidence/cockpit-state/sources.csv). H03 is the Bloomberg side view, H12 is from AD and X16 is the full-size version of H16 by Peter Dejong, AP.

- **Field cameras.** Of 337 candidate SIFT pairs we used [34 geometric matches](evidence/red-strip/background.csv) outside the red crop in N087 to initialise the cameras. We refined their relative orientation with these matches and 35 picked pairs, excluding R03 and the doubtful R01 and R36. We assumed centred cameras with the same 3,500-pixel focal length and no distortion correction. The trials also cover 3,200 to 3,800 pixels.
- **Local planes.** We triangulated the field pairs and fitted separate planes to nine neighbours on the fold, seven by the ring and eight at the narrow end. Each reading omits its own centre from its plane. A plane approximates the surface close to the mark.
- **Placement.** We fitted the H03 camera using the [corrected panel](PANEL-PLACE.md) and other hangar features, excluding both nose-ring controls. We fitted one scale, rotation and translation to six H03 and eight X16 readings. One H03 pixel counted as three X16 pixels. The [median miss when omitting each detail](evidence/red-strip/registration.csv) was 0.66 pixels in H03 and 2.40 in X16. H12 contributes to camera calibration through other features. Its paint reading stayed out.
- **Display.** The [local model](evidence/red-strip/model.json) stores the surface, two photograph mappings and both sets of projected lines. Both close-ups stop at the common area covered by the two cameras. The cockpit view connects nearby matched centres on the two measured sections of red paint, leaving areas without coverage blank. Those edges mark the limits of the model. The cropped source images are [N087](evidence/red-strip/N087.png), [N088](evidence/red-strip/N088.png) and [X16](evidence/red-strip/X16.png).

### Repeat the complete sequence in a separate folder

The [five-step runner](reproduction/ring.py) starts from the saved photographs, control coordinates, field matches, earlier cameras and placement records. It regenerates the red strip, nose curve, paint corner, local tilt and rim comparison without reading those five fitted models. This checks the calculation given the earlier inputs.

```sh
python -m pip install -r reproduction/requirements-geometry.txt
python reproduction/run.py ring --check
```

The result goes to `rerun/ring`. To regenerate the field crops and matches as well, supply the original N087 and N088 files or their album with `--originals`. Add the verified X16 original to `rerun/inputs` with `python reproduction/sources.py X16 --fetch` before that run.
