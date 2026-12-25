# MH17 | Do the cockpit marks predict one another?

[Interactive cockpit](joint.html) · [Workspace](aircraft.html#joint) · [Inventory](evidence/joint/inventory.csv) · [All fits](evidence/joint/fits.csv) · [Per-photo errors](evidence/joint/errors.csv) · [Open issues PHOTO-162 to PHOTO-165](INCONSISTENCIES.md)

**These photographs do not yet locate a shared physical origin.** A point can be fitted to 31 features. On the preferred frontal placement it improves the mean error on those same features by 0.8°. When a whole region is left out, it makes worse predictions than a parallel direction on three of the four regions. The estimated position is sensitive even to a single mark.

> **Later result:** a [corrected fit](PANEL-PLACE.md) puts the panel at 0.54 m per July unit, between the two sizes used here. With the panel there, a shared point and parallel paths fit equally well (21.7° each) and predict hidden regions about equally badly. The advantage reported below for parallel paths came from the old placement. There is still no stable shared point.

[Follow-up on the shape of the openings](OPENING-SHAPE.md) · [Compare P10 and its neighbours](opening-shape.html). A round cut along the fitted bearing predicts much less elongation than we see.

## What was included

The [325 photo records](CENSUS.md) overlap with 51 of the 61 features in the [3D assembly](ASSEMBLY.md). Ten other assembly features and one composite roof streak bring the union to 336. The streak uses two existing endpoints, counted only once for fitting. These are records of marks, controls, gaps and potentially related features. They are neither a physical hole count nor independent samples.

| Use | Records | Basis |
|---|---:|---|
| Orientation trial | 31 | 22 on the July panel, four on the roof, three plate marks and two window gaps |
| Mapped only | 31 | No adopted orientation. Includes S2, whose position is disputed |
| Unplaced July | 77 | 41 with fewer than three views and 36 failing the existing position check |
| Unplaced November | 196 | No verified mapping to these aircraft surfaces |
| Unplaced roof | 1 | Roof-flap failed the position check |

Select a record, then **Locate** to isolate its piece. The full page provides photo crops for all records. Click the photo label to cycle through readings and tap the crop to hide its outline. On the front placement with all sites fitted, the violet ring shows the point after leaving out the selected site. The compact version has one crop per angular site. The 3D surface textures use the [assembly](assembly.html) cameras and the scale is approximate.

The [original 17](PREDICTION.md) contribute 51 readings. The [nine additional roof, plate and window features](ROOF-TEST.md) contribute 29. Some features may be scuffs, gaps, fittings or damage from unrelated processes. To test the widest plausible set I allowed all of them into an exploratory fit. A close directional match cannot classify them.

I reviewed full-resolution July images for [P01](joint.html#P01), [P12](joint.html#P12), [C12](joint.html#C12), [E07](joint.html#E07) and [E09](joint.html#E09). The image digests match the archive catalogue. These five have usable positions but lack the standard trio of outline readings. I traced 17 outlines in alternate combinations of views, excluding the clipped J008 view of P01. The [native crops](evidence/joint/) and [manual vertices](src/joint-rims.json) are retained. Each crop is 288 pixels square. I restored the native crop offset and pixel centre, divided by 2.25 to match the camera grid, and intersected each camera ray with a local plane through the mapped mark. I took the long principal axis of the filled contour on that plane.

Local surface support is sparse. I estimated each of these five normals by fitting a plane to neighbouring **interpolated mesh vertices** within 0.18 July reconstruction units, with checks at 0.13 and 0.23. Mesh vertices reuse evidence and are not independent depth samples. At the middle radius the largest pairwise axis disagreements were 68.3°, 88.2°, 12.9°, 9.5° and 19.7° respectively. P01 and P12 are especially weak. See [all radii and view angles](evidence/joint/additional.csv). Removing all five moves the fitted point 1.52 nominal metres.

## What a bearing constrains

At a location **x**, let **n** be the unit sheet normal and **a** the unsigned long axis measured on it. A proposed point **p** predicts the in-plane component **u** of **v** = **p** − **x**, where **u** = **v** − **n**(**n** · **v**). For the parallel comparison, **v** is one fitted direction for the whole dataset. The error is arccos(|**a** · **u**| / ‖**u**‖). Angles range from 0° to 90°. If the projection vanishes the angle is undefined. The exported fits include the smallest relative projection to flag unstable geometry.

This assumes the photographed long axis follows the projected path, and assumes the reconstructed sheet orientation is relevant to the instant of damage. Neither assumption is demonstrated. Even if both hold, one reading permits a plane of directions with unknown inclination and sign. The gold links in the viewer join the fitted point to the marks by construction. Pink strokes are the observations.

I minimized squared sine of angular error, averaging views within each site and weighting sites equally by default. The parallel and point searches use 95 and 96 starting vectors respectively. The point search allows the parallel limit. I report ordinary mean absolute angles per site in degrees for interpretation. Equal region weighting changes the optimization, while keeping that reporting convention. No published source location or trajectory enters the fit.

## Tests

The nominal frame measures metres aft of the nose, right of the centreline and above the reference datum. Negative values in the first two columns mean forward and left. The frontal placement fits the shared photo landmarks better than the earlier side placement. See [registration checks](ASSEMBLY.md). The following are numerical sensitivity trials, not confidence bounds.

| Frontal trial | Aft | Right | Up | Point error | Parallel error |
|---|---:|---:|---:|---:|---:|
| Original 17 panel marks | 0.21 | −3.10 | 1.48 | 13.8° | 15.1° |
| 26 excluding five mesh estimates | −2.52 | −4.90 | 2.52 | 19.6° | 20.9° |
| All 31, equal sites | −3.73 | −5.69 | 2.98 | 21.2° | 22.1° |
| All 31, equal regions | 4.64 | 4.87 | 1.11 | 24.7° | 26.2° |
| 22 panel candidates plus main roof opening | 61.46 | −3.90 | −27.76 | 18.3° | 18.3° |

Errors in this table apply to the fitted subset. The last trial approaches parallel directions with almost no information about distance. The extra 22-site selection in the viewer excludes the five mesh estimates, round mark, pit, streak and lower speck. This is an exploratory selection.

The original and combined points differ by 4.95 m. The two weighting choices move the combined point 13.61 m across the centreline. Leaving out E05 moves it 8.02 m, omitting the lower plate speck moves it 6.36 m and omitting P10 moves it 0.05 m. The [fits table](evidence/joint/fits.csv) includes all 31 individual omissions.

For each row below I refitted both models to all the *other* regions, then scored the excluded sites. I kept camera, surface and placement estimates fixed. This checks prediction of omitted bearings with shared geometry. It cannot serve as independent photographic replication.

| Region left out | Sites | Point | Parallel |
|---|---:|---:|---:|
| Panel | 22 | 57.9° | 43.2° |
| Roof | 4 | 58.9° | 48.2° |
| Plate | 3 | 53.9° | 50.0° |
| Window gaps | 2 | 4.1° | 21.1° |
| Each site scored once | 31 | 54.2° | 43.1° |

With fixed frontal scale, the pooled errors become 59.8° and 45.9°. The earlier side placement reverses the ordering at 49.8° and 54.9° but fits the frontal landmarks poorly. Neither model gives consistently small errors. The 22 panel features dominate the pooled number.

The windows deserve a separate check. With both gaps excluded, the front point predicts the left gap within 2.1° and the right within 6.0°. I kept that prediction point fixed, refitted each window surface from subsets of its landmarks, and projected the same contours again. With spatial groups left out, the left error reaches 29.8°. Using only two-view guides raises it to 69.3°. The right stays within 5.8–7.2°, while parallel directions give 4.4–4.6°. The [frame checks](evidence/joint/windows.csv) measure sensitivity to those particular subsets. They do not sample all sources of uncertainty.

The most useful new measurement would be a matched physical track through two independently registered layers. A reliable pair would constrain inclination directly and let us test whether a rim's long axis follows that track.

## Reproduction

From the repository root, use the Python environment for the earlier assembly work with NumPy, SciPy and OpenCV. Existing assembly, prediction, census and roof-test outputs are inputs. With the local Flickr archive present the first script re-extracts the new crops and verifies the image hashes. Otherwise the retained crops are used for display.

```sh
OPENBLAS_NUM_THREADS=1 python scripts/joint.py
python scripts/joint-check.py
python scripts/joint-view.py
node scripts/check-joint.mjs
node scripts/build.mjs
```

The viewer test uses @napi-rs/canvas. The [model](evidence/joint/model.json) stores July panel positions and directions in their local frame, transformed by the selected pose at display time. Other features and fitted points are already in the aircraft frame. The [inventory](evidence/joint/inventory.csv) distinguishes location views from the views used for bearings. Earlier catalogues and their selection criteria remain unchanged.
