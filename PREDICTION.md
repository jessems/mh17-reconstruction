# MH17 | Can the other openings predict P10?

[Interactive test](prediction.html) · [Workspace](aircraft.html#prediction) · [Photographic assembly](assembly.html) · [Discrepancy log](INCONSISTENCIES.md)

**The P10 group is well predicted, but the full panel does not locate a reliable common source.** A point fitted to the other 14 sites predicts P10, the mark below it and P11 with a mean error of 4.3°. A parallel direction gives 7.7°. When we repeat the test on other regions, the fitted position moves by up to 3.57 nominal metres. The average error across all 17 withheld sites is 21.7° for a shared point and 19.4° for a parallel direction. Which model wins depends on how the local sheet is estimated.

[Both faces of test panels](AXIS-CHECK.md) show why a repeatable long axis need not follow an object’s path. The errors below compare directions in the sheet. They cannot be carried over to angles of incoming objects without a separate physical test.

## Reading the 3D comparison

The white cross is the previous [closest point](ASSEMBLY.md). The gold ring identifies the current fitted point. The violet markers repeat that calculation without one area at a time. Some overlap. The blue lines drawn to the gold point show the predictions the model makes by construction. Their visual intersection carries no evidential weight. Select **Measured axes** to add short pink strokes from the three outline readings. Select a chart row to see the corresponding hidden area in gold and its prediction errors. The controls change the displayed model. The chart always compares the two angular models on the original planes.

The same camera calibration, post-damage geometry, outline measurements and approximate aircraft placement feed all comparisons. The measurements come from [J007](evidence/aircraft/J007.jpg), [J012](evidence/aircraft/J012.jpg) and [J015](evidence/aircraft/J015.jpg). [J010](evidence/aircraft/J010.jpg) gives spatial context. No published source position, trajectory or damage interpretation enters the calculations. The 51 readings come from 17 sites on one detached panel. Counting them as 51 independent paths would triple the apparent sample size. Paired lobes may belong to one tear.

## What the cross measures

| Fit using all sites | Nominal aft / right / up, m | RMS distance | Mean bearing error |
|---|---|---:|---:|
| Original surface axes | 2.70 / −1.93 / 0.46 | 16.0 cm | 31.6° |
| Independent tilt per reading | 2.56 / −2.09 / 0.50 | 15.6 cm | 30.7° |
| Point fitted to bearings | 0.21 / −3.10 / 1.48 | — | 13.8° |
| Parallel direction fitted to bearings | No finite point | — | 15.1° |

Allowing tilt moves the cross 21.8 cm while improving the RMS distance by only 4.0 mm. Fitting the projected angles instead puts the point **2.93 m from the cross**. A point near the marks can have small physical distances to many axes even when it predicts their orientations poorly. Moving the point farther away can improve bearings while increasing distances. The coordinates use the free frontal placement solely for comparison. A common similarity of all panel positions and axes leaves the tested angles unchanged.

For an observed unit axis a, local unit normal n and site x, the original cross minimizes squared distances to the lines through x along a. Free tilt instead minimizes squared distances to the planes with normal n × a through x. The fit lets each reading tilt independently. These are optimistic geometric limits.

For the angular models, a trial point p predicts v = p − x. The parallel comparison uses the same vector v everywhere. Project v into the surface by subtracting n(n · v). Measure the acute angle between that projection and the observed axis. Either end can lead. This assumes a relation between path and long axis that tearing, bending, irregular shapes and existing fittings can violate.

The search minimizes mean squared sine of the angle, a smooth unsigned objective. The tables also report mean absolute angle in degrees for readability. I centred and scaled the training coordinates, represented the point with a fourth homogeneous coordinate to allow the parallel limit, and used damped least squares from the eigenvectors of the unnormalized equations and 92 seeded random directions. At least 60 starts per angular fit reached the best cost within 10⁻⁷. This is a numerical check, with no guarantee of a global optimum. No side, distance, direction of motion or range of incidence was imposed.

## Predicting each region from the other four

I grouped nearby sites by position before running the comparison. The fit excludes all three readings of every site in the selected area. It uses the held sites’ centres and local planes to make predictions. The cameras, panel registration and normals were estimated previously using shared photos. This is a retrospective test of omitted bearings, with no independently collected validation data.

| Area omitted | Sites | Point error | Parallel error | Point shift from all-site fit |
|---|---|---:|---:|---:|
| Forward | U03, U07, P07 | 38.0° | 6.5° | 0.81 m |
| P10 group | P10, Below P10, P11 | 4.3° | 7.7° | 0.03 m |
| Upper | H1, H2, T01, T02 | 18.0° | 23.1° | 1.45 m |
| Lower | V1, V2, R1, R2 | 17.0° | 21.1° | 1.12 m |
| Far edge | E01, E05, E06 | 33.7° | 37.1° | 3.57 m |

A shared point predicts four regions better, yet its large forward error outweighs those gains in the per-site mean. At P10 alone the three errors are 0.2°, 3.3° and 7.4°. Good prediction there does not select a unique point.

**U03 is the key exception.** Its withheld prediction is just 2.8° from the local normal. Only 4.9% of a unit direction remains after projection, and its mean angular mismatch is 74.2°. Rotating the assumed normal around each fixed measured axis until the predicted vector lies in its plane takes about 2.7° on average. That diagnostic keeps the axes fixed artificially. When I actually remeasure both plane and axes at the three radii below, keeping the original prediction fixed, the error remains 74–87°. I retained U03 in all reported comparisons.

## Does the sheet estimate decide the outcome?

The [original nine](NINE.md) use regional surface estimates and the [eight additions](CENSUS.md) use a local radius of 0.13 in unscaled panel coordinates. I repeated the calculation with the same estimator at all sites. I filtered the [panel matches](evidence/aircraft/panel-points.json) at ray separation ≥5° and residual ≤1.25 pixels, retained one sample per 0.005-unit cell, and fitted a plane by singular value decomposition with three outlier rejection passes. I projected each traced polygon back onto that plane through its site and recomputed the major axis from area moments. The eight additions reproduce their previous middle-radius axes to within 0.001°. These radii sample different folds and edges. They are sensitivity settings, with no independent reason to select the best result.

| Sheet estimate | Mean withheld error, point | Mean withheld error, parallel | Shift of all-site point from original bearing fit |
|---|---:|---:|---:|
| Original | 21.65° | 19.43° | — |
| Radius 0.085 | 27.72° | 20.74° | 1.54 m |
| Radius 0.130 | 17.82° | 19.17° | 0.14 m |
| Radius 0.180 | 17.65° | 16.84° | 2.17 m |

I also transferred both angular fits to the five [other cockpit outlines](evidence/prediction/outside.csv) without including them in training. In the free frontal placement, the point misses the two roof readings by 40° and 78°. The right screen gap is closer at 5–15°, but parallel directions also match it within 1–7°. The broken glazing, plate and roof still lack a verified second contact. Neither the lower overall error of the parallel comparison nor the successful P10 prediction establishes a physical cause.

## Could a typical bearing predict P10?

I used the same five folds and baseline planes to test a simpler rule after seeing the P10 result. Project the sill reference row onto each local plane, orient the normals consistently, then measure each outline relative to that projected row. Double the angles, average the unit vectors from the training sites, and halve the resulting angle modulo 180°. This treats either end of an axis equally. Predict that one angle at every hidden site. The calculation requires no source point or distances between sites.

Leaving out the P10 group, this rule predicts 42.05° against 42.94° for the point model at P10. The mean absolute errors for P10 alone are 3.80° and 3.65° respectively. For the three-site group they are 4.00° and 4.33°. Across the 17 withheld sites they are 18.64° and 21.65°. The apparent match at P10 therefore has little power to distinguish a specific origin from a common orientation. This exploratory comparison uses the same measurements and gives no probability of either physical explanation. [Per-site results](evidence/prediction/typical.csv) · [Calculation](scripts/typical-bearing.py)

## Audit and reproduction

[All fits](evidence/prediction/fits.csv) · [Per-site errors](evidence/prediction/sites.csv) · [Surface checks](evidence/prediction/planes.csv) · [Frozen predictions](evidence/prediction/replay.csv) · [Aggregate scores](evidence/prediction/scores.csv) · [Code](scripts/prediction.py)

In the CSV files, excluded = none denotes a fit to all sites. Other rows in the sites file report only excluded measurements. The two distance models use the raw multiview centres from the assembly without forcing them onto the reference shell. The reported bearing errors use the projection of the model point at each site. No fit supplies observed straight paths.

Run after the [assembly measurements](ASSEMBLY.md) from the repository root.

```sh
python scripts/prediction.py
python scripts/typical-bearing.py
python scripts/assembly-view.py
node scripts/check-prediction.mjs
node scripts/check-assembly.mjs
node --max-old-space-size=780 scripts/build.mjs
```

The checks recompute all baseline fold errors, independently solve the distance fits and exercise the viewer controls in an offline canvas renderer.
