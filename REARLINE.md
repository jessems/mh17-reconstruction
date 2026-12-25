# MH17 | Can we see the other side of the short diagonal?

[Rotate the sightlines](aircraft.html#rearline) · [Standalone viewer](rearline.html) · [Front surface test](TEXTURE.md) · [Discrepancies PHOTO-81 to PHOTO-84](INCONSISTENCIES.md)

**The reverse photographs cannot settle whether the grey band is a folded sheet or overlapping fragments.** We can locate the same general area from behind. We cannot identify the reverse of the short diagonal within it. The strongest result is a demonstration of how the view can change while the two rear photographs remain just as well aligned.

In the viewer, select **Main fit**, then **Try +13 px**. Watch the green projection cross the gold edge in J075. Toggle **Traces** off to see what is actually present. The slider changes how the rear camera pair is placed relative to the front model. It leaves the photographs untouched.

## What was measured

The subject is the short line in the grey band immediately below the lower corner F of one roadside panel, distinct from the longer A–K–B route in the [edge study](EDGE-DEPTH.md). Its association with the cockpit remains conditional on the [panel identification](COCKPIT.md). No published damage interpretation, proposed trajectory or cause was used to place any point.

* **Front.** The two picks in [J007](evidence/edge-depth/J007.png) run from (335, 466) to (345, 474), 12.81 native pixels apart. In the full JPEG these are (2775, 1926) to (2785, 1934). I intersected the two viewing rays with the tilted surface that fits ten marks and six texture patches in [J007, J012, J015 and J014](evidence/texture/sources.csv). I used the [saved fit](evidence/texture/contacts.csv) with ±4 px per coordinate and loss setting 0.025. Its surrounding texture is more reliable than the line itself.
* **Reverse.** [J058](evidence/behind/J058.png) and [J075](evidence/behind/J075.png) are original-resolution crops from two exposures four seconds apart by the camera clock. Green in these two views is a prediction. I traced the yellow-brown area and a longer dark streak independently in each photograph. The [picks](src/rearline.json) are auditable and were made with the search region known. These are exploratory comparisons.
* **Coordinates.** All image coordinates below refer to pixel centres in the cited lossless crops. Add (1640, 0) for J058 or (1240, 605) for J075 to get full JPEG coordinates. The six [source hashes, filenames and boxes](evidence/rearline/sources.csv) refer to the supplied Jeroen Akkermans photographs from 23 July 2014. The viewer embeds smaller lossless windows. Brightening affects the display only.
* **Scale.** One local unit is the median of three adjacent separations between round centres on the sill. Local x runs roughly right and y down in J007, with positive z toward the front cameras. The arrangement is a reconstruction of the photographed panel in the field. It supplies no physical thickness, in-flight shape, speed or impact angle.

## What changes when the cameras move

In the [main placement](evidence/rearline/sections.csv) the predicted J058 midpoint falls on a very dark area. The J075 midpoint falls on yellow-brown material. The red channel minus blue at each prediction is 5 and 60 levels, respectively. Along the interior 10–90% of the proposed yellow-brown section the medians are 57.8 and 59.6. This colour difference prompted the obstruction test. Colour alone cannot identify a material or its distance.

| Main fit | J058 | J075 |
|---|---:|---:|
| Predicted midpoint | 508.3, 804.8 | 227.1, 573.6 |
| Predicted length | 6.57 px | 5.70 px |
| Position relative to right edge, along section | 49.49 px outside | 10.12 px inside |
| Median error on 15 front landmarks | 29.94 px | 9.74 px |
| Error at the fold excluded from the fit | 72.44 px | 36.80 px |
| Largest shift of midpoint among 32 fits, measured from main | 122.44 px | 66.15 px |

**Geometry of the obstruction test.** The two camera centres and the predicted midpoint define a plane. In each camera its projection is a line after correcting radial distortion. I intersected that line with each hand-traced boundary. I required one crossing per boundary within its traced extent. Pairing left with left and right with right gives two points in space by intersecting the corresponding camera rays. The gold section is a straight segment connecting those points. Neighbouring [sections](evidence/rearline/contours.csv) provide the translucent surface in the viewer.

For a camera at E, target P and section from L to R, solve E + s(P − E) = L + t(R − L). A crossing requires t between 0 and 1. If 0 < s < 1 the section lies in the way. In the main fit J058 gives t = 1.994, outside the section. J075 gives t = 0.803 and s = 0.933, about 4.44 reference spacings before the target. That intercept would project near (450.5, 793.3) in J058, roughly 59 px from the front target prediction. This is a modeled displacement, with no matched physical point claimed there.

**Conditions.** This test assumes the boundaries correspond to the same physical edges across views and that the interior is continuous, straight in section and opaque. A moving silhouette, a second surface, a gap or curvature could invalidate those assumptions. The initial target is on the front plane. A ray missing this one piece has no guaranteed view of the back of the target.

| Refitted camera placements | Number out of 32 |
|---|---:|
| Only the J075 ray would be blocked | 16 |
| Both rays miss the piece | 13 |
| Both would be blocked | 2 |
| Both put the piece past the target | 1 |

The last row is a warning about ordering. The [placements](evidence/rearline/settings.csv) reuse the same photographs with different landmark sets, focal lengths, omitted points and fit choices. Counts are sensitivity tests, with no probability interpretation. In the main placement, all three points give the same visibility classification under [eight front-line choices](evidence/rearline/variants.csv), including four displacements of 0.025 to 0.25 spacing away from the front cameras along the surface normal. The same midpoint result survives all [81 horizontal shifts of the four traces at each of three sizes](evidence/rearline/edge-shifts.csv), using −a, 0 or +a independently for a = 3, 6 and 10 px. Shifting entire boundaries does not encompass every tracing error.

## A direct test of the ambiguity

Both rear cameras can turn and move together, and their separation can change by a common scale factor, while preserving the relative rotation and direction of the baseline. A matched point in either photograph will still predict exactly the same line of possible locations in the other. A check between those two images alone therefore cannot determine where the rear pair sits in the front coordinate system.

I imposed a horizontal shift of 0 to 25 native pixels in J075 at fixed vertical position. For each step I solved for a shared rotation, the depth of the target along that ray and the camera separation, minimizing the same robust loss over all 60 front landmark coordinates. Focal length, distortion, the front model and the edge picks stayed fixed. The largest change in the signed line residual across all 133 rear feature candidates, the 85 strip matches and nine centres at every step was below 0.0000001 px. The [complete sweep](evidence/rearline/locked.csv) records all three crossings, the costs, scale changes and withheld fold errors.

| Shift imposed in J075 | Points blocked out of start, midpoint and end | Signed midpoint margin | Increase in front landmark loss |
|---|---:|---:|---:|
| 0 px | 3 | −10.12 px | 0% |
| +9 px | 2 | −1.23 px | 0.22% |
| +11 px | 1 | +0.75 px | 0.33% |
| +13 px | 0 | +2.73 px | 0.46% |
| +20 px | 0 | +9.64 px | 1.09% |

At +13 px the camera pair rotates by 0.59° and its separation increases by 0.37%. The landmark loss goes from 42.273 to 42.467. The J058 and J075 landmark medians change to 35.34 and 10.89 px. The withheld fold errors change to 64.64 and 36.28 px. The main placement still scores better on the optimized loss. These are constructed alternatives showing sensitivity. There is no calibrated noise model that would convert a percentage change in loss into odds. At +13 px the 2.73 px margin itself is small compared with possible tracing errors.

## Does either long streak point the right way?

In the main fit the short projected directions differ from the longer dark streaks by **65.1° in J058 and 73.0° in J075**. Angles are unsigned modulo 180° in distortion-corrected pixel coordinates. Each streak is a least-squares line through six separate picks. Neither is assumed to be a mark on the same surface as the other.

I let each endpoint move independently in 3D within the [front pick constraints](src/texture.json) from the four views, removing the fitted plane requirement. As in the [previous geometry test](JOINS.md), each pick box is represented by the half-spaces through its four corrected corner rays. In a pinhole view, every possible projected endpoint lies within the convex hull of the projections of that endpoint's feasible vertices. Every possible line vector is consequently in the convex hull of the pairwise vertex differences. If all differences point strictly to the same side of the proposed direction, their extreme angles bound every possible direction in that hull. When the signed interval spans zero I use a zero lower bound. This conservative test does not identify a match.

I also subtracted the largest change in rear streak direction among two tests. One moved the first and last picks independently by −2, 0 or +2 px per axis. The other used the darkest three-row average within ten columns either side of each pick. The largest changes for the main fit were 7.6° and 9.5°. These tests cover the stated choices only.

| Front box half-width per axis | Smallest remaining angle gap in J058 across 32 fits | J075 |
|---|---:|---:|
| 3 px | 50.2° | 53.5° |
| 4 px | 24.9° | 33.6° |
| 5 px | 0° | 0° |

The [angle bounds](evidence/rearline/orientation.csv) at ±4 px weigh against identifying either longer streak with the exact same straight 3D segment. At ±5 px the test loses that discrimination for some fits. The tightest widths are exploratory. The front tip itself fails to fit all four photographs at ±2.5 px. A crease with a different reverse appearance remains possible.

At the projected line I sampled the same 15 stations and seven offsets as in [Surface marks](TEXTURE.md). Outer offsets land only 2.82 and 2.04 px away in the rear views. The centre is 0.40 grey level darker than the darker flank in J058 and 0.98 brighter in J075. These [profiles](evidence/rearline/profiles.csv) are weak evidence. Illumination can change, a different surface can intervene and the original short line is itself inconsistently visible across the front photographs.

## How the rear alignment was checked

1. Start from the [earlier rear poses](evidence/edge-depth/geometry.json) and [front landmarks](src/behind.json). There are 32 distinct placements. The earlier raw-texture comparison repeated the first placement. The [camera construction](BEHIND.md) uses a common principal point and the front lens estimate. Nominal rear focal length is 720.335 px at 1024 × 576, with radial coefficient −0.02818. Scale to 4608 × 2592 for the image measurements.
2. Run SIFT on the full exposures at 35% and 50% and on wide regions at 65% and 100%, with and without local contrast equalization. Use square-root normalized descriptors and mutual best matches with a nearest-to-next distance ratio below 0.8 in both directions. Thin at 3 px within each group, then at 5 px across groups, excluding neighbours in either view. The [690 saved matches](evidence/rearline/features.csv) before the last thinning and the [panel mask and exclusions](src/rearline.json) yield 133 candidate pairs outside the study area and fastened strip.
3. In the first fit exclude absolute Sampson residuals above 40 native pixels. Recheck all candidates after this fit, retain those below 4 px, then refit. The [three discarded candidates](evidence/rearline/matches.csv) in the main fit initially miss by 167, 461 and 198 px. Minimize the sum of √(1 + r²) − 1 with each landmark coordinate residual divided by 13.5 px and each signed rear Sampson residual divided by 2 px. The linear comparison uses quadratic loss for the landmarks. [Weights and alternating halves](evidence/rearline/weights.csv) give the same main midpoint classifications in 12 trials.
4. The Sampson residual approximates image disagreement perpendicular to the allowable paired projections. The median absolute residual on the [85 withheld strip matches](evidence/behind/rail1.csv) falls from 1.671 to 0.417 px, or from 1.668 to 0.415 px counting the 82 distinct coordinate pairs once. The nine manually selected centres improve from 1.337 to 1.115 px. These checks share images and some features. They test relative alignment. The [individual checks](evidence/rearline/holdout.csv) and [front landmark errors](evidence/rearline/registration.csv) show why a small rear residual cannot provide a depth or a front registration error. The “With fold” comparison includes the fold as a control.
5. Compare **Main fit** and **Nine points**. Their strip medians are 0.417 and 0.416 px. In the second case the J075 midpoint misses the traced edge by just 0.69 px. The slider test above keeps the same 15 landmarks throughout and shows the ambiguity even without changing the landmark set.

**Most useful missing observation.** A sharply resolved corner or opening identified independently from both faces near F would directly test the competing placements. A third view along the edge could also reveal whether the yellow-brown boundaries belong to one piece. Until then these images supply no basis for calling the short line a fracture, a through-hole or an impact trajectory.

## Reproduction

From the project root, use the project Python environment with NumPy, SciPy, Pillow and OpenCV. The first command uses the stored native crops and frozen feature coordinates. The second also verifies original archive members and repeats the descriptor search with OpenCV 5.1. ImageMagick and the existing Node dependencies build the interactive files. The [full model](evidence/rearline/model.json) retains the camera matrices, section intersections, projected points and shifted placements.

```sh
python scripts/rearline.py
python scripts/rearline.py --archive /path/to/2014-07-23-archive.zip --verify-matches
node scripts/build.mjs
node scripts/inline.mjs
node scripts/check-rearline.mjs
```

[Analysis code](scripts/rearline.py) · [Viewer source](src/rearline.html) · [Geometry and pixel checks](scripts/check-rearline.mjs)
