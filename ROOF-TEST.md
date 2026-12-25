# MH17 | Does the left panel predict the roof?

[Inspect the photographed features](roof-test.html) · [3D fit](prediction.html) · [Workspace](aircraft.html#roofTest) · [Discrepancies PHOTO-158 to PHOTO-161](INCONSISTENCIES.md)

**The fitted point fails to predict the long dimension of the main roof opening closely.** Its angular error ranges from 27° to 60° across five photographs. The parallel comparison does better in each of those views. Its errors still reach 46°. The 17 left-panel sites do not give us a verified source. Whether this roof opening and the panel damage share a cause remains unresolved.

> **Later result.** The [November photographs](GREY-SKIN.md) identify a misplaced control at the roof pit in X16 and H12. This earlier study retains the old placement. Its main opening and the seven nearby gouges are separate tests of different points.

## What was held fixed

I used the [angular fit](PREDICTION.md) from all 17 sites on the detached July panel. This is the gold candidate in the 3D view. The older white distance cross solves a different problem. I kept the angular point and parallel vector fixed in the July coordinates and applied each of the [three previously fitted placements](evidence/assembly/registration.json). The main results use the frontal fit with scale free. No roof, glazing or plate angle influenced either fit. Earlier work already examined some mounted photographs. The added measurements are retrospective and share camera and surface estimates.

Given the candidate point P, a feature position x and its unit surface normal n, take v = P − x. Its predicted bearing is the direction of v − n(n · v). For the parallel model v is constant. Compare the acute angle between that prediction and the long axis of a traced polygon after mapping its vertices onto the estimated local plane. I used the axis of maximum second moment about the area centroid, or the direction between two endpoints for the streak. Either end may lead. The overlay puts both lines at the visible mark to compare direction. It does not measure where the point would strike the surface.

This construction assumes the observed long dimension follows a projected path. A folded edge, irregular object, tear, oblique view through a thick layer or missing glass can violate that assumption. Five views of one opening remain one physical feature.

## Main roof opening

| Photograph | State of piece | Point error | Parallel error |
|---|---|---:|---:|
| [L08](evidence/cockpit-state/L08.jpg) | Being lifted | 35.1° | 21.8° |
| [D295](evidence/cockpit-state/D295.jpg) | Detached | 27.1° | 13.7° |
| [X16](evidence/cockpit-state/X16-roof.png) | Mounted, native AP pixels | 48.5° | 35.1° |
| [D590](evidence/aircraft/D590.jpg) | Mounted, oblique | 59.5° | 46.2° |
| [H12](evidence/aircraft/H12.jpg) | Mounted, close to the photo edge | 47.2° | 33.8° |

I traced the visible gap again, excluding the raised projection in D590. The earlier [D590 outline](src/assembly.json) included it and gave 77.6° against the angular point. That 18° change is itself a warning. The native AP crop replaces the reduced H16 reading for this opening. Both derive from the same exposure. [D595](evidence/cockpit-state/D595.jpg) and [D611](evidence/cockpit-state/D611.jpg) show folded material and serve as visual checks without additional camera fits.

**Independent boundary check.** L08 shows blue sky and D295 a green background through part of the opening. I isolated the connected pixels whose Euclidean RGB distance from the sampled centre was below 20, 35, 50 or 65 on 8-bit channels. I projected each outer contour separately. The point error was 44.4–52.8° in L08 and 37.0–40.7° in D295. The background is the visible passage through the layers from that camera. Its silhouette can differ from the original rim. The central 35 setting is available under **Background only**.

**Camera check.** For each detached view I used the [previously matched roof landmarks](evidence/cockpit-state/model.json) with the scored feature excluded. Ten remained for an opening and nine for the streak. I fitted a pinhole camera with centred principal point and zero distortion, trying focal lengths of 0.75, 1, 1.5, 2, 3, 5 and 8 image widths. For both main-opening trials the smallest training RMS occurred at the longest setting. That boundary solution suggests weak focal-length information. The selected fits missed the withheld opening centre by 9.6 px in L08 and 16.9 px in D295. The inferred axis rotated at most 1.1° and 4.1° from the selected reading over that grid. These internal checks cannot rule out local deformation or systematic calibration error. The mounted views alone miss by 47–60°.

**Which side of the sheet?** With the local normal facing the exterior camera, I also evaluated the signed elevation of P above the tangent plane. A direct approach from outside to that face would need positive elevation in the assumed geometry. The main fit puts P approximately 2.8° behind that plane, a nominal perpendicular offset of −0.21 m. With three placements, four panel-plane settings and the alternative roof fits the span is −15.3° to +7.9°. The sign is therefore unresolved. Over those same combinations the five manual bearing errors span 22–73°. These ranges describe the trials, not confidence intervals. Neither original curvature nor the condition at impact is known.

## Other surfaces and controls

| Feature | Point error | Parallel error | Interpretation limit |
|---|---:|---:|---|
| Brown roof streak | 22–38° | 37–52° | Visible surface mark of unknown cause |
| Upper plate mark | 22–46° | 12–36° | Aspect ratios 1.13–1.27 give weak axes |
| Middle plate mark | 66–78° | 72–84° | Only modest elongation |
| Lower plate speck | 53° | 57° | One usable outline, small pixel footprint |
| Right screen gap | 5–15° | 1–7° | Fracture may follow the frame |
| Left screen gap | 19–23° | 64–68° | Earlier frame tests found substantial depth uncertainty |

The streak uses the previously recorded start and end readings, projected onto a plane at their midpoint. Its detached camera check misses one D295 endpoint by 33 px. The [native plate detail](evidence/roof-test/plate.png) comes from the verified 5184 × 3456 AP source at (2820,1660), width 440 and height 710. I replaced the reduced H16 plate readings rather than counting the same picture twice. The [other working views](evidence/aircraft/images.csv) and the [roof photograph register](evidence/cockpit-state/sources.csv) preserve source credits and hashes.

**Two smaller roof candidates.** I also tested the dark regions labelled round and pit, with no assumed perforation. I located the darkest pixel within four pixels of the earlier mark, estimated the surrounding median in a ring at 63–94% of crop radius and segmented the connected dark region at 35%, 50% and 65% of the way from the minimum to that median. I flagged edge contact, fewer than 12 pixels or contrast below 32 grey levels. The same test on the main dark opening checks the folded silhouette. The round mark in X16 changes from 8.8° to 53.9° and back to 9.5°. The pit in D590 ranges from 1.0° to 24.5°. The X16 pit yields only one pixel. The viewer shows the middle cutoff when usable. These results do not establish an independently traceable rim.

**How to carry a typical orientation to a new surface.** The unsigned mean of all 17 sites is 42.6° relative to the projected sill row. I tested two conventions. One projects that reference row onto each receiving plane. The other rotates the row by the shortest rotation between the panel and receiving exterior normals. Both then apply the same unsigned mean with consistent coordinate handedness. The streak misses by 8–23° using projection and 1–12° using rotation. The apparent success changes with how the frame is defined. A physical connection between the row and roof mark has not been established. Conversely, the main roof opening disagrees with both row conventions by at least 65° in the free frontal placement.

Different models perform better on different features. I did not pool five photos as five independent impacts or use these ambiguous shapes to move the fitted point. A stronger test requires a feature where the same traversing object can be traced to a second, separately positioned contact.

## Audit

[New boundary readings](src/roof-test.json) · [Angles by view](evidence/roof-test/angles.csv) · [Threshold sweep](evidence/roof-test/segmentation.csv) · [Camera checks](evidence/roof-test/cameras.csv) · [Signed elevations](evidence/roof-test/side.csv) · [Surface sensitivity](evidence/roof-test/sensitivity.csv)

The sensitivity file changes the angular point using the earlier panel plane fits. The parallel vector and row mean stay at their original baseline definitions. The comparison is exploratory. No report interpretation or published source position supplied a constraint.

Run after the [panel prediction and assembly calculations](PREDICTION.md). The saved plate crop allows reproduction without access to the archive. If available, the script verifies the full AP photograph against the original SHA-256 before extracting that crop again.

```sh
python scripts/roof-test.py
node scripts/check-roof.mjs
node --max-old-space-size=780 scripts/build.mjs
```
