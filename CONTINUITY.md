# MH17 | Does the raised edge of P10 join the surrounding sheet?

[Aircraft workspace](aircraft.html#continuity) · [Compare the four shapes](continuity.html) · [Earlier edge measurements](FIVE.md) · [Discrepancies PHOTO-133 through PHOTO-137](INCONSISTENCIES.md)

**The edge descends toward the sheet. We cannot yet trace a continuous piece of material from one to the other.** One small dark spot is identifiable across four photographs. The pale streak that seems to connect the edge to the exterior has an interruption. A folded lip, overlapping material and a changing silhouette remain possible.

The most useful new constraint comes from the oblique view J008. A strip of sheet that would be 18 pixels wide in J007 can turn nearly edge-on in J008 if it rises to meet the rim. Missing detail in that photo alone cannot demonstrate a gap. Nor can a plausible slope demonstrate attachment.

## How to read the comparison

In the [viewer](continuity.html), keep station 30 and switch **Slope reaching rim** to **Constant height**. The two teal endpoints have identical J007 locations under both models. Their predicted separation changes in J008. Compare J014 and turn off the marks to see the source pixels. The 3D view shows separate fitted strips. Dashed lines extend a fit across the inner 12 J007 pixels, where this texture test has no measurements. They are hypotheses. Only the chart uses the signed local width calculation described below.

The analysis uses Jeroen Akkermans’ July photographs and our [camera solution](evidence/trace/model.json). The front crops are [J007](evidence/skin-map/J007.png), [J012](evidence/skin-map/J012.png), [J015](evidence/skin-map/J015.png), [J014](evidence/skin-map/J014.png) and [J008](evidence/skin-map/J008.png). [Source files and hashes](evidence/skin-map/sources.csv). Measurements use native pixels. The viewer embeds compressed copies.

A height unit is the median spacing between consecutive marks in the upper reference row. Positive height points toward the front cameras. The [reference plane](SKIN-MAP.md) and the surrounding photographed surface are different. Neither gives the original shape before the event. The new tests leave the master camera placement, aircraft axes and origin analysis unchanged.

## Round 1 · Look for the same physical detail

I started with the 15 selected [J007 rays and joint heights](evidence/five/joint.csv), stations 24–38. At each position I followed the outward normal in J007. I projected the same samples at the local sheet height and at the edge height. With the sheet height held constant along each normal, it takes a median 35.6 J007 pixels to reach the exterior side of the projected tangent in J008. The corresponding median in J012 is 6.1 pixels. This is a test of projection against a straight tangent. It cannot tell which surface blocks another. [Crossings](evidence/continuity/crossings.csv) · [Brightness samples](evidence/continuity/strips.csv).

The parallel [landmark study](ARC-LANDMARK.md) found a pale ridge, a dash and a dark spot. A separate [tip study](ARC-END.md) followed the turn below station 38. The [rear study](ARC-BACK.md) checked whether either of two reverse photographs could identify the back face.

## Round 2 · Follow texture outside the opening

A three-photo fit placed the dark spot at +0.140, about 0.032 above its local surroundings. The fourth photo J014 shows a distinct dot within 0.44 pixel over the tested measurement radii. The J014 dot was more isolated in brightness than any of 900 nearby control pixels. At one-pixel perturbations of the three training readings its J008 prediction can fall on either side of the boundary. [Spot and dash measurements](evidence/arc-landmark/geometry.csv) · [Perturbations](evidence/arc-landmark/ranges.csv).

| [J007](evidence/arc-landmark/J007.png) | [J014](evidence/arc-landmark/J014.png) | [J008](evidence/arc-landmark/J008.png) |
|---|---|---|
| ![Candidate details](evidence/arc-landmark/J007.png) | ![Fourth view](evidence/arc-landmark/J014.png) | ![Oblique view](evidence/arc-landmark/J008.png) |

The landmark panels show nominal camera projections. The interactive comparison applies the previous local texture correction to J008. The three candidate marks occur at different stations. Their heights alone cannot define a connected cross section.

I scanned exterior patches of radius 4, 7 and 10 J007 pixels at heights from −0.05 to +0.35 in steps of 0.01. Samples every two pixels were reprojected into J012, J015 and J014. I required over two pixels of clearance from the local tangent in all four images, a mean normalized correlation above 0.55, each comparison above 0.20 and a margin above 0.06 over heights farther away than 0.05. I rejected endpoints. Correlations subtract the patch mean and add four grey levels squared to each variance. [All patch trials](evidence/continuity/patches.csv).

## Round 3 · Compare simple shapes

For 13 stations with enough accepted 7-pixel-radius patches between 38 and 64 pixels out, I compared three predictions. One held height at the outer median. One extended a straight line fitted to those outer heights. One joined the measured arc height to that outer trend at a specified distance. The main test used 36 pixels. Comparison samples were 10–28 pixels out and up to six pixels to each side. To avoid scoring the dark edge, I used common samples at least three pixels outside the local tangent in all views and models.

| Simple prediction | Median texture correlation |
|---|---:|
| Constant outer height | 0.270 |
| Extended outer slope | 0.374 |
| Slope from rim | 0.538 |

The last model beat the first in 32 of 39 station and photo comparisons. These windows share pixels. The tests describe consistency with a slope. The constant-height model is a limited alternative. [Other distances and individual comparisons](evidence/continuity/models.csv).

## Round 4 · Let each slope fit without requiring a join

I varied the height at the trace from 0 to +0.36 and at 32 pixels out from 0 to +0.24 in steps of 0.01, interpolating linearly along each strip. The fit kept a three-pixel clearance in each comparison photo. I chose the best fit against two comparison images, then scored the omitted third. Each fold uses J007 and the shared camera, arc and clearance estimates. Only the omitted texture score is withheld. The 45 comparisons per row reuse the same area.

| Sampled distance from trace and half-width | Free slope | Reaches rim within 0.0051 | Constant height | Ends at least 0.06 below rim |
|---|---:|---:|---:|---:|
| 10–26 px, ±5 px | 0.540 | 0.540 | 0.486 | 0.561 |
| 12–30 px, ±6 px | 0.603 | 0.571 | 0.566 | 0.609 |
| 16–32 px, ±7 px | 0.681 | 0.702 | 0.582 | 0.636 |

Compare models within a row. The sampled pixels change between rows. The preferred endpoint switches with the strip. **The photos support several extrapolations across the inner band.** The viewer shows the main 12–30 pixel models fitted with all three texture comparisons. [Held-out and full fits](evidence/continuity/free.csv) · [Scores by endpoint height](evidence/continuity/curves.csv).

The bright streak also fails a direct continuity check. An outer stretch repeats at five positions, but in the intervening stretch none of five samples reaches five grey levels above both flanks in all four views at a shared height. The [streak test](evidence/arc-landmark/streak.csv) cannot distinguish a highlight from paint or a scratch.

## Round 5 · Test visibility, the rounded tip and the reverse side

At 21 pixels from each station, I projected two local steps of 0.05 J007 pixel, one outward and one along the edge. The signed width is 18 times their projected determinant divided by the projected tangent length, using derivatives per J007 pixel. A negative sign indicates that the proposed patch reverses orientation between views. Actual occlusion also depends on intervening material. This calculation does not model that material.

| J008 model | Median signed width | Reversed stations |
|---|---:|---:|
| Constant height across strip | +8.64 px | 0 / 15 |
| Free slope | +3.38 px | 4 / 15 |
| Slope reaching rim | −1.03 px | 9 / 15 |
| Ends at least 0.06 lower | +6.39 px | 1 / 15 |

These values carry the rim's along-edge height gradient into the strip. Holding that gradient at zero or taking it from neighbouring fitted strips changes the rim model to 7 or 12 reversals. No reversal occurs for this model in J012, J015 or J014 in the same midpoint tests. The projections of bright J007 pixels sometimes land in darkness in J008. Small registration changes alter that count substantially. [Orientation variants](evidence/continuity/orientation.csv) · [Brightness comparisons](evidence/continuity/oblique.csv) · [Centre samples](evidence/continuity/samples.csv).

At the end of the arc the measured offset drops from +0.077 to +0.043 over J007 rows 414–426 at grey threshold 80 with the varying alignment. In 294 of 325 row and setting combinations the boundary fits within two pixels. The local sheet prediction passes none. But the complete turn fits only 6 of 25 settings. The [endpoint analysis](ARC-END.md) finds neither a stable break nor a unique join.

The nearest measured rear strip remains separate from the arc in all 32 tested placements, even allowing a filled convex hull. A different part of that assembly could block the view. Rear control misses of 72.4 and 36.8 pixels exceed the 4.0–14.7 pixel separation between the two height predictions. [Rear projections and limits](ARC-BACK.md).

The most useful additional evidence would be an intermediate oblique photograph resolving a persistent mark that crosses the inner band, or a reverse photograph tied to this boundary by several identifiable marks. Nothing here identifies an entry or exit face, a second impact point or a direction of travel.

## Reproduce

Run from the project root with the existing five-photo measurements, native crops, NumPy, SciPy, OpenCV, ImageMagick and project Node dependencies. The [main calculation](scripts/continuity.py) imports the verified projection and native crops from [five.py](scripts/five.py).

```sh
export OPENBLAS_NUM_THREADS=1
python3 scripts/arc-landmark.py
python3 scripts/arc-end.py
python3 scripts/arc-back.py
python3 scripts/continuity.py
node scripts/build.mjs
node scripts/check-continuity.mjs
```
