# MH17 | Does the edge of P10 stand out from the sheet?

**The short edge shifts against nearby marks. How clearly we see that depends on where we place their centres.** Three close photographs agree better if that edge lies closer to the cameras. Two more views favour the same change, with visible errors. A different photographer's view gives a mixed result.

[Try the comparison](index.html#/story/rim-check) · [Readings](reproduction/rim/marks.csv) · [Crops and settings](reproduction/rim/design.json) · [All measurements](evidence/rim-check/two-images.csv)

The results below use the earlier marks. [A second way to read the centres](CENTRES.md) preserved all six improvements in the three-view test. It reduced the two-photo comparison from six out of six to one out of six. Even taking crop middles without reading their marks produced four of six improvements in the three-view comparison. [Try another reading](read-centres.html).

## Why this matters

An opening can look longer or shorter as the observer moves if one edge stands above the metal. A trace of the dark area can then include a shadow in one photograph and miss part of the gap in another. Before using a silhouette to infer what happened, we need to know whether it behaves like a drawing on the surrounding surface.

This test starts with three July photographs by Jeroen Akkermans and 13 nearby round marks. It uses no aircraft model, source point, damage classification or previous camera solution. The coordinates of the round marks come from [earlier readings](CAUSE.md). The stretch tested was chosen after inspecting those photographs in [an earlier study](LIP-TOP.md). We measure that stretch again from pixel values. These are new calculations on familiar material.

## A check with two photographs and a pencil

Open [J012](evidence/cockpit/J012.png) and [J015](evidence/cockpit/J015.png) at their native sizes. Coordinates start at the top left pixel centre and increase rightwards and downwards. Pick the fifth of nine points in J012. The brightness rule below puts it at (367.00, 282.41). Three nearby marks form a triangle around it.

| Mark | J012 x, y | Fraction of the triangle | J015 x, y |
|---|---|---:|---|
| s2 | 434, 219 | 0.033095 | 415, 246 |
| l2 | 351, 416 | 0.187310 | 291, 412 |
| s1 | 368, 253 | 0.779595 | 342, 262 |

Multiply each pair of coordinates by its fraction and add. The J012 columns recover the selected point. Using the same fractions in J015 predicts **(334.86, 289.57)**. The nearest point on the measured upper edge lies **16.37 pixels** away.

Each fraction is the area of the triangle formed by replacing that corner with the selected point divided by the whole area. This assumes that the image changes smoothly enough for straight interpolation within the triangle. It ignores perspective within a triangle and allows neighbouring triangles to have different tilts. The code uses a Delaunay triangulation in the starting picture to choose the triangle containing each point.

Would the same rule miss ordinary marks by just as much? Remove one round mark at a time and predict its centre from the others. Only use it if there are still marks on all sides. Six or seven per picture qualify. The table compares **the middle of the nine edge errors** with **the largest error on any eligible centre**. Each edge point may use the nearest point on a curve. The control must hit a specific centre. This gives the edge an advantage.

| From | Into | Edge, median px | Controls tested | Worst control, px | Best single triangle, px |
|---|---|---:|---:|---:|---:|
| J007 | J012 | 3.56 | 6 | 2.88 | 4.24 |
| J007 | J015 | 11.87 | 6 | 6.57 | 14.51 |
| J012 | J007 | 6.10 | 7 | 4.47 | 6.90 |
| J012 | J015 | 16.37 | 7 | 7.48 | 19.01 |
| J015 | J007 | 17.68 | 7 | 12.10 | 17.67 |
| J015 | J012 | 14.44 | 7 | 8.84 | 15.33 |

The last column tries every **single** triangle enclosing all nine points and keeps whichever gives the smallest median error, even using the test photo to choose. There are 41, 41 and 50 such triangles for the three starting photos. The comparison still shows a discrepancy. This simple exercise says nothing about which way the edge moves in depth. Curvature, perspective, an ambiguous boundary and errors in reading the centres remain possible.

[Every point and weight](evidence/rim-check/triangle-stations.csv) · [All 78 control attempts](evidence/rim-check/triangle-controls.csv) · [All 264 choices across the six transfers](evidence/rim-check/triangle-choices.csv)

We then [allowed full perspective on one flat sheet](PERSPECTIVE.md). All six pairs still require extra error to fit the edge. Even replacing one ordinary mark with just the middle edge point increases the required allowance in every comparison. This more permissive test uses a different measure of error.

## Which change of depth predicts another view?

1. Fit the three camera positions and the 13 centres together. Give each centre its own depth. The main trial uses an assumed 2,944 pixel focal length from the 23 mm equivalent recorded in these 4,608 pixel wide frames, a centred principal point and zero distortion. The centres reproject with a root mean square error of 1.05 pixels. Only the centres enter this fit.
2. Pass a least-squares plane through the group. Use the median of the distances r1–r2, r2–r3 and r3–r4 as one length unit. The [centres](evidence/rim-check/heights.csv) range from −6.9% to +8.3% of this unit. Positive is towards the cameras. Try both the fitted plane and a parallel plane through the highest centre, l1. The highest mark is a useful comparison. The metal between the marks can rise farther still.
3. For each sampled edge point in the first photo, follow its viewing ray until it hits a trial plane. Project all nine crossings into the second photo. Try 241 offsets from −60% to +60% in steps of 0.5% of one spacing. Keep the one with the smallest mean distance to the second edge. **The third edge is withheld.** Its round marks were used to fit its camera.
4. Without adjusting that height, predict the edge in the third photo. Compare the median of nine shortest distances to the observed curve in the original pixels. The same nine points were tried on all three planes.

| Start | Choose height in | Test in | Height as % of spacing | Plane, px | Highest centre, px | Fitted, px |
|---|---|---|---:|---:|---:|---:|
| J007 | J012 | J015 | 23.0 | 15.01 | 10.46 | 3.47 |
| J007 | J015 | J012 | 30.5 | 5.52 | 3.59 | 1.96 |
| J012 | J007 | J015 | 23.0 | 21.12 | 14.20 | 3.54 |
| J012 | J015 | J007 | 28.0 | 8.96 | 5.90 | 2.13 |
| J015 | J007 | J012 | 29.0 | 18.99 | 13.14 | 1.37 |
| J015 | J012 | J007 | 27.5 | 21.07 | 16.02 | 1.74 |

The six ordered tests share three photographs. They are not six independent events. The fitted heights are above every measured centre. The highest-centre plane and the group plane both miss by more than the fitted plane in all six tests. As a second way of scoring, sample brightness on opposite sides of each predicted curve without moving it. The fitted edge gives greater signed contrast in all 54 combinations of blur, probe distance and photo order. These combinations share most of their pixels.

[Pair results](evidence/rim-check/pairs.csv) · [All 1,446 trial scores](evidence/rim-check/profiles.csv) · [Contrast probes](evidence/rim-check/contrast.csv) · [Camera matrices](evidence/rim-check/geometry.json)

## How were the edges chosen?

Blur the grey image within the stated search box with a Gaussian of standard deviation 1.3 pixels. Join neighbouring pixels darker than 90 on a scale of 0 to 255, including diagonal neighbours. Take the largest connected region. Find its top in each column across the stated band. Interpolate the brightness crossing between adjacent pixel centres and join the points with straight segments. Sample nine evenly spaced columns from 361 to 399 in J007, 355 to 379 in J012 and 312 to 324 in J015. These intervals approximate the previously selected section. You can change all these choices in the [settings](reproduction/rim/design.json).

The extra photographs see a steeper boundary or a smaller opening. There we measure distances to the nearest horizontal or vertical brightness crossing anywhere on the selected component. An unrelated edge can give a spuriously small distance. The cyan dots in the viewer let you inspect that risk.

## Attempts to make the result fail

- **Changing the edge.** We tried seven cutoffs from 55 to 130 with three blur widths. At cutoff 55 and blur 2.0, the dark region in J015 fails to span the chosen columns. That [failed attempt](evidence/rim-check/edge-attempts.csv) stays in the record. The other 20 choices give heights from 22% to 31% and improve all six predictions against both references.
- **Changing the lens.** Twelve combinations of focal length and radial distortion give 21.5% to 31%. The coefficient k multiplies squared radius in focal-length units in the factor 1 + k r². The trials cover 2,600 to 3,600 pixels and k from −0.05 to +0.05. This is a sensitivity test.
- **Dropping a centre.** Leaving each one out changes the range to 21% to 32%. The height of the omitted centre itself, triangulated after fitting, goes no higher than 9.1%. [Omitted-centre checks](evidence/rim-check/controls.csv).
- **Starting the fit differently.** Of [12 starts](evidence/rim-check/starts.csv), three fail convergence or put points behind a camera. Six give the main answer. Three converge to another arrangement with a 3.13 pixel error on the centres. Four of its six heights are negative, two at the search limit. We prefer the lower error on the centres alone. The choice matters. [Summary](evidence/rim-check/trials.csv) · [Every pair](evidence/rim-check/sensitivity.csv).

## Three further photographs

Now use the other two close views together to choose a height for each starting view. Each additional camera gets its own pose from visible round marks. None of these three extra photographs affects the close-view solution.

| Extra photograph | Centres | Plane miss, px | Highest centre miss, px | Fitted miss, px |
|---|---:|---:|---:|---:|
| J014 | 8 | 14.9–24.8 | 13.3–19.8 | 7.0–9.3 |
| J008 | 8 | 21.5–26.0 | 13.7–27.7 | 5.8–9.2 |
| C, AFP | 13 | 1.0–6.6 | 0.6–4.6 | 0.7–1.3 |

The oblique views favour the raised prediction but still miss visibly. In J014 all eight controls are on one side of much of the tested curve. In J008 dropping a control can make that control miss by 9.2 pixels. In C the highest-centre plane is closer for two starting views. The fitted edge is closer for one. C uses an assumed focal length of 2,000 pixels, varied from 1,000 to 6,000. Repeating the pose fits with a landmark omitted or a different focal length does not resolve this disagreement. [Camera checks](evidence/rim-check/other-poses.csv) · [Predictions](evidence/rim-check/other-photos.csv).

## What does this say about 4.5 mm?

**This experiment has no scale in millimetres.** Its zero is a plane through 13 centres. [The earlier 4.5 mm estimate](DEFORMATION.md) measures from a [locally curved surface](SKIN-MAP.md) that already rises above a broad reference plane. It also needs the [panel scale](PANEL-PLACE.md). Combining the new relative offset with the earlier scale as though the zero were the same would be an error.

The repeatable finding is that a short visible boundary behaves like a feature standing forward of its surroundings. We cannot yet tell whether it is attached to the sheet, whether every camera sees exactly the same material edge, or when it moved. A bent sheet, a projecting lip and overlapping material can all change a silhouette. This is a reason to be cautious about counting impacts and reading travel angles from it.

## Repeat it

Use Python 3.11 in a fresh environment. The first comparison can run offline using three native crops. The second adds the camera fit and the other three photographs. The first run with `--fetch` obtains the registered AFP image and checks its hash. The five Akkermans photographs use checked crops unless you supply originals.

```sh
python -m pip install -r reproduction/requirements.txt
python reproduction/run.py triangles --check
python reproduction/run.py rim --fetch --check
python reproduction/run.py rim --cache-only --originals path/to/photographs --check
```

The optional originals can be separate files or a ZIP. To challenge the centre readings or edge boxes, copy [the settings](reproduction/rim/design.json) and [the centres](reproduction/rim/marks.csv) into a new folder and pass `--readings` with that folder. Use another `--work` directory for each experiment. The [two-photo code](reproduction/rim/triangles.py) checks the weights again by signed areas. A [separate program](reproduction/rim/verify.py) checks all 1,446 height scores using plane maps. These are arithmetic checks on shared inputs.

The [pixel procedure](reproduction/rim/photoset.py), [fit](reproduction/rim/fit.py) and [tests](reproduction/rim/measure.py) preserve the native coordinate grids. The main three crops are [J007](evidence/cockpit/J007.png), [J012](evidence/cockpit/J012.png) and [J015](evidence/cockpit/J015.png). The two oblique crops are [J008](reproduction/rim/crops/J008.png) and [J014](reproduction/rim/crops/J014.png). All five are crops of [Jeroen Akkermans's photographs](https://www.flickr.com/photos/jeroenakkermans/) under [CC BY-NC-SA 2.0](https://creativecommons.org/licenses/by-nc-sa/2.0/). Individual source pages, image dimensions, crop coordinates and hashes appear in the settings. Photograph C is by [Bülent Kılıç / AFP via TIME](https://time.com/3032691/investigators-examine-shrapnel-like-holes-in-mh17-debris/). Its rights are separate.
