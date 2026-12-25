# MH17 | Do the damage directions converge?

**Archived comparison.** This analysis uses published interpretations and is excluded from the [photograph findings](PHOTOGRAPHS.md). Its estimates cannot serve as independent measurements of the incident.

[Interactive reconstruction](photo-archive.html#lines) · [Scan illustration](evidence/023.jpg) · [Numerical method](scripts/trajectories.py)

**The six reconstructed axes narrow toward a region above and to the left of the cockpit. They remain separated.** The first pairing in the viewer gives a closest approach about **1.0 m ahead, 4.6 m left and 5.3 m above the illustrated nose tip**. The root mean square distance from that point to the six lines is **18 cm**. This measures their disagreement. Camera errors shared by all lines can shift the whole result.

## What can actually be traced?

The investigators placed fibreglass rods through successive layers and used 3D scans to reconstruct impact directions. [NLR §2.10, Figures 23–24](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=26) shows the [rods](evidence/022.jpg) and a [rendering with two views](evidence/023.jpg). I measured the visible lines in that rendering. These inputs already contain the investigators’ interpretation of the damage. The illustration lacks verified pair identifiers, surveyed hole coordinates and camera parameters. It cannot identify six separate fragments. The string ends in Figure 25 and the published detonation estimates play no part in this calculation.

The direct observations serve different purposes.

* **Travel through layers.** An entry A and a verified deeper strike B give a possible backward direction A − B for straight travel. [Inside lips](evidence/005.jpg) and the [outward lip](evidence/007.jpg) support local inward and outward motion respectively. Those photographs do not establish that the same object made the two openings. An object can also change direction after striking a layer. [NLR §§2.3–2.4](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=16)
* **A documented match elsewhere.** NLR identifies a [forward opening](evidence/029.jpg) and a [rear opening](evidence/031.jpg) on the left engine inlet as a pair. This supports front-to-rear travel. The published photographs omit the surveyed plate coordinates needed to add this line to the six cockpit axes. [NLR §2.11](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=29)
* **Roof grazes.** Two [ruler axes](evidence/026.jpg) differ by 7.95° in the photograph. Moving each endpoint coordinate by ±4 pixels gives 5.55°–10.35°. The roof curves and a graze only constrains the tangent component of a path. [Digitised endpoints](ARCHIVE.md#a-direction-is-not-a-distance)
* **Elongation.** On the [left skin](evidence/010.jpg), I selected three dark features and measured the connected pixels at greyscale cutoffs of 35, 45, 55, 65 and 75 out of 255. I used eight-neighbour connectivity and rejected a feature if its area doubled across the trials. The long axis is the leading eigenvector of the pixel coordinate covariance. The ratio is the square root of the ratio of the larger eigenvalue to the smaller one. The values below use cutoff 55. Angles run clockwise from image right, modulo 180°.

| Seed pixel (x, y) | Image angle | Long/short spread | Angle over cutoffs |
|---|---:|---:|---:|
| 476, 383 | 40.9° | 2.51 | 40.9–43.4° |
| 769, 282 | 35.8° | 4.46 | 35.8–36.4° |
| 534, 625 | Excluded | Merged with background | Area grew from 204 to 160,467 pixels |

These image axes carry no arrow. Unknown object shape, skin deformation and perspective prevent a unique incidence angle. None of the above photo checks supplies an extra metric constraint to the six-line fit.

## From two image lines to one spatial line

The coordinate origin is the illustrated nose tip. X points aft, Y right and Z up. Distances are metres. Pixel coordinates start at the top left of the original 1474 × 692 JPEG.

1. I extracted six long line traces independently in each panel with pixel voting and a local linear fit. T1–T6 label the oblique panel and S1–S6 label the side panel in increasing slope order for x = my + b.
2. I used the [same camera reconstruction](ARCHIVE.md#archived-calculation-from-two-views) for both the earlier projection fit and this analysis. It assumes an orthographic side view, 72.81 pixels/m from the nose-to-door distance, approximate circular sections and a pinhole oblique camera. Sixteen landmark controls give a 3.78 pixel RMS error per coordinate in the oblique image. The earlier fitted location is never read by the trajectory solver.
3. For line ℓ = (1, −m, −b) and camera P, all 3D points that project onto the line satisfy ℓᵀP(X,Y,Z,1)ᵀ = 0. Two such planes intersect along a spatial line. I normalised the cross product of their normals and chose the sign toward decreasing row in both panels, away from the observed structure. Each of the 36 lines reprojects onto its two source traces. This is an algebraic check and cannot verify the correspondence.
4. To draw a starting point on each line, I used the estimated row where T disappears at the cockpit. Changing that row moves the point along the same line. The dots can sit inside or outside the approximate display shell. They do not represent surveyed hole locations. The slider extends 8.5 m for inspection, without a time or velocity scale.

## How the example was selected

For the six T ends I read rows **424, 393, 373, 455, 458, 455**. For S I used **365, 365, 344, 374, 313, 325**. For each possible T–S correspondence I projected the T starting point into the side view and subtracted the observed S end row. I ranked all 6! = 720 one-to-one assignments by the RMS of these six row differences, before testing convergence.

The leading two scores are 8.275 and 8.282 pixels. Switching S3 and S4 between T1 and T6 produces this near tie. S3 overlaps S2, and changing its end row from 344 to 354 reverses the order. Occlusion can make the two visible ends correspond to different points along the same line. The displayed assignment is an example. The others include physically implausible correspondences and are useful for testing sensitivity.

| Oblique and side traces | Left of forward in plan | Up from horizontal | Side row gap | Miss from fit |
|---|---:|---:|---:|---:|
| T1 and S3 | 61° | 36° | −7.3 px | 24 cm |
| T2 and S6 | 57° | 35° | −9.2 px | 13 cm |
| T3 and S5 | 59° | 35° | −13.3 px | 19 cm |
| T4 and S1 | 55° | 44° | −3.7 px | 24 cm |
| T5 and S2 | 54° | 45° | −3.2 px | 15 cm |
| T6 and S4 | 41° | 46° | −8.5 px | 6 cm |

The angles describe backward directions. Incoming travel has the opposite sign. The [36 candidate axes](trajectories.csv) include both image lines, the drawing reference point and the unit direction vector. Extra digits preserve reproducibility.

## Two tests of convergence

**First, compare two rays at a time.** For every pair I minimised the separation between Aᵢ + tᵢdᵢ and Aⱼ + tⱼdⱼ, requiring both distances to be nonnegative. This calculation has no common target. In the displayed example the [15 gaps](pairwise.csv) range from 2.7 to 42.4 cm with a median of 20.2 cm. T4 and T5 are only 1.26° apart. Their infinite lines approach most closely about 9 m in the opposite direction. Their backward rays are closest near the cockpit. T1 and T3 approach most closely over 13 m back. A nearly parallel pair alone has little power to locate a source.

**Then fit all six axes.** For unit direction dᵢ, define Mᵢ = I − dᵢdᵢᵀ. The perpendicular displacement from line i to a point p is Mᵢ(p − Aᵢ). Minimising the sum of squared lengths gives (ΣMᵢ)p = ΣMᵢAᵢ. Each line has equal weight. The closest points lie on the backward halves for all 720 assignments. I never rotated or moved a line to pass through the solution.

The viewer also intersects the rays with planes perpendicular to their mean direction and reports the RMS distance from the centroid in each plane. Negative offsets are toward the cockpit. The calculation extends past the display slider.

| Offset from fitted point | −4 m | −2 m | 0 m | +2 m | +4 m |
|---|---:|---:|---:|---:|---:|
| Cross-sectional RMS, example | 51.6 cm | 30.2 cm | 18.1 cm | 30.1 cm | 51.5 cm |

The cross-sectional spread and the shortest distances to the lines are distinct quantities. The spread minimum is a property of these reconstructed directions. Its existence alone cannot prove a single physical source.

## What changes the answer?

| Trial | Ahead | Left | Above |
|---|---:|---:|---:|
| Displayed pairing | 0.96 m | 4.55 m | 5.32 m |
| Every assignment at this calibration | 0.90–0.99 m | 4.47–4.61 m | 5.22–5.36 m |
| Leave one of six axes out in turn | 0.82–1.03 m | 4.31–4.68 m | 5.08–5.44 m |
| 27 camera variants × 720 assignments | 0.54–1.39 m | 3.87–5.25 m | 4.69–5.96 m |

The camera grid uses width factors 0.9, 1.0 and 1.1 and shifts each principal-point coordinate independently by −100, 0 and +100 pixels. The values are sensitivity trials. There is no probability model for the cameras, correspondences or errors. Fitting five lines and measuring the excluded sixth gives misses of about 16–29 cm. Across [all 720 assignments](assignments.csv) the six-line RMS miss is 17.9–19.5 cm.

The agreement with the earlier fit to 12 projected planes reflects the shared source image and camera model. Neither calculation corrects for deflection, finite source size, material displacement or relative motion. The strongest conclusion is directional. More precise physical localisation would require the original registered scan, paired penetration coordinates, and information on how the axes were constructed.

## Reproduction

From the repository root, run the following with NumPy, SciPy, Pillow, Node.js and ImageMagick installed.

```sh
python3 scripts/estimate.py
python3 scripts/trajectories.py
node scripts/build.mjs
node scripts/check.mjs
node scripts/inline.mjs
```

The trajectory script outputs the three CSV files and [viewer inputs](src/tracks.json). The [browser solver](src/lines.js) recomputes every assignment. The checks compare assignment order, endpoint errors, fitted coordinates, line residuals and all five cross-sections against the Python results. The offline HTML includes the photographs at source resolution. The inline edition uses smaller previews.
