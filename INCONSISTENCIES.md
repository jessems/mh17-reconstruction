# MH17 | Discrepancy log

[Aircraft from photos](AIRCRAFT.md) · [Wreckage sites](SITES.md) · [Original pixels](NATIVE.md) · [Depth at P06](RELIEF.md) · [Three-view check](THREE.md) · [Across the gap](GAP.md) · [Thin detail](STREAK.md) · [Row test](ROWS.md) · [P06 from behind](REVERSE.md) · [Flickr tests](PATHS.md) · [Frame tests](LAYERS.md) · [Photograph analysis](PHOTOGRAPHS.md) · [Interactive viewer](photo-archive.html#issues) · [Archived comparisons](ARCHIVE.md)

**200 open · 41 explained.** FIELD entries cover the crash-site surfaces. AIR entries cover the 3D photo fits. SITE records cover the maps and unlocated ground photographs. PHOTO entries cover the current measurements and the correction to the earlier estimate. CVR, GEO and MAT entries preserve the earlier work for audit. They do not supply constraints to the photo fit. Only “Source conflict” means the documents directly disagree. Other entries track measurement limits, model differences and apparent discrepancies with an explanation. Open means evidence is still needed to settle the issue. Explained entries remain for traceability.

Edit [the register](src/issues.json) and run `node scripts/build.mjs` to regenerate this file and the viewer. Retain existing IDs, evidence and resolution history when new information changes an entry. Each record specifies the observed difference, its effect and a check that could resolve it. Page numbers refer to PDF pages.

## PHOTO-203 · The two smaller marks look green in J016 and dark in other views

**Open · Viewing conditions**

In J016 the only two green groups of at least eight pixels in the selected rectangle lie at Below P10 and P11. The same rule finds no green pixels in the three measurement circles in J014. The slot also contains green in J015. Its sightlines can meet those of either J016 green patch at different depths.

A feature can change colour with the view. Light through a gap, an edge, a surface behind it, reflection and processing remain possible. The photographs also differ in focus and exposure.

**Check** — Look for a recognisable feature behind the metal that can be followed into and out of a mark in two views. Use those two views to predict its position in a third photograph before matching it.

[LATER.md](LATER.md) · [evidence/later-check/projections.csv](evidence/later-check/projections.csv) · [evidence/later-check/discs.csv](evidence/later-check/discs.csv) · [evidence/later-check/patches.csv](evidence/later-check/patches.csv) · [evidence/later-search/search.csv](evidence/later-search/search.csv) · [SHARED-POINT.md](SHARED-POINT.md) · [evidence/later-check/slot-bounds.csv](evidence/later-check/slot-bounds.csv)

## PHOTO-202 · The dark patch in J015 extends beyond the shared P10 outline

**Explained · Image boundary**

At a cutoff of 90 after smoothing, the largest dark area in the J015 box spans 125.64 pixels. Restricting the pixels to the part inside all three traces reduces that to 92.85. The selected area extends beyond the common part of the traces.

The unrestricted measure includes dark pixels outside the shared outline. The restricted span exceeds the 90.51 pixel diagonal of the S1 square by only 2.34 pixels. A shadow, another layer or a small change of window could matter. Neither distance measures an object's width.

**Check** — Use Dark span in J015. Change Measure in between Search box and Inside all 3 traces. Compare the endpoints, then try other brightness cutoffs.

[SPACING.md](SPACING.md) · [evidence/spacing-check/spans.csv](evidence/spacing-check/spans.csv) · [evidence/spacing-check/runs.csv](evidence/spacing-check/runs.csv) · [evidence/spacing-check/traces.csv](evidence/spacing-check/traces.csv)

## PHOTO-201 · Two rows lead to P10, but their predicted positions differ

**Open · Existing pattern**

Extending S and L separately lands inside the three P10 outlines in each July close-up. The predicted positions in J015 differ by 18.20 pixels. In J012, with perspective allowed, one more step along each fits the earlier centres best. With ellipse centres half a step on L works at 3.4 pixels per coordinate, just below 3.5 for a full step.

A pre-existing fitting position is possible. This would complicate a count of separate strikes. We have no evidence that either row had to continue. A point inside the trace can even lie on a pale part of the image.

**Check** — Seek a detailed view of this joint undamaged, matched to the surrounding row positions. A reverse view might show a bore or hardware. Repeat the centre readings before looking at the proposed alignment.

[SPACING.md](SPACING.md) · [evidence/spacing-check/common.csv](evidence/spacing-check/common.csv) · [evidence/spacing-check/forecasts.csv](evidence/spacing-check/forecasts.csv) · [evidence/spacing-check/steps.csv](evidence/spacing-check/steps.csv) · [CENTRES.md](CENTRES.md)

## PHOTO-200 · A looser definition of darkness can reverse the local result at P10

**Open · Colour selection**

Using only J, at a cutoff of 60 a 239-pixel area at P10 is separate from a 57-pixel neighbour. At 100 both are part of a 374-pixel area. Its median colour difference from the background is 42.8 compared with 30.8 nearby.

The three marks rank closest to the background in 63 of 80 settings using both July images. Using J alone gives 10 of 80. A green patch is compatible with a gap. Its size and what can be seen through it remain uncertain.

**Check** — Select Show a failure in the colour test. Change only the brightness cutoff. Seek a photograph of a recognisable pattern behind the metal and test whether its edges continue through a mark.

[COLOUR.md](COLOUR.md) · [evidence/colour-check/groups.csv](evidence/colour-check/groups.csv) · [evidence/colour-check/all-groups.csv](evidence/colour-check/all-groups.csv) · [evidence/colour-check/sensitivity.csv](evidence/colour-check/sensitivity.csv) · [FIELD-CHECK.md](FIELD-CHECK.md)

## PHOTO-199 · A pixel can pass the green test but miss the background colour

**Explained · Colour measurement**

At (627, 314) in B, green exceeds both other channels by at least 15. The pixel is 7.81 RGB units from the reference colour. The range covering 95% of the background samples ends at 6.93.

The first rule selects a green tint at any brightness. The second asks how closely all three channels match the measured background. At P11, 46 of 48 positions pass the green cutoff but only nine fall within the background range.

**Check** — Inspect (624, 310), which passes both tests. Compare the two background rectangles separately and examine the pixels that fail the July selection.

[COLOUR.md](COLOUR.md) · [evidence/colour-check/samples.csv](evidence/colour-check/samples.csv) · [evidence/colour-check/background.csv](evidence/colour-check/background.csv) · [evidence/colour-check/groups.csv](evidence/colour-check/groups.csv) · [evidence/press-copies/colour.csv](evidence/press-copies/colour.csv)

## PHOTO-198 · A looser texture search finds a much worse map

**Explained · Image matching**

At the 0.90 distance ratio the search accepts 10 of 626 candidate pairs on the post. Reprojecting the nine distinct pairs gives a miss of up to 279.09 pixels in J058.

The same candidates contain 67 pairs consistent with the map fitted at 0.80, at 64 distinct locations. With those pairs the largest miss falls to 1.72 pixels. The search missed a better map. We tried this comparison after seeing the failure.

**Check** — Apply the saved map without refitting and count all pairs within the same tolerance. Check individual texture matches against both crops. Agreement with a map alone cannot prove a match.

[REAR-CHECK.md](REAR-CHECK.md) · [evidence/rear-check/texture.csv](evidence/rear-check/texture.csv) · [evidence/rear-check/maps.json](evidence/rear-check/maps.json) · [evidence/rear-check/depths.csv](evidence/rear-check/depths.csv)

## PHOTO-197 · A post probably hides the centre of T02 in the rear photograph J075

**Open · Visibility**

All 204 centre estimates land inside a marked patch of concrete. The closest is 20.7 pixels inside. The largest miss on withheld landmarks is 17.2 pixels. The main prediction sits 210.7 pixels beyond the area enclosed by those landmarks.

An alignment error could grow across that gap. The second view, J058, puts some predictions outside the photograph. The absence of an identifiable mark behind T02 tells us little about how many layers were affected.

**Check** — Find a rear view with visible reference points on both sides of T02. Withhold the site when placing that camera. Check what lies between the camera and the predicted position before inspecting the surface.

[REAR-CHECK.md](REAR-CHECK.md) · [evidence/rear-check/summary.csv](evidence/rear-check/summary.csv) · [evidence/rear-check/omissions.csv](evidence/rear-check/omissions.csv) · [evidence/rear-check/depths.csv](evidence/rear-check/depths.csv) · [evidence/rear-check/plane.csv](evidence/rear-check/plane.csv) · [LAYER-CHECK.md](LAYER-CHECK.md)

## PHOTO-196 · An ellipse moves by almost 25 pixels on two crops of one mark

**Open · Landmark selection**

Two windows on J015 l1 put the fitted centre 24.74 pixels apart in the same photograph. Seven of nine repeated marks agree exactly. The simple triangle test separates the edge from the worst control in just one of six comparisons using the ellipse readings.

The 3D edge prediction still improves in all six close views. Using crop middles without reading the marks also yields four improvements. Counts alone are weak evidence for the height of the P10 edge.

**Check** — Give readers only read-centres.html. Save confidence flags and missing readings. Compare first appearances with repeats and run the same tests without moving any point in response to a fit.

[CENTRES.md](CENTRES.md) · [evidence/centre-check/comparisons.csv](evidence/centre-check/comparisons.csv) · [evidence/centre-check/oval/readings/repeats.csv](evidence/centre-check/oval/readings/repeats.csv) · [PERSPECTIVE.md](PERSPECTIVE.md) · [evidence/centre-check/oval/perspective/swaps.csv](evidence/centre-check/oval/perspective/swaps.csv)

## PHOTO-195 · The same press photograph arrived with two different sets of pixels

**Explained · Source copy**

The same image URL returned 2,252,995 and 2,190,551 byte JPEGs. The second response reported resizing service input and output at the same dimensions. The asset URL supplied the larger file. We registered both hashes.

Both versions give the same six overlaps for the July alignment. Of 3,068 placements, 290 change one count by one pixel. One alternative fit gives 13 qualifying positions in place of 14. C and C-web are a single exposure.

**Check** — Repeat field, rim and layers with --press C-web in a separate directory. Compare the tables. Keep both versions separate and reject unrecognised files.

[FIELD-CHECK.md](FIELD-CHECK.md) · [evidence/press-copies/summary.csv](evidence/press-copies/summary.csv) · [reproduction/sources.json](reproduction/sources.json) · [REPRODUCE.md](REPRODUCE.md)

## PHOTO-194 · The additional views of P10 give different support for the height

**Open · Depth check**

With cameras fitted to 13 surrounding centres, lifting the upper edge improves all six close-view predictions. J008 and J014 improve too, but still miss by 5.8 to 9.3 pixels. In the AFP photograph a plane through the highest centre wins for two of three starting views.

The sign of the displacement has more support than its size. The 4.5 mm estimate uses a different camera fit, an estimate of the local surface and a scale for the panel.

**Check** — Remeasure the controls in the oblique views on both sides of the tested arc where possible. Compare the held-out errors of the controls with the edge. Avoid choosing a pose for its fit to that edge.

[RIM-CHECK.md](RIM-CHECK.md) · [evidence/rim-check/two-images.csv](evidence/rim-check/two-images.csv) · [evidence/rim-check/other-poses.csv](evidence/rim-check/other-poses.csv) · [evidence/rim-check/other-photos.csv](evidence/rim-check/other-photos.csv) · [evidence/rim-check/trials.csv](evidence/rim-check/trials.csv)

## PHOTO-193 · A visible hole can remain without full passage

**Explained · Calibration**

DB209 was one of three tilted panels where both outline readings missed vertical by over 50°. The report records no complete passage. DB224 has a described exit and DB223 a measured exit speed.

Selecting on a visible hole mixes different outcomes. For DB223 the two dark areas lie over 50° from vertical at one of the six cutoffs. The nominal reference also depends on camera orientation.

**Check** — Use both photographs, change the brightness cutoff and select the rows with a measured exit. Compare the counts with two readings of a single exposure.

[AXIS-CHECK.md](AXIS-CHECK.md) · [evidence/axis-check/tests.csv](evidence/axis-check/tests.csv) · [evidence/axis-check/paired.csv](evidence/axis-check/paired.csv) · [evidence/axis-check/selection.csv](evidence/axis-check/selection.csv)

## PHOTO-192 · The green corner at T02 is less distinct in the sixth photo

**Open · Edge identity**

With the twelve surrounding marks aligned, the 3D prediction misses the manual choice of G in the AFP photo by 0.6 pixels. A brightness cutoff of 75 locates the low point of the green edge 8.4 pixels away from that choice.

The manual match in the weaker view cannot be treated as a subpixel confirmation. The new camera fit and depth order use only the other five exposures.

**Check** — Have readers locate both boundaries in the AFP photograph before showing predictions or giving them an enlargement from another view. Compare disagreement with the gain from depth.

[LAYER-CHECK.md](LAYER-CHECK.md) · [evidence/layer-check/other-photo.csv](evidence/layer-check/other-photo.csv) · [evidence/layer-check/edges.csv](evidence/layer-check/edges.csv) · [evidence/layer-check/trials.csv](evidence/layer-check/trials.csv)

## PHOTO-191 · The proposed lower bound on hole size used two different denominators

**Explained · Calibration**

The ratio 0.9215 is 28.568 pixels divided by 31 pixels in a print of two holes. The other test series divides by a measured block width. An earlier summary pooled all 24 cases.

We withdraw the exclusion based on 0.92. At the fitted scale, 13 of 17 sites have all nine readings below the historical 18.4 mm threshold. Removing reader A changes the count to 14.

**Check** — Inspect both printed holes, the duplicate on the next page and the ruler ticks in the block photographs. Any proposed physical limit would need evidence under conditions comparable to these marks.

[WIDTH-CHECK.md](WIDTH-CHECK.md) · [KNOWN-DAMAGE.md](KNOWN-DAMAGE.md) · [evidence/width-check/printed-holes.csv](evidence/width-check/printed-holes.csv) · [evidence/width-check/block-widths.csv](evidence/width-check/block-widths.csv) · [evidence/width-check/omissions.csv](evidence/width-check/omissions.csv)

## PHOTO-190 · One corner controls the prediction of the narrow slot

**Open · Image alignment**

The two field photographs give 66 and 71 dark samples of 111 at the narrow green patch. Leaving out t4 at the lower right reduces the counts to 4 and 2. The nearby landmarks also become less accurate.

The three features recur, but how closely the outlines match depends on the chosen map. Seven sill screws and four nearby surface marks give 52 and 73 dark samples without t4. All these fits share the same photographs.

**Check** — Have another reader place the landmarks with the three interiors hidden. Test the transfer against the unused marks and compare all placements before adjusting any overlay.

[FIELD-CHECK.md](FIELD-CHECK.md) · [reproduction/field/anchors.csv](reproduction/field/anchors.csv) · [evidence/field-check/alignment.csv](evidence/field-check/alignment.csv) · [evidence/field-check/sensitivity.csv](evidence/field-check/sensitivity.csv)

## PHOTO-189 · The upper paint line has a better length but a worse position in X16

**Open · Surface orientation**

The visible white/red boundary spans about 56 pixels in X16. The corner plane gives 62 pixels, but its two ends miss by 30 and 24 pixels. The middle plane gives 34 pixels with misses of 25 and 8 pixels.

The field model also misses the nearby rim break. Aligning on the break cuts the lip error to 3.1 pixels, with 8.0 pixels left at the tear. Between mounted views, the rim alone predicts the paint and four fold details within two H12 pixels. A shared placement error and a change in the piece remain possible.

**Check** — Check independently matched details at intermediate positions down the rim. Compare their signed errors with nearby features on the sheet before changing the placement.

[RING-SHIFT.md](RING-SHIFT.md) · [evidence/ring-shift/lines.csv](evidence/ring-shift/lines.csv) · [evidence/ring-shift/depth.csv](evidence/ring-shift/depth.csv) · [evidence/ring-shift/mounted.csv](evidence/ring-shift/mounted.csv) · [evidence/ring-shift/refit.csv](evidence/ring-shift/refit.csv) · [STRIP-TILT.md](STRIP-TILT.md) · [evidence/strip-tilt/mounted.csv](evidence/strip-tilt/mounted.csv) · [evidence/strip-tilt/display.csv](evidence/strip-tilt/display.csv) · [evidence/strip-tilt/neighbours.csv](evidence/strip-tilt/neighbours.csv) · [PAINT-CORNER.md](PAINT-CORNER.md) · [RED-STRIP.md](RED-STRIP.md)

## PHOTO-188 · The red strip has a different width and upper corner in the intact fit

**Open · Surface orientation**

The fitted intact red band spans 34.6 cm at the seam. The field plane gives 30.4 cm. The angles between the seam and upper paint edge are 112.7° and 96.4°. At the lower edge they agree within 1.5°.

A fit can preserve local distances without recovering the original bearing of R03. The upper corner lies beyond the field stereo controls, and the two intact cameras also disagree on position.

**Check** — A later close-up shows the same turn at the lip. The extended plane misses its corner by 17.2 pixels. Matching 12 nearby details misses by 1.5 pixels. Compare the two surface fits against an independent side view of the unmounted strip, and check the width on the intact left side.

[STRIP-TILT.md](STRIP-TILT.md) · [PAINT-CORNER.md](PAINT-CORNER.md) · [evidence/paint-corner/edge-tests.csv](evidence/paint-corner/edge-tests.csv) · [evidence/paint-corner/checks.csv](evidence/paint-corner/checks.csv) · [evidence/paint-corner/spans.csv](evidence/paint-corner/spans.csv) · [NOSE-CURVE.md](NOSE-CURVE.md) · [evidence/nose-curve/corners.csv](evidence/nose-curve/corners.csv) · [evidence/nose-curve/checks.csv](evidence/nose-curve/checks.csv) · [evidence/nose-curve/trials.csv](evidence/nose-curve/trials.csv) · [RED-STRIP.md](RED-STRIP.md)

## PHOTO-187 · The red and blue paint meet along a line with two ends

**Open · Feature identity**

The old nose-ring control sits near the start in H03, inside the stripe in H12 and beyond its far end in X16. With the near end left out of the placement fit, the field pair predicts it about 60 pixels from the old X16 pick and 2 to 4 pixels from the measured start.

A single control mixes several locations. The earlier camera studies retain their inputs. The red-strip study excludes both nose-ring controls from its H03 camera fit.

**Check** — Match both ends separately, predict each in a third view and repeat the side-camera fit with those controls removed and replaced.

[RED-STRIP.md](RED-STRIP.md) · [evidence/red-strip/boundary.csv](evidence/red-strip/boundary.csv) · [evidence/left-controls/controls.csv](evidence/left-controls/controls.csv) · [SIDE-CAMERA.md](SIDE-CAMERA.md)

## PHOTO-186 · The nearby point fits the roof angles but may be behind the metal

**Open · Surface orientation**

The first point lies behind the surface at all seven gouges on both the mounted and fitted roofs. The refitted point gives three on the mounted roof and two on the fit to intact photographs. The two lines dip 1.3 and 4.1 mm below the fitted surface.

Agreement in projected direction alone cannot establish a direct approach from outside.

**Check** — Measure the transverse seam in a second intact view with distinct fasteners. Its bend along the aircraft and the curvature across the roof both affect the apparent arc.

[GREY-SKIN.md](GREY-SKIN.md) · [evidence/grey-skin/trials.csv](evidence/grey-skin/trials.csv) · [ROOF-CURVATURE.md](ROOF-CURVATURE.md) · [evidence/roof-curvature/results.csv](evidence/roof-curvature/results.csv) · [evidence/roof-curvature/placement.csv](evidence/roof-curvature/placement.csv)

## PHOTO-185 · Two front views put the roof pit beyond the paint line

**Explained · Feature identity**

The end of the line in X16 is 37 pixels from the old pit reading. Matching the end in X16 and D590 predicts it in H12 within a pixel. The old fit puts it 12 pixels away.

The new roof study uses the paint line end. The earlier opening studies and their fit displays retain the old registration for comparison.

**Check** — Use the end of the same line in all views. Compare the roof with this control corrected and removed.

[GREY-SKIN.md](GREY-SKIN.md) · [evidence/grey-skin/pit.csv](evidence/grey-skin/pit.csv) · [evidence/grey-skin/trials.csv](evidence/grey-skin/trials.csv) · [ROOF-TEST.md](ROOF-TEST.md)

## PHOTO-180 · The side photograph seemed to disagree with the corrected panel by 46 pixels

**Explained · Camera registration**

One pixel of error in H12 becomes about 17 in H03 when parts are located from the front pair alone. Solving the three photographs together gives a typical miss of 2 pixels and moves the panel by at most 2.4 cm. Five of 21 matches did not show the same point.

The side view supports the corrected placement. It cannot fix the placement without the front pair.

**Check** — Match the upper joint behind the window again. It still misses by 12 pixels.

[PANEL-PLACE.md](PANEL-PLACE.md) · [SIDE-CAMERA.md](SIDE-CAMERA.md) · [evidence/side-camera/placements.csv](evidence/side-camera/placements.csv)

## PHOTO-179 · Nine matched details miss by about 16 pixels at any panel size

**Explained · Feature identity**

Six of twelve front marks were on the wrong feature and miss by 14 to 39 pixels. With 18 corrected openings, one rigid panel fits both front photographs with a typical miss of 1.0 pixel.

The earlier frontal placements were off by up to 14 cm at the smaller size and 55 cm at the larger one. Results that depend on the panel's place were rerun.

**Check** — Have an independent reader match the openings again without seeing the fit.

[PANEL-PLACE.md](PANEL-PLACE.md) · [evidence/panel-place/earlier-details.csv](evidence/panel-place/earlier-details.csv) · [evidence/panel-place/left-out.csv](evidence/panel-place/left-out.csv)

## PHOTO-178 · Laying all 13 window screws over the hangar row gives a much smaller panel

**Explained · Deformation**

The full row gives 0.458 m per July unit and misses by 2.4 pixels. The straight part, screws 4 to 12, gives 0.574 and misses by 0.6 pixels.

Screws 1, 2 and 13 sit about half a gap off the line in the July photographs, so the strip is bent at both ends. The full-row value was not used.

**Check** — Repeat with an independent reader picking the screws.

[PANEL-SCALE.md](PANEL-SCALE.md) · [evidence/panel-scale/scale.csv](evidence/panel-scale/scale.csv) · [evidence/panel-scale/straight.csv](evidence/panel-scale/straight.csv)

## PHOTO-177 · The shape score prefers blocks on holes made by bullets

**Open · Model discrimination**

On six .30-calibre test holes a mix of blocks averages 84% overlap and a round shape 76%. On 18 holes made by a known block, a mix of other blocks scores 86% and the true block 85%.

A higher overlap for small-element sets on the MH17 panel does not identify what made the openings.

**Check** — Repeat with test holes made at fragment speeds, and penalise families that can take many shapes.

[KNOWN-DAMAGE.md](KNOWN-DAMAGE.md) · [evidence/known-damage/shape-only.csv](evidence/known-damage/shape-only.csv) · [PROFILE-ORIGIN.md](PROFILE-ORIGIN.md)

## PHOTO-176 · Readers disagree on what counts as the opening at T01 and T02

**Open · Edge identity**

Reader A included a green area below the dark area. Reader B and the earlier outline left it out. Overlap falls to between 36% and 54%. At T02 the round detail D is inside A’s outline and outside the other two in all three exposures.

The visible upper and green corners at T02 have different depths. Either a fold or separate pieces could explain them. The measurements cannot yet identify a complete opening in the outer sheet.

**Check** — Find a cross-section or a view registered on the opposite face. Test whether the green patch continues under the upper sheet. T01 needs its own depth test.

[RETRACE.md](RETRACE.md) · [evidence/retrace/agreement.csv](evidence/retrace/agreement.csv) · [retrace.html](retrace.html) · [LAYER-CHECK.md](LAYER-CHECK.md) · [evidence/layer-check/trace-test.csv](evidence/layer-check/trace-test.csv) · [evidence/layer-check/omitted.csv](evidence/layer-check/omitted.csv)

## PHOTO-175 · The earlier outline below P10 includes a strip in J015 that both new readers excluded

**Open · Edge identity**

Both readers stopped at a pale strip across the opening. The earlier outline continued past it to a bright area. Overlap is about 30% and the long axis turns by 39° to 44°.

The bearing of this opening in J015 depends on whether the strip lies in front of the opening or is part of the sheet.

**Check** — Measure the depth of the strip against the sheet on both sides of it.

[RETRACE.md](RETRACE.md) · [evidence/retrace/agreement.csv](evidence/retrace/agreement.csv) · [retrace.html](retrace.html)

## PHOTO-174 · V1 and E01 have sunken edges while nine other openings have raised ones

**Open · Local relief**

Four sections of V1 lie 2.0 to 3.3 mm below the nearby sheet and one section of E01 lies 3.5 mm below it. Nine openings have at least one raised section. T02 has both.

The panel does not show one consistent bending direction, so the edges do not establish a direction of travel.

**Check** — Repeat the measurement on damage of known direction, and look for a rear view of V1 or T02.

[RIM-RELIEF.md](RIM-RELIEF.md) · [evidence/rim-relief/sectors.csv](evidence/rim-relief/sectors.csv) · [retrace.html](retrace.html)

## PHOTO-173 · Fitting an extra deformation rule still leaves range unstable

**Open · Geometry**

With the frontal 9N314M templates, the first search selects extension in the three-view fit, gaining under 0.02 percentage points in training. The omitted-view score falls from 71.1% to 70.6%. Omitting J012 still puts the point about 50 m from the group.

Outline distortion and angle can compensate for one another. The extra fit parameter does not recover a stable distance.

**Check** — Constrain relative depth on a separate layer and measure a second contact before using the fitted range physically.

[DEFORMATION.md](DEFORMATION.md) · [evidence/deform/summary.csv](evidence/deform/summary.csv) · [evidence/deform/selected.csv](evidence/deform/selected.csv)

## PHOTO-172 · Lengthening alone cannot account for the narrow traced widths

**Open · Geometry**

At the frontal scale, the median lower bound on the missing fraction of a 20 mm disk is about 22%. The earlier scale reduces it to about 8%.

A failure to see a full diameter could reflect folded material, scale, occlusion or the absence of such a cut. Uniform reduction of a profile is indistinguishable from changing its size.

**Check** — Recover a reliable local scale and compare both faces of an opening.

[DEFORMATION.md](DEFORMATION.md) · [evidence/deform/strip-bounds.csv](evidence/deform/strip-bounds.csv)

## PHOTO-171 · The raised upper arc of P10 changes the apparent boundary between views

**Open · Geometry**

Across six ordered tests, a single fitted height predicts the omitted trace with median errors of 0.26–1.09 native pixels. The plane used in the profile study gives 2.70–13.74 pixels.

The short visible arc is displaced relative to its surroundings. A planar silhouette cannot fully describe it. Attachment and the timing of the displacement remain unresolved.

**Check** — Recover a continuous texture track from the arc onto the surrounding sheet or find a registered reverse view.

[DEFORMATION.md](DEFORMATION.md) · [evidence/deform/pair-test.csv](evidence/deform/pair-test.csv) · [evidence/deform/contrast.csv](evidence/deform/contrast.csv) · [deform.html](deform.html)

## PHOTO-170 · The fitted origin moves from nearby to effectively parallel

**Open · Geometry**

With the 9N314M templates at frontal scale, the finite point sits 2.08 m from the 17-site centre. Omitting J012 moves it to 50.34 m. Repeating the search gives 72.36 m for that omission.

Point predictions average only 0.62 percentage points above the parallel fit. A range along the bearing remains poorly constrained.

**Check** — Identify contacts on separate layers with a known registration and enough separation to measure inclination.

[PROFILE-ORIGIN.md](PROFILE-ORIGIN.md) · [evidence/profile-origin/fits.csv](evidence/profile-origin/fits.csv) · [profile-origin.html](profile-origin.html)

## PHOTO-169 · Bow-tie assignments can lose the waist entirely

**Open · Geometry**

The frontal 9N314M fit assigns five sites to a model bow-tie. Three produce convex silhouettes. A plain block substituted for the bow-tie in the mixture yields 71.7% mean omitted-view overlap against 71.1% for the waisted set.

A selected label cannot establish the original cross-section. P10 fits the block control better across the withheld photographs.

**Check** — Test independently measured element contours, recover the hidden rim and compare both faces before interpreting a waist.

[PROFILE-ORIGIN.md](PROFILE-ORIGIN.md) · [evidence/profile-origin/bow-projections.csv](evidence/profile-origin/bow-projections.csv) · [evidence/profile-origin/summary.csv](evidence/profile-origin/summary.csv)

## PHOTO-168 · Most traced widths fall below an ideal full-calibre 20 mm cut

**Open · Geometry**

Across all three views and four plane choices, 15 of 17 openings stay narrower than 20 mm at frontal scale and 14 at the earlier scale.

Intact full-width circular cuts are a poor match for most traces. Folding, material loss, secondary fragments, uncertain scale and occlusion limit interpretation.

**Check** — Establish a scale reference on this panel and measure the unobscured through-opening at both faces.

[PROFILE-ORIGIN.md](PROFILE-ORIGIN.md) · [evidence/profile-origin/widths.csv](evidence/profile-origin/widths.csv) · [evidence/profile-origin/summary.csv](evidence/profile-origin/summary.csv)

## PHOTO-167 · Similar shape scores leave the passing object unidentified

**Open · Geometry**

The projected ellipse averages 79.1% overlap and the rounded slot 78.2% over 17 panel sites. At P10 an ellipse leads in two omitted views and a diamond beats it in J015. The three P10 traces overlap each other by 80.3% on average.

Different profiles reproduce similar outlines. A clean circular section at another tilt can also produce an ellipse. A high score alone cannot identify the original object.

**Check** — Seek a second registered contact that fixes the path independently, and re-trace the rims blind to candidate profiles.

[OUTLINE-FIT.md](OUTLINE-FIT.md) · [evidence/outline-fit/summary.csv](evidence/outline-fit/summary.csv) · [outline-fit.html](outline-fit.html)

## PHOTO-166 · Matching a bearing fails to reproduce the shape of an ideal round cut

**Open · Geometry**

At P10 the joint front fit predicts a 1.06 ratio of span to width for a circular cylinder cutting a flat sheet. The observed range is 1.90–2.46. All 17 original sites exceed the corresponding front predictions over three views and four plane choices.

An angular fit alone cannot establish the shape of the passing object. Tearing, occlusion, the fitted point and the circular cutting assumption can all contribute to the discrepancy.

**Check** — Measure an independently matched path through a second layer and inspect both faces of its opening for bent or missing material.

[OPENING-SHAPE.md](OPENING-SHAPE.md) · [evidence/opening-shape/summary.csv](evidence/opening-shape/summary.csv) · [opening-shape.html](opening-shape.html)

## PHOTO-165 · The apparent left window match depends on the fitted frame

**Open · Geometry**

Excluding both windows gives a 2.1° left gap error at the front placement. Omitting spatial groups of guide points raises it to 29.8°. Keeping only the two-view guides raises it to 69.3°.

A close angular match depends on uncertain frame geometry. The right gap has smaller changes but also fits the parallel comparison.

**Check** — Recover independent landmarks across the left window, including the damaged corner.

[JOINT.md](JOINT.md) · [evidence/joint/windows.csv](evidence/joint/windows.csv) · [joint.html](joint.html)

## PHOTO-164 · The combined point changes side under regional weighting

**Open · Geometry**

Equal site weight puts the point 5.69 nominal metres left. Equal region weight puts it 4.87 metres right. Dropping E05 alone moves it 8.02 metres.

The position depends strongly on sampling and individual features. Neither weighting rule is independently justified.

**Check** — Constrain surfaces and preselect comparable physical mark types before fitting another point.

[JOINT.md](JOINT.md) · [evidence/joint/fits.csv](evidence/joint/fits.csv) · [joint.html](joint.html)

## PHOTO-163 · The combined point fails to predict three omitted regions closely

**Open · Geometry**

The front placement gives 21.2° average error in sample. Omitting a region at a time gives 54.2° across 31 sites, compared with 43.1° for parallel lines. The ranking reverses at the side placement.

The apparent convergence does not transfer reliably across parts. The placements are alternative reconstructions of the same evidence.

**Check** — Obtain independent registration constraints for the July panel and check correspondence across parts.

[JOINT.md](JOINT.md) · [evidence/joint/fits.csv](evidence/joint/fits.csv) · [joint.html](joint.html)

## PHOTO-162 · Two new panel outlines change orientation across photographs

**Open · Geometry**

The P01 and P12 trials span 68.3° and 88.2° across views. Both spans exceed 67° at every tested mesh radius.

The estimated local surface and the traced boundaries cannot supply a repeatable axis at these two positions.

**Check** — Trace each contour independently and obtain direct local depth measurements before assigning directional weight.

[JOINT.md](JOINT.md) · [evidence/joint/additional.csv](evidence/joint/additional.csv) · [joint.html](joint.html)

## PHOTO-161 · The same panel orientation transfers differently across curved surfaces

**Open · Geometry**

At the brown roof streak the projected reference row gives 8–23° errors. Rotating the reference plane to the roof gives 1–12° errors.

A row angle needs a convention on another surface. Agreement under one convention does not identify a path.

**Check** — Recover corresponding structural reference directions on the roof before using this comparison as a physical model.

[ROOF-TEST.md](ROOF-TEST.md) · [evidence/roof-test/angles.csv](evidence/roof-test/angles.csv) · [roof-test.html](roof-test.html)

## PHOTO-160 · Apparent small roof matches depend on the dark boundary

**Open · Geometry**

The round mark in the native AP image gives 9–54° point errors across cutoffs. The small pit in D590 gives 1–24°.

A low angular error at one cutoff may be a shadow or rim effect.

**Check** — Resolve the material boundary in another close oblique image.

[ROOF-TEST.md](ROOF-TEST.md) · [evidence/roof-test/segmentation.csv](evidence/roof-test/segmentation.csv) · [roof-test.html](roof-test.html)

## PHOTO-159 · The point lies near the roof tangent plane

**Open · Geometry**

The baseline fitted point lies 2.8° behind the exterior roof tangent at the main opening. Changes to local guides and the panel fit span −15.3° to +7.9°.

An exterior approach is sensitive to orientation. The reconstructed tangent cannot establish the original side of arrival.

**Check** — Measure the local slope on the original material and check its position against an intact neighbouring surface.

[ROOF-TEST.md](ROOF-TEST.md) · [evidence/roof-test/side.csv](evidence/roof-test/side.csv)

## PHOTO-158 · The panel point misses the main roof opening in five views

**Open · Geometry**

With the panel fit frozen, manual outlines miss by 27–60°. Matching just the visible background gives 37–53°. Detached camera fits miss the centre by 9.6 and 16.9 px.

The main opening provides no independent confirmation of the left panel fit. Its silhouette includes folded metal.

**Check** — Match material corners of both edges in an independently calibrated camera.

[ROOF-TEST.md](ROOF-TEST.md) · [evidence/roof-test/angles.csv](evidence/roof-test/angles.csv) · [evidence/roof-test/cameras.csv](evidence/roof-test/cameras.csv) · [evidence/roof-test/segmentation.csv](evidence/roof-test/segmentation.csv)

## PHOTO-157 · U03 has a near-normal prediction

**Open · Geometry**

Hiding the forward group gives a 74.2° mean bearing error at U03. The predicted line is only 2.8° from the fitted sheet normal. Keeping the line fixed and changing the local radius gives 74–87° errors.

Only 4.9% of the unit line remains after projection. The bearing is ill-conditioned, although the tested radius changes do not recover a match.

**Check** — Measure the material immediately around U03 from another viewpoint and test the same predicted direction.

[PREDICTION.md](PREDICTION.md) · [evidence/prediction/replay.csv](evidence/prediction/replay.csv) · [evidence/prediction/sites.csv](evidence/prediction/sites.csv)

## PHOTO-156 · The best point depends on which part of the panel is hidden

**Open · Geometry**

Hiding the P10 group moves the angle-based fit by 0.03 m, while hiding the far edge moves it by 3.57 m. The point predicts four regions better than parallel lines but has a higher overall hidden error, 21.65° versus 19.43°.

The preferred model changes with the local surface estimates. The same photographs underlie all folds.

**Check** — Test on a new region with independently measured normals and known registration.

[PREDICTION.md](PREDICTION.md) · [evidence/prediction/scores.csv](evidence/prediction/scores.csv) · [evidence/prediction/fits.csv](evidence/prediction/fits.csv) · [prediction.html](prediction.html)

## PHOTO-155 · Distance and bearing fits put their points 2.93 m apart

**Open · Geometry**

Allowing a tilt for each reading lowers the distance RMS by 4 mm and moves the cross 22 cm. Minimizing angular error moves the result 2.93 m from the original cross.

Extended outline axes do not give a unique origin. The answer depends on what is being minimized.

**Check** — Check physical alignment with a second independently located contact.

[PREDICTION.md](PREDICTION.md) · [evidence/prediction/fits.csv](evidence/prediction/fits.csv) · [prediction.html](prediction.html)

## PHOTO-154 · The left screen changes its apparent bearing with the frame fit

**Open · Geometry**

Two readings of the broken area differ by only 4.2° on the combined guide. Refitting the guide with different corner subsets moves the angular mismatch with the free panel fit through 15–72°.

Both readings depend on the same frame plane. Agreement between them understates the depth ambiguity.

**Check** — Measure the left frame from a calibrated oblique view and hold the damaged area out of that fit.

[ASSEMBLY.md](ASSEMBLY.md) · [evidence/assembly/sensitivity.csv](evidence/assembly/sensitivity.csv) · [evidence/assembly/surfaces.csv](evidence/assembly/surfaces.csv)

## PHOTO-153 · The roof opening gives two different axes

**Open · Image reading**

The D590 and H16 outlines differ by 37.8° after projection onto the fitted roof tangent. The D590 centre misses by 28 px when estimated from the two frontal images.

A folded edge or changed silhouette can rotate a measured outline. A reliable 3D direction is missing.

**Check** — Match individual rim corners across an additional oblique view before interpreting the dark area.

[ASSEMBLY.md](ASSEMBLY.md) · [evidence/assembly/directions.csv](evidence/assembly/directions.csv) · [evidence/assembly/checks.csv](evidence/assembly/checks.csv)

## PHOTO-152 · The right sill fork and folded cover have uneven support

**Open · Correspondence**

S2 misses D590 by 16.4 px even with that view in the fit. C1 fits three photos within 1.3 px but misses ABC04 by 8.6 px. S1 misses ABC04 by only 0.9 px yet misses D590 by 59 px when that image is withheld.

A low miss in one view cannot establish a precise 3D contact. S2 remains disputed.

**Check** — Identify the same material corner on both sides of each split and check a third camera baseline.

[ASSEMBLY.md](ASSEMBLY.md) · [evidence/assembly/checks.csv](evidence/assembly/checks.csv) · [assembly.html](assembly.html)

## PHOTO-151 · Two frontal checks nearly coincide

**Open · Measurement**

In X16 the P11 and below-P10 picks are only 4.1 native pixels apart, about 1.4 in H16. The same two readings are 6.0 pixels apart in H12.

The six held-out pixel readings cover three nearby marks in two views. They give limited independent depth information.

**Check** — Check the two labels against the full-resolution frontal photograph with the July readings hidden.

[ASSEMBLY.md](ASSEMBLY.md) · [evidence/assembly/registration.csv](evidence/assembly/registration.csv) · [assembly.html](assembly.html)

## PHOTO-150 · Two frontal fits place the closest point half a metre apart

**Open · Geometry**

Keeping the earlier scale increases the withheld P10 group RMS from 8.37 to 9.66 px. The closest point of the same 51 panel axes moves 51.1 cm and one mapped position moves 63.6 cm.

The frontal photographs leave the detached panel scale and depth weakly constrained. A smaller nominal line miss follows directly from shrinking the panel.

**Check** — Obtain an independent scale or measure a calibrated oblique view that spans the left frame and the panel.

[ASSEMBLY.md](ASSEMBLY.md) · [evidence/assembly/registration.csv](evidence/assembly/registration.csv) · [evidence/assembly/closest.csv](evidence/assembly/closest.csv)

## PHOTO-149 · A single location strongly affects the 51-line fit

**Open · Geometry**

Omitting E01 moves the closest point by 19.4 cm and lowers the trial RMS gap from 20.03 cm to 14.97 cm. Its withheld centre error is only 2.26 pixels.

Centre repeatability does not establish the orientation of a path. E01 remains in the wider test.

**Check** — Check the folded rim and the layer visible in J015 with a distinct rear contact.

[evidence/census/observations.csv](evidence/census/observations.csv) · [evidence/census/convergence.json](evidence/census/convergence.json) · [evidence/census/axes.csv](evidence/census/axes.csv)

## PHOTO-148 · Shuffling measured bearings changes the comparison with arbitrary directions

**Open · Geometry**

With all 17 sites, 472 of 20000 uniform-direction runs fit as closely as the measured arrangement. Preserving the observed bearing distribution gives 8704 of 20000. Removing the two red lobes raises the second fraction to 62.635%.

A preferred orientation can mimic convergence. A selected 12-site subset stands out but the result does not persist in the wider set.

**Check** — Use independent sites chosen without reference to their directions. Check panel grouping and correlated tears.

[evidence/census/control.csv](evidence/census/control.csv) · [CENSUS.md](CENSUS.md) · [expanded.html](expanded.html)

## PHOTO-147 · Three additional rim axes repeat better than the other five

**Open · Geometry**

T01, T02 and U03 keep their maximum spread below ten degrees at three plane radii. E01 reaches 22.78 degrees. The E05 and E06 local surfaces depend strongly on radius.

Adding only the three most repeatable new outlines shifts the trial closest point by 27 cm. Adding all eight gives a different fit. The selection rule was evaluated after inspecting the outlines.

**Check** — Repeat the outlines independently and verify sheet normals and a second contact.

[evidence/census/axes.csv](evidence/census/axes.csv) · [evidence/census/convergence.json](evidence/census/convergence.json) · [expanded.html](expanded.html)

## PHOTO-146 · The number of usable panel locations depends on pixel tolerance

**Open · Registration**

Of 76 proposed matches with at least three July views, 22, 40 and 51 pass paired fit and withheld limits of 3/6, 6/12 and 9/18 pixels respectively. T11 misses by 216.76 px in one withheld view.

The reference locations are provisional. A region, a seat or a moving edge can appear consistent without identifying a penetration.

**Check** — Use unambiguous edge corners in independent views and retain the failing readings.

[evidence/census/sites.csv](evidence/census/sites.csv) · [evidence/census/observations.csv](evidence/census/observations.csv) · [census.html](census.html)

## PHOTO-145 · Two earlier targets disagree with the wider panel photographs

**Open · Registration**

The earlier twin reading in J007 was about 321 working pixels below the upper red slot. The former small group mixed picks around both branches of a rupture. The prior maximum fit errors were 231.09 and 80.43 px.

The new E05 and E06 centres have worst withheld errors of 3.40 and 5.38 px. U12 has 4.49 px while the lower P09 branch has 48.50 px. Old readings remain in the archive.

**Check** — Verify whether the red bridge connects both lobes on the opposite face. Keep the lower rupture branch out of the point fit.

[evidence/cockpit-state/positions.csv](evidence/cockpit-state/positions.csv) · [evidence/census/sites.csv](evidence/census/sites.csv) · [evidence/census/observations.csv](evidence/census/observations.csv)

## PHOTO-144 · Free tilts move the closest point without materially lowering the gaps

**Open · Geometry**

Extending 27 surface axes from nine trial positions puts the least-squares point near V1 with 10.15 cm RMS separation. Optimizing each tilt separately changes the RMS to 10.11 cm but moves the point by about 23 cm.

The position depends strongly on the imposed depth model. No common crossing or physical source is established.

**Check** — Identify an independent second mark associated with a particular opening, and establish relative depth and movement.

[NINE.md](NINE.md) · [convergence.html](convergence.html) · [evidence/nine/convergence.json](evidence/nine/convergence.json) · [src/line-fit.mjs](src/line-fit.mjs)

## PHOTO-143 · A common point barely improves on parallel directions across nine openings

**Open · Geometry**

With all 27 July outline readings the smallest maximum angular corrections are approximately 19.97° for one shared point and 20.10° for parallel paths. Selecting five openings with spread under 6° changes both results.

The openings alone cannot identify an origin. The test assumes a connection between surface shape and travel direction.

**Check** — Re-evaluate using independently paired contacts and measured surface normals.

[NINE.md](NINE.md) · [evidence/nine/fits.json](evidence/nine/fits.json) · [nine.html](nine.html)

## PHOTO-142 · Ordinary fasteners align better than the rear spot for eight centres

**Open · Geometry**

In the main fit a line from each opening centre to the best of nine fasteners fits the three outline directions better than the proposed rear spot in eight cases. At P10 the spot wins by less than one degree.

The geometry permits coincidental alignments. The fasteners have nine chances to improve the fit.

**Check** — Look for a second damaged site with independently established correspondence and material continuity.

[NINE.md](NINE.md) · [evidence/nine/targets.csv](evidence/nine/targets.csv)

## PHOTO-141 · The post obscures candidate locations in the wider J075 view

**Open · Registration**

The projected centres of H1 and H2 fall inside the approximate concrete post silhouette across 32 rear camera fits. At H1 the closest prediction is roughly a pixel from the estimated edge.

A missing match on this face cannot establish what lies behind the post. Camera registration and hand placement of the edge are uncertain.

**Check** — Use a further reverse view clear of the post and the fastened strip.

[NINE.md](NINE.md) · [evidence/nine/reverse.csv](evidence/nine/reverse.csv) · [evidence/nine/J075-wide.png](evidence/nine/J075-wide.png)

## PHOTO-140 · Averaging the R1 directions hides a missed crossing

**Open · Geometry**

R1 reaches the main 82-point strip footprint in all 32 camera placements under the average direction. The individual J015 direction misses in all 32.

A mean outline can conceal disagreement about whether a straight continuation is geometrically possible.

**Check** — Identify which boundary J015 records and measure the surrounding sheet from another angle.

[NINE.md](NINE.md) · [evidence/nine/angles.csv](evidence/nine/angles.csv) · [nine.html](nine.html)

## PHOTO-139 · H1 and H2 overlap a window guide in the trial placement

**Open · Registration**

Both centres and all 36 traced vertices land behind an approximate window guide when viewed along the model’s lateral axis. J007 shows sheet metal around both openings.

The guide and the trial placement disagree. Neither establishes the exact positions relative to the intact window. The close-up hides the guide without moving the traces.

**Check** — Register the sill and the upper pair to measured window edges in a calibrated view.

[EXTRA-RIMS.md](EXTRA-RIMS.md) · [evidence/extra-rims/placement.json](evidence/extra-rims/placement.json) · [rims.html](rims.html)

## PHOTO-138 · Six transferred outlines agree less well in J015

**Open · Geometry**

For all six added openings the projected J007 region overlaps the hand trace less in J015 than in J012. R2 falls from 84.7% to 46.5% of the union. Its projected centre misses by 12.59 native pixels in J015.

The local plane may miss the relief. A different visible edge, pose error or tracing choices could also change the overlap. Angular spread cannot be attributed to impact.

**Check** — Repeat the tracings independently and test with a camera fit that excludes these regions.

[EXTRA-RIMS.md](EXTRA-RIMS.md) · [evidence/extra-rims/checks.csv](evidence/extra-rims/checks.csv) · [rims.html](rims.html)

## PHOTO-137 · J008 can show the fitted strip nearly edge-on

**Open · Geometry**

An 18 px strip in J007 gives median signed J008 width −1.03 px in the rim-constrained model. Across three tangent assumptions 7–12 of 15 local projections reverse orientation.

Missing matches in J008 cannot establish a material break. Visibility depends on the proposed shape.

**Check** — Test the disputed band from an intermediate camera angle with known visible surface detail.

[CONTINUITY.md](CONTINUITY.md) · [continuity.html](continuity.html) · [evidence/continuity/orientation.csv](evidence/continuity/orientation.csv)

## PHOTO-136 · Fitting exterior texture does not require the surface to reach the rim

**Open · Geometry**

In 32 of 39 comparisons a simple ramp scores above a constant exterior height. With individually optimized slopes, the median omitted-view score is 0.571 for reaching the rim and 0.609 for ending at least 0.06 spacing lower. The order reverses with a different strip width and distance.

The outer texture supports a slope but does not uniquely fix the inner connection.

**Check** — Track recognizable material across the unsampled twelve-pixel band.

[CONTINUITY.md](CONTINUITY.md) · [evidence/continuity/models.csv](evidence/continuity/models.csv) · [evidence/continuity/free.csv](evidence/continuity/free.csv)

## PHOTO-135 · A rear strip may obscure P10 without meeting it

**Open · Registration**

Across 32 camera fits the measured strip hull remains at least 0.450 spacing from the fitted arc. The two rear projections of raised and local heights are only 4.0–14.7 px apart, below the scale of the withheld mark misses.

The reverse photographs cannot discriminate the two heights. Unmeasured extensions of the strip remain possible.

**Check** — Find shared detail on both faces to improve registration before identifying a back rim.

[CONTINUITY.md](CONTINUITY.md) · [ARC-BACK.md](ARC-BACK.md) · [evidence/arc-back/discrimination.csv](evidence/arc-back/discrimination.csv)

## PHOTO-134 · The rounded end of P10 is sensitive to the camera placement

**Open · Geometry**

At 2 px allowance, right-edge rows 416–421 fit all 25 settings. The entire turn fits six. At threshold 80 a change in J008 alignment lowers the worst bottom miss from 3.83 to 1.97 px.

There is no stable gap or unique intersection with the sheet at the tip.

**Check** — Measure a persistent endpoint feature in a closer oblique photograph.

[CONTINUITY.md](CONTINUITY.md) · [ARC-END.md](ARC-END.md) · [evidence/arc-end/settings.csv](evidence/arc-end/settings.csv)

## PHOTO-133 · The bright streak beside P10 is interrupted

**Open · Geometry**

Five outer samples of a pale streak repeat across four views. In the intervening segment none of five samples clears the same low contrast test. A separate dark spot projects within 0.44 px in J014 across the tested aperture sizes.

The reliable spot is outside the rim. A visible trace connecting it continuously to the edge is missing.

**Check** — Look for the same surface detail under another lighting angle.

[CONTINUITY.md](CONTINUITY.md) · [ARC-LANDMARK.md](ARC-LANDMARK.md) · [evidence/arc-landmark/streak.csv](evidence/arc-landmark/streak.csv)

## PHOTO-132 · The measured width of P11 changes with the edge definition

**Open · Geometry**

J008 gives 19.88 px at the strongest gradients, 23.72 at grey level 150 and 16.77 at local half contrast. The first favours the edge fit and the second favours the plane.

A common image translation cannot settle which of these boundaries traces the metal.

**Check** — Identify physical marks that fix the two sides under different lighting.

[SLOT-TEST.md](SLOT-TEST.md) · [evidence/slot-test/width-summary.csv](evidence/slot-test/width-summary.csv) · [FIVE.md](FIVE.md)

## PHOTO-131 · Small views disagree on the right edge below P10

**Open · Geometry**

Corrected five-photo fits give about +0.064 to +0.069 spacing over nearby texture, compared with +0.034 before alignment. J010 favours the raised edge while J013 and J060 favour the nearby surface across six registrations.

Only four to five vertical pixels cover the test region in the small views. Two views are nearly duplicates.

**Check** — Acquire another close oblique image with a persistent mark on this boundary.

[LOWER-TEST.md](LOWER-TEST.md) · [evidence/lower-test/alignment.csv](evidence/lower-test/alignment.csv) · [FIVE.md](FIVE.md)

## PHOTO-130 · A common P10 boundary tolerates a small change of the anchor trace

**Open · Geometry**

At moderate smoothing, all 15 selected positions clear the four-photo contrast test at the original trace and at offsets of one or two pixels either way. At four pixels 11 or 8 remain, at eight none.

The images support a narrow band of possible edges. The test does not establish point identity or physical attachment.

**Check** — Find texture continuing across the apparent boundary on a second face.

[FIVE.md](FIVE.md) · [arc-check.html](arc-check.html) · [evidence/five/agreement.csv](evidence/five/agreement.csv)

## PHOTO-129 · Widening the height search reveals competing edges

**Open · Geometry**

With the original search bounds all six stations 33–38 have four peak heights within 0.06 spacing. The wide search retains three. J014 changes at 34 and 35 and J008 at 36.

A strongest brightness change can switch to a different feature when the search range changes.

**Check** — Transfer each candidate to high resolution views at a new angle.

[FIVE.md](FIVE.md) · [PEAK-TEST.md](PEAK-TEST.md) · [evidence/five/wide-displaced.csv](evidence/five/wide-displaced.csv) · [arc-check.html](arc-check.html)

## PHOTO-128 · The texture correction varies with the image region

**Open · Registration**

An affine correction improves transfer to the P10 neighbourhood in nine of nine settings. On omitted quadrants it loses to constant shift in two of nine settings.

The local adjustment may absorb depth or texture errors and cannot be applied as a new global calibration.

**Check** — Test on separate physical points on both sides of the opening.

[FIVE.md](FIVE.md) · [evidence/five/transfer.csv](evidence/five/transfer.csv) · [MARK-FIT.md](MARK-FIT.md)

## PHOTO-127 · J008 landmark corrections have several possible causes

**Open · Registration**

Eleven candidate marks all lie left of the original projections. Omitted-mark RMS is 3.89 px after a pose fit, 3.93 after rotation only and 3.98 after a mean image shift.

The improvement from allowing camera translation is small. The aligned image alone cannot identify the camera motion.

**Check** — Measure additional secure off-plane landmarks farther from P10.

[MARK-FIT.md](MARK-FIT.md) · [evidence/mark-fit/pose.csv](evidence/mark-fit/pose.csv) · [FIVE.md](FIVE.md)

## PHOTO-126 · A single image shift reduces two separate edge misses in J008

**Open · Registration**

A translation estimated from 167 exterior texture patches reduces the median P10 contrast miss from 6.5 to 2.0 pixels. Below P10 the median miss drops from 7.30 to 2.37 pixels with J008 omitted from the edge fit.

The two misses share an alignment component. All nine P10 brightness peaks still lie on one side of the prediction. The shift could absorb camera, surface or patch errors.

**Check** — Test the same correction against separately measured physical detail in the frame and a fresh camera fit.

[SKIN-MAP.md](SKIN-MAP.md) · [skin-map.html](skin-map.html) · [evidence/skin-map/registration.csv](evidence/skin-map/registration.csv) · [evidence/skin-map/reread.csv](evidence/skin-map/reread.csv) · [LIP-TOP.md](LIP-TOP.md) · [LIP-LOWER.md](LIP-LOWER.md)

## PHOTO-125 · The oblique photo initially prefers a flat panel

**Open · Registration**

Over 225 checks the J008 median texture score is 0.258 on the flat reference and 0.217 on the recovered surface. J010, J013 and J060 favour the recovered surface.

The result depends on camera alignment. On a smaller common test region the order reverses after fitting a translation farther away.

**Check** — Repeat with a camera solution fitted to new nearby controls and the original lens model checked separately.

[SKIN-MAP.md](SKIN-MAP.md) · [evidence/skin-map/checks.csv](evidence/skin-map/checks.csv) · [evidence/skin-map/registration.csv](evidence/skin-map/registration.csv)

## PHOTO-124 · Local texture disagrees with a lower reference mark

**Open · Registration**

At l3 the median surface exceeds the triangulated mark height by 0.093 spacing. At l1 and l2 the masks and matching filters leave no samples within 0.12 spacing.

The reference marks do not verify the surface everywhere. A protrusion, mismatched feature or camera error could affect a local comparison.

**Check** — Resolve the l3 centre against adjacent metal in another angle.

[SKIN-MAP.md](SKIN-MAP.md) · [evidence/skin-map/reference.csv](evidence/skin-map/reference.csv)

## PHOTO-123 · The P11 edge difference depends on the reference surface and tracing

**Open · Geometry**

The edges differ by 0.060 spacing. A local slope accounts for 0.045 in one texture fit and 0.020 in the wider fit. Changing the selected outlines or brightness can reverse the remaining difference in the first test.

These readings cannot establish a direction of travel.

**Check** — Measure continuous exterior detail across both tips and identify repeatable marks on the edges.

[LIP-SLOT.md](LIP-SLOT.md) · [SKIN-MAP.md](SKIN-MAP.md) · [evidence/skin-map/surfaces.csv](evidence/skin-map/surfaces.csv)

## PHOTO-122 · The apparent rise below P10 largely tracks its surroundings

**Open · Geometry**

The right edge measures +0.145 spacing above the common plane. Nearby texture predicts +0.111. Allowing eight pixels per coordinate admits the common plane on all 23 rows.

A small residual cannot identify a rolled lip or the material behind the silhouette.

**Check** — Trace both sides with texture fixed to the edge and improve camera alignment.

[LIP-LOWER.md](LIP-LOWER.md) · [SKIN-MAP.md](SKIN-MAP.md) · [evidence/skin-map/surfaces.csv](evidence/skin-map/surfaces.csv)

## PHOTO-121 · Smoothing can select another apparent P10 edge

**Open · Geometry**

J014 agrees with the upper arc to half a pixel at 1.3 pixels of smoothing. At 2 pixels, three of nine stations switch to a contrast peak 10–11.75 pixels away.

The visible outline may combine multiple physical boundaries.

**Check** — Follow persistent texture from the outer sheet to the arc in another close oblique photo.

[LIP-TOP.md](LIP-TOP.md) · [SKIN-MAP.md](SKIN-MAP.md) · [skin-map.html](skin-map.html)

## PHOTO-120 · Rear strip coverage changes with texture selection

**Open · Registration**

Fixing the projected crossing, the 82-match flat footprint admits common heights of 6.05–7.10 spacings. The 76-match footprint gives no overlap. Across 32 camera fits, 25 and 8 respectively admit a height.

The footprint fills gaps between matches. Presence or absence of coverage does not locate a physical source.

**Check** — Obtain a continuous surface measurement and tie both faces to shared controls.

[REAR-PATH.md](REAR-PATH.md) · [rear-path.html](rear-path.html) · [evidence/rear-path/bounds.csv](evidence/rear-path/bounds.csv) · [evidence/rear-path/centres.csv](evidence/rear-path/centres.csv)

## PHOTO-119 · The projected paths fit fastener centres more easily than the dark spot

**Open · Geometry**

For the main camera placement the smallest allowance connecting a tip midpoint to the rear spot while reconciling all 18 axes is 12.90 degrees. Two round centres require only 6.27 and 6.39 degrees in separate tests.

A small adjustment can also fit comparison points without evidence of damage.

**Check** — Check the physical rim of any proposed contact and validate the camera placement independently.

[REAR-PATH.md](REAR-PATH.md) · [evidence/rear-path/controls.csv](evidence/rear-path/controls.csv) · [evidence/jig-tips/joint.csv](evidence/jig-tips/joint.csv)

## PHOTO-118 · Unrelated endpoints also give a crossing inside P10

**Open · Geometry**

A line through the tentative inner speck and rear spot crosses just 0.057 px inside the J015 outline. Three of nine fastener centres and 23 of 82 texture matches also give crossings inside all three outlines.

A crossing alone is weak evidence for a physical connection. Only 52 of 81 one-pixel perturbations keep the proposed pair inside.

**Check** — Independently identify physical damage at each endpoint before pairing them.

[REAR-PATH.md](REAR-PATH.md) · [rear-path.html](rear-path.html) · [evidence/rear-path/pair-test.csv](evidence/rear-path/pair-test.csv) · [evidence/rear-path/pixel-shift.csv](evidence/rear-path/pixel-shift.csv)

## PHOTO-117 · The green detail disappears in the fourth view

**Open · Visibility**

J015 gives 271 green pixels. None of the 534 pixels in the J014 trace passes the same test. At half a spacing behind the plane, zero project inside J014 but eight come within 2.5 px.

The visibility changes with depth. The absent colour cannot identify a second contact or establish that material moved.

**Check** — Seek a third angle with a clear common region at the proposed depth.

[REAR-SLOT.md](REAR-SLOT.md) · [evidence/rear-slot/depth.csv](evidence/rear-slot/depth.csv)

## PHOTO-116 · The lower pale edge can lie on the sheet

**Open · Depth**

With a 2.5 px allowance the 25 compatible rows require depth. At 4 px, 23 of 27 rows permit zero depth. The shared viewing region misses the strip in 32 of 33 fits.

The apparent edge may be relief near the rim or a changing silhouette.

**Check** — Check the boundary from a closer direction that separates overlapping edges.

[REAR-LOWER.md](REAR-LOWER.md) · [evidence/rear-lower/strip.csv](evidence/rear-lower/strip.csv)

## PHOTO-115 · Several specks can match the reading through P10

**Open · Correspondence**

A tentative pair misses by 0.63 and 0.92 px in two views. Three J012 peaks at the tested blur allow a fit behind the plane within three pixels per view. Its J015 prediction is 6.87 px beyond the trace.

The feature could be texture on the pale patch. Its depth does not establish a separate impact.

**Check** — Identify the same feature in a third unobstructed view.

[REAR-P10.md](REAR-P10.md) · [evidence/rear-p10/comparison.svg](evidence/rear-p10/comparison.svg)

## PHOTO-114 · The apparent meeting distance depends on angle allowance

**Open · Geometry**

Combining 18 measured axes requires a maximum turn of at least 5.935 degrees. At 6 degrees the permitted stations are +11.38 through +12.14 spacings. At 8 degrees both sides allow unbounded distances. Three single-control omissions rule out a crossing at 6 degrees.

This tests consistency of repeated shape measurements. Choosing an allowance just above the minimum creates a narrow interval even with no calibrated direction errors.

**Check** — Require an independent second contact or depth measurement to test any physical path.

[JIG-TIPS.md](JIG-TIPS.md) · [evidence/jig-tips/joint.csv](evidence/jig-tips/joint.csv) · [evidence/jig-tips/ranges.csv](evidence/jig-tips/ranges.csv) · [evidence/jig-tips/omit-control.csv](evidence/jig-tips/omit-control.csv) · [ORIGIN.md](ORIGIN.md)

## PHOTO-113 · Two tracings of one image change the lower axis

**Open · Measurement**

Two outlines of the lower opening overlap by 76% of their union but give bearings of 35.02 and 45.98 degrees in the July plane. The P11 difference is 2.38 degrees.

The smallest common turn is 0.40 degrees for A and 1.80 for B. The second solution is close to parallel. Neither reading has an independent accuracy guarantee.

**Check** — Check the upper-left spur of the lower opening from a view with a distinguishable rear edge.

[JIG-TIPS.md](JIG-TIPS.md) · [evidence/jig-tips/turns.csv](evidence/jig-tips/turns.csv) · [sightlines.html](sightlines.html)

## PHOTO-112 · The lower opening centre agrees more closely than its tips

**Open · Correspondence**

In the close view the projected tip midpoint misses by 1.95 px. The two selected ends miss by 5.79 and 4.05 px, and the apparent bearing differs by 21.57 degrees.

Changing the control set one point at a time gives little change. A different convention for choosing ends could explain the discrepancy.

**Check** — Use an explicit edge definition and compare repeat tracings at native resolution.

[JIG-TIPS.md](JIG-TIPS.md) · [evidence/jig-tips/predictions.csv](evidence/jig-tips/predictions.csv) · [sightlines.html](sightlines.html)

## PHOTO-111 · Background features change the apparent stereo direction

**Open · Registration**

Seven distant matches miss the dominant transformation by 161–172 px. Omitting that patch changes the direction of the line for P10 by about 18 degrees. One withheld match fails by about 295 px.

The close views contain parallax but a local flat mapping already predicts the three centres within 0.91 px. This limits depth recovery.

**Check** — Seek controls on the metal at different known depths beyond the opening group.

[JIG-GEOMETRY.md](JIG-GEOMETRY.md) · [JIG-TIPS.md](JIG-TIPS.md)

## PHOTO-110 · The wider jig transfer misses the narrow slot

**Open · Registration**

In image 96 the predicted P11 centre misses the nearest dark slot pixel by 4.06 px. P10 is too bright for that threshold. One tentative control misses by 13.50 px when held out.

The original labelling can outperform swaps while individual centres remain uncertain. Removing five controls moves one u20 prediction by 7.59 px.

**Check** — Check the middle circular mark and recover the uncropped exposures if possible.

[JIG-TRANSFER.md](JIG-TRANSFER.md) · [evidence/jig-transfer/rim-check.csv](evidence/jig-transfer/rim-check.csv) · [evidence/jig-transfer/controls.svg](evidence/jig-transfer/controls.svg)

## PHOTO-109 · The two lower marks separate on the timber jig

**Open · Correspondence**

Three views show lighter material between two distinct marks. The original assignment wins all 60 transfer tests. In the AP image the stored readings fall on one connected dark area.

The timber photos support two identities on this panel. They cannot assign the AP pixels in PHOTO-108.

**Check** — Use another frontal view of the same display with the separating strip visible.

[JIG-RIMS.md](JIG-RIMS.md) · [JIG-TRANSFER.md](JIG-TRANSFER.md) · [evidence/side-bundle/pixels.csv](evidence/side-bundle/pixels.csv)

## PHOTO-108 · Two AP readings share a single dark patch

**Open · Correspondence**

The P11 and lower readings in the original AP image are 4.12 pixels apart. Both fall in the same connected patch at all twelve settings. The H03 readings are in different patches. Both H12 readings fall on bright pixels.

Swapping the AP readings improves both three-view fits slightly. Counting them as independently resolved openings could distort the depth estimate.

**Check** — Trace the boundaries separately in the timber-jig images and test both possible identities. Keep the existing readings flagged.

[SIDE-BUNDLE.md](SIDE-BUNDLE.md) · [evidence/side-bundle/pixels.csv](evidence/side-bundle/pixels.csv) · [evidence/side-bundle/assignments.csv](evidence/side-bundle/assignments.csv) · [sightlines.html](sightlines.html)

## PHOTO-107 · A small joint image error coexists with a large side prediction error

**Open · Registration**

With the nine nearby controls P11 fits within 2.79 px per coordinate, yet a prediction using both frontal readings misses H03 by 60.32 px. The independent 21-control camera gives 4.77 and 128.32 px respectively.

The nearby fit gives a P10 to P11 distance of 0.90 times the P10 to lower distance. The July reconstruction gives 1.99 times. Depth and correspondence remain uncertain.

**Check** — Use additional depth information and verify the two frontal marks before moving the panel.

[SIDE-BUNDLE.md](SIDE-BUNDLE.md) · [evidence/side-bundle/stability.csv](evidence/side-bundle/stability.csv) · [evidence/side-bundle/errors.csv](evidence/side-bundle/errors.csv)

## PHOTO-106 · A contact sheet appears to link two camera angles

**Explained · Correspondence**

Only mq met the initial automatic match threshold against both H03 and a front view. It reproduces different pictures in separate tiles. Another apparent candidate closely duplicates H16.

Neither supplies a new camera. Timber supports differ from the later assembly.

**Check** — Keep the individual timber-jig views separate and check ties on metal only.

[LEFT-BRIDGE.md](LEFT-BRIDGE.md)

## PHOTO-105 · Flattening the July panel predicts the same side pattern

**Open · Registration**

The three withheld marks miss by 1.41–2.24 px in H03. Flattening the panel before refitting gives 1.36–2.11 px. All three original predictions fall to the left.

A close side match supplies little information about relief.

**Check** — Test the same points in a calibrated view from a substantially different angle.

[FIELD-POSE.md](FIELD-POSE.md) · [SIDE-BUNDLE.md](SIDE-BUNDLE.md)

## PHOTO-104 · Changing the side camera reduces but leaves a mismatch

**Open · Registration**

With the three openings held out, 21 marks outside the panel reduce the front distances from 57–73 px to 6–10 px. Four control matches miss by over 15 px, one by 70 px.

Camera choice accounts for much of PHOTO-103. The adjusted camera still misses other marks on both sides of their predicted lines.

**Check** — Identify fixed corners beyond the sill in another view of the same assembly.

[LEFT-CONTROLS.md](LEFT-CONTROLS.md) · [SIDE-BUNDLE.md](SIDE-BUNDLE.md) · [sightlines.html](sightlines.html)

## PHOTO-103 · The side and front maps still conflict without a shell

**Open · Registration**

P10, the mark below it and P11 need 27.33–27.69 px per coordinate across H03, H12 and H16, even as separate free 3D points. The front pair needs less than one pixel.

Removing the reference skin alone cannot reconcile PHOTO-95. Other nearby marks shift in the same direction.

**Check** — Register a left-oblique image using measured landmarks outside the panel, independently of mirrored windows.

[SIGHTLINES.md](SIGHTLINES.md) · [sightlines.html](sightlines.html) · [evidence/sightlines/sensitivity.csv](evidence/sightlines/sensitivity.csv) · [evidence/sightlines/offsets.csv](evidence/sightlines/offsets.csv)

## PHOTO-102 · Different right windscreen guides win at different corners

**Open · Registration**

Adding ABC04 improves all four Z97 predictions over the front pair. The older rim fit still places both outboard corners closer to their Z97 readings.

The two studies share photographs but use different corner picks. No single guide performs best everywhere.

**Check** — Identify consistent seal edges in another intact view with a well resolved centre post.

[SIGHTLINES.md](SIGHTLINES.md) · [evidence/sightlines/intact-check.csv](evidence/sightlines/intact-check.csv) · [OBLIQUE.md](OBLIQUE.md)

## PHOTO-101 · Bulkhead predictions depend on the source of camera matches

**Open · Registration**

Excluding tracks seen in H18 lowers the bulkhead control median from 5.52 to 2.97 px at the 1030 px cutoff. Nearby validation gets worse.

Choosing a fit by bulkhead error alone risks hiding a local camera bias in PHOTO-98.

**Check** — Use independent controls around the plate and balance the distribution of matching features.

[PLATE-CAMERA.md](PLATE-CAMERA.md) · [evidence/plate-camera/donors.csv](evidence/plate-camera/donors.csv)

## PHOTO-100 · The wide right view permits competing camera fits

**Open · Registration**

Omitting one forward lower window corner in NOS03 gives camera directions 140–145 degrees apart depending on starting pose.

A small fit residual at six corners does not establish an additional camera.

**Check** — Measure distinct roof or lower skin features beyond the two windows.

[NOS03.md](NOS03.md) · [evidence/nos03/branches.csv](evidence/nos03/branches.csv)

## PHOTO-99 · The interior spur appears between grid wires but misses an exterior prediction

**Open · Correspondence**

Two wires continue past the end of the short dark spur in NOS01. The transfer of the outside endpoint misses by 7.26 px.

The interior comparison separates a short trace from the grid. Its physical edge correspondence is unresolved.

**Check** — Check the gap from a calibrated view with the opposite rim visible.

[INSIDE-WINDOW.md](INSIDE-WINDOW.md) · [evidence/inside-window/held.csv](evidence/inside-window/held.csv)

## PHOTO-98 · Two transfers put the upper bulkhead mark on opposite sides

**Open · Registration**

Using the same ABC04 centre, the H16 projective transfer misses by 5.25 px to the right and the three-camera prediction misses by 4.58 px to the left. All 13 nearby 3D controls also miss to the left.

A local offset explains much of the error. The residual cannot identify a second contact or a path.

**Check** — Use additional views that resolve the edges and the reverse surface. Check non-planarity and local camera distortion with independent controls.

[evidence/abc04/bulkhead-check.csv](evidence/abc04/bulkhead-check.csv) · [ABC04-DAMAGE.md](ABC04-DAMAGE.md) · [NOS-FRONT.md](NOS-FRONT.md)

## PHOTO-97 · The right windscreen gap overlaps less from the side

**Open · Correspondence**

After mapping the frame corners to a rectangle, the H12 and H16 outlines overlap by 74%. ABC04 gives 35% and 28% against the same outlines.

The gap is recognisable but perspective, uncertain corners and obstruction limit inferences about its shape. The difference cannot date a change.

**Check** — Resolve the lower inboard corner and trace the same exposed edges using additional full-resolution photographs.

[OBLIQUE.md](OBLIQUE.md) · [evidence/abc04/window-perturb.csv](evidence/abc04/window-perturb.csv) · [NOS-FRONT.md](NOS-FRONT.md)

## PHOTO-96 · Two frontal views give an unstable windscreen depth

**Open · Registration**

Adding ABC04 reduces the upper outboard corner miss in D590 from 66.0 to 2.4 px. The upper inboard miss grows from 2.0 to 5.4 px. The fourth corner is beyond that photo.

The new right windscreen guide predicts two of three corners better. It does not determine the left sill placement in PHOTO-95.

**Check** — Measure the rim with another registered view that resolves all four corners, and test the left sill separately.

[OBLIQUE.md](OBLIQUE.md) · [evidence/abc04/window-guides.csv](evidence/abc04/window-guides.csv) · [cockpit.html](cockpit.html)

## PHOTO-95 · The side and front views disagree

**Open · Registration**

With skin contact imposed, H03 predicts the withheld openings within 2.3 px. Median errors in H12 and H16 rise to 76 and 99 working pixels.

The display places all axes on the skin by design. The aircraft-relative origin remains unresolved.

**Check** — Test a calibrated oblique view with visible window corners, sill and openings.

[ORIGIN.md](ORIGIN.md) · [skin-contact.html](skin-contact.html) · [evidence/origin/sill-errors.csv](evidence/origin/sill-errors.csv)

## PHOTO-94 · All 12 axes miss the reference skin in the original fit

**Open · Placement**

The opening group is 26 cm outside. Omitting the Z97 nose point puts it 4.6 cm inside.

Aircraft-relative paths and source coordinates are unreliable.

**Check** — Locate the sill against independent skin measurements.

[ORIGIN.md](ORIGIN.md) · [skin-gap.html](skin-gap.html) · [evidence/origin/contact-variants.csv](evidence/origin/contact-variants.csv)

## PHOTO-93 · One rigid panel fit misses mounted details

**Open · Placement**

Omitted marks miss by up to 36 px in H12 and 40 in H16. Changing the cockpit fit shifts the projected origin by up to 32 cm.

The aircraft overlay is provisional.

**Check** — Test a calibrated side view and a known panel dimension.

[ORIGIN.md](ORIGIN.md) · [evidence/origin/registration.csv](evidence/origin/registration.csv) · [evidence/origin/placement.csv](evidence/origin/placement.csv)

## PHOTO-92 · Small rotations remove the distance limit

**Open · Source distance**

The tip axes can meet near −41 spacings at ±0.655°. At ±1° the interval is −87.35 to −25.37. At ±1.31° both sides extend indefinitely.

The allowed angles are hypothetical. Depth remains free.

**Check** — Compare the fit to a path verified through two surfaces with known original positions.

[ORIGIN.md](ORIGIN.md) · [aircraft-origin.html](aircraft-origin.html) · [evidence/origin/fits.csv](evidence/origin/fits.csv) · [evidence/origin/ranges.csv](evidence/origin/ranges.csv) · [TRACE.md](TRACE.md)

## PHOTO-88 · An unmarked parallel line also lines up with P11

**Open · Specificity**

A second stripe is visible in four photographs. Reflecting its parallel offset across the main stripe gives a control with no comparable bright trace. The control overlaps all four P11 outlines for 0.590 spacing, the main line for 0.689.

Projection inside all four outlines does little to identify which mark, if either, belongs to P11.

**Check** — Seek a continuous physical junction at the rim or an independently paired contact.

[STRIPE.md](STRIPE.md) · [stripe.html](stripe.html) · [TRACE-COMPANION.md](TRACE-COMPANION.md) · [evidence/trace-companion/mirror.csv](evidence/trace-companion/mirror.csv) · [evidence/trace-window/slices.csv](evidence/trace-window/slices.csv)

## PHOTO-89 · Most of the stripe tilt disappears against nearby material

**Open · Surface tilt**

The angle is 8.57° against the round-centre plane and 0.99° against 70 surrounding texture patches with the stripe masked. The far-end depth difference changes sign across omitted photos.

A line following the bent sheet is compatible with the photographs. Neither grazing nor its cause is established.

**Check** — Find an oblique view showing a groove, displaced material or a distinct edge at the stripe.

[STRIPE.md](STRIPE.md) · [TRACE-SURFACE.md](TRACE-SURFACE.md) · [evidence/trace-surface/fits.csv](evidence/trace-surface/fits.csv)

## PHOTO-90 · The apparent rear contact moves off the round centre

**Open · Parallax**

A line point selected near centre 5 in J075 misses by 4.53 px there and 76.76 px in J058. The main line misses the hull of the 82 rear texture matches by 2.29 spacings.

A single projected crossing cannot supply a second physical contact. Other parts of the rear assembly remain untested.

**Check** — Identify a second feature that agrees at the same 3D position in both rear views.

[STRIPE.md](STRIPE.md) · [TRACE-CONTACT.md](TRACE-CONTACT.md) · [evidence/trace-contact/parallax.csv](evidence/trace-contact/parallax.csv) · [evidence/trace-contact/support.csv](evidence/trace-contact/support.csv)

## PHOTO-91 · The one rear-strip crossing also reverses depth elsewhere

**Open · Placement**

The extended line misses the measured rear patch in 31 camera placements. Nine 110% permits an intersection within the visible stripe length and places the yellow-brown section beyond the front target in a separate test.

The exception does not identify a distinct deeper strike. The fits reuse camera evidence.

**Check** — Resolve the order of the panel and rear strip with another independently located landmark.

[TRACE-CONTACT.md](TRACE-CONTACT.md) · [evidence/trace-contact/patch.csv](evidence/trace-contact/patch.csv) · [evidence/trace-contact/sweep.csv](evidence/trace-contact/sweep.csv) · [evidence/rearline/sections.csv](evidence/rearline/sections.csv) · [evidence/rearline/settings.csv](evidence/rearline/settings.csv)

## PHOTO-85 · The stripe and P11 have different axes

**Open · Direction**

A pale stripe fits a straight 3D line across four July photographs. Its bearing on the panel differs from the P11 span by 9.51°. The gap remains 9.41° to 9.94° over 90 tests with the span fixed.

Using the long dimension of the opening as a path would disagree with the stripe. We cannot identify either as the direction of an impact.

**Check** — Look for an independent contact on a second layer along the extension.

[TRACE.md](TRACE.md) · [trace.html](trace.html) · [evidence/trace/sweep.csv](evidence/trace/sweep.csv) · [evidence/trace/image.csv](evidence/trace/image.csv)

## PHOTO-86 · The extension fits inside P11 but the brightness breaks

**Open · Continuity**

A segment 0.69 spacing long projects inside the four outlines. It lies 0.08 to 0.18 spacing toward the cameras from the reference plane. All four views have a contrast interruption between the rim and the fitted stripe.

An overlap in projection allows a line passing in front of the sheet. Lighting could also hide a physical connection.

**Check** — Find a close oblique view that shows the transition at the rim.

[TRACE.md](TRACE.md) · [trace.html](trace.html) · [evidence/trace/intervals.csv](evidence/trace/intervals.csv) · [evidence/trace/contrast.csv](evidence/trace/contrast.csv) · [evidence/trace/bridge.csv](evidence/trace/bridge.csv)

## PHOTO-87 · The apparent crossing changes sides

**Open · Convergence**

Spans cross near −28.7 spacings and rims at +10.3 to +14.4. The spans can be parallel at ±1.31°. All 12 axes span 10.95 spacings at −41 and 1.79 near the openings.

The long axes alone provide no stable common source or distance.

**Check** — Seek independently paired holes or captured material on separately located surfaces.

[TRACE.md](TRACE.md) · [trace.html](trace.html) · [evidence/trace/axes.csv](evidence/trace/axes.csv) · [evidence/trace/pairs.csv](evidence/trace/pairs.csv) · [ORIGIN.md](ORIGIN.md)

## PHOTO-81 · The rear pair agrees while the front location shifts

**Open · Alignment**

The 85 strip matches have a median line error of 0.42 px after refitting. The fold held out from the front misses by 72 and 37 px. The projected diagonal is only 6.6 and 5.7 px long.

Rear agreement alone cannot locate the opposite face of the diagonal.

**Check** — Find a through-feature near the lower corner identifiable from both sides.

[REARLINE.md](REARLINE.md) · [evidence/rearline/registration.csv](evidence/rearline/registration.csv) · [evidence/rearline/holdout.csv](evidence/rearline/holdout.csv) · [evidence/rearline/matches.csv](evidence/rearline/matches.csv)

## PHOTO-82 · The yellow-brown piece may hide the target

**Open · Visibility**

Connecting the traced edges blocks J075 alone in 16 of 32 fits. Both rays miss in 13, both meet the piece first in two, and one places the piece beyond the target.

The edge order depends on the camera fit. The edges could also be different silhouettes.

**Check** — Look for a common physical corner on each traced edge in an oblique view.

[REARLINE.md](REARLINE.md) · [rearline.html](rearline.html) · [evidence/rearline/sections.csv](evidence/rearline/sections.csv) · [evidence/rearline/edge-shifts.csv](evidence/rearline/edge-shifts.csv) · [evidence/rearline/settings.csv](evidence/rearline/settings.csv)

## PHOTO-83 · The visibility result changes with the same rear line checks

**Open · Depth ambiguity**

Moving the J075 prediction 13 px right and refitting the pair makes both endpoints and the middle miss the piece. The front landmark loss rises 0.46%. Every rear line check stays fixed.

These photos cannot distinguish a hidden surface from a missing feature here.

**Check** — Use a new shared reference to test the shifted and original placements.

[REARLINE.md](REARLINE.md) · [rearline.html](rearline.html) · [evidence/rearline/locked.csv](evidence/rearline/locked.csv)

## PHOTO-84 · The long rear streaks run at different angles

**Open · Direction**

The two longer streaks differ from the projected direction by 65° and 73°. A gap remains across 32 fits with ±4 px front picks. Some bounds reach zero at ±5 px.

Neither streak securely identifies the back of the short front line. A looser test leaves its direction unresolved.

**Check** — Seek a longer front feature with identifiable endpoints on the reverse.

[REARLINE.md](REARLINE.md) · [evidence/rearline/orientation.csv](evidence/rearline/orientation.csv) · [evidence/rearline/profiles.csv](evidence/rearline/profiles.csv)

## PHOTO-77 · Two depth peaks can fit one plane

**Open · Local slope**

The lower mark and crossing peak at −0.005 and +0.0575 spacings from the starting plane. At ±4 px a different plane fits ten picks and both peak centres. At ±2.5 px it cannot.

The apparent rise depends on which plane is used. Removing the dark spot also allows a level slope across the lower group at ±4 px.

**Check** — Find another reference left of the crossing that gives the same slope without using the dark spot.

[TEXTURE.md](TEXTURE.md) · [texture.html](texture.html) · [evidence/texture/single.csv](evidence/texture/single.csv) · [evidence/texture/planes.csv](evidence/texture/planes.csv) · [evidence/texture/sensitivity.csv](evidence/texture/sensitivity.csv)

## PHOTO-78 · The crossing has a stronger rival in J012

**Open · Texture match**

A shared plane aligns six boxes better than their nearby alternatives on the three-view mean. At the crossing J012 alone has 20 shifts at least as good. A depth chosen from the other views also loses there.

The local match is plausible but the diagonal cannot establish an unbroken strip of material.

**Check** — Trace the end of the diagonal in a clearer photograph taken from the J012 side.

[TEXTURE.md](TEXTURE.md) · [evidence/texture/reprojected.csv](evidence/texture/reprojected.csv) · [evidence/texture/predict.csv](evidence/texture/predict.csv) · [evidence/texture/scores.csv](evidence/texture/scores.csv)

## PHOTO-79 · The upper mark fails on the same plane

**Open · Visibility**

The upper mark misses by up to 6.5 px in a four-view fit. Its mean correlation falls to −0.144 on the plane that aligns the lower patches. In the oblique J008 the pale interval also reverses contrast.

The upper boundary and background can enter the same box. The colour change farther down cannot establish a physical break.

**Check** — Seek a close view that separates the upper marking from the rim and shows the far side.

[TEXTURE.md](TEXTURE.md) · [evidence/texture/marks.csv](evidence/texture/marks.csv) · [evidence/texture/reprojected.csv](evidence/texture/reprojected.csv) · [evidence/texture/pale.csv](evidence/texture/pale.csv)

## PHOTO-80 · The larger patch matches better than the line itself

**Open · Fine detail**

The diagonal is darker than both sides in only two views on the shared plane. No parallel offset among 161 tests gives all four. Seven of 81 endpoint variants do, with a weakest contrast under two grey levels.

The texture match does not identify this short line as a continuous scratch or a physical seam.

**Check** — Look for a view that resolves both flanks and the far end of the line.

[TEXTURE.md](TEXTURE.md) · [evidence/texture/diagonal.csv](evidence/texture/diagonal.csv) · [evidence/texture/perturb.csv](evidence/texture/perturb.csv) · [evidence/texture/widths.csv](evidence/texture/widths.csv)

## PHOTO-74 · The recessed corners can share a depth

**Open · Sheet continuity**

At ±6 px, U and F can both sit 0.368 spacings behind one plane through G, D, E and S. No plane can contain all six marks even at ±8 px.

One bent sheet and overlapping surfaces remain possible.

**Check** — Trace a distinctive surface mark around the lower slit from both sides.

[JOINS.md](JOINS.md) · [joins.html](joins.html) · [evidence/joins/planes.csv](evidence/joins/planes.csv) · [evidence/joins/omissions.csv](evidence/joins/omissions.csv)

## PHOTO-75 · The notch result depends on the right side

**Open · Reference choice**

H2a is closer than H2b for all nine five-view matches at ±6 px. Omitting f in the four-view test allows one plane through both picks and the other three marks.

The reduced triangle leaves the lower pick outside it.

**Check** — Find another clear reference beyond the lower right edge.

[JOINS.md](JOINS.md) · [evidence/joins/choices.csv](evidence/joins/choices.csv) · [evidence/joins/omissions.csv](evidence/joins/omissions.csv)

## PHOTO-76 · A bright route is ambiguous in depth

**Open · Visibility**

The route via the lower face mark reaches 81 gray levels in the first four photos and 32 in J008. A five-photo search restores 81. A one-pixel margin drops that trace to 13. Searching again gives 54.

At all three sites a different path 0.25 spacings away in places can retain the same minimum brightness.

**Check** — Seek texture shared along each lip and its attachment.

[JOINS.md](JOINS.md) · [evidence/joins/routes.csv](evidence/joins/routes.csv) · [evidence/joins/clearance.csv](evidence/joins/clearance.csv) · [evidence/joins/margins.csv](evidence/joins/margins.csv) · [evidence/joins/deflections.csv](evidence/joins/deflections.csv)

## PHOTO-69 · The lower notch splits into several marks

**Open · Image correspondence**

H2b lies behind all 20 enclosing triangles at ±6 px in three views. Its prediction misses J014 by 9.0 px and the first J009 pick by 39.5 px. Nine of 96 five-view combinations fit at ±6 px. None fits at ±4 px.

The apparent depth depends on which part of the split is matched. The original five picks fail even at ±8 px.

**Check** — Identify the two ends of the short line separately on magnified crops, with the projected position hidden.

[REPEAT.md](REPEAT.md) · [repeat.html](repeat.html) · [evidence/repeat/extra.csv](evidence/repeat/extra.csv) · [evidence/repeat/alternatives.csv](evidence/repeat/alternatives.csv) · [evidence/repeat/wide.csv](evidence/repeat/wide.csv)

## PHOTO-70 · One silver lip sits closer

**Open · Local relief**

V2c lies closer in 151 of 151 triangles at ±4 px and 6 of 151 at ±6 px. Its prediction misses the first J008 tip by 9.6 px. Only one of two matches works at ±4 px.

A small offset on the camera side is plausible. The result depends on reading precision and may concern a different layer.

**Check** — Track the lip into the sheet. Compare the two bright tips in J008 with their profiles in J015.

[REPEAT.md](REPEAT.md) · [evidence/repeat/wide.csv](evidence/repeat/wide.csv) · [evidence/repeat/extra.csv](evidence/repeat/extra.csv) · [evidence/repeat/alternatives.csv](evidence/repeat/alternatives.csv)

## PHOTO-71 · A nearby surface mark also sits closer

**Open · Surface references**

One of 24 testable reference positions lies closer at ±4 px. Removing arc leaves the sill classifications unchanged. The S1c fold straddles zero with three views and sits behind with four at ±4 px.

The sheet itself may be uneven. No second pair of recessed edges emerges in the eight comparisons.

**Check** — Measure adjacent sheet texture away from the arcs and bright rims.

[REPEAT.md](REPEAT.md) · [evidence/repeat/results.csv](evidence/repeat/results.csv) · [evidence/repeat/wide.csv](evidence/repeat/wide.csv)

## PHOTO-72 · Nearby details can be mistaken for each other

**Open · Image correspondence**

Nine reference readings were revised or shortened before the depth test. Seven of 69 proposed reference positions still miss by over 4 px. The high h check misses J009 by 81 px. The side blip and strand crossing miss J008 by 34 and 20 px.

A three-view match can fail in another view. A strand crossing can move across an edge with viewpoint.

**Check** — Retain the first readings. Recheck the reference rows and the strand independently.

[REPEAT.md](REPEAT.md) · [src/repeat.json](src/repeat.json) · [evidence/repeat/fits.csv](evidence/repeat/fits.csv) · [evidence/repeat/extra.csv](evidence/repeat/extra.csv)

## PHOTO-73 · Different photo matches share a zero ID

**Explained · Traceability**

Image searches have no feature ID. Zero occurs 64 times among the 76 matches here and 306 times among the previous 350.

Both camera registers now include unique one-based panel rows. Repeating the fits gave identical cameras and heights.

**Check** — Verified every source row, excluded crop and image position.

[REPEAT.md](REPEAT.md) · [evidence/repeat/calibration.json](evidence/repeat/calibration.json) · [evidence/edge-depth/calibration.json](evidence/edge-depth/calibration.json)

## PHOTO-66 · The diagonal and two corners differ in depth

**Open · Local relief**

F and U stay behind the main triangles at ±6 px. F admits zero at ±8 px or ±4 px using U as a reference. K admits either side at ±2.5 px.

Local depth cannot establish the force or original shape.

**Check** — Follow the lips into the surrounding sheet in profile.

[EDGE-DEPTH.md](EDGE-DEPTH.md) · [edge-depth.html](edge-depth.html) · [evidence/edge-depth/bounds.csv](evidence/edge-depth/bounds.csv) · [evidence/edge-depth/depths.csv](evidence/edge-depth/depths.csv)

## PHOTO-67 · K changes sides of the strip edge

**Open · Rear alignment**

K projects 24.8 px above the margin in J058 and 32.7 px below in J075. It shifts up to 123.7 and 59.6 px across fits.

These shifts exceed the best rear match error of 17 px.

**Check** — Register both faces locally.

[EDGE-DEPTH.md](EDGE-DEPTH.md) · [evidence/edge-depth/rear.csv](evidence/edge-depth/rear.csv) · [evidence/edge-depth/pairs.csv](evidence/edge-depth/pairs.csv) · [evidence/behind/registration.csv](evidence/behind/registration.csv)

## PHOTO-68 · Revised marks fit better

**Open · Image correspondence**

Revising D and E reduces misses from 9.33 and 4.33 px to 1.24 and 1.40 px. Three lower-edge matches still miss by over 14 px.

Fit alone cannot establish continuity.

**Check** — Repeat the readings blind.

[EDGE-DEPTH.md](EDGE-DEPTH.md) · [evidence/edge-depth/fits.csv](evidence/edge-depth/fits.csv) · [evidence/edge-depth/flat.csv](evidence/edge-depth/flat.csv) · [evidence/edge-depth/calibration.csv](evidence/edge-depth/calibration.csv)

## PHOTO-62 · The apparent interruption moves along the diagonal

**Open · Fracture sequence**

Four surrounding marks transfer the selected ends and bends from J007 to J012 within 2.51 pixels. The pixel completing the dark path misses by 42.09 pixels in the main test. Fitting one 3D point gives an 11.57 px maximum miss. A narrow straight search lowers these to 1.06 and 0.46 px.

The chosen pixel depends on the search and the photograph. A fixed strip of intact material cannot be located this way. The order of opening and tearing remains unresolved.

**Check** — Inspect both faces at the same two corners under changing light and look for a displaced or truncated edge.

[FRACTURES.md](FRACTURES.md) · [fractures.html](fractures.html) · [evidence/fractures/common.csv](evidence/fractures/common.csv) · [evidence/fractures/alignment.csv](evidence/fractures/alignment.csv) · [evidence/fractures/paths.csv](evidence/fractures/paths.csv)

## PHOTO-63 · Two marks compete for one dark sliver

**Open · Oblique view**

In J008 the dark widening and possible recess project near the same sliver. The two-view estimates fall within 1.1 px of its dark pixels at level 60. Using four views increases those distances to 3.3 and 5.0 px. One proposed upper rim match misses by 46.9 px and the round spot has a 12.6 px four-view error.

The oblique photograph cannot tell whether the diagonal crosses the sheet or whether a separate recess is visible. The weak surface picks cannot supply a local depth reference.

**Check** — Find a sharp intermediate view separating both marks and the visible lip.

[FRACTURES.md](FRACTURES.md) · [evidence/fractures/points.csv](evidence/fractures/points.csv) · [evidence/fractures/sliver.csv](evidence/fractures/sliver.csv) · [evidence/fractures/sources.csv](evidence/fractures/sources.csv)

## PHOTO-64 · Two short traces approach a rim without a visible crossing

**Open · Circular feature**

The apparent endpoints in J009 lie 4.1 and 1.2 pixels outside a fitted circular outline. Their positions differ by about 89 degrees around the centre. Neither wider view resolves the upper contact.

A trace may pass under the face, stop nearby or be unrelated. The rim cannot establish a sequence.

**Check** — Look for the same two trace ends on the reverse and identify the material under the circular feature.

[FRACTURES.md](FRACTURES.md) · [evidence/fractures/rim.csv](evidence/fractures/rim.csv) · [evidence/fractures/sources.csv](evidence/fractures/sources.csv)

## PHOTO-65 · The apparent roof T has no straight pair of arms

**Open · Roof junction**

The closest pair deviates from straight by 38 to 54 degrees over three trace lengths in D295 and D611. The appearance of the lower edge changes in the lifting view.

A bend, a branch and a later break meeting a bent edge remain possible. The shape does not date either arm.

**Check** — Seek close views of both fracture faces at the corner and of any displaced matching surface mark.

[FRACTURES.md](FRACTURES.md) · [evidence/fractures/roof.csv](evidence/fractures/roof.csv) · [evidence/fractures/sources.csv](evidence/fractures/sources.csv)

## PHOTO-61 · Two nearly frontal photographs poorly constrain the roof depth

**Open · Roof depth**

The main roof opening fits three views within 1.1 working pixels. Omitting D590 and predicting it from the two frontal views misses by 28.0 pixels. The grey patch misses by 63.7 pixels.

Small fit errors alone cannot establish accurate depth. A nearby round mark also changes colour classification when the sampling square grows.

**Check** — Use a second side view to check the roof bends and identify the edges of the small round mark.

[COCKPIT.md](COCKPIT.md) · [evidence/cockpit-state/omissions.csv](evidence/cockpit-state/omissions.csv) · [evidence/cockpit-state/color.csv](evidence/cockpit-state/color.csv)

## PHOTO-57 · The July pattern transfers best to the mounted side view

**Open · Panel identity**

Thirteen marks give a median omission error of 1.22 px in H03. Widening the field tolerance from 6 to 12 px raises it to 13.62 px. The proposed edge match then misses by 109 px.

The selected pattern supports a local identification. The oblique views and rejected pairs do not support a rigid placement of the entire panel.

**Check** — Measure fresh correspondences on the folds and repeat with independently calibrated side views.

[COCKPIT.md](COCKPIT.md) · [evidence/cockpit-state/sensitivity.csv](evidence/cockpit-state/sensitivity.csv) · [cockpit.html](cockpit.html)

## PHOTO-58 · The roof openings resemble their backdrops but the geometric matches vary

**Open · Roof correspondence**

Two regions appear blue in L08 and greenish in D295. Omitting the smaller one from the transfer fit gives misses of 18.5 and 54.9 px.

The larger opening has the clearer colour change. Neither colour nor a rough position establishes an impact direction or identifies a projectile.

**Check** — Seek sharper views across the roof and the inner face with the same tear junctions visible.

[COCKPIT.md](COCKPIT.md) · [evidence/cockpit-state/color.csv](evidence/cockpit-state/color.csv) · [evidence/cockpit-state/sensitivity.csv](evidence/cockpit-state/sensitivity.csv)

## PHOTO-59 · Green detail moves across the slot while the metal also departs from a plane

**Open · Aperture alignment**

Across 36 choices the median green position in J007 differs from the aligned J015 median by 124 to 183 px. A lower reference centre misses by 63 px in the main alignment. J014 has just 51 selected pixels in the main test.

The moving colour is consistent with seeing past an edge. A single depth, backing layer or impact path cannot be recovered.

**Check** — Track a persistent background landmark independently of colour and model the bent rim.

[COCKPIT.md](COCKPIT.md) · [evidence/cockpit-state/alignment.csv](evidence/cockpit-state/alignment.csv) · [evidence/cockpit-state/slot.csv](evidence/cockpit-state/slot.csv)

## PHOTO-60 · Different gaps in the two windscreens cannot measure total damage

**Open · Visible area**

The two selected gaps take up about 10% and 4% of projected frame areas. The right gap appears bright in H16 and dark in H12.

Counting dark pixels would be sensitive to the background. The selected areas omit smaller gaps and have no direct time or force interpretation.

**Check** — Compare the unmounted panes and catalogue all detached and retained areas using separate frame controls.

[COCKPIT.md](COCKPIT.md) · [evidence/cockpit-state/windows.csv](evidence/cockpit-state/windows.csv) · [cockpit.html](cockpit.html)

## AIR-01 · The photographs support three local models at different scales

**Open · Coverage**

Nine display photos registered together. Nine roadside and three yard photos support separate local reconstructions. The display poses reflect mounting and the field photos show loose pieces. The isolated underside views D309 and D621 did not register in the nine-camera display model.

Joining the clouds in one aircraft frame would require unmeasured relative scales and poses. Missing coverage does not establish that aircraft material was absent.

**Check** — Find overlapping views across each proposed join, with visible scale references and other landmarks held back for verification.

[AIRCRAFT.md](AIRCRAFT.md) · [evidence/aircraft/images.csv](evidence/aircraft/images.csv) · [evidence/aircraft/cameras.json](evidence/aircraft/cameras.json)

## AIR-02 · The opening between the painted areas looks different in the hangar

**Open · Display versus field**

The sill, wide and narrow slots and several nearby marks have candidate matches in J012 and H03. Red and blue material appears in H03 in the interval below the torn edge where vegetation or background is visible in J012.

The mounted group and roadside panel cannot be treated as one unchanged rigid surface. This comparison alone cannot distinguish a separate piece, an overlap or a change in orientation.

**Check** — Trace the edges in further photographs of each stage. Verify joints independently of the displayed arrangement.

[AIRCRAFT.md](AIRCRAFT.md) · [src/aircraft-match.json](src/aircraft-match.json) · [evidence/aircraft/images.csv](evidence/aircraft/images.csv)

## AIR-03 · Several photo matches predict a withheld view poorly

**Open · Point stability**

The worst omitted-view errors reach 9.20 px on the cockpit and 28.65 px on the roadside panel. In all, 379 cockpit and 857 roadside samples exceed 3 px on at least one omission. Two-view samples have no such check.

Small residuals using all views can hide unstable depth, calibration errors and false matches. Nearby samples share cameras and image information.

**Check** — Use Checks ≤3 px to isolate the more consistent subset. Verify with independently calibrated views before treating distances as physical.

[AIRCRAFT.md](AIRCRAFT.md) · [evidence/aircraft/nose-checks.csv](evidence/aircraft/nose-checks.csv) · [evidence/aircraft/panel-checks.csv](evidence/aircraft/panel-checks.csv) · [evidence/aircraft/yard-checks.csv](evidence/aircraft/yard-checks.csv)

## AIR-04 · Some window readings do not agree across photos

**Open · Window edges**

Six of 34 hand-picked window entries exceed a 6 px maximum fit error. Two entries repeat the first reading to close an outline. Eleven comparisons in H16 have a median discrepancy of 1.39 px and a maximum of 6.19 px.

Only retained readings and adjacent guide segments appear. Smooth edges can admit multiple correspondences. The guides supply no aircraft dimensions.

**Check** — Repeat the readings on distinct fasteners or rim corners. H16 contributed to the camera solution and is only a check on the manual point fits.

[AIRCRAFT.md](AIRCRAFT.md) · [src/aircraft-rims.json](src/aircraft-rims.json) · [evidence/aircraft/windows.json](evidence/aircraft/windows.json)

## AIR-05 · The 2012 Hong Kong file title and painted registration disagree

**Open · Photo identification**

The Commons file title identifies 9M-MRD. The enlarged 3,840 px view reads 9M-MRG on the rear fuselage.

X12 is excluded from model fitting, paint placement and counts of corroborating aircraft views.

**Check** — Check the registration in independent views of the same exposure or sequence.

[WHOLE.md](WHOLE.md) · [evidence/airframe/X12-detail.png](evidence/airframe/X12-detail.png) · [evidence/airframe/sources.json](evidence/airframe/sources.json)

## AIR-06 · The left registration changes position between photographs

**Open · Paint location**

Z98 shows the letters ahead of the left rear door. N13 shows them behind it. D792 shows an opening left of the letters. Aligning on the letters predicts its top centre 19.2 px away.

The 2013 left layout is a candidate. The opening identity, displaced fragments, opposite side in 2014 and exact placement are unresolved.

**Check** — Find a closer dated view of each side, then check seams, fasteners and opening edges across separate pieces.

[WHOLE.md](WHOLE.md) · [evidence/airframe/N13-detail.png](evidence/airframe/N13-detail.png) · [DSB PDF p. 153](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=153)

## AIR-07 · The rigid wing misses the photographed tips

**Open · Camera fit**

Four withheld wingtip picks miss by 16.5–20.7 px. The 2003 camera reaches the allowed inverse-range limit.

Approximate shape, wing load, moving surfaces, camera error and indistinct edges can each contribute. The photos do not identify the contribution of each.

**Check** — Use calibrated views and compare fixed root landmarks separately from the moving surfaces.

[WHOLE.md](WHOLE.md) · [evidence/airframe/checks.csv](evidence/airframe/checks.csv)

## AIR-08 · The trial fit misses the front centre post

**Open · Cockpit placement**

The eight side-window corners give four front checks in Z97 with misses of 1.7, 3.5, 8.5 and 14.0 px. Omitting the Z97 nose camera pick shifts a corner by 0.31 m.

The similarity fit provides a provisional reference for the mounted cockpit only. The error neither measures deformation nor bounds the position of individual pieces in flight.

**Check** — Add an independently scaled frontal view with distinct rim and fastener correspondences.

[WHOLE.md](WHOLE.md) · [evidence/airframe/cockpit-checks.csv](evidence/airframe/cockpit-checks.csv) · [evidence/aircraft/windows.json](evidence/aircraft/windows.json)

## AIR-09 · One stored omission fell on the filter boundary

**Explained · Threshold rounding**

Cockpit sample 960 in D590 missed by 3.000003 px. Five-place rounding recorded 3.0 and let the viewer include one more point than the full-precision check.

The export now preserves extra digits at the boundary. Both the viewer and the recomputation retain 2,101 samples.

**Check** — Regenerate the table and verify that sample 960 stays outside the 3 px selection.

[AIRCRAFT.md](AIRCRAFT.md) · [evidence/aircraft/nose-checks.csv](evidence/aircraft/nose-checks.csv) · [WHOLE.md](WHOLE.md)

## FIELD-01 · The opening appears at opposite ends of the registration

**Open · Identification**

With the lettering upright in A006, the D is next to the opening. In D792 the opening is on the 9 side. A006 does not show the whole number.

These images cannot be merged on colour and lettering alone. The field mesh uses A005, A006 and A072 only.

**Check** — Compare edges, rivet rows and dated photos of both sides.

[layer-field.csv](layer-field.csv) · [evidence/wreckage/sources.json](evidence/wreckage/sources.json) · [src/field-mrd.json](src/field-mrd.json) · [DSB PDF p. 153](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=153)

## FIELD-02 · Two rib picks disagree with five skin picks

**Open · Relative scale**

In the A072 frame the ratio between the two camera baselines is 0.495–0.500 from five paint and skin readings and 0.538–0.552 from two rib readings.

The median gives a trial scale. The rib and skin are poorly tied and separate surface patches remain open.

**Check** — Remeasure the exposed rib from a third angle. Check feature identity and lens calibration.

[layer-field.csv](layer-field.csv) · [evidence/wreckage/calibration.json](evidence/wreckage/calibration.json) · [src/field-mrd.json](src/field-mrd.json)

## FIELD-03 · The MRD and yard folds are weakly constrained

**Open · Surface support**

With blocks of depth samples withheld, 26 of 86 MRD locations lose coverage. The largest testable image misses are 125.6 px for MRD, 88.8 px at the roadside and 41.6 px in the yard.

Paint texture can appear sharp across a weak depth estimate. Missing triangles can be filtering or coverage gaps. The photographic detail does not resolve thickness.

**Check** — Compare the shaded relief and depth support layers. Seek overlapping views at the open boundaries.

[layer-field.csv](layer-field.csv) · [evidence/wreckage/surface-checks.csv](evidence/wreckage/surface-checks.csv) · [evidence/wreckage/calibration.json](evidence/wreckage/calibration.json)

## SITE-01 · Three camera coordinates recur across 97 photographs

**Open · Location**

All 212 July files lack GPS coordinates. The 99 November files include two without positions. The other 97 have just three coordinate pairs, used 70, 24 and 3 times, and only four distinct GPS date and time combinations.

A camera may have reused an older fix. The November tags describe a possible area. Neither the exact camera centres nor the positions of photographed parts follow from them. The July scenes remain separate from both maps.

**Check** — Identify fixed building corners, poles and road bends in the ground photographs. Verify each proposed placement against other landmarks outside the fit.

[SITES.md](SITES.md) · [evidence/sites/locations.csv](evidence/sites/locations.csv)

## SITE-02 · A western field edge misses by 56 m

**Open · Map alignment**

Fitting six Hrabove controls left a 38.8 m residual at the western field edge. After I dropped it, the discrepancy there grew to 56.4 m. Six separate checks changed from 6.3–27.4 m to 3.1–13.0 m.

The exclusion followed inspection of the errors. The edge may have changed, or I may have picked a different feature. The final check range gives no uniform accuracy guarantee.

**Check** — Find durable control points in the west and repeat both fits with an independently positioned, dated image.

[SITES.md](SITES.md) · [evidence/sites/controls.csv](evidence/sites/controls.csv) · [evidence/sites/checks.csv](evidence/sites/checks.csv)

## SITE-03 · The fenced yard has little support across three views

**Open · Sparse coverage**

Only 3 of 15 selected yard photos registered together at 2,048 pixels. Of 337 retained points, just 13 occur in all three. The roadside model has 533 points seen in at least three views. A different yard trio also registered separately at 1,024 pixels.

A small reprojection error can coexist with fragile depth. The points include distant scenery and do not trace an outline of the wreckage.

**Check** — Look for wider views with a changed camera position and common static features. Check depth against a fourth image and a measured length.

[SITES.md](SITES.md) · [evidence/sites/cameras.json](evidence/sites/cameras.json) · [evidence/sites/points.csv](evidence/sites/points.csv)

## SITE-04 · Parallel pale rows southwest of the junction predate the crash

**Explained · Earlier image**

Two groups of narrow pale roofs beside the trees are visible in both October 2012 and July 2014. The older image alignment depends heavily on this part of the scene.

The repeated pattern was already present. It cannot be counted as newly scattered wreckage. The repeated roofs alone cannot establish precise registration near the road.

**Check** — Compare marker 3 across dates. Use the pond and road layout to distinguish the entire group from a match to one repeated roof.

[SITES.md](SITES.md) · [evidence/sites/oct12-matches.csv](evidence/sites/oct12-matches.csv)

## SITE-05 · Two satellites show a dark patch without establishing when it appeared

**Open · Timing**

A dark area crosses the track near the junction in the QuickBird and WorldView-1 images dated 20 July. I do not see that outline in October 2012. Parts of the 21 July view are obscured.

The 2012 comparison spans different seasons and a long interval. The views do not identify a cause, a specific part or its first contact with the ground.

**Check** — Seek dated imagery immediately before and after 17 July and match persistent landmarks away from the patch.

[SITES.md](SITES.md) · [evidence/sites/oct12-matches.csv](evidence/sites/oct12-matches.csv) · [evidence/sites/wv1-matches.csv](evidence/sites/wv1-matches.csv) · [evidence/sites/jul21-matches.csv](evidence/sites/jul21-matches.csv)

## SITE-06 · Five roadside points each repeat a photograph

**Explained · Duplicate observations**

In tracks 86, 303, 463, 526 and 734 the same camera frame contributes two image features about 0.13–1.00 pixels apart. Counting observations overstated the number of distinct views by one for each point.

I corrected the view counts in the point table. Each affected point still has at least three different photographs. The totals of 533 roadside and 13 yard points with three or more views are unchanged. The original camera fit still includes both observations.

**Check** — Count distinct photograph IDs per point. Preserve the repeated detections for the maximum error check.

[SITES.md](SITES.md) · [evidence/sites/observations.csv](evidence/sites/observations.csv) · [evidence/sites/points.csv](evidence/sites/points.csv)

## PHOTO-40 · The apparent gap in 114 falls between two bright traces

**Explained · Sampling**

Rows 191 to 193 have a darker middle in the reduced view. All 14 original rows in that band have two local green peaks with a trough at least 37 levels below the weaker peak. Four resize filters preserve the darker middle before the final JPEG save.

A single column samples the dark interval while brighter pixels continue on both sides. This explains why the earlier single-line brightness test loses its peak. The image cannot determine how many objects produced the traces or whether any object broke.

**Check** — Inspect each original row. Keep the observations under PHOTO-27 to PHOTO-29 and avoid treating the bright runs as one physical line.

[NATIVE.md](NATIVE.md) · [native-profiles.csv](native-profiles.csv) · [native-resize.csv](native-resize.csv) · [native-sources.csv](native-sources.csv) · [GAP.md](GAP.md)

## PHOTO-41 · Several bright spots inside the right edge can fit the same plane

**Open · Point identity**

The original photos yield 5, 6 and 10 local peaks in the selected areas. Of 300 triples, 12 fit the nearby plane within the largest reference error. They admit 10 ordered pairs. Replacing just the lower spot in 114 changes a worst miss of 0.42 to 0.47 working pixels.

The small errors are compatible with a common surface. Multiple assignments fit and the upper and lower peaks in 110 merge with stronger smoothing. This does not settle the depth of the middle under PHOTO-36.

**Check** — Seek a connected outline around these peaks that can be identified independently of the fitted positions.

[NATIVE.md](NATIVE.md) · [native-peaks.csv](native-peaks.csv) · [native-triples.csv](native-triples.csv) · [native-pairs.csv](native-pairs.csv) · [native-fits.csv](native-fits.csv) · [RELIEF.md](RELIEF.md)

## PHOTO-42 · The original 112 adds direct matches, yet the predicted position still varies

**Open · Position uncertainty**

Nine of ten direct matching settings give maps between 114 and 112. In the four fits that surround the test point, positions differ by up to 4.45 pixels in the original 112. The projected three-row region spans 4.02 to 4.16 pixels. The nearest retained feature across the fits is 285.6 original pixels away in 114.

Larger images give more matches than in PHOTO-30. The surrounding texture is too far away to resolve the identity of the traces across a tear with this method.

**Check** — Require local features surrounding the gap on the same visible surface before using 112 as an independent match.

[NATIVE.md](NATIVE.md) · [native-fourth.csv](native-fourth.csv) · [native-matches.csv](native-matches.csv) · [gap-locations.csv](gap-locations.csv)

## PHOTO-43 · A low fitting error in 112 conceals a large disagreement at the gap

**Explained · Extrapolation**

At scales 0.66 and 1 with cutoff 0.72, five matches give a largest error of about 0.55 pixels and map the target to (202.48, 1243.24). All nine maps span 68.24 pixels. This prediction falls outside the region supported by the matches in 114.

The five points constrain a map at their own positions. Their small residuals supply no local validation across the tear. This explains why a low residual is insufficient to choose that prediction. Its actual correspondence is unknown.

**Check** — Retain the extreme estimate in All fits and report the subset with the target inside the convex hull separately.

[NATIVE.md](NATIVE.md) · [native-fourth.csv](native-fourth.csv) · [native-matches.csv](native-matches.csv)

## PHOTO-44 · Three openings share a slant but their rim measurements disagree

**Open · Shape and depth**

Three selected spans lie 44–47° from a nearby row. Traced outlines give 38–50°. The two ends of the lower span miss J015 by 11.61 and 10.74 native pixels when fitted in J007 and J012. The selected lip at P10 sits within the relief range of the controls.

The coarse orientation recurs. The rims give no secure sign of travel or count of impacts.

**Check** — Compare independently traced rims on both faces and look for a matching contact on another layer.

[CAUSE.md](CAUSE.md) · [src/cockpit-damage.json](src/cockpit-damage.json) · [evidence/cockpit/angles.csv](evidence/cockpit/angles.csv) · [evidence/cockpit/checks.csv](evidence/cockpit/checks.csv)

## PHOTO-45 · An irregular opening in the red paint overlaps a possible row position

**Open · Possible fastener**

In J010 and J014, extending the left column by two intervals reaches the opening. Extending the adjacent column misses. The continuation of either column is unknown.

Tearing at an existing hole and a separate strike both remain possible. Exclude this opening from any confirmed strike count.

**Check** — Check the opposite face or an intact counterpart for a continuing row.

[CAUSE.md](CAUSE.md) · [evidence/cockpit/rows.csv](evidence/cockpit/rows.csv) · [src/cockpit-damage.json](src/cockpit-damage.json)

## PHOTO-46 · A strip may hide the backs of three openings

**Open · Depth order**

The fitted strip lies in front of all three centres from both rear cameras. A withheld feature misses by 71 and 38 pixels. With nine controls and a 10% longer rear focal length, P10 and P11 reverse order with the strip.

The photographs cannot establish a second contact or an intact backing.

**Check** — Find an oblique view that resolves both sheet edges and constrains the cameras near the openings.

[BEHIND.md](BEHIND.md) · [evidence/behind/sensitivity.csv](evidence/behind/sensitivity.csv) · [evidence/behind/registration.csv](evidence/behind/registration.csv) · [behind.html](behind.html)

## PHOTO-47 · The colour match depends on pixels near the selected spots

**Open · Object identity**

Widening the exclusion radius from 11 to 20 pixels drops the channel-to-loose colour correlation from 0.267 to 0.021. Grey texture remains weak. Two channel views retain grey texture.

The loose object is a candidate. No continuous view ties the channel to P10 or P11.

**Check** — Seek a continuous removal sequence and a wider view with identifiable neighbouring damage.

[BEHIND.md](BEHIND.md) · [evidence/behind/surface.csv](evidence/behind/surface.csv) · [behind.html](behind.html)

## PHOTO-48 · Two published views of the open channel appear to share an exposure

**Explained · Repeat image**

One transformation aligns 1,238 distinct pairs in gal6 and om144 with a median error near half a pixel across the retained matches.

Count these once. The copy supplies no additional viewing angle.

**Check** — Retain both files and their digests for comparison.

[BEHIND.md](BEHIND.md) · [evidence/behind/sources.csv](evidence/behind/sources.csv)

## PHOTO-49 · Three views of P11 can see different patches behind the opening

**Open · Shared visibility**

The common viewing region ends 0.24 row spacings behind the fitted plane with the original traces, or 0.33 with 2.5 pixels allowed on each axis. Refitting the plane gives 0.30 to 0.38 at that allowance.

A green patch visible in only one view cannot establish a separate damaged surface. The depth bound applies only to a point common to all three views.

**Check** — Find an intermediate camera angle with a resolved surface pattern visible through the opening.

[P11.md](P11.md) · [p11.html](p11.html) · [evidence/p11/overlap.csv](evidence/p11/overlap.csv) · [evidence/p11/planes.csv](evidence/p11/planes.csv)

## PHOTO-50 · Two bright pairs fit closely but miss the highlights in J015

**Open · Moving highlights**

Predictions from J007 and J012 miss the two J015 peaks in vertical order by 20.4 and 22.5 native pixels. With 2.5 pixels allowed per axis neither pair fits any of 271 selected green pixels. At 3 pixels five fit the lower pair.

The two-view fit could follow a raised edge, a reflection or a mistaken correspondence. No third view fixes the identity of either point.

**Check** — Look for a kink or textured edge that can be recognised without matching brightness.

[P11.md](P11.md) · [evidence/p11/pairings.csv](evidence/p11/pairings.csv) · [evidence/p11/green.csv](evidence/p11/green.csv)

## PHOTO-51 · The strip projects over P11 from behind and away from it from the front

**Open · Viewing direction**

The measured strip region misses P11 in all three front views for 31 of 33 camera trials. The two exceptions use nine controls, longer focal lengths and have larger stereo errors.

An obstruction in the rear photographs need not be the background visible from the front. Unmeasured portions of the strip remain possible.

**Check** — Locate a photograph of the strip edge and P11 together from the side.

[P11.md](P11.md) · [evidence/p11/strip.csv](evidence/p11/strip.csv) · [BEHIND.md](BEHIND.md)

## PHOTO-52 · Neighbouring openings give overlapping views but no unique colour match

**Open · Different openings**

The green pixels in P11 and the other two openings give no cross-opening pair through a four-pixel allowance. At six pixels 69 pairings become possible between J015 at P11 and J012 below P10.

A shared line of sight to a surface remains possible. Many candidate pixel pairs use the same small patches and cannot be counted as separate observations.

**Check** — Seek a repeated boundary with distinctive texture in a further camera view.

[P11.md](P11.md) · [evidence/p11/cross.csv](evidence/p11/cross.csv) · [evidence/p11/cross-pixels.csv](evidence/p11/cross-pixels.csv)

## PHOTO-53 · Marks within P10 reverse their order across views

**Open · Edge identity**

One of 14,400 assignments of the five selected marks fits within 2.5 pixels per axis. At six pixels all 210 feasible assignments place A behind the reference plane and B through E in front. At eight pixels 52 assignments allow exceptions.

The depth difference depends on identifying the same five features in three views. A substitute corner or an occluded edge could invalidate the correspondence.

**Check** — Test a further view chosen independently of the current readings and compare persistent surface texture.

[P10.md](P10.md) · [evidence/p10/permutations.csv](evidence/p10/permutations.csv) · [evidence/p10/texture.csv](evidence/p10/texture.csv) · [p10.html](p10.html)

## PHOTO-54 · Opposite depth signs at P10 also fit one tilted plane

**Open · Surface continuity**

A single plane fails the four-view test at 3.8 pixels per axis but passes at 3.9 pixels. An explicit example tilts about 70 degrees from the surrounding sheet.

The depth signs do not establish two pieces, a fold angle or a direction of travel.

**Check** — Trace a material bridge or distinct overlapping edges in a closer side view.

[P10.md](P10.md) · [evidence/p10/marks.csv](evidence/p10/marks.csv) · [evidence/p10/tilt.csv](evidence/p10/tilt.csv) · [p10.html](p10.html)

## PHOTO-55 · The proposed ends of the P10 strip fail a separate view check

**Open · Attachment**

From J007 and J012 two possible right-end points miss J008 by 12.7 and 21.2 pixels. Two possible left connections miss J015 by 10.6 and 10.9 pixels.

Connecting the marks to the rim would add unsupported geometry. The ends remain open.

**Check** — Check both proposed connections in a view along the lower edge, including the surfaces between them.

[P10.md](P10.md) · [evidence/p10/junctions.csv](evidence/p10/junctions.csv)

## PHOTO-56 · Two proposed P10 features nearly coincide in J015

**Open · Possible occlusion**

The earlier lower-left mark and C are 48 pixels apart in J007 and 1.4 pixels apart in J015. Fitting only J007 and J012 places their predicted positions 2.9 pixels apart in J015.

J015 may show one edge hiding the other. Excluding J015 still puts C toward the cameras under a four-pixel allowance, while the earlier mark could lie on the reference plane.

**Check** — Compare the two tracks in a view that clearly separates them before claiming a junction or counting both as visible in J015.

[P10.md](P10.md) · [evidence/p10/overlap.csv](evidence/p10/overlap.csv) · [p10.html](p10.html)

## PHOTO-36 · The three dark centres fit a free point much better than the nearby plane

**Open · Point identity**

The largest miss is 0.53 pixels with a free point and 4.89 pixels on the plane of five nearby marks. The largest error when holding out one mark at a time is 0.86 pixels. Aligning the dark centres increases the median spread of the right edge from 1.36 to 4.81 pixels in the scale of photo 110.

If all three centres show one fixed point, its position is inconsistent with the local plane at the scale of the reference errors. We have no unique match inside the patch. Its visible edge and centre may respond differently to a change in viewpoint.

**Check** — Look for the same identifiable textured corner within the patch in an additional view. Do not infer the depth of a second layer or a trajectory from these picks.

[RELIEF.md](RELIEF.md) · [relief-planes.csv](relief-planes.csv) · [relief-checks.csv](relief-checks.csv) · [relief-edges.csv](relief-edges.csv)

## PHOTO-37 · Moving the reference plane down the rows reduces the centre error

**Open · Surface choice**

A plane fitted to six lower sites gives a 1.20 pixel miss at the centre, but misses a held-out site by up to 3.58 pixels. The nearby plane gives 4.89 and 0.86 respectively. In the four-site fit without L, withholding L2 leaves nearly aligned R, R1 and R2 and the miss at L2 reaches 11.99 pixels.

The lower rows do not predict one another as closely as the nearby marks do. Extrapolation from nearly aligned controls is unstable. Bending, differing surfaces and landmark selection remain possible.

**Check** — Add independent points surrounding the patch on visibly continuous material. Test each on a fit which excludes it. Leave the left site in 114 unassigned.

[RELIEF.md](RELIEF.md) · [relief-planes.csv](relief-planes.csv) · [relief-checks.csv](relief-checks.csv) · [ROWS.md](ROWS.md)

## PHOTO-38 · The right edge changes at a higher brightness cutoff

**Explained · Selection limit**

The nearby sites give a narrower edge spread than centre alignment in 237 of 240 comparisons. All three reversals occur at green 120. In each, photo 114 has two upward crossings in the plane alignment and the rule selects the farther one beyond column 450. Selecting the first crossing instead gives eight different reversals, all on row 366 at green 90.

A second transition can change which edge is measured. Changing the selection rule removes the original three reversals and introduces others. The physical identity of either transition remains open.

**Check** — Keep the crossing counts and all cutoffs. Do not interpret correlated rows or alternate camera fits as independent votes.

[RELIEF.md](RELIEF.md) · [relief-edges.csv](relief-edges.csv) · [scripts/check-relief.py](scripts/check-relief.py)

## PHOTO-39 · Several points on the plane look dark in all three photographs

**Explained · Correspondence limit**

Twelve of 169 locations pass a green cutoff of 40 under the main fit. The location one pixel right of the 110 pick passes in five of eight camera fits. Five locations including (438, 364) pass in all eight.

The darkness test admits multiple locations by construction. A dark pixel in each view is insufficient to establish the same point on a surface. The cause of the dark appearance remains open under PHOTO-36.

**Check** — Keep the original picks and show the alternative projections separately. Require additional texture or an identifiable boundary for any physical match.

[RELIEF.md](RELIEF.md) · [relief-dark.csv](relief-dark.csv) · [three-cameras.csv](three-cameras.csv)

## PHOTO-31 · The predicted line is close in 111 but the lower point is 6.80 pixels away

**Open · Point identity**

The line constructed from 110 and 114 passes within 1.82 pixels of all six selected peaks in 111. The first point misses by 1.26 pixels and the last by 6.80. The largest error at nine separate checks is 2.00 pixels. Across eight camera fits the last point misses by 6.34 to 7.44 pixels.

Two stretches can have similar alignment without sharing endpoints. The lower readings are poor candidates for the same fixed point. The data still allow a continuous detail with changing visibility.

**Check** — Identify a stable corner or other surface detail on the proposed object in several views. Retain the distinction between point and line errors.

[THREE.md](THREE.md) · [three-checks.csv](three-checks.csv) · [three-lines.csv](three-lines.csv) · [three-shifts.csv](three-shifts.csv)

## PHOTO-32 · The bright run in 114 extends beyond the old search window

**Explained · Selection limit**

The previous box stopped after row 206. In the next row a peak at column 576 has prominence 42, above the cutoff of 30. In 111 lowering the cutoff to 15 moves the last pick from row 395 to 398, reducing the miss to 4.67 pixels.

The last accepted sample depends on a search boundary and a contrast choice. It cannot be treated as the physical end of a strand.

**Check** — Keep the previous picks and compare the extra row and fainter peaks separately. The nature of the detail remains open under PHOTO-27.

[THREE.md](THREE.md) · [three-extension.csv](three-extension.csv) · [three-checks.csv](three-checks.csv) · [streak-peaks.csv](streak-peaks.csv)

## PHOTO-33 · Predicting 110 looks accurate even when the two inputs disagree

**Explained · Projection check**

Using the lower readings in 111 and 114 predicts the reading in 110 within 0.60 pixels. The fitted point misses one of the two input readings by 4.85 pixels. Reversing the test gives a miss of 9.19 pixels in 114.

An apparently successful third view can conceal a poor fit in the first two. I do not accept that lower correspondence.

**Check** — Report the larger error in the two input pictures with each third-view distance. Test each view in turn.

[THREE.md](THREE.md) · [three-checks.csv](three-checks.csv) · [three-cameras.csv](three-cameras.csv)

## PHOTO-34 · Some camera fits allow other lower matches

**Open · Model sensitivity**

In the main fit, 55 of 84 upper combinations and none of 40 lower combinations stay within both observed landmark error limits. The closest eligible lower combination misses by 2.18 pixels against 2.00. Three of the eight camera fits admit between two and six lower combinations.

The comparison cannot rule out every lower match. Many upper combinations fit, so the test cannot identify a unique upper match either.

**Check** — Use separately identifiable features and independent camera information before assigning a physical correspondence.

[THREE.md](THREE.md) · [three-triples.csv](three-triples.csv) · [three-training.csv](three-training.csv)

## PHOTO-35 · Two pairwise matches fail a three-view check by about 650 pixels

**Explained · False match**

At 1.75 times the horizontal search scale, one proposed three-photo match missed its initial prediction in 114 by 649.61 pixels. The other 215 candidates missed by less than ten pixels. This outlier prevented the first joint fit from converging.

Pairwise matches sharing a feature in 110 do not guarantee a consistent third point. I retained the rejected record and excluded it from the camera fit.

**Check** — The exclusion is unchanged for cutoffs from 10 to 100 pixels. The main fit also requires repeat detection at two or more scales.

[THREE.md](THREE.md) · [three-detections.csv](three-detections.csv) · [three-training.csv](three-training.csv)

## PHOTO-28 · Four rows failed the original brightness test in 114, but the fourth has a weak peak

**Explained · Detection threshold**

In column 574, rows 191 to 193 are darker than both neighbours in all three channels. Row 194 is brighter. Its green values are 50, 62 and 55, giving only seven levels above the brighter neighbour. The earlier prominence cutoff was 30.

The gap in the list of peaks records a detection limit. The dark rows contain measured detail. A physical gap, a continuous object and a shadow remain separate possibilities.

**Check** — Inspect the three raw pixels in each row. Keep brightness and physical continuity separate in subsequent tests.

[GAP.md](GAP.md) · [gap-pixels.csv](gap-pixels.csv) · [gap-bounds.csv](gap-bounds.csv) · [streak-peaks.csv](streak-peaks.csv)

## PHOTO-29 · A perfect run of 12 predicted peaks depends on the last upper point

**Open · Fit sensitivity**

The first seven points in photo 114 predict a peak on all 12 lower rows. Omitting row 190 gives two. Estimating peak centres between pixels gives three. In reverse the ten lower points predict six of seven upper peaks exactly and all seven within one pixel.

The top and bottom line up at pixel scale. The exact count is unstable. The same 12-row pattern also gives 15 other all-positive placements elsewhere in the green channel. Neither the selection nor the adjacent rows are independent trials.

**Check** — Repeat with a separately resolved outline, keeping the row selection and brightness test fixed.

[GAP.md](GAP.md) · [gap-fits.csv](gap-fits.csv) · [gap-controls.csv](gap-controls.csv) · [gap-pixels.csv](gap-pixels.csv)

## PHOTO-30 · Four routes to photo 112 disagree by more than the size of the gap

**Open · Position uncertainty**

Only four matches survive the direct 114 to 112 fit. Via 110 and 111 the four-row interval projects to 1.18 to 1.31 pixels under the original masks. Estimates of the point at row 192 are up to 2.23 pixels apart. Expanding the exclusions by 30 pixels increases the spread to 15.67 pixels.

Two original routes land on the same local green minimum. The others miss it. One route shifts to a maximum with 10 extra pixels excluded. A small fit error on the surrounding panel cannot identify this pixel. Photo 112 cannot decide what crosses the gap.

**Check** — Require a closer view or stable local landmarks spanning the gap before equating any of the pixels.

[GAP.md](GAP.md) · [gap-locations.csv](gap-locations.csv) · [gap-models.csv](gap-models.csv) · [gap-matches.csv](gap-matches.csv)

## PHOTO-24 · One apparent strand in 110 separates into bright peaks in 111 and 114

**Open · Feature identity**

In 110 both selections occupy column 436 on different rows. In 111 the warm peak is four pixels left of a nearby peak. In 114 it is ten pixels right. A search on both sides finds a pair in 90 of 180 settings in 111 and 78 of 180 in 114. Six settings in 114 pick a different neighbour. No setting gives a stable pair in 110.

The apparent continuity in 110 does not establish a single wire. A short reflection, two edges or details on different surfaces can produce separate peaks. The settings reuse the same pixels.

**Check** — Look for a distinctive shape or endpoint that can be followed through several views independently of brightness.

[STREAK.md](STREAK.md) · [streak-profiles.csv](streak-profiles.csv) · [streak-peaks.csv](streak-peaks.csv) · [streak-search.csv](streak-search.csv)

## PHOTO-25 · The warm streak shifts much farther than the adjacent peak after alignment

**Open · Depth ambiguity**

With the middle fixed and three local references, the apparent shifts between 111 and 114 are 9.83 and 0.31 pixels on the scale of 110. The common height spans just 1.35 pixels. In 60 of 405 changes of alignment or centre there is no shared height. In the other 345 the warm streak shifts farther.

This comparison depends on identifying the same details across views. Changing reflections or a mismatched peak could imitate a depth difference. The photos leave the depth order unresolved.

**Check** — Identify a common surface texture or a visible occlusion boundary across views before estimating depth.

[STREAK.md](STREAK.md) · [streak-height.csv](streak-height.csv) · [streak-alignment.csv](streak-alignment.csv)

## PHOTO-26 · The warm streak points near the right mark in only one of the two oblique views

**Explained · Apparent alignment**

At the height of the right mark, the warm line passes 4.67 pixels right in 114 and 38.35 pixels left in 111. A line within two pixels of that mark needs at least 0.68 pixels of perpendicular leeway in 114 and 2.35 in 111.

The apparent single-view match fails a repeatability test at one pixel of leeway. These are extensions of short brightness patterns. They cannot establish contact with the right mark.

**Check** — Keep the two views separate and require any proposed straight link to satisfy the same test in both.

[STREAK.md](STREAK.md) · [streak-lines.csv](streak-lines.csv) · [streak-slack.csv](streak-slack.csv)

## PHOTO-27 · Including the lower dots changes the straight-line result in 114

**Open · Continuity**

The adjacent trace has seven consecutive samples followed by four rows below the original threshold. A line reaching within two pixels of the middle can fit those seven within 0.76 pixels. Using all 17 samples requires 3.84 pixels. The last five consecutive samples alone require 1.76 pixels.

At one pixel of leeway, a connection is possible for the upper group alone. Combining the groups presumes they trace one straight detail. The photo does not establish this.

**Check** — The follow-up in PHOTO-28 to PHOTO-30 found aligned peaks and a contrast reversal. Photo 112 lacks sufficient detail to distinguish a bend, break or intervening edge. Look for a closer independent view.

[STREAK.md](STREAK.md) · [streak-runs.csv](streak-runs.csv) · [streak-peaks.csv](streak-peaks.csv) · [GAP.md](GAP.md)

## PHOTO-21 · A close fit to the lower rows misses the middle mark in photo 114

**Open · Extrapolation**

The nine sites below P06 fit with a root mean square error of 1.78 pixels in 114. Leaving out a complete row gives misses up to 4.44 pixels at those sites. The fit to all nine misses the picked middle mark by 9.22 pixels. The wider texture match misses it by 1.96 pixels. In 111 the row fit is closer than the texture match.

The most useful landmarks change with the view. Depth, bending, a mistaken match or uncertain mark centres can all affect the result. The left round mark has no secure reading in 114.

**Check** — Use landmarks on the exposed sheet above and below P06, then check the fit in a further oblique image.

[ROWS.md](ROWS.md) · [row-checks.csv](row-checks.csv) · [row-omissions.csv](row-omissions.csv)

## PHOTO-22 · A stronger contrast pattern moves the estimate away from a visible mark

**Explained · False match**

In 114 the nine-site grid scores better after shifting half a column left and 0.4 of a row down. The average score on rows left out of the search also improves. The shifted estimate misses the middle mark by 34.76 pixels, the right mark by 30.70 and a point above by 26.52.

Torn edges and changes in brightness also score highly. The test rewards contrast even where it fails to recover the selected sites. I reject this shift as evidence of a more accurate location.

**Check** — Require independently identifiable features near P06 before accepting any grid shift.

[ROWS.md](ROWS.md) · [row-search.csv](row-search.csv) · [row-withheld.csv](row-withheld.csv) · [row-checks.csv](row-checks.csv)

## PHOTO-23 · The apparent improvement in the two rear views depends on how contrast is measured

**Open · Model sensitivity**

The original estimates differ by 7.26 pixels in 121. One contrast rule reduces the difference to 3.54, while another increases it to 10.77. Both rules select the same wrong offset in the outside check in photo 114. Across 12 settings the rear difference ranges from 3.54 to 12.91 pixels.

Close agreement between two estimates can coexist with a shared error. No repeated row of identified fasteners on the back has been established. PHOTO-18 and PHOTO-20 remain open.

**Check** — Use known common landmarks on the same layer in views of both faces. Test them against unused locations before narrowing the search.

[ROWS.md](ROWS.md) · [row-rear.csv](row-rear.csv) · [row-search.csv](row-search.csv) · [REVERSE.md](REVERSE.md)

## PHOTO-18 · The reverse views locate P06 too roughly to separate its three marks

**Open · Position uncertainty**

The middle mark in Donetsk 110 projects onto the apparent plate below the curved strip in both 120 and 121. The nearest round mark projects 8.15 and 5.74 pixels away. The largest misses at four other proposed matches are 13.24 and 8.95 pixels. In 120 the alternative C03 reading reduces the fit error and shifts P06 toward the lower edge of the plate.

The estimated area could include more than one mark. The photographs do not establish which layer is visible at the exact point, whether it was perforated or which way an object travelled.

**Check** — Find an unobstructed view tied to the same fastener rows on the exposed sheet and a side view that resolves the layer spacing.

[REVERSE.md](REVERSE.md) · [reverse-fits.csv](reverse-fits.csv) · [reverse-controls.csv](reverse-controls.csv) · [reverse-screen.csv](reverse-screen.csv)

## PHOTO-19 · A bright patch near P04 appears in only one of the rear views

**Open · Visibility**

At the same threshold, the nearest bright group to the projected P04 check lies 1.47 pixels away in 120 and 32.36 pixels away in 121. For the middle P06 mark the distances are 42.99 and 33.35 pixels.

A dark patch cannot distinguish continuous metal from a shadowed or covered opening. A bright patch could also be a reflection. The brightness check does not classify either mark.

**Check** — Inspect the exposed layer from both sides under controlled transmitted and reflected light.

[REVERSE.md](REVERSE.md) · [reverse-light.csv](reverse-light.csv) · [reverse-controls.csv](reverse-controls.csv)

## PHOTO-20 · Two ways of locating P06 in photo 121 disagree by 7.26 pixels

**Open · Image alignment**

Between the two rear images, 103 retained texture matches give a root mean square error of 1.33 pixels. Transferring the centre estimate from 120 into 121 misses the direct estimate from 110 by 7.26 pixels. Replacing the projective fits with affine fits shifts the centre by 38.05 pixels in 120 and 9.25 pixels in 121.

Good agreement between rear textures does not verify the identities of points picked on opposite sides of a bent panel. The two estimates share the same front photograph and possible matching errors.

**Check** — Measure common reference points very close to the mark on one identifiable layer. Test separate surface fits against additional unused landmarks.

[REVERSE.md](REVERSE.md) · [reverse-matches.csv](reverse-matches.csv) · [reverse-fits.csv](reverse-fits.csv)

## PHOTO-13 · I described 069 as adjoining 068 before establishing a match

**Explained · Unsupported join**

The November camera times are seven seconds apart. The openings and a nearby row look similar. The 068 to 069 fit retains four pairs, just enough to define a planar map. A fit in reverse also retains four. No distinctive shared fracture outline or stud sequence establishes a join.

I retract the adjacency claim. The relationship between these details remains unknown. I keep 072 and 091 separate as well.

**Check** — Reconsider adjacency only with an overlapping overview or matching structural landmarks on both sections.

[PATHS.md](PATHS.md) · [path-screen.csv](path-screen.csv) · [FLICKR.md](FLICKR.md)

## PHOTO-14 · A tear crosses a predicted fastener position

**Open · Fastener pattern**

In November 025 and 026, one intervening station fits a row better than zero or two. The prediction lies 1.2 and 2.9 pixels from the manually picked upper lobe centres. In 069 the corresponding offset is 6.9 pixels, but omitting a single stud can shift the estimate by 11.9 pixels.

An existing hole could account for part of the shape. Neither an impact at a fastener nor a tear during separation can be excluded. I count no extra strike from the rounded lobe.

**Check** — Identify the layout on an intact equivalent part and inspect both sides for displaced material and remnants of a fastener.

[PATHS.md](PATHS.md) · [path-pitch.csv](path-pitch.csv)

## PHOTO-15 · The lower tip moves relative to the row after image alignment

**Open · Depth ambiguity**

After fitting 026 to 025 away from the tear, three reference heads miss by at most 2.2 pixels. The nut opening misses by 16.7 pixels and the lower tip by 22.7. Including the tear changes the tip error to 21.0 pixels.

One planar map is inadequate there. Depth, bending and extrapolation all affect the residual. Changes between views cannot measure how the metal travelled during the event.

**Check** — Use calibrated views with a scale and independent controls on each surface. Recover the original relation of the surfaces separately.

[PATHS.md](PATHS.md) · [path-probes.csv](path-probes.csv) · [path-matches.csv](path-matches.csv)

## PHOTO-16 · Three marks inside P06 do not have equal support as contacts

**Open · Ambiguous match**

A grid extended from the lower rows comes closer to the two round marks than to the irregular middle mark in A, J012 and J007. The largest change when one control is removed reaches 20.2 pixels in J007.

The two round marks could be fastener positions. A dark centre in the remaining mark could be a recess or shadow. No distinct through-passage or unique point on the torn outer sheet is established.

**Check** — I found two rear views of the assembly, Donetsk 120 and 121. They leave the opposite face of the specific mark unresolved. See PHOTO-18 through PHOTO-20. Matching intact rows across that joint remains necessary.

[PATHS.md](PATHS.md) · [path-grid.csv](path-grid.csv) · [PHOTOGRAPHS.md](PHOTOGRAPHS.md) · [REVERSE.md](REVERSE.md)

## PHOTO-17 · A round comparison feature passes the line test in 049

**Open · Nonunique alignment**

A line intersects the near opening, dark opening and round comparison region. Replacing the third region with a small fleck or raised tab requires 1.74 or 7.88 pixels of padding. Enlarging outlines by 25 percent admits the fleck too.

An apparent line can include hardware. The upper marks are unclassified, and their pre-damage positions are unknown.

**Check** — Locate the same details in an independent oblique image and confirm whether each one is an actual hole before interpreting a line.

[PATHS.md](PATHS.md) · [path-strip.csv](path-strip.csv)

## PHOTO-11 · The frame close-up matches a photograph in the November Flickr archive

**Explained · Image provenance**

External close-up H shows the tear, round rim and notch R1–R3. Separate image fits retain 32 feature matches to F and 16 to G. The accessible copy is a 4608 × 2592 JPEG reposted in a discussion. At first the photographer and date were unknown. I later matched H to Jeroen Akkermans’s Flickr image 16865084411 in the supplied archive. The photo page and camera metadata both give 10 November 2014.

The image helps distinguish neighboring edges. The shapes and their proximity do not establish that a single object made them. The posting date cannot date the damage.

**Check** — The 1,024-pixel working image and the repost have a grey-level correlation of 0.998 at the same size. Their source file hashes differ. Keep the earlier coordinates for the earlier measurements.

[FLICKR.md](FLICKR.md) · [OUTSIDE.md](OUTSIDE.md) · [outside-matches.csv](outside-matches.csv) · [NLR PDF p. 20](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=20) · [TNO PDF p. 8](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/edde09c73ca4appendix_y_tno_report_en.pdf#page=8)

## PHOTO-12 · A third field view links the photographs but leaves a local mismatch

**Open · Ambiguous match**

A small red detail and a torn edge look similar in field views J and K. The projective fit retains only four feature pairs between them. Four general point pairs already suffice to determine a projective mapping. I initially linked the crops to Flickr by filename. Each crop now matches its own 1,024-pixel working image with a grey-level correlation above 0.998. This verifies the source of each crop separately.

In the working set J008 has 28 matches to J006 and 77 to J012. A fit excluding the red detail in J006 predicts it within 0.5 px in J008. The J008 to J012 fit misses by 9.4 px there. This supports the regional identification. The original gap and its relationship to P14 remain unresolved.

**Check** — Seek distributed controls around the red detail in all three views. The gap width before deformation cannot be read from these pictures.

[FLICKR.md](FLICKR.md) · [OUTSIDE.md](OUTSIDE.md) · [outside-matches.csv](outside-matches.csv) · [layer-field.csv](layer-field.csv) · [PATHS.md](PATHS.md) · [path-probes.csv](path-probes.csv)

## PHOTO-05 · A small shift changes the result for C1, C2 and C3

**Open · Edge sensitivity**

No line crosses all three central outlines as traced. Expanding each by 1.47 px in F or 0.34 px in G allows a line in that image. Rectangles enclosing the outlines also admit a line. Using the centres alone requires 21.37 and 12.29 px of expansion.

The photo test cannot reliably exclude a shared path. The edges were read by hand. The brown area C3 could have another cause and the material could have moved.

**Check** — Repeat the outlines independently on the original pixels and inspect the exposed surfaces in calibrated close-ups. Retain the original readings for comparison.

[LAYERS.md](LAYERS.md) · [layer-tests.csv](layer-tests.csv) · [NLR PDF p. 20](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=20) · [TNO PDF p. 8](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/edde09c73ca4appendix_y_tno_report_en.pdf#page=8)

## PHOTO-06 · The same notch aligns with two upper marks

**Open · Ambiguous match**

Both the irregular tear R1 and the round mark R2 can align with R3 and R4 in each photograph. R1 also aligns with C2 and C3 across the frame. Shrinking all outlines to 75% about their centres leaves only R2 with R3 and R4. R2 lies 3.20 and 3.16 px from a midpoint between adjacent fasteners.

An ordinary fastener position remains possible for R2. Perspective can shift a midpoint. The selection of three groups of marks, the size of each outline and the origin of the brown patches all affect the interpretation.

**Check** — Compare the round mark with a matching undamaged frame or a measured fastener pattern. Check the edges, depth and material of the marks before treating any as connected.

[LAYERS.md](LAYERS.md) · [layer-points.csv](layer-points.csv) · [layer-tests.csv](layer-tests.csv) · [NLR PDF p. 20](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=20) · [TNO PDF p. 8](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/edde09c73ca4appendix_y_tno_report_en.pdf#page=8)

## PHOTO-07 · An opening behind torn material lacks a matching first contact

**Open · Missing depth**

In D an apparent opening and a smaller notch lie within a larger torn contour. The outer contour has no unique contact point. The separate photo E shows a curved mark on exposed material with no clear second through-hole.

The apparent nesting in D does not identify two points struck by the same object. Layer spacing and displacement remain unmeasured. D and E are separate examples.

**Check** — Inspect both faces of the same component and measure the original spacing and deformation relative to fixed features.

[LAYERS.md](LAYERS.md) · [DSB PDF p. 122](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=122) · [NLR PDF p. 17](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=17)

## PHOTO-08 · The first P14 selection in the field photograph misses by about 30 pixels

**Open · Registration**

A and B predict locations 30.97 and 29.85 px from the mark at (449, 900) in C. A nearby tear at (421, 913) misses by only 2.70 and 1.06 px. I selected that alternative after inspecting the first errors.

The original correspondence is doubtful. Choosing the closer feature after seeing the fit can bias the error downwards. I retained the initial selection in all reported summary errors.

**Check** — Trace the paint boundary, torn edge and surrounding marks in another overlapping view without showing the predictions to the reader.

[LAYERS.md](LAYERS.md) · [layer-field.csv](layer-field.csv) · [photo-matches.csv](photo-matches.csv)

## PHOTO-09 · A repeated fastener pattern led to an incorrect first alignment

**Explained · Control correction**

I initially paired K06 in G with (176, 454) in F. A fit using only the other 15 controls predicts a position in G 69.45 px from K06 for this choice. The fastener at (42, 458) misses by 1.20 px.

The corrected match is used in the frame alignment. Both candidates remain in the measurement file. Neither enters any of the straight-line tests.

**Check** — Exclude K06 before fitting F to G and compare the two predictions with (89, 230) in G.

[LAYERS.md](LAYERS.md) · [layer-points.csv](layer-points.csv) · [NLR PDF p. 20](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=20) · [TNO PDF p. 8](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/edde09c73ca4appendix_y_tno_report_en.pdf#page=8)

## PHOTO-10 · Two rear views of the inlet supply one effective viewpoint

**Explained · Repeated photograph**

The rear inlet images in DSB Figure 17 and NLR Figure 29 match after a uniform scale and translation. Excluding red annotations, the middle region withheld from the fit has a grey-level correlation of 0.978. The torn opening and a background patch both exceed 0.97.

Counting these as distinct camera angles would overstate the available evidence. The apparent correspondence between front and rear openings still needs independent verification.

**Check** — Compare the original photographs and reproduce the fit on the upper and lower strips alone. A new rear view with parallax or a measured survey could supply further information.

[LAYERS.md](LAYERS.md) · [inlet-comparison.json](inlet-comparison.json) · [DSB PDF p. 60](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=60) · [NLR PDF p. 30](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=30)

## PHOTO-01 · Withdrawal of the independent range claim

**Explained · Input dependency**

The earlier two-view and six-axis calculations measured the directions drawn in NLR Figure 24. The subsequent 7.1 m minimum-spread calculation used those same lines. I described it as independent even though its directional inputs came from the investigators.

All three are analyses of the same illustration. The distance, residual spread, angular direction and simulations based on those lines have been excluded from the photographic finding. This resolves the provenance question. The physical distance remains open.

**Check** — The replacement measurement reads only the unmarked panel photographs A and B. The scripts and earlier comparison records retain the distinction.

[PHOTOGRAPHS.md](PHOTOGRAPHS.md) · [NLR PDF p. 27](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=27) · [TRAJECTORIES.md](TRAJECTORIES.md)

## PHOTO-02 · Two views show one face. The next strike is unknown.

**Open · Missing depth**

Features in photographs A and B, including irregular edges and a line of fasteners, align under one approximate image mapping. Neither photograph supplies a verified corresponding strike in a second layer.

A repeat view of one opening can constrain its location. Treating it as another point along an object's path would create a spurious direction. A source distance cannot be determined from these matches.

**Check** — Seek calibrated views or surface measurements of two distinct layers with independently verifiable correspondence and original spacing. Repeat for a separate path before testing convergence.

[NLR PDF p. 19](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=19) · [DSB PDF p. 79](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=79) · [photo-matches.csv](photo-matches.csv) · [PHOTOGRAPHS.md](PHOTOGRAPHS.md)

## PHOTO-03 · A reproducible dark slot in A vanishes under the same test in B

**Explained · Image contrast**

P11 has 153 pixels below grey level 55 in a 25 × 25 window in A and zero in B. The feature appears green in B. Its manually identified position in B is within 0.98 px of the prediction. The dark-pixel discrepancy persists across the nine tested window and threshold combinations. C gives 132 dark pixels at the original setting. P07 gives 204, 1 and 118 in A, B and C.

A dark-pixel mask tracks contrast. The same choice can miss a visible feature against another background. The previous single-image angle cannot establish an incidence angle.

**Check** — Select P11 and switch between A and B with the marks hidden. Inspect the rim separately from its apparent filling.

[PHOTOGRAPHS.md](PHOTOGRAPHS.md) · [photo-contrast.csv](photo-contrast.csv) · [photo-matches.csv](photo-matches.csv) · [LAYERS.md](LAYERS.md) · [layer-field.csv](layer-field.csv)

## PHOTO-04 · One planar mapping leaves local disagreement

**Open · Registration**

The median mismatch across 14 withheld features is 2.39 px. P07 differs by 6.15 px. Omitting one control at a time moves the prediction for P01 by up to 6.61 px. The largest error and the largest sensitivity concern different features.

The images alone do not separate nonplanarity, camera effects, obstructions and uncertain landmark centres. These errors are image distances and cannot measure fragment divergence.

**Check** — Repeat the landmark readings blinded to the first selections, and compare calibrated, overlapping views with a survey of the panel.

[PHOTOGRAPHS.md](PHOTOGRAPHS.md) · [photo-matches.csv](photo-matches.csv)

## PHOTO-181 · The same small marks fan out in two photographs but not the third

**Open · Measurement limit**

For 544 marks, angles from J007 favour a point 1.5 m away with a gain of 21.1 over parallel paths. Angles from J015 give a gain of −0.1 and effectively parallel paths.

J015 reads the front of the panel 3° to 5° flatter because it sees it about 50° from square. From good views alone it neither supports nor opposes the point. Blur accounts for part of the error and the rest is unexplained.

**Check** — Find what else flattens the slope in steep views, for example shading inside dents.

[NEAR-POINT.md](NEAR-POINT.md) · [evidence/small-marks/same-marks.csv](evidence/small-marks/same-marks.csv) · [RING-STRIP.md](RING-STRIP.md) · [evidence/ring-strip/photographs.csv](evidence/ring-strip/photographs.csv) · [STEEP-VIEW.md](STEEP-VIEW.md) · [evidence/steep-view/frozen.csv](evidence/steep-view/frozen.csv)

## PHOTO-182 · Four openings cross the shared slope of the small marks

**Open · Measurement limit**

P01, P12, V1 and E01 miss the shared slope by more than 40°. The median over 22 openings is 19°.

One direction does not describe every opening on the panel. Some may have another cause, or outlines changed by tearing.

**Check** — Compare the small marks immediately around each of the four with the opening’s own outline.

[SMALL-MARKS.md](SMALL-MARKS.md) · [evidence/small-marks/openings.csv](evidence/small-marks/openings.csv)

## PHOTO-183 · The hangar photograph gives the panel’s small marks the wrong slope

**Explained · Measurement limit**

Marks on the mounted panel in X16 measure 2° on the sheet. The close July photographs give 155° for the long marks.

X16 sees the panel about 75° from square and stretches each mark along the aircraft. Its apparent alignment on the side windows, right skin and roof is not evidence of damage direction.

**Check** — Use only views within about 60° of square, and test each one on the panel first.

[NEIGHBOUR-MARKS.md](NEIGHBOUR-MARKS.md) · [evidence/neighbour-marks/hangar-regions.csv](evidence/neighbour-marks/hangar-regions.csv)

## PHOTO-184 · Many small marks sit where the nearby point could barely reach

**Open · Geometry**

Near the rear edge of the July panel, J015 shows 42 to 57 marks per square decimetre. The nearby point sees that metal at 84° to 87° from square. Fitted without that area, the point leaves 105 of its 424 marks facing away.

The metal there is creased. With three guesses at the earlier smooth shape, 0 to 5 marks face away instead of 105. The point survives only if the metal creased after it was marked. An even spread of marks still fits better than the point.

**Check** — Find evidence of the order that does not assume the point, such as flaked paint or marks cut by the crease.

[STEEP-VIEW.md](STEEP-VIEW.md) · [evidence/steep-view/hidden-areas.csv](evidence/steep-view/hidden-areas.csv) · [evidence/steep-view/density.csv](evidence/steep-view/density.csv) · [REAR-CREASE.md](REAR-CREASE.md) · [evidence/rear-crease/surfaces.csv](evidence/rear-crease/surfaces.csv) · [evidence/rear-crease/density.csv](evidence/rear-crease/density.csv)

## GEO-07 · A weaker seventh line candidate lacks separate image support

**Explained · Archived illustration**

In the side rendering, lowering the vote cutoff from 150 to 115 added a candidate x = 0.67724 y + 793.69. In rows 18–308 with x above 815, 66 rows were farther than 2.5 px from all six stronger lines. None had a pixel above grey level 40 within one column of the rounded prediction.

The weaker candidate had support only where other traces were close. The line count describes an illustration. None of these lines enters the photographic analysis.

**Check** — The side rendering is retained to identify the excluded source. A count of visible lines cannot establish the number of physical fragments.

[NLR PDF p. 27](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=27) · [TRAJECTORIES.md](TRAJECTORIES.md) · [PHOTOGRAPHS.md](PHOTOGRAPHS.md)

## CVR-01 · Figure 9 has two time scales

**Open · Source conflict**

The final report says 4 ms for each plot. Appendix H says 0.04 s (40 ms) for the corresponding plots. The printed outer labels appear to read 1811.800 and 1811.840 s, about 195 pixels apart. There is more trace outside those ticks.

The labels support a 40 ms tick span. Neither caption provides a reliable scale for the entire panel. The plotted order can be inspected without converting columns to time.

**Check** — Obtain the original export with its axis metadata or a documented correction. Preserve both captions.

[DSB PDF p. 46](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=46) · [Appendix H PDF p. 50](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/77c9b856be08report_mh17_crash_appendices.pdf#page=50) · [recorder-markers.csv](recorder-markers.csv)

## CVR-02 · The final 20 ms and the two uses of 2.3 ms

**Explained · Time definitions**

The Board examined the final 20 ms. It reports a 2.1 ms first peak, a 2.3 ms interval between peaks and a 2.3 ms second peak. The plotted context can be longer than the interval analysed.

These are distinct quantities. None gives the interval from the captain’s microphone to the first officer’s. Peak 1 appears only on CAM and may have an electrical origin.

**Check** — Keep peak duration, inter-peak spacing and cross-channel delay in separate fields. The report does not specify the exact fiducials used for the inter-peak interval.

[DSB PDF p. 45](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=45) · [DSB PDF p. 111](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=111) · [DSB PDF p. 112](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=112)

## CVR-03 · Poor CAM audio and its use for timing

**Open · Data quality**

Appendix H describes poor or unusable audio on CAM. The second download agreed with the first. The Board reports a missing cap and says it did not affect the calculation.

Poor speech quality can coexist with a visible transient. Repeating a download checks retrieval but cannot measure microphone response, channel latency or the timing error of a transient.

**Check** — Request the four synchronised channels, the onset-picking procedure and an end-to-end relative delay calibration. Check the result with CAM omitted.

[Appendix H PDF p. 50](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/77c9b856be08report_mh17_crash_appendices.pdf#page=50) · [Appendix H PDF p. 51](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/77c9b856be08report_mh17_crash_appendices.pdf#page=51) · [DSB PDF p. 111](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=111) · [DSB PDF p. 112](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=112)

## CVR-04 · Image markers and trace correlation give different pilot lags

**Open · Measurement disagreement**

The main plot’s large-excursion markers put P2 1.5 pixels after P1 using the tick midpoint, or 2 pixels after using the cursor. A correlation of the illustrated transients peaks at a shift of −2 pixels at the central contrast cutoff. The pre-event traces give +1 pixel.

The transient correlation is weak. The two methods track different features of noisy, overprinted curves. Across 180 marker settings, 118 agree with the reported groups, 50 complete readings do not and 12 lack a marker. Neither result is a calibrated delay.

**Check** — Compare raw samples, baseline coherence and multiple onset definitions after measuring channel offsets. Keep both signs visible.

[DSB PDF p. 46](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=46) · [Appendix H PDF p. 50](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/77c9b856be08report_mh17_crash_appendices.pdf#page=50) · [recorder-markers.csv](recorder-markers.csv) · [recorder-correlation.csv](recorder-correlation.csv)

## CVR-05 · How close together were CAM and P1?

**Open · Ambiguous timing**

The report puts CAM and P1 in the first group without a numerical tolerance. The two default image alignments give a half-pixel difference or a tie. Exact synchrony would add a separate geometric constraint.

The order test leaves this pair unordered. In the example layout, the first-group gap is 0.11 ms for the six-axis point and 2.10 ms for its lower reflection at 340 m/s. Both pass the weaker order test.

**Check** — Obtain the actual CAM–P1 delay and uncertainty. Test a measured bound before using this group to infer elevation.

[DSB PDF p. 112](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=112) · [recorder-markers.csv](recorder-markers.csv) · [recorder-geometry.csv](recorder-geometry.csv)

## CVR-06 · Image spacing and direct-path times differ

**Open · Model disagreement**

If the outer ticks span 40 ms, the pilot markers differ by roughly 0.3–0.4 ms. The trial geometry gives about 2.20 ms for the six-axis source and 2.07 ms for NLR under straight propagation at 340 m/s.

The trial layouts reproduce an order while failing to reproduce that tentative spacing. The plot markers may not represent the same physical onset. The real layout, transmission through the structure and channel delays are uncalibrated.

**Check** — Revisit after CVR-01, CVR-03 and CVR-04. Do not fit a speed or range to this difference.

[DSB PDF p. 46](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=46) · [DSB PDF p. 112](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=112) · [recorder-markers.csv](recorder-markers.csv) · [recorder-geometry.csv](recorder-geometry.csv)

## CVR-07 · A directional finding and a weaker order-only result

**Explained · Inference limit**

The Board inferred an exterior source above the left cockpit using its recording analysis. With just the published order, the trial lower reflection and an illustrative point inside the cockpit also pass. The right reflection fails.

The order preserves less information than the original analysis. These counterexamples address what the order can establish in isolation. They do not account for the penetration or material evidence.

**Check** — Keep this result conditional on the propagation and microphone model. Reassess using numerical differences and microphone coordinates if released.

[DSB PDF p. 112](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=112) · [DSB PDF p. 117](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=117) · [recorder-geometry.csv](recorder-geometry.csv) · [RECORDER.md](RECORDER.md)

## CVR-08 · The sound peak has no matching acceleration pulse

**Explained · Instrument response**

The Board found stable acceleration records through the end of recording. The stated rates of 4 and 8 Hz give intervals of 250 and 125 ms, far longer than a 2.3 ms transient.

A local pressure signal and whole-aircraft acceleration are different observables. The sampling intervals also permit a brief response to fall between samples.

**Check** — Keep recorder cut-off, accelerometer sampling and local acoustic timing separate. A high-rate synchronised record would be needed for a pulse comparison.

[DSB PDF p. 112](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=112) · [DSB PDF p. 113](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=113)

## CVR-09 · A short recorded peak and longer comparison signatures

**Open · Record boundary**

The Board compares the 2.3 ms waveform with much longer signatures from other accidents. The MH17 recording ended abruptly. The available plots do not establish how long an acoustic tail could have been recorded without interruption.

A short measured feature can be real while total event duration remains uncertain. Duration alone is insufficient here to classify the event.

**Check** — Check the last valid sample in each channel, the cut-off process and how the Board defined the comparable portions of the signals.

[DSB PDF p. 45](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=45) · [DSB PDF p. 117](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=117) · [Appendix H PDF p. 50](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/77c9b856be08report_mh17_crash_appendices.pdf#page=50)

## GEO-01 · The six-axis fit and NLR differ by 2.35 m

**Open · Model disagreement**

The first pairing gives about 0.96 m ahead, 4.55 m left and 5.32 m up. NLR reports 0.25, 3.0 and 3.7 m respectively. About 2.33 m of the separation lies along the mean back direction, with 0.35 m perpendicular to it.

The largest disagreement concerns range. The local fit uses a processed scan illustration. NLR also modelled the dynamic damage pattern. The audio ordering does not choose between these points.

**Check** — Verify the coordinate registration and recover the original scan and camera information. Test predictions against damage directions excluded from each fit.

[NLR PDF p. 27](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=27) · [NLR PDF p. 60](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=60) · [DSB PDF p. 142](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=142) · [TRAJECTORIES.md](TRAJECTORIES.md) · [recorder-geometry.csv](recorder-geometry.csv)

## GEO-02 · Near-tied assignments and systematically signed endpoint errors

**Open · Ambiguous matching**

The leading endpoint errors are 8.275 and 8.282 pixels RMS. The two assignments swap S3 and S4. Moving the obscured S3 endpoint by ten pixels changes their order. All six side-row differences in the first example are negative.

A common calibration or visibility offset is possible. Different parts of an axis may disappear in each view. The leading pairing does not uniquely identify six objects.

**Check** — Identify the same physical endpoints in both original views and test for position-dependent projection error.

[NLR PDF p. 27](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=27) · [trajectories.csv](trajectories.csv) · [assignments.csv](assignments.csv)

## GEO-03 · Camera choices move the fitted point

**Open · Calibration**

The two-view calculation shifts from 0.94 m ahead to 1.92 m ahead if calibrated from cockpit windows alone. Withheld cabin controls then miss by about 76 pixels RMS per coordinate. The scale checks give 72.8 and 72.4 pixels/m.

Changing camera geometry matters more than swapping trace labels in the tested grid. A small residual within one calibration does not bound the shared error.

**Check** — Use a measured exterior and camera matrices. Validate on controls withheld from the calibration.

[NLR PDF p. 27](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=27) · [ARCHIVE.md](ARCHIVE.md) · [TRAJECTORIES.md](TRAJECTORIES.md)

## GEO-04 · The 13 cm and 18 cm residuals measure different distances

**Explained · Different estimators**

The earlier estimate minimises distances to 12 projection planes. The six-axis calculation minimises distances to six spatial lines. The fitted coordinates differ slightly, including 4.54 versus 4.55 m left at two decimal places.

The two estimators reuse the same illustration. Neither residual gives location accuracy. Rounding can make the leftward offsets appear as 4.5 and 4.6 m.

**Check** — Retain each residual with its definition and input set. Do not count the two fits as independent measurements.

[ARCHIVE.md](ARCHIVE.md) · [TRAJECTORIES.md](TRAJECTORIES.md) · [trajectories.csv](trajectories.csv)

## GEO-05 · Strings meet at a point while the reconstructed rays miss

**Explained · Illustration**

The Board brought the strings together for illustration. The six example rays have pairwise gaps of 2.7–42.4 cm. The T4 and T5 infinite lines approach most closely in the opposite direction.

The tied endpoint has no independent positional weight. Nearly parallel paths constrain distance poorly. The 36 damage-map paths also meet by construction.

**Check** — Keep the measured projections, back-ray constraints and illustrative paths separate. Revisit gaps using surveyed axes.

[DSB PDF p. 124](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=124) · [NLR PDF p. 27](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=27) · [pairwise.csv](pairwise.csv)

## GEO-06 · Several published locations clear all selected landmarks

**Open · Model discrimination**

The published models in Table 20 differ in location, yet each passes the 36-point line-of-sight check on the reference shell. Selections are concentrated on the left. The original fits also share information.

Visibility alone cannot identify a particular origin. Positive results from shared or selected data should not be multiplied as independent support.

**Check** — Test documented boundaries on intact recovered surfaces and grazing directions separately. Exclude missing material from negative evidence.

[DSB PDF p. 142](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=142) · [ARCHIVE.md](ARCHIVE.md) · [landmarks.csv](landmarks.csv)

## MAT-01 · 304, over 350, over 800 and about 250 per square metre

**Explained · Counting basis**

NLR counted 304 hits on the initial material, assessed over 350 when further parts arrived and extrapolated over 800 for the full affected structure. About 250 per square metre concerns local density on a window layer.

The totals cover different sets of material. Density has different units. Our 36 inspection landmarks are a selected subset.

**Check** — Retain coverage, measurement units and the distinction between counted and extrapolated hits for each figure.

[NLR PDF p. 18](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=18) · [landmarks.csv](landmarks.csv)

## MAT-02 · Inward and outward lips cannot be joined reliably

**Open · Unpaired damage**

The photographs show inward deformation on one face and outward damage elsewhere. NLR also documents return paths after a second layer is struck. The recovered right side panes and lower-right skin cover different areas.

Opposite lip directions can coexist. No photographed cockpit entry has been established here as the partner of that specific exit.

**Check** — Require registered consecutive strikes and inspect for deflection before extending any such line.

[NLR PDF p. 16](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=16) · [NLR PDF p. 17](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=17) · [NLR PDF p. 21](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=21) · [TRAJECTORIES.md](TRAJECTORIES.md)

## MAT-03 · An engine opening pair may have a different origin history

**Open · Fragment population**

NLR identifies a paired engine-inlet penetration. None of the five front holes in the cockpit-like 6–14 mm size range also penetrated the back plate. NLR discusses the inlet damage as consistent with secondary fragmentation.

An earlier suggestion to triangulate directly from this pair needs qualification. A longer baseline helps only if the direction can be registered and the common-origin assumption is justified.

**Check** — Recover both plate positions and determine whether the object could be treated as sharing the same emission point before combining datasets.

[NLR PDF p. 29](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=29) · [NLR PDF p. 30](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=30) · [NLR PDF p. 62](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=62)

## MAT-04 · A third dark feature changes shape with contrast

**Explained · Image artefact**

At seed pixel (534,625) the connected area grows from 204 to 160,467 pixels under the threshold sweep, while two other features remain isolated.

The large area incorporates the background. Its changing apparent axis cannot supply a stable direction. The other two angles remain image-plane observations only.

**Check** — Leave this feature out unless a clearer image isolates its physical edge.

[NLR PDF p. 19](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=19) · [TRAJECTORIES.md](TRAJECTORIES.md)
