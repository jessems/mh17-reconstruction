# MH17 | Can two views predict the same bright spot in a third?

[Original-file follow-up](NATIVE.md) · [Interactive three-view check](photo-archive.html#three) · [Next test of the dark patch](RELIEF.md) · [Earlier gap test](GAP.md) · [Discrepancies PHOTO-31 to PHOTO-35](INCONSISTENCIES.md)

**The bright stretches can line up even when their visible ends disagree.** In photo 111 a line predicted from 110 and 114 passes within 1.82 pixels of all six selected spots. But the last bright pixel in each view fails a more specific test. If the last pixels in 110 and 114 show the same fixed point, the predicted position in 111 misses its last selected pixel by **6.80 pixels**. Nine nearby checks miss by at most 2.00 pixels.

I would not use those three lower pixels to triangulate an endpoint. A reflection can fade, another surface can obscure part of a detail, or the selections may follow different features. The test does not distinguish those explanations or establish what crossed the aircraft skin.

## Two questions with different answers

I used the earlier [list of peaks](streak-peaks.csv) next to the warmer streak at P06. “First” and “last” mean top and bottom in the selected rows. They imply no travel direction. Each row in the table tests one image using the other two. All distances are in the tested photograph's working pixels, apart from the final column.

| Tested photo | First point miss | Last point miss | Worst of nine check points | Farthest peak from predicted line | Larger input error for last point |
| --- | ---: | ---: | ---: | ---: | ---: |
| [110](evidence/paths/J012.jpg) | 0.75 | 0.60 | 2.73 | 1.08 | 4.85 |
| [111](evidence/paths/J007.jpg) | 1.26 | 6.80 | 2.00 | 1.82 | 1.04 |
| [114](evidence/paths/J008.jpg) | 1.74 | 9.19 | 7.44 | 4.40 | 2.08 |

**Point test.** Under a pinhole camera model, each selected pixel defines a line of sight. The two input lines can miss each other. I found the projective 3D point minimising the sum of squared image errors in those two views and projected it into the third. The third reading plays no part in fitting that point. For 111 the lower prediction is (79.85, 401.45) versus (82, 395) observed. A small miss in 110 is misleading because fitting its two input readings already requires a 4.85-pixel miss in one of them. [Point results](three-checks.csv)

**Line test.** I fitted horizontal position against row for each input stretch. An image line defines a plane through its camera centre. The two planes intersect in a 3D line. I projected that line into the remaining picture and measured perpendicular distances from the peaks. This allows a spot to fall anywhere along the line. It cannot establish an endpoint, even with zero error. Point and line errors are different quantities. The predicted line for 111 misses by up to 3.71 pixels when fainter peaks are included. [Line results](three-lines.csv)

## What changes the result?

- **Selection.** Lowering the prominence cutoff from 30 to 15 moves the last selected pixel in 111 to (83, 398). The miss falls to 4.67 pixels. I also examined six more rows beyond each old search box, looking at the fitted column and its two neighbours. In 114 the very next row contains a peak at (576, 207) with prominence 42. Using that point instead of (575, 206) increases the original miss in 111 to 7.70 pixels. [Extension samples](three-extension.csv)
- **Pixel placement.** I shifted the two input positions in 110 and 114 independently by −1, 0 or +1 pixel in each axis. Across 81 combinations the lower miss in 111 ranges from 5.60 to 9.33 pixels. The upper miss ranges from 0.24 to 4.63. This holds the target pick and cameras fixed. [Sensitivity table](three-shifts.csv)
- **Camera fit.** Across eight fits, the main lower miss in 111 ranges from 6.34 to 7.44 pixels. Each exceeds the worst of its own nine checks. The fits share photographs and many reference points. These ranges describe sensitivity to modelling choices.
- **Which spots to pair.** I tested every triple from the original upper groups, then every triple from the lower groups. I compared both the larger input error and the third-view miss with the corresponding maxima for the nine landmarks, always predicting 111. In the main fit 55 of 84 upper triples and 0 of 40 lower triples meet both limits. The nearest lower result meeting the input limit is 2.18 pixels away, just beyond 2.00. Three alternative fits allow two to six lower triples. These empirical limits cannot exclude all lower matches. [All 992 tests](three-triples.csv)

## Where the geometry comes from

The three 1,024 × 576 working copies are Jeroen Akkermans’s Donetsk [110](https://www.flickr.com/photos/jeroenakkermans/14542021030), [111](https://www.flickr.com/photos/jeroenakkermans/14726319534) and [114](https://www.flickr.com/photos/jeroenakkermans/14542042599). Coordinates count from zero at top left. [Hashes and camera times](evidence/paths/inventory.csv) · [Original selections](STREAK.md)

I assumed the surrounding matched details were stationary between pictures. Camera calibration and lens distortion are unknown. I excluded keypoint centres inside the three [detail boxes](src/streak-readings.json) and within 12 pixels of each check point. The checks are the middle and right marks, an upper landmark and six positions below. Descriptor patches may extend beyond excluded areas. The readouts were chosen after inspecting the images. This was a consistency test, with no blind selection.

I matched square-root normalised SIFT descriptors through 110, with contrast threshold 0.018, distance ratio 0.78, distinct rounded locations and one-pixel MAGSAC fundamental matrix fits. I tried five horizontal scales for matching 114, from 1 to 2 in steps of 0.25, to accommodate foreshortening. All coordinates return to the working frame before geometry is fitted. The intensity tests use unwarped pixels.

The original-scale pairs initialise three projective cameras. Of 216 [candidate observations](three-detections.csv), one missed its initial prediction in 114 by 649.61 pixels and disrupted optimisation. I excluded initial misses over 20 pixels after seeing that failure. Any cutoff from 10 to 100 removes the same one. The main fit uses 71 distinct matches seen at two or more scales, grouped by the identical 110 and 111 features and taking the median position in 114. Alternatives use each scale separately, all 92 distinct matches and 36 seen at three or more scales.

I refined the [camera matrices](three-cameras.csv) and [matched points](three-training.csv) together with a soft L1 loss on image residuals. The main fit's median training error is 0.22 pixels. The nine checks give a better indication of local limits. Projective coordinates have no calibrated metre scale or physical angles. No aircraft dimensions, report interpretations, drawn trajectories or full-resolution originals enter the calculation.

[Reproduce the fit](scripts/three_views.py) and [verify it independently](scripts/check-three.py) using the [build instructions](README.md#reproduce-the-measurements). The check uses optimal two-image correction from the stored cameras and triangulates the corrected matches. It also verifies the line planes, training residuals and the original green-channel samples. Agreement checks the calculation. The identity of the physical detail remains open.
