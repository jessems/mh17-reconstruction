# MH17 | A guided investigation

**[Draw all 27 traces on the aircraft](convergence.html)** · [Open in the tour workspace](aircraft.html#convergence) · [Why the closest point moves](NINE.md#all-traces-on-the-aircraft). The closest point at zero tilt is near V1. No single point lies on all the lines.

[Start the tour](progress.html) · [Full workspace](aircraft.html#progress) · [Discrepancy register](INCONSISTENCIES.md)

The tour follows the questions we asked about the recovered cockpit panel. The order describes our investigation. The photographs do not tell us the order in which the openings formed.

Choose **Visit the cockpit** to begin. Use the arrows below the scene or pick a numbered stop. The note under each scene suggests a comparison. Try the controls above the model to see the result. Select **Inspect photo** for an enlarged view and the available sources. **Jump to findings** opens the closing assessment.

Drag to orbit and use the wheel or + and − to zoom. The left and right arrow keys move between stops. When the canvas has focus, the arrows rotate the model instead. **Reset** restores the current stop. **Resume tour** returns from the opening finder. In the full workspace, **Open detailed study** and **Browse studies** give access to the underlying work. Choose **Return to tour** to pick up where you left off.

## Find an opening

[See all nine](rims.html). The six additional traces are H1, H2, V1, V2, R1 and R2. Select one and open J012 or J015 under **Inspect photo**. Choose **Compare projection** to compare the dashed prediction with the gold outline. [Trace measurements and placement conflict](EXTRA-RIMS.md).

Choose [P10](holes.html), [Below P10](progress.html#below) or [P11](progress.html#p11) under **Find on plane**. The gold marker follows the selected opening. Use **Aircraft** to locate the cockpit, **Cockpit** to see the window immediately above it, and **Openings** to separate the three outlines. Select another outline to switch openings. Selecting the gold outline opens the photograph. **Reset** faces the left cockpit again after rotation.

In **Inspect photo**, J007 shows the traced outline on the roadside panel. H03 marks the separately recorded centre on the mounted cockpit. **Hide mark** reveals the underlying pixels. P10 is the wide opening above the smaller one and forward of the narrow slot P11.

The [mapping script](scripts/hole-locations.mjs) projects the J007 outlines onto the reference shell along the local surface normal, using the [side-view placement](ORIGIN.md#placing-the-candidate-on-the-3d-aircraft). It checks the three centres against the earlier axis study. The [coordinates](evidence/origin/locator.json) record each centre and outline vertex, the mesh triangle it intersects and the photo readings. P10 lies about 2.7 m aft of the model nose in this fit.

This placement assumes left-right window symmetry, an approximate camera projection and contact with the intact shell. **Alternate fits** shows seven violet dots for the selected centre, each omitting one window corner. They measure sensitivity to those landmarks alone. The original front-view placement missed the reference skin by 26 cm. That unresolved disagreement is tracked as [PHOTO-95](INCONSISTENCIES.md). Neither the dots nor the 26 cm discrepancy defines an uncertainty radius.

## What changed at each stage

| Stage | Observation or revision | Evidence and limits |
|---|---|---|
| [Aircraft](progress.html#aircraft) | The outline provides a coordinate system in metres. | [Intact reference](WHOLE.md). The cockpit marker locates the study region approximately. |
| [Cockpit](progress.html#cockpit) | Window measurements let us place 2,101 photo points against the shell. Four withheld window corners miss by 1.7–14 pixels. | [Camera and window tests](WHOLE.md) · [Photo alignment](AIRCRAFT.md). The mounted assembly has a trial placement. |
| [Panel](progress.html#panel) | Nine photos give 5,181 measured depths and a textured surface. Three openings can be distinguished below the sill. | [Crash-site meshes](FIELD.md) · [Checks of the three marks](JIG-TIPS.md). The mesh uses its own coordinates. It is incomplete and supplies no measured back face. |
| [Openings](progress.html#openings) | J007 gives nine outlines. H03 supplies a trial placement. The upper pair overlaps a window guide. | [Compare the two placements](ORIGIN.md#placing-the-candidate-on-the-3d-aircraft). The front and side fits conflict. |
| [Axes](progress.html#axes) | Extending tip directions and tracing full outlines give candidates on opposite sides of the opening group. | [Original fits](ORIGIN.md) · [Later comparisons](JIG-TIPS.md) · [Search for a second contact](REAR-PATH.md). These are projected directions with unknown depth. |
| [Rear test](progress.html#contacts) | A line from a speck to a rear spot passes through P10, as do lines to three ordinary fasteners. | [Pair tests](REAR-PATH.md). No second impact could be verified. |
| [Sheet](progress.html#sheet) | The panel has broad relief. P10 stands about 0.162 reference spacing above a local fit, compared with 0.260 above the common plane. | [Original surface comparison](SKIN-MAP.md) · [Revised lower edge](LOWER-TEST.md) · [P11 uncertainty](SLOT-TEST.md). The charted offsets retain the original comparison for consistency. |
| [P10 rim](progress.html#edge) | A brightness change repeats at 15 selected positions, falling from +0.264 to +0.202 spacing. | [Cross-view tests](FIVE.md) · [Competing edges](PEAK-TEST.md). Adjacent samples share pixels. The apparent edge might be a silhouette. |
| [Join](progress.html#junction) | The edge descends toward the sheet. A nearby spot repeats, but we cannot follow continuous material across the intervening band. | [Shape tests](CONTINUITY.md) · [Landmarks](ARC-LANDMARK.md) · [Rounded tip](ARC-END.md) · [Reverse views](ARC-BACK.md). Attachment remains unresolved. |
| [Inside](progress.html#inside) | The mottled patch and bright strip appear at different depths. | [Native photo comparison](p10-inside.html) · [Depth test](P10.md) · [Possible speck](REAR-P10.md). The photos do not identify a separate object. |
| [Findings](progress.html#findings) | The holes and part of the raised edge are visible. The cause, timing and common origin remain open. | [Evidence for possible causes](CAUSE.md) · [Unresolved discrepancies](INCONSISTENCIES.md). |

## Reading the fits
 
[Compare all nine openings](nine.html) and [review the assumptions](NINE.md). The full workspace opens this comparison from any tour stop or selected hole. The original three-opening study below uses a different set of readings.

Under **Axes**, select **Show fit** and switch between the three measurements of the tips, nine July outline readings and all 18 readings. The white ring minimizes the largest angular change needed to make the selected axes meet. The coloured lines retain their measured directions. The numbers are positions along a common axis in the local reference plane. Positive is toward the P11 end. The candidate is about −41.0 for tips, +24.7 for the July outlines and +11.7 for all readings. The latter needs up to 5.93° of adjustment. Changing the number of readings changes the fit, without adding openings. No point in physical space has been established as the source. [Tip calculation](evidence/origin/fits.csv) · [Combined fits](evidence/jig-tips/joint.csv).

The Sheet, P10 rim and Join stops use the median spacing between adjacent upper-row marks for scale. Heights are exaggerated threefold where marked. The P10 rim stop also offers true scale. The surface colours run from blue at lower heights toward pale green at higher ones. Empty areas lack retained texture matches. The surface display samples every second row and column of the accepted grid.

In **Join**, teal segments show the fitted outer strips. Dashed sections extend across the unsampled inner band. The fit constrained to meet the rim is a test case. The free fit uses exterior texture without that requirement. Pink marks are the three candidate details. The dotted arc and strip profiles are estimates in the local panel frame.

## Sources and reproduction

The embedded displays re-encode existing project photographs for size. [N13 by Masakatsu Ukon](https://commons.wikimedia.org/wiki/File:Malaysia_Airlines_Boeing_777-200_9M-MRD_NRT_(16073510797).jpg) is resized and re-encoded under [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/). [H03](evidence/aircraft/comparison.json) is the Bloomberg side view. [July photographs](evidence/skin-map/sources.csv) are by Jeroen Akkermans. [Timber-jig detail](JIG-RIMS.md) uses image 64. These photographs are used as visual evidence.

The [build script](scripts/progress.mjs) packages the existing geometry and measurements into a self-contained file. Run `node scripts/build.mjs` to regenerate the viewer and both workspace embeds. The [viewer checks](scripts/check-progress.mjs) use the optional @napi-rs/canvas package to render all stages, exercise their controls and check the embedded copies. No extra libraries are downloaded by the viewer.
