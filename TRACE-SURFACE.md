# MH17 | Does the stripe follow the nearby sheet?

[Path tests](aircraft.html#trace) · [Stripe reconstruction](TRACE.md) · [Photograph register](evidence/trace-surface/sources.csv) · [Code](scripts/trace-surface.py)

**The stripe beside P11 runs nearly parallel to the surrounding surface.** Its inclination to the earlier plane through 13 round centres is 8.57°. Measuring the local surface using texture on either side of the stripe gives a line-to-plane angle of **0.99°**. The local fit excluded the stripe from every image.

This explains how a feature on a bent panel could have most of the measured tilt. An object moving nearly tangent to the panel could also leave a feature with this orientation. Depth alone cannot establish that the stripe is a scratch, that it connects to P11 or that anything travelled along it.

## How close is it?

The [four source crops](evidence/trace-surface/sources.csv) are wider than the earlier P11 detail crops. See [J007](evidence/trace-surface/J007.png), [J012](evidence/trace-surface/J012.png), [J015](evidence/trace-surface/J015.png) and [J014](evidence/trace-surface/J014.png). In J007 the pale stripe runs roughly from (317, 336) to (449, 371). The narrower region measured earlier spans stations 0.344 to 1.260 along the fitted line. A spacing is the median of the three successive separations along the reference row. No conversion into millimetres is available.

| Station along stripe | Depth behind 13-centre plane | Depth behind local plane | With J014 added to local surface fit |
|---|---:|---:|---:|
| 0.35 | 0.0462 | 0.0165 | 0.0194 |
| 0.65 | 0.0909 | 0.0113 | 0.0131 |
| 0.95 | 0.1356 | 0.0062 | 0.0068 |
| 1.25 | 0.1803 | 0.0010 | 0.0005 |

Each column measures perpendicular distance to its own plane, in reference spacings. Positive means behind the plane, farther from the front cameras. The first plane is the earlier coordinate reference. The second models nearby texture and has a median absolute residual of 0.0074 spacing across 70 accepted patches. The third uses 59 patches, gives a 0.0102 median residual and makes a 1.20° angle with the stripe.

The last few thousandths are not resolved. Keeping the local plane fixed while [leaving one photo out of the stripe fit](evidence/trace-surface/linecheck.csv) changes the gap at station 1.25 from −0.0074 to +0.0058 spacing. The sign reverses. At 0.35 the same test gives +0.0086 to +0.0326. A slightly recessed near end remains possible. Curvature between the sampled flanks and small shifts in which bright pixels were chosen are alternative explanations.

## How the comparison was made

1. The [previous line](evidence/trace/model.json) provides a region to exclude and coordinates for reporting. Its fitted endpoints are A and B. Define u along B − A, v perpendicular to u and parallel to the 13-centre plane, and w perpendicular to both, toward the front cameras. Report positions relative to A as t along u, g across v and h along w. The stripe line has g = h = 0.
2. Exclude a corridor in **every** photo around the projected A–B segment. The main half-width is 8.6% of its projected length plus 2 px to protect against interpolation. Extend the ends by 12% and 10% of the length plus 2 px. Reject an entire patch at any trial depth where even one pixel would use a masked area. The larger-mask test uses 12.5% plus 2 px. The [mask check](evidence/trace-surface/mask.csv) places all 235 earlier peak pixels and their horizontal averaging neighbours inside the excluded region. Position and masking still depend on the earlier study.
3. Cast J007 camera rays through the native pixels onto planes parallel to the **13-centre reference**, stepping through depths −0.450 to +0.250 in increments of 0.005 spacing. Keep the reference image fixed. For every trial sample J012 and J015 at the corresponding projections after lens correction, with J014 added for a separate comparison. The sampling planes use the original round-centre orientation throughout. No plane based on the stripe slope is used for the image search.
4. Every seventh J007 row and column inside the search area, compare the reference and projected 19 × 19 patches by normalized correlation. Require grey-level standard deviation above 5 in J007, a mean score above 0.62 and each individual score above 0.40. Reject a peak within 0.01 spacing of the depth limits. Require an available alternative more than 0.045 spacing from the selected depth and a score advantage above 0.04 over the strongest such alternative. These exploratory thresholds select distinct peaks, with no guarantee of a physical match. The [471 retained candidates](evidence/trace-surface/patches.csv) cover the wider search area.
5. Fit h = c + s(t − 0.8) + r g to the candidates with 0.10 < t < 1.50 and |g| < 0.50 spacing, using a soft L1 loss with scale 0.015. For the main fit c = 0.00879, s = −0.01730, r = 0.09435. The angle is the arcsine of the absolute dot product between the plane's unit normal and u. The signed gap at each station is (c + s(t − 0.8)) divided by √(1 + s² + r²). The main [fit row](evidence/trace-surface/fits.csv) uses mask 0.086, window 19, targets J012+J015, halfwidth 0.5, balanced 0, omitted −1.

## Where this could fail

**Uneven texture.** The main fit uses 13 upper and 57 lower patches. The 19 px windows overlap on the 7 px grid. Counts do not measure independent observations. The grey upper side has relatively few high-contrast features, and the lower side could draw the plane toward its shape.

**Dependence on the fitting region.** All 72 full-area combinations put the four sampled stations inside the convex hull of the selected patch centres in t,g coordinates. Those combinations use two mask widths, three window sizes (15, 19, 23), two camera sets, three reach choices (0.5, 0.7, 1.0 spacing across) and either equal patch weights or equal total weight on each side. Line-to-plane angles range from 0.02° to 1.37°. The largest absolute gap over all four stations is 0.0384 spacing. Dropping one quarter of the length in turn raises the maximum angle to 3.77° and maximum absolute gap to 0.0479. Some of these tests extrapolate, indicated by the inside flags. [Eight tests](evidence/trace-surface/skipped.csv) lacked at least three patches on each flank. The [352 retained fits](evidence/trace-surface/fits.csv) are correlated sensitivity checks. They cannot supply probabilities.

**A plane breaks down farther away.** I separately [picked 15 features](src/trace-surface.json) by eye in J007, J012 and J015. [Ten fit within 2.5 original pixels](evidence/trace-surface/marks.csv) in all three images. Five fail, with the worst miss over 30 px. The pale speck immediately below the stripe (whiteBelow) misses the local surface by 0.0033 spacing. The candidate spot above its far end (spotFar) misses by 0.0598. Beyond the fitted length, darkFar and brightFar miss by 0.153 and 0.187. Those [contradictions](evidence/trace-surface/comparison.csv) can reflect bending, relief, changing appearance or mismatches. The manual readings use the same pictures and may share texture with the patch estimates. They are a check on individual correspondences, not a separately calibrated surface.

**No measured metal inside the opening.** All the input texture is outside the stripe mask. We interpolated across that mask. The result describes the stripe region in the present damaged state. Extending the local plane toward the rim or through the void would add a new assumption. The calculation provides neither a verified penetration direction nor the pre-damage shape.

## Reproduction

Run from the project root using NumPy, SciPy, OpenCV and Pillow. The archive argument re-extracts all four native crops after checking the full JPEG hashes. Leave it out to use the saved crops.

```sh
python scripts/trace-surface.py --archive /path/to/2014-07-23-site-aff182ac595a.zip
```
