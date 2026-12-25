# What happens at the lower end of the P10 arc?

**The raised boundary approaches the surrounding sheet. Whether it joins the sheet remains unresolved.** Just below station 38 the dark shape narrows into a rounded end in J007 and J012. In J015 and J014 the last visible feature is a thin seam against grey detail. The darker area in J008 has a blunter corner. No fastener or junction repeats clearly in all five photographs.

| [J007](evidence/skin-map/J007.png) | [J012](evidence/skin-map/J012.png) | [J015](evidence/skin-map/J015.png) | [J014](evidence/skin-map/J014.png) | [J008](evidence/skin-map/J008.png) |
|---|---|---|---|---|
| ![Narrowing arc](evidence/arc-end/J007.png) | ![Round termination](evidence/arc-end/J012.png) | ![Thin dark line](evidence/arc-end/J015.png) | ![Diffuse end](evidence/arc-end/J014.png) | ![Blunt corner](evidence/arc-end/J008.png) |

The enlargements repeat each native pixel five times in each dimension. Station 38 is near the horizontal centre, 30 original pixels from the top. The [July photographs and coordinates](evidence/skin-map/sources.csv) are from Jeroen Akkermans. The coordinates below use native pixels in the linked source crops.

## Do the lowest dark pixels agree?

I projected [station 38](FIVE.md) at +0.202 mark spacings using the July cameras and the local J008 correction from the varying texture fit. Around each rounded projection I searched from 11 columns left through 7 right and from the centre row through 22 below. At a grey cutoff of 80 I recorded the last row containing a darker pixel and the mean x of those pixels.

| View | Station 38 | Lowest dark pixels | Last row at cutoffs 70 / 75 / 80 / 85 / 90 |
|---|---|---|---|
| J007 | 382.93, 414.48 | 380.5, 428 | 428 / 428 / 428 / 428 / 428 |
| J012 | 261.64, 297.25 | 255, 307 | 307 / 307 / 307 / 307 / 307 |
| J015 | 198.99, 251.98 | 199, 261 | 261 / 261 / 261 / 270 / 272 |
| J014 | 104.11, 164.89 | 103, 169 | 167 / 169 / 169 / 170 / 170 |
| J008 | 304.28, 287.89 | 302, 302 | 300 / 300 / 302 / 302 / 302 |

J007's dark end is 7.1 pixels left and 1.9 down from station 40. Treating those two positions as the same point would change the measurement. At cutoffs of 95 and 100 the J015 reading reaches the bottom of the search and is censored.

[Grey values](evidence/arc-end/strips.csv) · [Candidate pixels](evidence/arc-end/tips.csv)

## Fit one point and predict J008

I minimized the sum of squared reprojection distances in native pixels, adding views in table order. Heights are measured from the mark reference plane, positive toward the front cameras. RMS is the root mean squared distance over the fitting views. The last row includes J008 in the fit.

| Fitting views | Height | RMS (px) | J008 miss (px) |
|---|---:|---:|---:|
| J007, J012 | +0.006 | 0.52 | 23.56 |
| Add J015 | +0.131 | 2.16 | 8.37 |
| Add J014 | +0.147 | 2.32 | 6.26 |
| Add J008 | +0.173 | 2.63 | 2.19 |

At cutoffs 70, 75 and 80 the three-view fit misses J008 by 7.34, 7.63 and 8.37 pixels, always below it. The lowest dark pixel can move around a curved outline as the viewpoint changes.

[Fit summary](evidence/arc-end/fits.csv) · [All projections](evidence/arc-end/predicted.csv) · [Script](scripts/arc-end.py)

## Let the readings slide along the boundary

A fixed point might lie near the end without being the bottom pixel in every photo. I measured where each horizontal or vertical pixel pair crosses the grey cutoff by linear interpolation. I kept crossings within three or six vertical pixels of the bottom of the last dark pixel, or used the entire strip. The samples include both sides of a narrowing shape. Each photo may choose a different side.

The search used a half-pixel grid in J007 and depths −0.400 to +0.800 in steps of 0.005. I counted a 3D point as admissible if its projection in **every** view lay within a selected tolerance of a crossing sample. The reference surface is a single robust local plane from the [texture map](SKIN-MAP.md), centred on the J007 tip ray at +0.150 and using radii 0.35 to 1.25 spacings. The offset is the difference in height from the plane intersection along each J007 ray.

| Within last three vertical pixels at cutoff 80 | Admissible height | Offset from local plane |
|---|---:|---:|
| 1 px tolerance | +0.175 to +0.195 | +0.037 to +0.057 |
| 1.5 px | +0.160 to +0.205 | +0.022 to +0.067 |
| 2 px | +0.135 to +0.210 | −0.002 to +0.072 |
| 3 px | +0.115 to +0.225 | −0.022 to +0.087 |

The smallest maximum miss is 0.77 px at J007 (377.5, 426), with local offset +0.052. Allowing six vertical pixels changes the preferred J007 position to (384.5, 423), with maximum miss 0.63 px. At cutoffs 70, 75, 80 and 85 the three-pixel search gives 2.04, 1.50, 0.77 and over 4 pixels respectively. At 85 the J015 reading moves into the grey region beneath the seam.

**Several boundary positions fit.** A point effectively on the sheet becomes possible at 2 px tolerance. These are sampled ranges for specific choices, with no calibrated probability attached. Even a precise fit to multiple silhouettes need not trace one physical point.

[Best sampled points](evidence/arc-end/best.csv) · [Admissible ranges](evidence/arc-end/slide.csv)

## Follow the turn one row at a time

I traced the rightmost grey crossing in J007 rows 414–428, followed the bottom crossings below row 428 and returned along the left side to row 423. Each J007 position stayed fixed. The other four photos could match any crossing in their strips, extended six rows upward. I tested depths −0.400 to +0.800 in steps of 0.001, minimizing the largest miss independently on each ray. No smoothing connects the estimates.

At cutoff 80 with the varying texture correction, all 13 right-side rows through 426 fit within 1.46 px. The local offset falls from +0.077 to +0.043. Forcing the same rays onto the local plane gives misses of 2.90–8.01 px. At row 427 the best miss rises to 2.07 px, then reaches 3.83 px around the turn. The left side at row 426 fits again within 0.77 px.

I repeated the test at cutoffs 70, 75, 80, 85 and 90 with five J008 shifts from [the alignment studies](FIVE.md). A pass requires all comparison views within 2 px.

| Fixed J007 sample | Passes |
|---|---:|
| Right side, rows 414–426 combined | 294 / 325 |
| Same rays on the local plane | 0 / 325 |
| Right side at 427 | 14 / 25 |
| Right side at 428 | 7 / 25 |
| All sampled crossings around the bottom | 6 / 25 |

Rows 416–421 pass under all 25 settings. At 80, using the tentative marks or the original texture correction reduces the worst bottom miss to 1.97 px, as does omitting J008. **The apparent break depends on registration.** These settings reuse the same pixels. They test how the conclusion changes with measurement choices. Neither the physical continuity of the edge nor an impact direction follows from these matches.

[Independent ray fits](evidence/arc-end/turn.csv) · [Matched crossings](evidence/arc-end/matches.csv) · [Settings](evidence/arc-end/settings.csv) · [All rays and shifts](evidence/arc-end/sensitivity.csv)

Run `OPENBLAS_NUM_THREADS=1 python scripts/arc-end.py` at the repository root with NumPy, SciPy and OpenCV.
