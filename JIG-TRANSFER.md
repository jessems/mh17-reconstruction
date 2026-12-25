# MH17 | Can the July panel predict the three marks on the timber supports?

[Inspect the numbered controls](evidence/jig-transfer/controls.svg) · [Control readings](evidence/jig-transfer/controls.csv) · [Projection matrices and readings](evidence/jig-transfer/fit.json) · [Independent rim inspection](JIG-RIMS.md)

**The three marks keep their identities under this check.** I mapped the July photograph to each timber-support photograph using other features on that panel. In nlr64 and u20 the three predicted centres land in three separate dark areas identified by another reader. In nlr96 the prediction for P11 falls 4.06 pixels below the closest dark pixel of the narrow slot. The transfers support recognition of the local pattern. They leave the [overlapping readings in the AP photograph](SIDE-BUNDLE.md), the depth of the panel and any path through it unresolved.

## How the comparison works

I first recorded approximate centres by inspecting the three photographs. I used the [J012 working photograph](evidence/aircraft/J012.jpg) by Jeroen Akkermans, the existing [July readings](src/cockpit-state.json), and the archived native images [listed here](evidence/left-bridge/inventory.csv). The two PDF labels refer only to image objects 64 and 96, on pages 19 and 26. No diagram, annotation, timber position or published interpretation entered the measurement.

The [numbered image](evidence/jig-transfer/controls.svg) shows matching features at the window trim (1–6), scattered circular impressions and tear corners (7–16), and the three target readings. Some matches are tentative. The initial visual targets were known while I chose the controls. I kept their coordinates out of every transformation. This tests a proposed correspondence with separate landmarks in the same photographs. It is not a blind identification.

I fitted a local projective transform from the 16 J012 controls to each view, minimizing image distances with equal weights. That assumes the local patch can be approximated by a plane. The method leaves room for error from relief, changes in the tears and uncertain picks. All three July targets lie within the outline of the controls. Each predicted location is obtained by multiplying the original homogeneous image point by the saved matrix and dividing by its third coordinate. The fits never connect the timber structure to the other assemblies.

| View | P10 miss | Lower miss | P11 miss | RMS, recorded order | RMS, best alternative | RMS, swap lower and P11 |
|---|---:|---:|---:|---:|---:|---:|
| nlr64 | 5.11 | 0.94 | 1.14 | 3.07 | 32.21 | 48.79 |
| nlr96 | 3.36 | 2.43 | 3.26 | 3.05 | 14.16 | 24.13 |
| u20 | 0.66 | 0.90 | 0.44 | 0.69 | 12.55 | 12.63 |

All distances use pixels in the target image. The last three columns are root mean squares over the three radial misses. I tried [all six label orders](evidence/jig-transfer/assignments.csv) per fit. The same order wins all 60 trials. The comparison only tests reassignment of the three chosen features. The photographs, controls and repeated trials are correlated.

### Separate check on the pixels

The [rim reader](JIG-RIMS.md) placed P10 one pixel farther left in nlr64 and u20, and P11 one pixel up and left in nlr96. I retained both sets. I compared each prediction, rounded to the nearest pixel, with the connected region of that reader's point using the same native crop, gray level below 100 and edge or diagonal connections. [Seven predictions hit the corresponding region](evidence/jig-transfer/rim-check.csv). In nlr96 the P10 reading has gray level 118, excluding it from this test. The P11 prediction has level 153 against a reading of 92. Its miss illustrates how matching the group can still fail to locate a narrow feature precisely. The regions depend on lighting and threshold.

### Control failures and sensitivity

* [Omit each control](evidence/jig-transfer/checks.csv). Median misses on those omitted points are 2.22, 3.52 and 2.57 pixels in table order. The lower corner numbered 14 misses by 9.19 pixels in nlr64. Control 16, a tentative circular impression, misses by 13.50 in nlr96 and 8.32 in u20. I retained it in the main fit. Removing any single point moves a target by at most 1.32 pixels.
* [Change the fit](evidence/jig-transfer/predictions.csv). Omitting the trim (1–6) moves a target by about 3.04 pixels at most. Replacing the projective transform with an affine map moves one by up to 2.89 pixels. Removing the five lower controls (11–15) puts every target outside the remaining controls' convex hull and moves P11 by 7.59 pixels in u20. Control coverage matters.
* These offsets show sensitivity to a few explicit choices. They give no calibrated confidence limit. The low-resolution centres and corners can shift by multiple pixels. No new metric camera or aircraft position follows from the pattern match.

Run `python3 scripts/jig-transfer.py` from the project root with NumPy and OpenCV after the [archive extraction](LEFT-BRIDGE.md) and [rim measurement](JIG-RIMS.md). The [script](scripts/jig-transfer.py) checks source hashes and reuses the recorded manual coordinates. Its native crop overlay labels match the rows of controls.csv, numbered from one. Recomputing the results does not require redrawing the controls.
