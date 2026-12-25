# MH17 | Where could the three opening axes meet?

**[Does the P10 edge join the sheet?](aircraft.html#continuity)** · [Compare the shapes](continuity.html) · [Photographs and five rounds of tests](CONTINUITY.md). A dark spot repeats in four photos. The edge descends toward the sheet, but the visible detail stops short of establishing a join.

**[Inspect the P10 edge in five photographs](aircraft.html#arc)** · [Standalone 3D comparison](arc-check.html) · [Five rounds of checks](FIVE.md). Four photos support a common boundary along part of the J007 trace. Individual photos also contain competing edges. The lower opening and P11 remain ambiguous.

**[Compare the edges with the surrounding sheet](aircraft.html#skinmap)** · [Rotate the surface and inspect five photos](skin-map.html) · [Measurements and limits](SKIN-MAP.md). The upper arc of P10 stands out after accounting for local curvature. Aligning J008 by exterior texture reduces two edge discrepancies. Neither measurement establishes a trajectory.

**[Check for a second contact](aircraft.html#rearpath)** · [Interactive photos and 3D lines](rear-path.html) · [Evidence and calculations](REAR-PATH.md). A line joining two dark marks passes through P10 in the main model. Three fastener centres also pass the same test. No opening has a verified second contact.

**[Compare the timber-jig photographs](aircraft.html#sightlines)** · [Test all 18 axes](sightlines.html) · [Findings and measurements](JIG-TIPS.md). Three photos distinguish the two lower marks. Two tracings of the same opening change its bearing by 11°. A common physical origin remains unresolved.

**[Inspect the two close readings](aircraft.html#sightlines)** · [Camera tests and source pixels](SIDE-BUNDLE.md). The AP front photograph places two readings in one dark patch. Fitting the side camera without window symmetry reduces much of the discrepancy. The three openings still lack reliable positions in the aircraft frame.

**[Do the three camera views agree?](sightlines.html)** · [Evidence and calculations](SIGHTLINES.md). With the earlier window-based camera map, the left sill discrepancy survives even when each opening can move freely in 3D. The right windscreen guide with ABC04 also fits the 1997 photograph more closely than the frontal pair alone.

**[New cockpit angles](cockpit.html#oblique)** · [Front bulkhead](cockpit.html#plate) · [Measurements and limits](OBLIQUE.md). Adding ABC04 reduces the median error at three right windscreen corners in D590 from 13.9 to 4.8 px. The left sill and possible shared origin remain unresolved.

**[Revised placement](skin-contact.html)** · [Before and after](skin-contact.png). The side-photo placement puts the opening group on the reference skin by construction. The original front-view placement missed by 26 cm. The camera conflict leaves a physical source unresolved.

[Aircraft and origin](aircraft-origin.html) · [Render](aircraft-origin.png) · [Projection chart](origin-plot.html) · [Fits](evidence/origin/fits.csv) · [Angle tests](evidence/origin/ranges.csv) · [Discrepancies PHOTO-87, PHOTO-92 and PHOTO-93](INCONSISTENCIES.md)

**A candidate projection lies about 41 row spacings toward the P10 end of the group.** This is the point in the reference plane that needs the smallest maximum rotation of the three tip axes to make them meet. No unadjusted common intersection exists. Measuring the whole rims moves the candidate across the group to the P11 side. The evidence leaves both the side and the distance of a physical source unresolved.

## All extrapolations in one frame

[Interactive overlay](all-lines.html) · [Full-size render](all-lines.png) · [Current positions](evidence/origin/skin-placement.json) · [Original line coordinates](evidence/origin/extensions.csv) · [Cross-section widths](evidence/origin/widths.csv)

The twelve axes come from three openings measured four ways. Each colour represents one reading of P10, the opening below it and P11. I used the three-view tip solution and the three full-rim readings shown in the aircraft viewer. The omitted-view checks and single-photo tip tests reuse the same tip observations and stay in the sensitivity table. No additional impact count follows from plotting the readings together.

The **Surface axes** view extends each line through its own measured centre in both directions in the panel reference plane. The aircraft view draws ten metres each way for visibility and hides portions behind the shell. The chart enlarges transverse distances. Choose **Cockpit close-up** to see the same white cross-section at the aircraft scale. **Fitted 3D paths** deliberately rotates each set to pass through its own fitted point at a user-selected depth. **Four depth lines** shows the free normal through each of those projections. The apparent convergence in the fitted view follows from its construction.

For the simultaneous comparison only, all readings use the same origin and orientation, the centroid and mean direction of the three-view tips. At station s, each measured axis crosses the transverse section at y + (s − x) tan(a), where x and y locate its centre and a is the bearing relative to that direction. The width is the largest transverse coordinate minus the smallest. This piecewise linear width can change slope only at pairwise crossings. I evaluated all finite crossings to find the minimum. The chart shows the width of the visible subset. The narrowest button restores all twelve lines.

The minimum is **1.79 row spacings at +1.07**, within the opening cluster. At the earlier adjusted tip candidate, −40.99, the unadjusted readings span **10.95 spacings**. The alternative measurements disagree increasingly at that distance. Some of the spread reflects how different views trace the same opening. It cannot quantify the size of a source or establish whether there was just one. This comparison updates PHOTO-87.

## Inputs and conditions

I used the [three front photographs and original readings](CAUSE.md) and the [reconstructed centres and axes](evidence/trace/model.json) from the [earlier projection test](TRACE.md). The full-rim axes come from the area moments of each outline after rectification to the reference plane. They use different centres as well as different bearings. These are alternative measurements of the same openings. The stripe, reported paths, rods, detonation estimates and full-aircraft placement have no role in the fit.

For a trial common origin, assume each long axis represents the projection of a straight path through its opening centre onto one common plane. Assume the relative positions and orientations on that plane have survived the damage. Both assumptions are unverified. A tear, an irregular projectile, a bent surface or subsequent deformation could break that relationship. Neither line end has a known order.

One spacing is the median of three adjacent distances along r1 through r4. Zero is the centroid of the three openings for each fit. Positive runs along the mean of the three unit axes oriented toward increasing local x and y, toward the P11 side. Negative runs toward P10. These signs label positions, without indicating travel. They have no assigned compass or aircraft direction.

## Two different estimates

* **Keep the measured axes fixed.** The point minimizing the sum of squared perpendicular distances lies at −28.68 spacings along the mean axis. The root mean square miss is 0.357 spacing. The lines still miss each other there. The viewer shows this point in white.
* **Allow the smallest change that makes the axes meet.** Minimize the largest absolute bearing change at any of the three centres. The solution lies at −40.993 along the mean axis and −0.143 across it. In the original local reference frame this gives (−28.278, −28.563) spacings. The required rotations of P10, lower and P11 respectively are −0.65473°, +0.65473° and +0.65473°. The viewer marks this conditional solution in gold.

| Reading | Closest fit along axis | Smallest-rotation fit along axis | Maximum turn needed |
|---|---:|---:|---:|
| Three-view tips | −28.68 | −40.99 | 0.655° |
| J007 whole rims | +14.44 | +16.42 | 1.030° |
| J012 whole rims | +10.33 | +11.26 | 1.349° |
| J015 whole rims | +10.43 | +16.04 | 2.220° |
| Tips without J015 | −20.98 | −21.02 | 0.039° |
| Tips without J012 | −26.26 | −54.81 | 0.797° |
| Tips without J007 | −1.53 | +3012.06 | 1.388° |

Each row uses its own centroid and mean bearing. In the last row, changes of 1.396° already allow parallel axes. The very distant crossing illustrates instability. A small best-fit rotation alone cannot select the correct reading.

## Sensitivity to the angle allowance

Holding the centres fixed, allow each of the three tip bearings to change independently in either direction. The following ranges are possible signed coordinates along the mean axis. The slider controls a trial tolerance. Its default of 1° is illustrative. There is no calibrated error distribution or confidence interval.

| Maximum turn per tip axis | Allowed positions in row spacings |
|---|---|
| 0.50° | None |
| 0.75° | −48.04 to −35.00 |
| 1.00° | −87.35 to −25.37 |
| 1.25° | −476.55 to −19.97 |
| 1.31° | At or below −19.01, or at or above +7011.05 |
| 2.00° | At or below −14.75, or at or above +61.82 |

Half the measured spread in tip bearings is 1.30618°. Beyond this threshold there is a shared interval of parallel directions. At sufficiently large distances toward either end, the offsets between centres become negligible and the projected bearings can all meet the tolerance. There is no finite outer bound. The chart clips the drawing to −95 through +45 and prints the full allowed range beneath it.

## Calculation

Rotate the reference plane so that its horizontal coordinate follows the mean axis. For a measured centre (u,v), bearing a relative to that axis and tolerance e, a trial station x allows all transverse positions between

    v + (x − u) tan(a − e)    and    v + (x − u) tan(a + e).

The lower and upper ends exchange at x = u. Split at the three centre stations. Within each piece every bound is linear in x. A common point exists exactly when every lower bound is at or below every upper bound. Intersect those nine linear inequalities and keep the resulting intervals, including unbounded ends. All tested angles stay away from the tangent singularity. Bisection on e finds the first feasible point. The plotted area samples the vertical slices at display resolution. The reported intervals use the inequalities directly.

For the adjusted tip fit, every point (−40.993, −0.143, z) in the rotated frame has the same projection for any finite z. The **Panel** view joins an arbitrary point on that line to the three projected centres. The measured field mesh provides context in the same local units. The lines are drawn through the surface for visibility. Slider extremes are display choices. The mesh itself is deformed and supplies no measured impact angle. A verified second contact on a separately located surface could supply the missing depth constraint. The [rear-strip check](STRIPE.md) has yet to identify one.

## Reproduction

Run `node scripts/origin.mjs` to write both CSVs. The [solver](src/projected-origin.mjs) uses no external packages. The [checks](scripts/origin.mjs) compare against the earlier least-squares coordinates, recompute the three signed rotations, test the parallel threshold, and compare interval membership with direct vertical slices at 1,601 stations for each of 15 tolerances and 10 readings. Run `node scripts/build.mjs` for the interactive files. The optional PNG export uses `node scripts/aircraft-status.mjs --png` with ImageMagick, esbuild and @napi-rs/canvas available.

## Placing the candidate on the 3D aircraft

[Contact check](skin-contact.html) · [Original and revised fits](skin-contact.png) · [Aircraft with 12 axes](all-lines.html) · [Trial origin](aircraft-origin.html) · [Surface coordinates](evidence/origin/skin-placement.json)

**All twelve axes now touch the fuselage at their own opening centres.** This is a local constraint in the display. The three openings were measured four ways. They do not supply twelve independent trajectories. The axes lie along the reference surface at the openings. Nothing in this placement determines penetration angle, depth or direction of travel.

**How the placement was made.** The [side photograph H03](evidence/aircraft/H03.jpg) shows the group below the window sill. I matched [seven approximate window corners](src/sill-registration.json) with the [fitted opposite-side windows](evidence/airframe/cockpit.json). This assumes left-right symmetry and an affine approximation from longitudinal and vertical coordinates to the photograph. The right-to-left reflection leaves both of these coordinates unchanged. Two readings extrapolate damaged corners. One missing corner was excluded. The root mean square corner discrepancy is 6.92 image pixels.

1. Invert this two-dimensional map at ten retained field landmarks in H03. Withhold P10, the lower opening and P11. Intersect each lateral line with the left side of the actual triangulated reference shell. This supplies a transverse coordinate by assumption.
2. Fit one rotation, positive scale and translation from the ten July landmarks to those reference points by least squares. The [solver](scripts/sill-placement.py) keeps the field geometry rigid apart from one common scale. Evaluate the three excluded field landmarks in H03. Their misses are 1.86, 2.14 and 1.42 pixels respectively.
3. Keep the fitted opening group's longitudinal position and height. Move its reference-plane centroid 2.41 mm laterally onto the mesh and turn the local plane 1.26° to match that face's normal. Transfer each measured point along that normal onto the nearest local triangle. All twelve centres fall on the same planar patch to numerical precision. The [mapping](scripts/skin-placement.mjs) keeps the angular differences between readings. The torn outer portions of the field mesh can still intersect the intact reference.
4. Recheck the withheld H03 positions after the local adjustment. They miss by 1.89, 2.20 and 1.37 pixels. The images were already available during the work. These are internal tests. The small errors measure agreement with this particular side image.

**The front views expose an unresolved conflict.** I transferred the new pose through the inverse of the original mounted-cockpit transform and checked the same twelve landmarks in each front camera. The [per-landmark results](evidence/origin/sill-errors.csv) give median H12 and H16 errors of 76.4 and 99.2 working pixels, compared with 12.4 and 10.6 in the original front-view fit. Neither fit is an independently verified in-flight pose. This discrepancy remains open as [PHOTO-95](INCONSISTENCIES.md). A calibrated oblique photograph or surveyed window and skin coordinates would help distinguish camera errors from shape and placement errors.

**What changes in the trial view.** The new display scale is 30.34 mm per row spacing. Omitting one of the seven corners at a time gives 29.81–31.26 mm. The [seven variants](evidence/origin/skin-trials.csv) appear as purple dots when selected in Plane + origin. They do not cover the disagreement between front and side placements. Under the tip-based construction, the trial displacement from the group in metres aft, right and up is approximately

    (−0.868, +0.534, +0.713) + d (−0.375, −0.901, +0.219).

The slider controls d in metres. Its starting value of +1 m is illustrative. Measured axes and trial segments are depth-tested against the aircraft. Diagnostic labels and the adjustable source marker are guides. The contact comparison draws the axes over the panel for inspection. The chart below it refers only to the original 26 placements.

**Verification.** The [independent test](scripts/check-skin-contact.mjs) checks the shortest distance from each centre to the actual shell and intersection at that same centre, including tangent lines. It checks every projected angular adjustment at depths −5, −1, 0, 1 and 5 m. All 12 anchors and all 60 trial contacts pass at a numerical tolerance of 0.0000001 m. This tolerance describes software arithmetic only.

Run from the project root with Node, Python, NumPy, SciPy, esbuild and ImageMagick. The final image export also needs @napi-rs/canvas.

    node scripts/origin.mjs
    python3 scripts/origin-aircraft.py
    python3 scripts/aircraft-contact.py
    python3 scripts/sill-placement.py
    node scripts/build.mjs
    node scripts/check-skin-contact.mjs
    node scripts/aircraft-status.mjs --png

## Archived front-view placement

The [original fit](skin-gap.html) is retained for comparison. Its coordinates and the formula below describe the earlier registration only.

**How the provisional scale was obtained.** Of the 13 [field landmarks](evidence/cockpit-state/model.json) retained by the [prior panel comparison](COCKPIT.md), 12 have measured positions in both H12 and X16. X16 is the original image for H16. I divided its coordinates by 2.88 and used the existing calibrated H12 and H16 cameras. I fitted one rotation, one positive scale and one translation from the July geometry to the mounted cockpit. Each working pixel coordinate has equal weight in the sum of squared residuals. I ran eight starting rotations and kept the lowest residual solution with all landmarks in front of both cameras. H03 identifies the area in the side photograph but its earlier affine fit supplies no metric coordinates.

I composed the result with the [window-based cockpit fit](WHOLE.md). The resulting [matrix](evidence/origin/panel-frame.json) takes coordinates in reference-plane spacings to metres aft, right and up. The fitted spacing is about 24 mm. The three-view tip projection is about 0.99 m from the opening centroid in this plane. The scale and orientation depend on the camera fits, the assumed correspondence of marks and the assumption that the field panel kept its shape into the display. The display may differ from the in-flight assembly. This fit is archived in the contact diagnostic.

For a chosen depth d in metres along the fitted plane normal, the trial position relative to the opening group in aircraft coordinates is approximately

    (−0.637, +0.616, +0.444) + d (−0.601, −0.772, +0.208) metres.

Positive depth points toward the front faces seen by the July cameras. The display starts at +1 m to separate the symbols visually. Neither that choice nor the ±5 m slider endpoints are measured. In particular, the lateral offset can change sign with depth. The position of an external source is unresolved. Select **Origin fit** for the angle sensitivity and **Panel** for the independent demonstration in local units.

**Registration checks.** In [the two mounted views](evidence/origin/registration.csv) the median misses are 12.4 working pixels in H12 and 10.6 in H16. When each landmark is removed from both photographs in turn, its predicted position misses by a median of 15.4 and 14.3 pixels, with maxima of 36.2 and 40.2. The two front views are similar. They offer limited depth leverage and the residuals rule out treating the placement as exact.

The [25 alternative placements](evidence/origin/placement.csv) use the tip fit. The 12 omissions above produce spacings of 22.4 to 27.4 mm and move the zero-depth point by up to 0.164 m. Separately, the 13 earlier cockpit variants move it by up to 0.316 m. They are sensitivity tests sharing the same photos. They do not include unknown deformation, incorrect identification or angle error.

The [placement solver](scripts/origin-aircraft.py) reads the saved photo measurements and camera solutions. No published trajectory, explosion location or projectile classification enters it.

## Checking the gap to the fuselage

**Correction to the interpretation of the aircraft overlay.** I checked that the photographed panel and its projected marks used the same transform. I failed to check the separate requirement that the marks meet the aircraft skin. The photographic assembly was positioned using the intact right-side cockpit windows. The field piece was then fitted to the mounted assembly. The [aircraft reference](WHOLE.md) was built from approximate elliptical cross-sections. Neither fit requires the left panel to sit on this shell. The earlier line overlays were drawn through the model and could look attached in a side view.

The original mode in the [edge-on view](skin-gap.html) uses the actual July mesh and the same transform. The camera and scale stay fixed when switching placements. The measurement runs from the centroid of the three tip midpoints in the panel plane to the closest point on a fuselage triangle. The viewer hides the decorative window guides for this check. The skin and textured panel occlude each other. The colored axes and ruler are drawn on top so their positions remain visible even behind the skin.

* In the original fit, the centroid is **26.03 cm outside** the reference skin. The [12 anchor positions](evidence/origin/contact.csv) lie 25.38 to 27.11 cm outside it. The [independently stored field landmarks](evidence/origin/contact-landmarks.csv) for P10, lower and P11 are 26.18, 26.04 and 27.05 cm from it before flattening. The landmarks share the same placement.
* Extending each unadjusted axis infinitely in both directions gives **zero intersections**. The closest approach of any axis is 14.45 cm. Including every mesh part, even the stylized window guides, also yields zero intersections. This check applies only to the projected opening axes. The selectable trial paths impose a different direction.
* Of the [25 alternative placements](evidence/origin/contact-variants.csv), only omitting the 1997 Z97 nose landmark makes the axes intersect. That fit puts the group 4.63 cm **inside** the shell. All 12 axes cross the shell somewhere, which still fails to place the opening centres on it. Removing individual panel landmarks leaves the group 25.14 to 27.28 cm outside. The omission trials share photos and are sensitivity checks, with no probability interpretation.

This discrepancy could arise from the approximate nose profile, camera or window alignment, panel alignment, deformation, or a combination. It measures a conflict between reconstructions. It gives no evidence that the sheet was physically separated at the moment the damage formed. Forcing contact would add a constraint to the model. Neither the altered placement nor the original demonstrates a path or a common physical source.

The [geometry check](scripts/aircraft-contact.py) intersects two-sided lines with the viewer's triangles. For a point it tests perpendicular feet on faces and nearest points on finite edges. For a line missing a triangle, it checks all three edges projected perpendicular to the line. A lateral ray through the opening group determines inside or outside. Each omission transform follows from the recorded group centre, displacement to the adjusted projection, unit depth vector and scale. Run the placement steps above, then `python3 scripts/aircraft-contact.py` with NumPy and Node available, then rebuild the HTML and PNGs. The retained discrepancy is PHOTO-94.
