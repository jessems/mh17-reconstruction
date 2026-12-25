# MH17 | Does the camera fit explain the bulkhead offset?

**Which points locate the camera matters.** In [ABC04](evidence/aircraft/ABC04.jpg), the original prediction places all 13 bulkhead controls too far left by a median of 4.64 pixels. A similar shift survives fitting the camera away from the controls. Removing tracks seen in [H18](evidence/aircraft/H18.jpg), the largest contributor to the original camera fit, reduces the error on the bulkhead while increasing it in the neighboring region. No bulkhead control or selected dark mark sets the camera in any of the new fits.

## Testing an unseen part of the picture

I held fixed the [existing 3D estimates](evidence/nos-front/bulkhead.json) for the 13 controls and three dark marks. Each was constructed from H12, H16 and D609 with the ABC04 mark omitted. I estimated the ABC04 pose and focal length from [automatic feature matches](evidence/abc04/pose-matches.csv) farther left in the picture. For the split, x is the larger of the detected and transferred horizontal pixel positions. The controls start at x = 1131. The same prior aircraft model underlies both steps. This is an internal consistency check.

The table uses x < 950 for fitting and the 37 matches at 950 ≤ x < 1080 for an extra check away from the selected marks. Each error column gives a median Euclidean miss in ABC04 pixels. Horizontal offset is predicted minus measured, so negative means left.

| Camera variation | Fit, 159 matches | Neighboring strip | Bulkhead controls | Horizontal offset |
|---|---:|---:|---:|---:|
| Centred pinhole | 0.63 | 1.51 | 5.03 | −4.92 |
| One radial coefficient | 0.63 | 1.53 | 5.11 | −5.00 |
| Free principal point | 0.56 | 4.04 | 7.50 | +6.06 |
| Both changes | 0.53 | 2.71 | 4.28 | +2.74 |

Letting the lens centre move reverses the horizontal discrepancy here. It also makes predictions worse in the neighboring strip. The centred fit puts 34 of 37 strip matches within four pixels. The free principal point alone puts 17 there. A small fitting error can hide a poor extrapolation.

I repeated all four models at cutoffs 900, 950, 1000 and 1030. Across [16 settings](evidence/plate-camera/fits.csv), the smallest median bulkhead control miss was 4.08 pixels. The validation strip starts at the larger of 950 and the cutoff. The comparison row called `published_fit` is our saved [earlier pose](evidence/abc04/pose.json), which already used matches in the strip. Its strip residuals are in-sample.

## Changing the photographs behind the fit

A track is a point seen in several photographs. I removed every track containing the specified view, even where a different photograph provided the ABC04 match. These [additional fits](evidence/plate-camera/donors.csv) use a centred pinhole with x < 1030. The 13 automatic matches from 1030 ≤ x < 1080 are separate from the 13 manually picked controls.

| Tracks removed | Fitted tracks | Neighboring strip | Bulkhead controls | Three dark marks |
|---|---:|---:|---:|---:|
| None | 181 | 1.31 px | 5.52 px | 5.34 px |
| H12, H16 or D609 | 158 | 1.39 px | 6.22 px | 6.08 px |
| H18 | 31 | 1.61 px | 2.97 px | 1.73 px |

Does the effect simply reflect fewer points? I drew [150 random subsets](evidence/plate-camera/subsets.csv) of 31 distinct tracks from the 181, initializing each fit at the same centred solution. I repeated the same refinement using its 31 tracks without H18. The random subsets produced control misses of 3.28–7.65 pixels, all larger than 2.97. On the adjacent strip, 128 of 150 random subsets did better than the H18 exclusion.

At x < 950 the H18 exclusion leaves 26 points and drops the control miss to 2.31 pixels. One of 150 equal-size subsets does better. The strip error increases from 1.51 to 3.60 pixels. The selections share features, and removing H18 also changes the spatial distribution and the other contributing cameras. These exploratory counts supply no probability that H18 is wrong.

The [marks](ABC04-DAMAGE.md) respond to the same change as neighboring fittings. Their apparent displacement alone cannot identify material movement, a penetration or a fragment direction. I kept the original camera and [trajectory placement](ORIGIN.md). A useful next check would balance feature locations across donor photographs and test the resulting poses against independent measurements around the plate.

## Reproduction

Run `python3 scripts/plate-camera.py` with NumPy, SciPy and OpenCV after the [ABC04](OBLIQUE.md) and [NOS](NOS-FRONT.md) analyses. The [script](scripts/plate-camera.py) uses the original robust camera search on each training set. It keeps the centred model's four-pixel consensus fixed across intrinsic variants, refitting by soft L1 minimization with unit scale. The optional radial multiplier is 1 + k times squared normalized radius, with |k| ≤ 1. Principal-point shifts are bounded by 150 pixels per axis. The bounds are analysis choices. Random draws use seed 41987 and trial −1 denotes the corresponding H18 exclusion.

[Camera parameters and sample IDs](evidence/plate-camera/cameras.json) · [Strip errors](evidence/plate-camera/validation.csv) · [Plate errors](evidence/plate-camera/predictions.csv) · [Donor variants](evidence/plate-camera/donor-cameras.json) · [Donor plate errors](evidence/plate-camera/donor-predictions.csv)
