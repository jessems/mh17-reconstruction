# MH17 | Could P10 be a missing fitting?

**One more step along either of two rows of round marks lands inside P10 in three July views.** The dark patch extends much farther than one ordinary mark appears to. The two rows could have stopped at the edge. These photographs cannot establish that a fitting was present, or whether a tear or impact used a pre-existing weak spot.

[Extend both rows](index.html#/story/spacing) · [All model comparisons](evidence/spacing-check/common.csv) · [Repeat from photographs](index.html#/reproduce/spacing)

## Why ask about a fitting?

We see small round features in fairly regular rows on the sheet below the cockpit window. Near [P10](index.html#/openings/P10) two rows seem to run into a larger, irregular feature. If a hole or fitting already existed there, a break could have grown through it. Counting the outline as one separate strike would then need more evidence. A similar question arose on a [different red panel](CAUSE.md).

For this test P10 names a region that people traced on photographs. The name carries no judgement about whether an object crossed the sheet. A round mark could show hardware, a recess, missing hardware, a damaged surface or a change of colour. We use its centre. We have no undamaged reference for this exact position.

## Try it with a pencil

Open [the native crop of J012](evidence/cockpit/J012.png). Pixel centres start at (0, 0) in the top left corner. The first row runs up to the right from P10. The second runs down to the right. Number from the end nearest P10. The letters S and L are just names.

| Row | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| S | 368, 253 | 434, 219 | 498, 186 | 556, 155 |
| L | 328, 346 | 351, 416 | 373, 482 | No fourth reading |

First ignore perspective. Fit a straight line with equal intervals to positions 1, 2 and 3. With the three readings a, b and c, the average is (a + b + c) / 3 and the step is (c − a) / 2. Go back two steps from the average to predict position zero. That gives **(4a + b − 2c) / 3**. Apply the rule to x and y separately.

- Along S we get (303.33, 286.33). For example, x is (4 × 368 + 434 − 2 × 498) / 3.
- Along L we get (305.67, 278.67). The two predictions are **8.01 pixels apart**. Each is inside all three earlier outlines of P10.
- To check the rule against something visible, reverse the first three marks on S. The predicted S4 is (563.33, 152.33). The recorded S4 is (556, 155), a miss of **7.80 pixels**.

We tried both ends of S and both ends of a nearby row R. All four have a recorded answer. L has only three readings and cannot supply an equivalent check. Even the biggest miss among four checks gives no guaranteed error bound. The two extrapolations use six marks. The next calculation also uses S4.

| Photo | Distance between the two predictions | Largest miss on a visible mark | How many outlines contain both predictions? |
|---|---:|---:|---|
| [J007](evidence/cockpit/J007.png) | 12.23 px | 14.52 px | 3 of 3 |
| [J012](evidence/cockpit/J012.png) | 8.01 px | 7.80 px | 3 of 3 |
| [J015](evidence/cockpit/J015.png) | 18.20 px | 5.96 px | 3 of 3 |
| [C](index.html#/reproduce/C) | 3.59 px | 2.48 px | No traced comparison |

The disagreement in J015 is conspicuous. So is the size of the target. Two predictions can be quite far apart and still land inside a large outline. [Read all the forecasts, including the failures](evidence/spacing-check/forecasts.csv).

## Could both rows actually share one more position?

Suppose the round marks along a row were equally spaced on a straight piece of metal. Perspective can make them look closer together towards one end. We fit both rows to the seven centres, allowing a different direction, interval and perspective for each row. Only the predicted position at step zero must be shared. We do this separately in each picture, without using the outline to select the answer.

Put a square around each measured centre. A 2 px allowance means that the prediction can differ by up to 2 px horizontally and 2 px vertically. This is an allowance for errors in the measurements **and in the assumed pattern**. It is neither a confidence interval nor displacement of the metal. Increase the allowance in tenths of a pixel until a shared position becomes possible. Keep increasing it until some possible position touches or passes a traced boundary.

| Earlier centres, perspective allowed | S alone | L alone | Together | Best other spacing | First boundary reached |
|---|---:|---:|---:|---:|---:|
| J007 | 1.0 | 0.4 | **2.6** | 5.8 | 7.5 |
| J012 | 0.6 | 0.1 | **1.8** | 3.6 | 5.9 |
| J015 | 1.6 | 0.5 | **2.5** | 3.4 | 6.0 |
| C | 0.4 | 0.1 | **0.6** | 1.4 | Unmeasured |

These are pixels per coordinate in each camera's own image. The differences from the first table reflect perspective, the additional centre and the change from a distance between two predicted points to an allowance on every reading. In J012 a single position works at 1.8 px and fails at 1.7 px. Every possible position lies strictly inside the three traces through 5.8 px. At 5.9 px that guarantee is lost for reader B, at 6.4 px for A and at 9.1 px for the first trace. A position inside can still work at larger allowances.

### Challenge the spacing and the readings

We tried extending each row by half a step, one, one and a half, or two. The other intervals stay one step apart. Of these 16 combinations, one step on both rows fits most closely in all four photographs with the earlier readings and perspective allowed. We chose the rows and the alternatives after seeing the photographs. There is no probability of a chance match attached to this result.

1. **Read the centres by [ellipse](CENTRES.md).** In J012 one step on S and half a step on L needs 3.4 px, slightly less than the 3.5 px for one each. In J015 with equal steps in the image the first working allowance of 6.0 px already reaches the A and B outlines. The result depends on both the readings and the model.
2. **Ignore the pixels within each [reading window](reproduction/rim/windows.csv).** Use the middle of the window. A shared position can still fall inside all three outlines in all three J views. In J012 five alternatives now fit at least as closely. Selecting the windows around these marks already gives away part of their arrangement.
3. **Look at the predicted place itself.** An example at the first working allowance in J012 falls at (304.19, 284.14). The nearest pixel has a grey value of 153 out of 255. It is on a pale part of the outline. The equivalent examples give 106 in J007, 91 in J015 and 16 in C. These separate fits need not pick the same material point. A position inside a traced area need not even be dark.

[Compare all 20 fits](evidence/spacing-check/common.csv) · [All 320 choices of steps](evidence/spacing-check/steps.csv) · [Three tracings in each J view](evidence/spacing-check/traces.csv)

## Is the patch the size of an ordinary round mark?

Use a comparison that can be made directly in the picture. The square used to read S1 is larger than the visible round mark. Its diagonal is the greatest distance the square could contain. If the dark feature at P10 were simply a copy of the appearance of S1 at the same image scale, its dark pixels would fit within that distance.

Use the [existing P10 search box](reproduction/rim/design.json). Keep pixels with grey level below 90 after Gaussian smoothing by 1.3 pixels. Find the largest connected patch, allowing diagonal contact. Measure the straight distance between its two farthest pixel centres. A line between them can cross lighter pixels. Repeat using only pixels strictly inside all three manual traces before grouping. This limits the effect of joining a neighbour.

| View | S1 square diagonal | Dark span in box | Inside all three traces | Smallest inside span in 14 settings |
|---|---:|---:|---:|---:|
| J007 | 113.14 | 213.82 | 211.55 | 153.91 |
| J012 | 90.51 | 119.27 | 118.43 | 116.21 |
| J015 | 90.51 | 125.64 | 92.85 | 92.02 |

All lengths are in image pixels. We used cutoffs 55, 70, 85, 90, 100, 115 and 130 with and without smoothing. All 42 comparisons for the three J views exceed the diagonal even after the restriction. **J015 is close.** As little as 1.51 px separates the spans. A small change of crop size could reverse that comparison. The unrestricted patch touches the search box in 4 of 14 settings in J007, 6 in J012, 6 in J015 and 13 in C. No comparison square or set of three traces exists for C.

The square is a reading aid, with a chosen size of 80 px in J007 and 64 px in the other two. It has no physical status as a maximum fitting size. A missing part, a torn edge, a different viewing angle or shadow can give a much longer patch than an intact head. This test cannot give the width of a hole or the diameter of an object. [Measured endpoints](evidence/spacing-check/spans.csv) · [All highlighted pixels as inclusive runs](evidence/spacing-check/runs.csv)

## What would decide this?

A photograph of the same intact joint, detailed enough to match the surrounding centres and show whether both rows continue, would test the proposed position directly. An undamaged surface on a different aircraft would need a check of the panel type and layout. A view of the reverse face could show a matching bore, backing strip or remaining hardware. Even a confirmed fitting there would leave open whether it failed first, was torn out during a larger break or was struck.

## Calculation and independent check

For position i along either row use the two coordinates (x + i a) / (1 + i g) and (y + i b) / (1 + i g). A point on a straight line at equal intervals changes linearly in three dimensions. Dividing its horizontal and vertical camera coordinates by distance gives this form. The two rows share x and y. Each gets its own a, b and g. Set g to zero for equal steps in the image. The last denominator must be at least 0.001 to keep every sampled point in front of the camera. There is no correction for bending or lens distortion.

At a measured horizontal value u and allowance t, the permitted interval for a runs from ((u − t)(1 + i g) − x) / i to ((u + t)(1 + i g) − x) / i. No lower endpoint may exceed any upper endpoint for that row. Compare them pair by pair. Do the same vertically and then eliminate g in the same way. Each remaining rule limits x and y to one side of a straight line. Intersect all those regions with the crop, including the outermost pixel centres. The result can be empty, a point, a line or a polygon.

The [integer calculation](reproduction/spacing/geometry.py) works in thousandths of a pixel with doubled indices for the half steps. It tests every edge against every outline segment. A concave outline can let a line escape between two inside points. The [displayed example](evidence/spacing-check/examples.csv) averages the [vertices](evidence/spacing-check/areas.csv), selects the feasible g closest to zero and takes the middle of the allowed slope intervals. It is one example among the possibilities.

The [second calculation](reproduction/spacing/verify.py) keeps all eight variables. It uses linear programming to try each minimum, one tenth less and contact with outline segments. At the thresholds it checks the extent along the polygon edge normals. It also reconstructs the 1,339 displayed examples and all 98 pixel selections, using a separate method of smoothing, grouping and finding the longest span. Both programs share the readings and assumptions.

## Sources and reproduction

The [J007](https://www.flickr.com/photos/jeroenakkermans/14726319534/), [J012](https://www.flickr.com/photos/jeroenakkermans/14542021030/) and [J015](https://www.flickr.com/photos/jeroenakkermans/14542234227/) crops are from Jeroen Akkermans's 23 July photographs, [CC BY-NC-SA 2.0](https://creativecommons.org/licenses/by-nc-sa/2.0/), cropped and annotated here. [C by Bülent Kılıç, AFP via TIME](https://time.com/3032691/investigators-examine-shrapnel-like-holes-in-mh17-debris/) shows the same sheet. Add (710, 360) to positions in the C crop to recover coordinates in the registered file. [Photo origins and hashes](reproduction/rim/design.json) · [Earlier centres](reproduction/rim/marks.csv) · [All centres used](evidence/spacing-check/centres.csv).

The [first outline](src/cockpit-damage.json) and the [two AI retracings](evidence/retrace/readings.json) reuse the same exposures. They measure variation among tracings. They cannot validate the underlying identification. These photos also appear in the [colour](COLOUR.md), [rim](RIM-CHECK.md) and [perspective](PERSPECTIVE.md) tests.

```sh
python -m pip install -r reproduction/requirements-core.txt
python reproduction/run.py spacing --check
python reproduction/compare.py rerun/spacing/run.json
python -B -S -m unittest discover -s reproduction/tests -p test_spacing.py
```

To start from full originals, add `--originals path/to/photos --fetch` to the second line. This reads the three JPEGs from files or ZIPs and requests the registered version of C. The last line repeats the J012 boundary calculation and artificial cases using only standard Python. See the [source guide](REPRODUCE.md).

To challenge the point placement, [make a fresh reading](CENTRES.md) and run `python reproduction/run.py spacing --readings my-marks --work my-test --check`. The rows labelled `earlier` now use your replacement centres. The other methods keep the same selection windows and C keeps its original readings. If preparing files manually, include `marks.csv`, `design.json` and `windows.csv` from `reproduction/rim/`. Keep the old results so that the differences remain visible.
