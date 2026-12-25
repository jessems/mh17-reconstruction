# MH17 | Which openings support a direction?

[Inspect each record](census.html) · [Rotate the aircraft with 51 traces](expanded.html) · [Open the integrated workspace](aircraft.html#census) · [Measurements](evidence/census/observations.csv) · [Discrepancies PHOTO-145 to 149](INCONSISTENCIES.md)

**The wider set does not locate a shared origin.** The 51 lines measure shapes at 17 sites on one detached piece. Each site contributes three photographic readings. A straight path, its tilt and the direction of travel remain unverified. Some of the marks may be parts of the same rupture. The result cannot resolve whether a single physical event produced the damage.

## What was examined

I reviewed contact sheets of the three supplied albums, examined all 99 November frames at larger scale, and mapped the roadside panel in seven July views. I also revisited the earlier front-plate and roof landmarks. The [source list](evidence/census/sources.csv) records the 84 images used for 644 individual observations. I checked the full-resolution Flickr files against the archive digests. For the front and roof I used the archived images and the existing AP roof crop. The photographs and project measurements are the sole inputs here. Published damage labels, line drawings and interpretations are excluded.

| Group | Records | Opening candidates | Tears or folds | Possible fittings | Unresolved marks | Photo observations |
|---|---:|---:|---:|---:|---:|---:|
| Roadside panel | 117 | 27 | 40 | 33 | 17 | 367 |
| November photos | 196 | 76 | 45 | 22 | 53 | 235 |
| Roof | 9 | 1 | 3 | 1 | 4 | 36 |
| Front plate | 3 | 0 | 0 | 0 | 3 | 6 |
| Total | 325 | 104 | 88 | 56 | 77 | 644 |

**The unit is a review record.** It can be an opening, a lobe of a tear, a control feature, a possible hardware site or a doubtful identification. These categories describe appearance. A through-hole is not necessarily an impact and a single object may affect multiple layers. Some album parts have no verified location on the aircraft. The totals cannot be converted to counts of physical holes, fragments or hits.

The search includes every area in the [previous comparison](coverage.html), other visible openings and contrasting marks, and comparison features along seams and rows. I reviewed the wider J012 panel including the left extension and lower paint. A second pass inspected dark clusters for omissions. The November inventory groups apparent repeats within the album by hand, including the 028/030 and 027/034 pairs. Candidate repeat matches are provisional. No rigorous deduplication across all collections is possible here. I excluded regular manufactured grids, most intact fasteners and unrelated scenery. Oblique views, shadows, missing pieces, overlaid metal and limited resolution leave blind spots. Small marks or additional views can be missed. This is an inventory of the visible sites I identified, with no claim of exhaustive detection throughout the airframe.

## How to inspect a record

Use [E05](census.html#E05) and [E06](census.html#E06) to compare two lobes separated by a bright bridge in the same red patch. Try [E01](census.html#E01), [T02](census.html#T02), [P07](census.html#P07), [P10](census.html#P10), [N025a](census.html#N025a) and [Roof-open](census.html#Roof-open). Select a photograph thumbnail for context. Gold polygons on the eight additions are the manual outlines, circles elsewhere are pointers. The atlas displays compressed crops. The measurements use the archived pixels.

[Site table](evidence/census/sites.csv) · [July picks](src/census-panel.txt) · [November picks](src/census-other.txt) · [Detailed readings](evidence/census/observations.csv) · [Processing code](scripts/census.py)

Each source uses a top-left origin with x right and y down. The grid width is 2,048 pixels in July and 512 in November. November portrait photographs are rotated clockwise after EXIF orientation. The sources table records that extra rotation. Other views use their archived dimensions. Coordinates in the observations table refer to the oriented image, including any crop already present in the source file.

For each pick I measured the median grey level in an annulus at 34–47% of the crop width and found the strongest change within 8.5% of its centre after Gaussian smoothing. I extracted the connected region containing that peak at 35%, 50% and 65% of its signed contrast. A contrast below 32 grey levels, contact with the crop edge or an area under 20 pixels prevents an angle assessment. For a repeatable contrast axis I required a minimum aspect ratio of 1.5, at most a twofold area change and at most 10° angular variation. The reported angle is the leading covariance axis at the middle cutoff, clockwise from image right modulo 180°. A high-contrast edge or shadow can dominate. These diagnostics never enter the 3D line fit.

## From photographs to 3D

I fitted a point to each of 88 panel records with multiple readings by minimizing squared image errors using the [existing camera solutions](evidence/aircraft/cameras.json). For 76 with three or more readings I then omitted each reading in turn and predicted it from the others. The images had already been seen. The camera fits are shared. This is an internal consistency check.

I used 6 pixels maximum joint error and 12 pixels maximum omitted-view error in the 2,048-wide images as working thresholds. **40 positions pass**, including 22 opening candidates, five tears, six potential fitting sites and seven uncertain marks. Limits of 3/6 and 9/18 admit 22 and 51 respectively. Failed placements are retained for audit. A location that passes may still be a fitting or an outline that changes with viewpoint.

Of the 22 retained opening candidates, **all 17 with readings in J007, J012 and J015** enter the extended outline test. P01, P12, C12, E07 and E09 lack this common trio of usable readings. L02, P02, P05, U02 and C03 fail the position check. In the November set and the roof and front views I have no verified link to a second contact in a shared physical frame. No additional path was assigned to these groups. See [front registration](ABC04-DAMAGE.md), [roof landmarks](COCKPIT.md) and [joint and row tests](PATHS.md).

### Earlier 13 areas

| Earlier area | New record | Decision |
|---|---|---|
| 1 | C03 | Inconsistent centre |
| 2 | U07 | Outline test, near a possible fitting |
| 3 | P06 | Layered break, uncertain centre |
| 4 | U11 | Lifted fold, inconsistent centre |
| 5 | U12 | Position only, next to a split |
| 6 | U16 | Several connected lobes, inconsistent centre |
| 7 and 8 | T01, T02 | Repeatable shape axes |
| 9 and 10 | T03, T05 | Long connected breaks, inconsistent centres |
| 11 | E01 | Location repeats, axis varies |
| 12 | E05, E06 | Separate lobes tested together and omitted together |
| 13 | E07 | Position only, missing a usable J015 reading |

The [old twin position](src/cockpit-state.json) in J007 was at (1930, 1104), about 321 working pixels below the upper red slot. I reread the two lobes separately. The old small-mark group also mixed different parts of the rupture. U12 and P09 retain the two competing regions. The old readings remain available in the [earlier fit](evidence/cockpit-state/positions.csv). P14a and P14b retain an unresolved identity near a tear and round seat. Project labels are navigational aids.

## How repeatable are the eight new outlines?

[Hand traces](src/census-rims.json) · [Calculation](scripts/census-axes.py) · [All radii](evidence/census/axes.csv) · [3D vectors](evidence/census/axes.json)

I traced the apparent rim or exposed lobe in the J007, J012 and J015 originals. The vertex coordinates are relative to a 220 × 180 display centred on the rounded native pick, at twice native size for E01, E05 and E06 and native scale elsewhere. I fitted local planes to nearby [July points](evidence/aircraft/panel-points.json), retaining points with at least 5° ray separation and at most 1.25 px fit error. One point per 0.005-unit cell reduces clustering. I rejected distant points in three passes using 2.8 times the median perpendicular distance with a 0.003-unit floor. The normal comes from the smallest singular direction. Each reference plane passes through the fitted site.

I intersected the camera rays for each outline with its plane and used the long axis of the filled polygon's second moments. I tested neighbourhood radii of 0.085, 0.13 and 0.18 in the arbitrary July units. Spread is the greatest pairwise difference of unsigned axes. The final column compares mean axes with the middle-radius estimate.

| Site | Spread at middle radius | Largest spread over radii | Mean axis shift |
|---|---:|---:|---:|
| T02 | 5.76° | 5.99° | 0.51° |
| T01 | 8.57° | 8.57° | 0.54° |
| U03 | 8.85° | 8.88° | 0.80° |
| P07 | 13.30° | 14.07° | 3.32° |
| U07 | 16.71° | 17.86° | 8.51° |
| E01 | 19.80° | 22.78° | 2.82° |
| E05 | 14.39° | 17.15° | 6.70° |
| E06 | 17.57° | 22.84° | 3.68° |

I distinguished three additions after inspecting the data. Across all radii I required spread at most 10°, aspect ratio at least 1.5, smallest to middle singular value ratio at most 0.15, and mean direction change at most 5°. The selected set retains the original nine unchanged for comparison. This exploratory rule was applied only to the additions. A repeatable edge may reflect sheet tearing or a pre-existing aperture.

## Do the lines converge?

[Fit and omissions](evidence/census/convergence.json) · [Aircraft placement](scripts/census-fit.mjs) · [Direction controls](evidence/census/control.csv) · [Simulation](scripts/census-control.py)

Using the same [H03 trial placement and objective](NINE.md#all-traces-on-the-aircraft), I extended each undirected outline axis in its local plane. For the original nine I kept the J007 surface anchors. For the new sites I used their multiview centres and imposed lateral contact with the reference shell. White squares include all 23 other passing positions. The aircraft scale is approximate. The cross minimizes squared perpendicular distances.

| Sites | RMS gap | Worst gap | Fraction of shuffles fitting at least as closely |
|---|---:|---:|---:|
| Original 9 | 10.15 cm | 20.22 cm | 23.925% |
| Original 9 plus T01, T02 and U03 | 11.25 cm | 17.14 cm | 0.905% |
| All 17 | 20.03 cm | 52.56 cm | 43.520% |
| All except the two red lobes | 20.89 cm | 54.38 cm | 62.635% |
| Eight additions alone | 26.28 cm | 52.93 cm | 97.060% |

Adding the three most repeatable new outlines moves the closest point about 27 cm relative to the original nine. Omitting E01 from the full set moves it 19.4 cm and reduces the RMS gap to 14.97 cm. E01 has a withheld centre error of only 2.26 pixels. Position and direction can have very different reliability. Allowing every reading a freely chosen tilt reduces the full-set RMS gap only to 19.60 cm. Using one mean axis per site gives 19.86 cm. Using the 17 raw fitted centres before imposing contact gives 20.05 cm.

I ran two comparisons with 20,000 trials per set, keeping the positions, local normals and within-site spread fixed. One rotates all three axes of each site together by an independent uniform angle from 0 to 180°. Only 472 of 20,000 full-set trials fit as closely as the measured axes. The second shuffles the observed mean bearings among sites. Bearings are measured from the projected aircraft aft axis in each local plane. **8,704 of 20,000** now fit at least as closely. A general tendency toward similar orientations can give the appearance of convergence. A specific relationship between bearing and location is much harder to show. The 12-site subset merits an independent check, with selection fixed before measuring.

These simulations are geometric comparisons. They do not model fragment physics, skin failure or sample selection. Sites may be correlated, the criteria were chosen during analysis, and repeated views share errors. The fractions are not probabilities of a cause. No verified second strike or direction of motion has emerged.

## Reproduction

Run from the project root with NumPy, SciPy, OpenCV and Node. The Flickr manifest and ZIPs reside on the mounted secondary volume. The viewer check also uses the project's existing canvas dependency. The second viewer build refreshes its chart after the control runs.

```sh
python3 scripts/census.py
python3 scripts/census-axes.py
node scripts/convergence.mjs --census
python3 scripts/census-control.py
node scripts/convergence.mjs --census
node scripts/census-view.mjs
node scripts/check-census.mjs
node scripts/build.mjs
```
