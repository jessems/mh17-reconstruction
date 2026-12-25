# MH17 | Do opposing edges belong to one continuous sheet?

The follow-up [texture test at F](TEXTURE.md) compares the shape of a grey band across four photos. One tilted plane reproduces six patches near the corner. The top mark does not line up on that plane. [Inspect the surface marks](aircraft.html#texture).

[Rotate the tests in the aircraft viewer](aircraft.html#joins) · [Standalone comparison](joins.html) · [Photograph register](evidence/joins/sources.csv) · [Discrepancies PHOTO-74 to PHOTO-76](INCONSISTENCIES.md)

**The original gap is compatible with a common recess. I cannot verify that the two corners are joined by uninterrupted metal.** At this opening the photographs rule out a single flat surface through both corners and four surrounding marks. They allow both corners to sit equally far behind that surface. A bent sheet could do that. So could overlapping pieces. The positions describe the photographed wreckage, without identifying which parts moved or when.

The most useful contrary observation is at the upper notch. At the main setting the upper pick must lie closer to the cameras than the lower pick. That result depends on the surrounding marks and the identity of the lower point. A third opening, beside a silver lip, admits a flat arrangement at the same setting.

## Inspect the original gap

In [Sheet continuity](joins.html) choose **Gap by the strip**.

1. Choose **Show a feasible plane in 3D**, then **Profile**. Blue marks locate the four surrounding references. The two green points U and F are one possible equal-depth arrangement. Rotate to see the distance from each point to the plane. The plane is a geometric test surface. The viewer leaves the opening empty.
2. Turn off the plane example. Select **Via lower face mark**, **Search 4 views** and **Extra photo**. J008 shows where a route that looks bright from the first four cameras runs into darkness from another angle. Switch off **Overlay** to inspect the pixels there.
3. Select **Search 5 views** and **Largest bend**. Rotate to a profile and compare the green and orange paths. Both preserve the same endpoints. The orange detour moves by a quarter of a reference spacing and keeps the brightness test satisfied. This is a counterexample to recovering a unique 3D surface from an apparently unbroken bright line.

The viewer uses the nominal four-view coordinates for the path search. Selecting a feasible plane replaces the 3D drawing with one admissible arrangement while the photograph still shows the search path. The plane allowance changes only the geometric test. Brightness is sampled on native images. The chart shows the minimum along each short segment at successive search steps. The slider gives the proportion of steps, so it is only approximately proportional to distance.

## What would a common sheet predict?

Continuity alone imposes no requirement of flatness. A sheet can bend, double back or be partly hidden. The simpler proposition that these points occupy one *flat* sheet does have a geometric test. I asked whether any plane could pass through a position allowed by all the views for every surrounding mark and both edge picks. I then relaxed the test so that both picks could share one offset from the surrounding plane.

| Four photographs, ±6 original pixels per axis | Four surrounding marks | One plane for all six | Equal offset possible | First minus second |
|---|---|---|---|---:|
| Original gap, U and F | G, D, E, S | No | Yes | −0.402 to +0.290 |
| Upper notch, H2a and H2b | b, c, e, f | No | No | +0.109 to +0.643 |
| Jagged opening, V2a and V2c | pock2, r3, r5, t4 | Yes | Yes | −0.519 to +0.240 |

Positive means the first pick is closer to the camera side relative to the same local plane. The unit is the median of three distances between adjacent round marks near the sill. No conversion to millimetres is available. The intervals allow the reference plane to tilt, the surrounding points to move within their photographic limits and both edge readings to vary. They are conditional geometric ranges with fixed cameras, without a probability attached.

**Original gap.** At ±6, one solution puts both picks 0.368 spacings behind a permitted reference plane. That is an example, not a unique depth estimate. The two heights can also differ. The single-plane test fails at ±2.5, ±4, ±6 and ±8, with either three or four views. It still fails on dropping any one of G, D, E or S. At ±8 the lower point alone can lie on a reference plane. The upper point still cannot.

**Upper notch.** With four cameras there is no common location for the original lower pick at ±4. At ±6 the upper point stands above the lower one relative to every permitted plane. Removing either right-hand reference e or f permits equal offsets. Removing f also permits one flat arrangement. The remaining triangle then leaves the lower point outside it, so this involves extrapolation. At ±8 the original four references allow equal offsets while excluding a single plane through all six marks.

The additional J009 photograph resolves [different possible matches at the notch](REPEAT.md). I tried all 96 recorded combinations for the lower point while also requiring the upper point to agree with its J009 reading. At ±4 none fits. At ±6 nine fit. Across those nine the difference runs from +0.094 to +0.648 with four-view references, and from +0.142 to +0.576 when the references must also agree with J009. At ±8, 28 combinations fit. Ten admit equality with four-view references. Adding J009 to the references brings the lowest difference to just +0.013. These choices share images and feature assignments. The fractions do not estimate likelihood.

**Jagged opening.** At ±4, the silver lip V2c cannot lie on a flat plane through the surrounding marks, although V2a can. The two can share a common offset from that plane. At ±6 a plane can contain all six. Requiring the two edge picks to agree with J008 leaves one of two candidate assignments feasible at ±6. The difference spans −0.380 to +0.143. The photo does not identify which visible layer forms the lip.

[All plane tests](evidence/joins/planes.csv) · [Positions attaining the bounds and equal-depth examples](evidence/joins/witnesses.csv) · [Reference omissions](evidence/joins/omissions.csv) · [Extra-view assignments](evidence/joins/choices.csv) · [Six alternative camera fits](evidence/joins/refits.csv)

## Can a visible route be followed around the opening?

The second test asks a narrower question about the images. Can a single 3D curve near a proposed route project onto relatively light pixels in every photograph? The apparent openings here have dark interiors in at least some views. A bright trace is useful for locating a possible connection. It cannot establish where along each line of sight the visible surface actually sits. Shadows, dark paint and the loose strip can interrupt a real surface. Two overlapping bright surfaces can conceal a break.

I compared routes on both sides, a direct shortcut across each apparent opening, and a comparison on nearby sheet. The routes are constrained search areas around measured guide points. The intermediate guides allow lateral and depth changes. They do not force the path to touch each guide. The first four photographs fit the endpoint positions. The extra photograph initially tests the projected route. A second search includes its brightness without forcing an unverified fifth endpoint correspondence.

| Minimum brightness on the selected path, 0 to 255 | Four-view search | Same path in extra photo | New search across five | One-pixel margin, searched again |
|---|---:|---:|---:|---:|
| Gap via lower face mark | 81.3 | 32.3 | 81.3 | 54.0 |
| Upper notch via left side | 100.8 | 121.1 | 100.8 | 87.6 |
| Jagged opening via right side | 90.5 | 126.2 | 90.5 | 94.5 |

The five-view direct shortcuts give 18.8, 29.6 and 24.5 respectively. The nearby surface comparisons give 100.2, 144.9 and 153.4. The selected detours avoid much of the darkness found on the shortcuts, yet all three admit different depths. These are exploratory image comparisons. There is no universal brightness cutoff for metal.

At the original gap, routes across the diagonal and lower slit give minima of 17.1 and 20.1. A detour past the end of the slit gives 60.7. After seeing the interruptions I tried two additional routes avoiding the hanging strip, including the route via the lower face mark in the table. The original four-view search for that route encounters a dark region at native J008 pixel (3849, 613). Including J008 changes the route. Requiring one pixel of clearance on the five-view path drops its minimum from 81.3 to 12.6 at J014 pixel (1832, 1315). A fresh search with that margin recovers 54.0. This sensitivity is one reason I cannot certify the attachment.

The search maximizes a minimum at discrete stations. I then measured between them at much closer spacing. This second minimum can be lower and can even improve after re-optimizing with an added margin, as on the jagged opening. The grid is a search aid. It gives no guarantee of the best possible continuous path. Doubling the main grid step drops the gap detour to 49.0. Halving it gives 86.7. The detailed tables preserve both scores, including the failures.

[All 195 route settings](evidence/joins/routes.csv) · [Segment brightness and 3D coordinates](evidence/joins/profiles.csv) · [Pixel clearance](evidence/joins/clearance.csv) · [Repeated searches with margins](evidence/joins/margins.csv) · [Every deliberate depth change](evidence/joins/deflections.csv)

## Evidence and calculation

All observations come from Jeroen Akkermans’ July field photographs in the supplied Flickr archive. I used the earlier native [edge picks](src/edge-depth.json), [rim readings](src/repeat.json), [3D panel cameras](evidence/aircraft/cameras.json) and a wider native J008 crop. Each PNG was verified against its decoded JPEG and each original checked by hash. The three openings were chosen because the previous study found contrasting depth results. They share a detached panel and registrations. I did not import a trajectory, damage interpretation, timing or cause.

| Region | J007 | J012 | J015 | J014 | Additional angle |
|---|---|---|---|---|---|
| Gap | [U and F](evidence/edge-depth/J007.png) | [Second](evidence/edge-depth/J012.png) | [Third](evidence/edge-depth/J015.png) | [Fourth](evidence/edge-depth/J014.png) | [J008](evidence/joins/J008.png) |
| Upper notch | [H2](evidence/repeat/high-J007.png) | [Second](evidence/repeat/high-J012.png) | [Third](evidence/repeat/high-J015.png) | [Fourth](evidence/repeat/high-J014.png) | [J009](evidence/repeat/high-J009.png) |
| Jagged opening | [V2](evidence/repeat/side-J007.png) | [Second](evidence/repeat/side-J012.png) | [Third](evidence/repeat/side-J015.png) | [Fourth](evidence/repeat/side-J014.png) | [J008](evidence/joins/J008.png) |

**Permitted positions.** Intersect the cones through the four distortion-corrected corner rays of each reading square, using the [earlier method](REPEAT.md). The straight-sided cones approximate the corrected pixel regions. Reprojecting all 348 saved witness points through the full lens model exceeds the nominal allowance by at most 0.0002 pixel. The [six calibration trials](evidence/joins/refits.csv) change the best-fitting height difference only slightly. They reuse the existing registrations and test camera sensitivity separately from the reading bounds.

**Planes and differences.** A plane intersects a convex region if the region's vertices touch or straddle it. For the single-plane test I used the [plane search at P10](P10.md), exhausting planes through non-collinear triples of vertices. For the height-difference test I first verified that three reference regions always form a nondegenerate triangle in projection. This excludes a vertical reference plane. In local coordinates with z toward the cameras, write each reference plane as z + p x + q y = h. Holding the side of each vertex fixed gives a bounded polyhedron in (p,q,h). Its corners have three independent contacts. The lower bound of the difference between the two heights is a minimum of affine functions over the endpoint vertices. This concave function attains its minimum at a corner. The upper bound follows by reversing the signs. I checked the two endpoints against the **same** reference plane throughout. Equality is reported only with an explicit feasible placement. An empty viewing region is reported as a failed fit.

**Route search.** The [guide list](src/joins.json) fixes the proposed routes. I sampled each leg at intervals no greater than 0.0125 row spacing. Each station permits offsets in a disk of radius 0.20 spanning the local transverse direction and depth. I smoothed the direction at turns with a Gaussian of scale 0.10. Each grid point can connect to offsets up to one grid index away along each axis at the next station. At the two ends I required agreement within six native pixels per axis in each primary photograph. Trials also use tighter and looser readings, different radii and step sizes, and a separate test omitting 0.12 units at both ends.

At each station I projected each allowed position through the camera model and bilinearly sampled grayscale. A dynamic program maximized the lowest whole gray level across the search photographs and stations. Ties favour smaller summed squared offsets. The saved segment minima come from rechecking the chosen paths at approximately quarter-pixel spacing or finer. A margin of one uses the darkest pixel in each 3 × 3 neighbourhood before interpolation. The depth counterexample adds a smooth cosine-shaped bend with a peak of ±0.25 spacing over a 0.60-spacing section of a five-view path. Both ends stay fixed. I tested each altered curve independently of the initial search tube and retained examples that preserve the floor of the original minimum. These are synthetic tests of what the photographs can distinguish. They do not reconstruct otherwise unseen metal.

## Reproduction

From the project root, use the existing Python and Node dependencies. Add `--archive /path/to/2014-07-23-site.zip` to verify the source JPEGs again. The stored crops are sufficient for an offline rerun.

```sh
python scripts/joins.py
node scripts/build.mjs
node scripts/inline.mjs
node scripts/check-joins.mjs
node scripts/check-repeat.mjs
```

[Measurement source](scripts/joins.py) · [Path coordinates](evidence/joins/paths.json) · [Alternative paths](evidence/joins/alternates.json) · [Geometry](evidence/joins/geometry.json) · [Independent reprojection and brightness checks](scripts/check-joins.mjs)
