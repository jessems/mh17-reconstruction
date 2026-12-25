# MH17 | Does the dark patch at P06 sit below the surrounding surface?

[Original-file follow-up](NATIVE.md) · [Interactive comparison](photo-archive.html#relief) · [How the cameras were fitted](THREE.md) · [Discrepancies PHOTO-36 to PHOTO-39](INCONSISTENCIES.md)

**The photographs leave the depth of the patch unresolved.** The centres I originally marked appear to shift relative to the surrounding material as the camera moves. Yet the right edge stays much closer to the surrounding marks. I cannot identify the same physical point inside the dark area in all three photographs. That prevents me from using the apparent shift to establish a hole, a second contact or a direction of travel.

In the viewer, watch the coloured edge relative to the white dashed column. Press **Align centres**. The pink circles now coincide, but the edges spread out. **Hide marks** shows the underlying pictures. **Context** returns to the original viewpoints and shows the reference marks in white. **Centre picks** and **Dark pixels** use unwarped close-ups.

## What the images contribute

I used only the 1,024 × 576 copies of three photographs taken by Jeroen Akkermans on 23 July 2014. The original Flickr files remain in reserve. Pixel centres have integer coordinates, starting at the top left.

| Flickr photo | Working image | Left round mark L | Middle pick M | Right round mark R |
|---|---|---:|---:|---:|
| [110](https://www.flickr.com/photos/jeroenakkermans/14542021030) | [J012](evidence/paths/J012.jpg) | 429, 371 | 440, 365 | 453, 368 |
| [111](https://www.flickr.com/photos/jeroenakkermans/14726319534) | [J007](evidence/paths/J007.jpg) | 71, 409 | 87, 403 | 111, 408 |
| [114](https://www.flickr.com/photos/jeroenakkermans/14542042599) | [J008](evidence/paths/J008.jpg) | Unassigned | 581, 205 | 597, 209 |

The middle observations are the [earlier hand selections](src/path-readings.json) and [additional view](src/row-readings.json). “Centre” names the selected pixel. The dark patch has an irregular outline and no unique geometric centre. I retained all three picks. I could not confidently match L in 114 and used only its other two readings. [Image hashes and times](evidence/paths/inventory.csv)

## 1. Can one point on a nearby plane explain the picks?

A stationary point on a flat surface has a predictable image position in each camera once the surface and the point's position on it are fixed. I compared two fits. One allows the point to move freely in projective 3D. The other restricts it to a plane through nearby features. Both minimise the sum of squared image distances in all available views. The unrestricted point has one extra degree of freedom. A smaller error alone would be expected.

I estimated the plane from L, R and the three closest marked sites in the lower rows, R1, L2 and R2. These provide 14 image observations. They span the area laterally and below. M never contributes to the plane. To check the approximation, I removed each reference site in turn, refitted the plane to the remaining four and tested how well a single point on it could fit the omitted site's observations.

| Main fit | Photo 110 | Photo 111 | Photo 114 |
|---|---:|---:|---:|
| Best point on the plane, x and y | 440.62, 364.68 | 91.52, 402.18 | 576.47, 206.83 |
| Distance from the original pick in that photo, px | 0.70 | 4.60 | 4.89 |

The worst miss for the free point is **0.53 px**. The individual worst misses when holding out L, R, R1, L2 and R2 are 0.49, 0.56, 0.86, 0.72 and 0.86 px. The error for M exceeds those five checks by a wide margin. Omitting any one of the five reference sites leaves its maximum error between 4.58 and 5.25 px. Across the eight [camera fits](three-cameras.csv) with all five sites, it ranges from 4.79 to 4.99 px.

**If the three picks identify a fixed physical point**, the local plane fits it poorly. The other marks are easier to locate than the middle of a dark patch, so their errors provide a comparison and cannot serve as a formal uncertainty bound. All three views contribute to each point fit. The checks exclude a site from plane estimation, with no camera held out.

## 2. Does the edge move with the centre?

I mapped the pictures to the coordinate system of 110 using the plane fitted above. The middle picks land at horizontal coordinates 440.00, 437.91 and 443.59. Their spread is 5.68 px in the common frame. This is a horizontal range after alignment. The previous 4.89 px is a distance from a best-fitting point in an original image.

The transition from dark to green on the right is visible in each view. I chose the search window after inspecting the photographs. For each row, I sampled green values along columns 441 to 451 in steps of 0.025 px using bilinear interpolation in the working images. I took the last crossing from at most 100 to above 100 on a 0–255 scale, interpolating between adjacent samples. Subpixel sampling makes the calculation repeatable without adding optical detail.

I measured the range of the three horizontal crossing positions. Then I translated each aligned image horizontally and vertically to place its centre pick at (440, 365) and repeated the same scan. This shift tests whether the visible pattern moves together locally. It does not fit another physical plane.

| Row in 110 | Edge spread with nearby marks aligned, px | Edge spread with centres aligned, px |
|---:|---:|---:|
| 361 | 2.34 | 4.92 |
| 362 | 1.73 | 4.50 |
| 363 | 1.37 | 5.11 |
| 364 | 1.34 | 4.70 |
| 365 | 0.81 | 4.51 |
| 366 | 0.40 | 5.28 |
| **Median** | **1.36** | **4.81** |

The centre alignment changes which pixels are sampled. As a check, I also kept the exact same crossings and shifted them only horizontally by the centre offsets. The median spread increases to **4.32 px**. The choice of registration matters even with the sample positions fixed.

**Exceptions.** I repeated the calculation for green cutoffs 80, 90, 100, 110 and 120 under eight camera fits. The nearby marks give a narrower spread in 237 of 240 comparisons. The three reversals occur at 120 on row 361 for fits `width1` and `width1.25`, and row 365 for `width1.25`. In each case 114 has two upward crossings and the last is beyond column 450. Taking the first crossing instead removes those reversals and introduces eight others, all at 90 on row 366. Even in the main test, 114 has two crossings on row 366 at 100. [All scans and crossing counts](relief-edges.csv)

The rows, thresholds and fits reuse pixels. The count cannot be converted into a probability. A brightness boundary could follow material, a shadow or an occluding edge. The test measures alignment and cannot decide which surface produced the light.

## 3. Could the same plane still yield dark pixels in every photo?

Yes. I projected each of the 169 integer locations in a 13 × 13 square centred on M in 110 into the other two photos on the nearby plane. With a green value of at most 40 in each view, **12 locations** pass in the main fit. Changing the threshold to 30, 35, 45 or 50 yields 3, 5, 20 or 30 locations respectively. Green is a convenient contrast channel here. Its values depend on lighting and exposure.

| Example in 110 | Projected into 111 | Projected into 114 | Green in 110, 111, 114 | Fits passing at 40 |
|---|---|---|---|---:|
| 441, 365 | 92.07, 402.70 | 577.20, 207.47 | 28.0, 33.5, 38.0 | 5 of 8 |
| 438, 364 | 87.47, 400.82 | 572.01, 206.06 | 31.0, 27.6, 22.0 | 8 of 8 |

I chose the first example for its proximity to the original pick in 110 and the second as one of five grid locations passing across all eight fits. They illustrate ambiguity. A projected point could land on unrelated dark material in another photo. Neither example replaces the old picks or establishes a surface match. [All projected samples](relief-dark.csv)

## 4. How much does the reference surface matter?

| Reference sites | Plane fit RMS, px | Largest miss at M, px | Largest omitted-site error, px |
|---|---:|---:|---:|
| Nearby five | 0.47 | 4.89 | 0.86 |
| Nearby without L | 0.48 | 4.96 | 11.99 |
| Nearby plus the upper mark U | 0.58 | 4.25 | 1.71 |
| L, R and the six lower sites | 1.17 | 3.32 | 3.00 |
| Six lower sites alone | 1.11 | 1.20 | 3.58 |

RMS here is the square root of the mean squared two-dimensional error at the fitted sites. The six lower sites are R1, L2, R2, L3, R3 and L4. Their plane brings M closer while missing its own omitted sites by more. In the fit without L, dropping L2 leaves R, R1 and R2 nearly in a line. In 110 their x coordinates are 453, 459 and 462. They give little leverage across the panel. The 11.99 px miss at L2 is a warning about extrapolation. [Plane fits](relief-planes.csv) · [Omitted-site results](relief-checks.csv)

## Reproducibility and limits

The earlier [three-view fit](THREE.md) provides projective cameras from image features outside the tear crops. The main fit, `repeat`, uses 71 matched details. It assumes an approximately rigid scene and pinhole projection. The calculation uses no cockpit coordinates, inferred fragment paths or published interpretation of the damage.

In the stored coordinates a point is `X = (u, v, 1, t)`. In 110, `x = 400u + 512` and `y = 400v + 288`. A plane in this chart has `t = au + bv + c`. I optimised the three plane coefficients and each reference site's two coordinates jointly, keeping the cameras fixed. Every observed image coordinate has equal weight. Projection multiplies X by the stored camera matrix and divides the first two components by the third. Substituting the plane equation gives a mapping from each pixel in 110 to each other image. These cameras preserve incidence but provide no calibrated depth scale. I assign no distance or front-to-back ordering to the fitted points.

Run [the measurement script](scripts/relief.py) and [the independent check](scripts/check-relief.py) from the project root after preparing the earlier camera fit, as in [the build instructions](README.md#reproduce-the-measurements). The check reads the original marks, fits points separately, verifies the plane residuals and slopes of the error function, and resamples the image pixels independently. It also checks both edge selection rules and the viewer data.

The next useful observation would be a distinctive corner on the apparent inner surface visible from another angle, with nearby reference features surrounding it. That would test whether the apparent depth persists when the point can be identified without relying on darkness.
