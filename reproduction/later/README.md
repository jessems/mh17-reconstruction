# Replicating the later view

Start with [the question and photographs](../../LATER.md). Use the Python 3.11 [geometry environment](../requirements-geometry.txt) from the project root.

## Which readings matter?

[Design](design.json) · [Image readings](readings.csv) · [Earlier 2D inputs](../rear/points.csv) · [Photograph register](../photos.csv)

The view, role and label identify each row. Read x to the right and y down from the centre of the first pixel of each PNG in [photos](photos). The native JPEG crop runs from left and top inclusive to right and bottom exclusive, given by `ltrb`. The catalogue records camera files by their SHA-256. In the crop register `rgb_sha256` hashes decoded row-major red, green, blue bytes, without the file header.

| Role | Reading | Where it enters |
|---|---|---|
| control | 17 corresponding centres across J016 | Fit the long-lens camera. See [the early view](../rear/photos/J015.jpg) and [the viewer](../../index.html#/story/later) |
| sill | Five consecutive screw centres in J012, J015, J014 and J016 | Estimate a local shift after fitting the camera. S4 is the fourth screw after the dark pair at the left in J015. One alternative includes all five in the camera fit |
| mark | Three manually chosen centres in each of nine photographs | Colour discs. J016 also supplies the withheld positions for scoring |
| No reading | J011 | Inspect scene and focus only |

To test dependence on the hand readings, give someone the unlabelled PNGs, a description of the features and a blank copy of the CSV with x and y removed. Record ambiguities before opening the annotated viewer. A person who has already seen the overlays has different information. Keep both versions and compare the tables.

```
python reproduction/run.py later --check --work first
python reproduction/run.py later --check --readings my-readings --work second
python reproduction/compare.py second/later/run.json --against first/later/run.json
```

The alternate folder needs both design.json and readings.csv. For example, moving the J016 hand centre by a few pixels should change its score. The projected positions, the shift and the green patches obtained from the full box should stay fixed. Early **mark** readings in this CSV set the comparison discs. The early 3D locations use the existing traced polygons separately.

## Image calculations

[Input checks](inputs.py) verify ten crops or extract them afresh from JPEGs using `--originals`. EXIF sampling code 1 denotes 4:2:2 in Pillow. Red, green and blue are encoded image values. There is no raw sensor file, linearisation, physical brightness calibration or independent measurement of illumination.

[Measurement](measure.py) counts inside a disc at each mark of radius 0.10, 0.16 or 0.23 times the P10-to-P11 separation in the same photo. Include pixels on the circle. The reference band extends from over 0.24 to 0.30 times that separation. For the alternative adjustment multiply red and blue by their own gain so each band's median equals its green median. Leave green alone. Use floating point without clipping. The band can contain coloured material.

The J016 search rectangle has 20,250 native pixels. The green score is G minus the larger of R and B. Test cutoffs 5, 8, 10 and 15 inclusively. A separate test selects an arithmetic mean **below** 50, 80, 100, 120 or 140. For added blur, convolve each channel separately with a Gaussian at integer standard deviations 1 through 5 pixels, with real surrounding pixels to four standard deviations. The filter operates in encoded RGB space. Threshold before rounding. Rounded PNGs are for display. Components use eight neighbours, including diagonals. Sort retained groups by x then y of their mean pixel centre. Rows of [runs.csv](../../evidence/later-check/runs.csv) include both endpoints. Every group of at least eight pixels is retained.

The [windows](../../evidence/later-check/windows.csv) are automatic display crops for the nine frames and a fixed inspection crop in the blurred companion. The area shown in **Pixels** comes from the full designated search rectangle. Neither selection changes the original PNGs.

## Location calculations

[Geometry](geometry.py) imports the [front fit](../rear/measure.py) and [projection functions](../layers/cameras.py). The earlier coordinates use a 1024 by 576 corner origin. A native integer reading in a crop becomes `(reading + offset + 0.5) / 4.5`. The earlier focal length assumption is 654 working pixels and the principal point is (512, 288). The five earlier views are J012, J007, J015, J014 and J010. The base solution fixes scale by setting the first point's depth in the first view to one. No aircraft dimensions are needed.

Estimate 3D centres and cameras by minimising reprojection errors. The early input audit checks that the 375 recorded 2D rows, including other groups unused by this study, derive from the earlier image readings. With the early cameras fixed, triangulate the extra positions from the available early readings. Use only 17 other landmarks for the J016 pose. Project onto the **native** crop, centred at (693.5, 425.5). Initialise with SQPnP, then minimise pixel residuals using SciPy soft L1 with scale three pixels. Report radial error as the Euclidean distance in the image. The five screw offsets use the median separately on each axis.

The [51 settings](../../evidence/later-check/fits.csv) comprise the main fit, 11 other focal length and radial coefficient pairs, 13 early landmark omissions, 17 late landmark omissions, 2 later focal length changes of 10%, squared loss, one pose including the screws and five omissions of one screw from the shift. If an early landmark is withheld, its position can still be triangulated after the early cameras have been fixed. Combine each setting with both supplied trace sets and the centres of the polygon area and bounding box. No correspondence to an individual material particle is implied by these centres.

The small round features come from [the separate close-up readings](../../src/cockpit-damage.json). Project all 13 from three early views. Their score subtracts mean brightness within two native pixels of the prediction from mean brightness more than four and at most six pixels away. Seven earlier edge tips are also projected for inspection. They do not contribute to the contrast score.

[Verification](verify.py) recomputes perspective division, target errors, offsets and permutations from the saved [camera file](../../evidence/later-check/cameras.json), allowing two hundred-thousandths of a pixel for stored decimal precision. With `--images`, it recounts unsmoothed disc and box measurements with Pillow and a separate flood fill, and checks the display crops. The verification shares the camera solution. It checks the arithmetic without establishing that the underlying matches are correct.

## Optional discovery search

[Search script](search.py) · [All results](../../evidence/later-search/search.csv) · [Catalogue and archive instructions](../../FLICKR.md)

1. Prepare the 311 full frames at a maximum dimension of 1024 pixels. Validate every working JPEG against its registered digest. Use the four references J012, J075, J015 and J014. Skip identical IDs.
2. Decode to grey. Request 1,900 SIFT features with contrast threshold 0.035. L1 normalise and take the square root of each descriptor. Keep the nearest match when its Euclidean distance is under 0.78 times that of the runner-up.
3. For at least six matches estimate a homography using RANSAC, four working pixels, at most 500 iterations and confidence parameter 0.995. This is an exploratory planar screen on a bent surface. Repeated features, background structure and nearby objects may support a fit.
4. Mark pairs with at least nine inliers and both rounded convex hull areas over 500 working square pixels for visual review. The rule was chosen while exploring these photographs. It supplies no detection probability.

```
python reproduction/later/search.py --originals path/to/albums --out first-search --check
python reproduction/later/search.py --reduced path/to/flickr --out second-search --check
```

The first route verifies the original JPEGs and regenerates the working versions in memory. The second uses the working files created with `photos.py --reduced`. One route is sufficient. The script checks exact agreement with the saved rows. Different releases or builds of the vision libraries may change weak matches. Keep the new results if a comparison fails. Only the small selected set of photographs is needed by `run.py later`.

Photographs by Jeroen Akkermans, [23 July 2014](https://www.flickr.com/photos/jeroenakkermans/albums/72157645471359080/), [CC BY-NC-SA 2.0](https://creativecommons.org/licenses/by-nc-sa/2.0/). The PNGs are crops. The files named box-1 through box-5 also include the specified additional blur.

## Could one point show through P11 twice?

[Question and limitations](../../SHARED-POINT.md) · [Calculation](visibility.py) · [Second calculation](check_visibility.py) · [Inputs to the second calculation](../../evidence/later-check/slot-models.json) · [Results](../../evidence/later-check/slot-bounds.csv)

1. Use native pixel centres within the two large PNG crops. Add (531, 711) for J015 or (1610, 870) for J016 to recover coordinates in the JPEGs. Fill the [J015 polygon](../../src/cockpit-damage.json) with OpenCV, erode with a 5 by 5 square and select G − max(R, B) ≥ 8. Its 271 pixels are the [earlier selection](../../evidence/rear-slot/pixels.json) translated by (+39, +289) between crops. In J016 take the unsmoothed green runs from the box search. Midpoints at x ≥ 100 give the right group (51 pixels). The remaining 96 pixels give the deliberately different pairing. The division is a choice made after seeing the two groups.
2. Vary the green cutoff in both photos to 5, 10 or 15, or vary only the J015 inset to zero or three pixels. The last alternative pairs the complete J015 outline with the J016 runs on the right where the mean of R, G and B is below 140. Preserve separate runs even on the same row.
3. Fit a plane to the 13 round features. Use their centroid as the origin, positive Z pointing away from the cameras and X along the projection of r1 to r4 onto this plane. Y completes a right-handed frame. Each axis uses the median of the three consecutive 3D spacings r1 to r4. Of the 51 camera settings, 43 allow the straight lines needed here. Eight with nonzero radial distortion are excluded. Repeat the main plane fit 13 times, each time omitting one feature from the plane but retaining the spacing rule.
4. Each integer matrix in `slot-models.json` is a 3 by 4 projection multiplied by a billion and rounded. Multiply by the column (X, Y, Z, 1). With a positive third result, divide the first and second by the third to obtain the two pixel coordinates. The scale factor cancels. Use `early` for J015 and either `raw` or `sill` for J016. The latter adds the screw correction.
5. A run [a, b, c, b] covers x from a − ½ to c + ½ and y from b − ½ to b + ½, including all borders. Expand each side by the specified allowance for that view. Multiply both limits for each axis by the positive projection denominator to give four linear inequalities in X, Y, Z. Test every pairing of strips and combine only overlapping or touching depth intervals. Keep any gaps.

### Work through one pair

Take the `main`, `sill`, `green` row with both allowances zero. There are 31 × 11 = 341 pairs, of which 62 allow a point. The largest Z comes from strips 14 and 10 (counting from zero). Try (1.989936566, 1.402909921, 0.161308881) in the two matrices. Allow two millionths of a pixel for the saved precision.

| Photograph | Strip | Permitted x | Permitted y | Projection |
|---|---|---|---|---|
| J015 | [517, 661, 524, 661] | 516.5 to 524.5 | 660.5 to 661.5 | (524.5, 660.5) |
| J016 | [130, 435, 137, 435] | 129.5 to 137.5 | 434.5 to 435.5 | (131.004562, 435.5) |

This example shows that one point fits. To check that none can lie further back, run the following from the root with Python 3.11 alone.

```
python -S reproduction/later/check_visibility.py evidence/later-check --full
```

The first method enumerates corners of the allowed region. The second uses Fourier–Motzkin elimination to remove X and Y from the inequalities, then compares exact fractions for Z. It tests 142,810 strip pairs across 416 settings. There are 410 recorded extremal points. The six settings with no J016 pixels have no depth result. Both methods use the same rounded matrices and pixel choices. Agreement tests the bounds under those choices. It cannot establish a match, the identity of a material or the history of the opening.
