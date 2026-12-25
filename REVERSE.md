# MH17 | Does the middle mark at P06 go through the exposed metal?

[Follow-up on the fastener rows](ROWS.md) · [Interactive comparison](photo-archive.html#reverse) · [Three marks on the outside](PATHS.md) · [Discrepancies](INCONSISTENCIES.md) · [Photo inventory](evidence/paths/inventory.csv)

**Unresolved.** Two photographs show the back of the same assembly. In both, the estimated location falls on the image of a plate just below a pale curved strip. I cannot identify an opposite rim belonging to the irregular middle mark. A recess, a shadow and an opening hidden by another part remain possible. I have left P06 without a trajectory or a new count of impacts.

## Which photographs show the same part?

I used the 1,024 × 576 working copies from Jeroen Akkermans’s July 23 album. The times below are camera readings. The full-resolution archives stayed in reserve.

| Flickr photograph | Local copy | Time | Visible evidence |
|---|---|---|---|
| [Donetsk 110](https://www.flickr.com/photos/jeroenakkermans/14542021030) | [J012](evidence/paths/J012.jpg) | 13:53:34 | Outside, with three marks exposed inside a torn area |
| [Donetsk 120](https://www.flickr.com/photos/jeroenakkermans/14542229457) | [J058](evidence/paths/J058.jpg) | 13:54:38 | Closer view from behind |
| [Donetsk 121](https://www.flickr.com/photos/jeroenakkermans/14728682365) | [J075](evidence/paths/J075.jpg) | 13:54:42 | Wider rear view four seconds later |

The assembly stands by a concrete post. From the opposite side the broken upright, the long arm with a damaged end, the positions of openings along it and the red paint near the lower break appear in reversed order. Together these support identification of the assembly. They do not identify the back of an individual mark.

I also [searched all 311 derivatives](reverse-screen.csv) for additional views of each face separately. The search compared two masked reference regions to 310 other photos each. For the back, 121 was the only candidate with more than four geometrically consistent matches to 120. The broad search capped the number of features per candidate at 1,300 and can miss genuine overlap. I did not mirror one face and treat similarity in texture as evidence of penetration.

## How accurately can the centre be located?

In 110 the three [outside readings](src/path-readings.json) are (429, 371), **(440, 365)** and (453, 368) pixels, measured right and down from the upper left. For each rear photograph I picked [ten proposed common landmarks](src/reverse-readings.json) on the broken outline, ends, notch and openings. I left P06 and four other checks out of the main fits. The checks are tentative visual matches selected during the same inspection.

For a thin flat sheet viewed by two pinhole cameras, a projective map relates positions on the sheet. I fitted eight coefficients by minimizing squared distances in the rear image. Each map reverses orientation at P06. The real panel is bent, has multiple layers, and P06 lies outside the outline spanned by the ten controls. These are extrapolated search positions. A point on an underlying plate can shift relative to the outer sheet with viewing angle.

| Measurement in rear image pixels | 120 | 121 |
|---|---:|---:|
| Predicted middle (x, y) | (679.04, 287.57) | (501.17, 314.33) |
| Root mean square miss at ten fitted landmarks | 8.38 | 4.47 |
| Largest centre shift when dropping one landmark | 6.65 | 3.96 |
| Gap to nearer projected round mark | **8.15** | **5.74** |
| Miss at P03 | 13.24 | 7.75 |
| Miss at P04 | 1.59 | 1.38 |
| Miss at P05 | 12.13 | 8.95 |
| Miss at the small opening between P02 and P03 | 9.17 | 3.29 |

In each image two or more [check errors](reverse-controls.csv) exceed the gap to the nearer round mark. The dashed circle in the viewer shows the largest check error for scale. It gives no statistical coverage guarantee.

Across [31 fits](reverse-fits.csv), the centre fell within my outlines of the apparent plate or strip in all cases. These variants share readings, so their counts give no probability. Using the other bright spot for C03 in 120 lowers the fitted error from 8.38 to 7.58 pixels and moves the estimate to (674.97, 292.57). Affine fits give larger errors and shift the estimates by 38.05 and 9.25 pixels. No fit establishes which layer is visible at the exact point.

## Two further checks

**Do the two estimates agree?** For the rear pair alone I repeated texture matching without the feature cap and with a lower contrast threshold. Of [127 distinct candidate pairs](reverse-matches.csv), 103 survived a robust fit. Their root mean square residual was 1.33 pixels. Transferring the estimate from 120 into 121 gives (508.02, 311.95), **7.26 pixels** from the direct estimate in 121. Good alignment of rear texture cannot validate a match across the thickness of the assembly.

**Would a hole show as a bright patch?** I [measured distances](reverse-light.csv) to groups of at least three connected pixels, allowing diagonal neighbours. Each colour channel had to exceed 160, 180, 200 or 220 out of 255 in the unadjusted copies. At 180, the nearest group to P06 was 42.99 and 33.35 pixels away. Even at P04, where the two proposed rim matches fit closely, this distance changed from 1.47 to 32.36 pixels. A change in viewpoint can reveal a bright background, a reflection or a shadow. Darkness alone cannot exclude penetration.

The decisive missing observation is a clear view of the **same exposed sheet** from behind with adjacent fasteners identifiable on both faces. A side view with scale would help separate the layers. Even a confirmed hole would require additional evidence to establish a direction.

## Reproduce

[Run the checks](README.md#reproduce-the-measurements) from the project root. The [fit](scripts/reverse.py) uses three local working copies, their hashes and image readings. No reported trajectory, classification, scale or 3D model enters the calculation. [Verification](scripts/check-reverse.py) checks the projections, residuals and pixel thresholds. Only repeating the [album search](scripts/reverse_screen.py) needs the remaining derivatives on secondary storage.
