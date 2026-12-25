# MH17 | Does the P10 result depend on where we put the marks?

**Yes. Changing the centres weakens the evidence for a displaced edge.** The 3D comparison still favours a raised edge with a second set of readings. Some of the same pattern appears even when we use the middle of each crop without looking at the mark.

[Make your own readings first](read-centres.html) · [Compare the crops](index.html#/story/centres) · [All results](evidence/centre-check/comparisons.csv) · [Repeat the fits](index.html#/reproduce/centres)

## What is at stake?

A short edge above the dark patch at P10 seems to move against the surrounding sheet as the camera moves. A lip could do that. But a small error in where we place the surrounding marks can change how we align the photographs. Before inferring a bend, we need to know what survives a different reading.

We tested three sets of centres with exactly the same photographs, edge measurements and fitting procedures. The first is the [earlier set](reproduction/rim/marks.csv). The second uses an ellipse fitted to the local contrast in each picture. The third ignores the pixels of the round marks and takes the middle of each crop. **Even the third has a head start.** We selected the crops around earlier readings. All three methods still use real pixels at P10.

## What changed?

| Question | Earlier | Ellipses | Crop middles |
|---|---:|---:|---:|
| Does the triangle miss the edge by more than the worst ordinary mark? | 6 of 6 | 1 of 6 | 1 of 6 |
| Does a flat sheet need a larger allowance to include the edge? | 6 of 6 | 5 of 6 | 4 of 6 |
| Does replacing one mark with one edge point increase the allowance? | 78 of 78 | 46 of 78 | 48 of 78 |
| How well do the 3D cameras fit the centres, in pixels RMS? | 1.05 | 2.78 | 4.11 |
| Does raising the edge beat the plane through the highest centre in a third photo? | 6 of 6 | 6 of 6 | 4 of 6 |

Each column uses just **three exposures**. Changing their order gives six ways to test a pair or to choose the remaining photograph. The 78 replacements are 13 changes for each of those six pairs. The counts overlap and cannot be read as independent votes. RMS is the square root of the mean squared position error. Lower values indicate better agreement with one camera model. They cannot establish which point was the true centre.

- **Two photographs.** The [triangle test](RIM-CHECK.md) loses most of its ability to distinguish the edge from an ordinary mark. Moving a centre can change both the triangle chosen and the error at a control mark.
- **Flat sheet.** From J012 to J015, the smallest working allowance for the marks rises from 5.0 to 9.9 pixels with the ellipses. The allowance with the edge rises from 8.2 to 11.7. The difference shrinks from 3.2 to 1.8. From J007 to J012 it disappears at 0.1 pixel resolution. In the 78 replacements, 17 now tie and 15 improve the fit. [Earlier](evidence/perspective-check/pairs.csv) · [Ellipse](evidence/centre-check/oval/perspective/pairs.csv) · [Middle](evidence/centre-check/midpoint/perspective/pairs.csv) · [One-point replacements](evidence/centre-check/oval/perspective/swaps.csv).
- **Three photographs.** Fit a height from two images and predict the edge in the third. Compare the miss with a plane parallel to the mean surface passing through the highest fitted round mark. The ellipse readings still favour the raised model every time. With crop middles, one fit hits the height search limit and misses the third view by 18.76 pixels. A plane through the highest mark misses by 13.96. All three readings beat the weaker mean plane every time. [Earlier](evidence/rim-check/pairs.csv) · [Ellipse](evidence/centre-check/oval/rim/pairs.csv) · [Middle](evidence/centre-check/midpoint/rim/pairs.csv).

The picked centres are less consistent with a common 3D fit under the second rule. That makes disagreement unsurprising. It does not show that the earlier centres are wrong. Conversely, recovering several positive comparisons with crop middles shows how little a raw count of improvements tells us. The control retains approximate locations and may still capture real displacement. It is **not a photograph of a known flat surface** and cannot give a false positive rate.

## Where can the reading go wrong?

[J007](https://www.flickr.com/photos/jeroenakkermans/14726319534/), [J012](https://www.flickr.com/photos/jeroenakkermans/14542021030/) and [J015](https://www.flickr.com/photos/jeroenakkermans/14542234227/) are photographs by Jeroen Akkermans. The exercise uses unscaled crops under [CC BY-NC-SA 2.0](https://creativecommons.org/licenses/by-nc-sa/2.0/). The comparison adds overlays. See the [catalogue](index.html#/reproduce/J015) for file identities.

For each of the 13 marks in the three views, we took a square 80 pixels wide in J007 or 64 in the others. We shifted the crop origin by up to one eighth of its width on each axis. We included nine repeat crops, three marks in each photograph. Their origins are at least one eighth of a width from the first. We shuffled the sequence and separated a repeat from its first appearance by at least 12 positions. The [generator](reproduction/centres.py) uses seed 17072014. All fits use first appearances only.

We used the [same rule](reproduction/rim/centres-protocol.md) for every image. Fit a small ellipse where the contrast across its boundary is strong on opposite sides. The [program](reproduction/rim/oval.py) sees 48 numbered tiles, with no mark labels or target coordinates. The rule was written after looking at the photographs and before scoring the new readings. It was exploratory. A [separate calculation](reproduction/rim/verify_oval.py) checks each chosen ellipse's score. It does not independently search every candidate.

Of the 39 first readings, 13 move by more than five pixels. The median change is 4.03 pixels. Seven of the nine repeats land at identical coordinates. Two differ substantially.

| Same mark in the same photo | First centre | Second centre | Difference |
|---|---:|---:|---:|
| J007, r3, T16 and T46 | (384.25, 253.00) | (395.00, 245.00) | 13.40 px |
| J015, l1, T20 and T38 | (280.50, 338.00) | (268.25, 316.50) | 24.74 px |

The repeat measures sensitivity to the window. It tells us nothing about motion of the metal. To check the second distance, subtract coordinates in the common photo and take the square root of 12.25² + 21.50². [All changes](evidence/centre-check/oval/readings/changes.csv) · [All repeats](evidence/centre-check/oval/readings/repeats.csv) · [Crop positions](reproduction/rim/windows.csv) · [Chosen ellipses](evidence/centre-check/ellipses.csv).

## Make an independent reading

Give a new reader just [read-centres.html](read-centres.html). The file works offline and contains no key or reference positions. Save the CSV before opening the comparison page. A fresh reader can challenge point placement. A fully independent investigation would also choose photographs, landmarks and edge intervals anew.

1. Record the best centre you can see on each tile. Mark uncertain readings and skip a tile if you cannot identify a centre. Keep the original CSV unchanged.
2. Open [Compare the crops](index.html#/story/centres) and choose **Compare my own CSV**. The page processes the file on your device. It displays your distances and overlays. Running a fit requires the commands below.
3. Decode the file into a new directory. Only standard Python 3.11 is needed for this step.

```sh
python reproduction/centres.py centre-readings.csv --out my-marks
```

The new directory contains the session, readings, changes, repeat distances and a record of input hashes. A complete set also includes the inputs for the [two-row test](SPACING.md). A missing first reading prevents the fit. A repeat never replaces a missing centre. By default a reading marked unsure is included and stays flagged. Add `--strict` to require 39 confident first readings. Incomplete observations are saved even when the command reports failure. The additional views J008, J014 and C keep their original readings.

```sh
python -m pip install -r reproduction/requirements-core.txt
python reproduction/run.py perspective --check --readings my-marks --work my-test
python reproduction/run.py spacing --check --readings my-marks --work my-test
python reproduction/run.py rim --check --readings my-marks --work my-test
python reproduction/record.py --project --readings my-marks my-test/perspective/run.json
python reproduction/compare.py my-test/perspective/run.json
```

The comparison reports changes and returns exit code 1 if a table differs. Keep failures, including missing fits. A different result is a reason to inspect the readings. It is not a reason to move a centre until it agrees. No independent human responses are included in this study.

## Reproduce both automatic trials

```sh
python reproduction/centres.py --verify
python reproduction/run.py centres --check
python reproduction/compare.py rerun/centres/run.json
```

The first command regenerates the windows and checks every native RGB pixel against the exercise. The second recomputes both sets of readings, checks the selected scores and runs the triangle, flat sheet and 3D tests. Add `--originals path/to/photos` to rebuild the photographic inputs to the geometric fits from the [registered JPEGs](REPRODUCE.md). See [how the flat sheet is tested](PERSPECTIVE.md) and [how the cameras are fitted](RIM-CHECK.md).
