# MH17 | What the front-right photograph changes

[Compare the 3D guides](cockpit.html#oblique) · [Check the bulkhead](cockpit.html#plate) · [Source photograph](evidence/aircraft/ABC04.jpg) · [Discrepancies PHOTO-96 to PHOTO-98](INCONSISTENCIES.md)

**The extra angle improves the right windscreen depth estimate. The location of a possible common origin remains unresolved.** ABC04 shows the mounted cockpit from the aircraft’s right. The left sill openings P10, P11 and the opening below P10 cannot be identified in this view. The three dark features on the exposed front plate have no verified pairing to those openings. I left the [twelve extrapolated axes and their trial origin](ORIGIN.md) unchanged.

## What changed in the model

The two frontal views H12 and H16 look toward the right windscreen along almost parallel rays. A point can move along those rays and still appear near the right place in both images. At the revised corners the [ray separations](evidence/abc04/window-parallax.csv) are 2.6–3.0° for the frontal pair and 37.8–49.0° when pairing either with ABC04. That gives a much stronger check on depth.

I used the [original frame guides](evidence/cockpit-state/guides.csv) as the baseline. I fitted each right-hand corner separately to [the earlier observations](src/cockpit-state.json) and [new picks](src/oblique.json) in ABC04, minimizing squared pixel errors with equal weight per working pixel. I divided H16 original coordinates by 2.88. The guide connects approximate image corners. It imposes no planarity, symmetry or dimensions. Both versions remain selectable in the rotating model. The underlying point cloud and original camera solutions are unchanged.

### Predicting a fourth photograph

I kept the [D590](evidence/aircraft/D590.jpg) corner readings out of both corner fits. The larger [NOS07](evidence/nos-front/NOS07.webp) shows the same exposure. The outboard corners are on the viewer’s left in these photographs.

| D590 landmark | Original H12 + H16 miss | With ABC04 |
|---|---:|---:|
| Upper outboard | 66.04 px | 2.43 px |
| Upper inboard | 2.00 px | 5.37 px |
| Lower outboard | 13.86 px | 4.79 px |
| Lower inboard | Outside D590 | Outside D590 |

The median drops from 13.86 to 4.79 px across three corners. **The upper inboard prediction gets worse.** The lower inboard pick in ABC04 approximates a partially obscured junction and lacks a fourth-view check. The measurements are working-image pixels. There is no physical distance calibration.

- [Camera sensitivity](evidence/abc04/window-cameras.csv) — Excluding every ABC04 match tied to D590 and every match in a rectangle around the windscreen leaves 182 candidates. Re-estimating that camera and the corners gives a 4.91 px median miss in D590. The frozen 3D reference still depends on D590, and the images were available during selection. This checks reuse of matching features within that limitation.
- [Corner sensitivity](evidence/abc04/window-perturb.csv) — Shifting one ABC04 corner at a time by −3, 0 or +3 px on each axis gives median misses from 2.43 to 5.37 px. The 36 settings include the baseline four times. These are sensitivity checks, with no probability interpretation.
- [Per-view errors and coordinates](evidence/abc04/window-guides.csv) — The upper outboard pick in ABC04 is 33.35 px from its old projection. It is close to the top of the supported region. The upper inboard pick lies above that region.

### Does the visible gap have a stable outline?

The broad end of the upper gap appears on opposite sides when seen from [outside](evidence/aircraft/ABC04.jpg) and [inside](evidence/nos-front/NOS01.webp). Select **View from inside** in the oblique comparison. The mesh, bars and remaining glazing limit what can be seen. The [wide side view](evidence/nos-front/NOS03.webp) shows the supporting structure but gives little detail on this opening. Neither interior nor wide side photograph supplied a fitted camera.

The hand-traced gap spans 2.54% of the projected ABC04 frame area. I repeated the [earlier comparison](COCKPIT.md) by mapping the four corners to a 600 × 400 rectangle and rasterizing each gap. The [intersection divided by union](evidence/abc04/window-overlap.csv) is 0.74 for H12 against H16, 0.35 for ABC04 against H12 and 0.28 for ABC04 against H16. The three-pixel corner trials move the latter two results to 0.11–0.59 and 0.10–0.44. The contour is sensitive to the frame approximation, remaining pieces, lighting and viewing angle. These differences do not establish a change over time.

## Three marks on the bulkhead

The [two-dimensional comparison](ABC04-DAMAGE.md) and [four-camera check](NOS-FRONT.md) used slightly different centre picks. For the viewer I measured both predictions against the same three ABC04 centres from the four-camera check. The 2D map from the H16 original predicts the upper mark 5.25 px away on its right. The 3D estimate using H12, H16 and D609 predicts it 4.58 px away on its left. The latter predicts the upper-to-middle displacement vector within 0.59 px. These methods use different information.

**All 13 nearby 3D controls also miss to the left.** Their median predicted minus observed offset in ABC04 is (−4.64, −1.49) px. Subtracting that offset without using the target marks gives the [following check](evidence/abc04/bulkhead-check.csv). Select **Check local offset** to see both predictions. The shift is diagnostic and leaves the cameras and model unchanged.

| ABC04 feature | Original 3D miss | After local shift | Leave one control out, range |
|---|---:|---:|---:|
| Upper | 4.58 px | 2.17 px | 1.86–2.26 px |
| Middle | 5.16 px | 2.43 px | 2.12–2.61 px |
| Lower speck | 4.15 px | 0.80 px | 0.23–0.84 px |

The median error for a control predicted using the other twelve offsets is 2.23 px. The smallest dark component is just 2 × 2 pixels at the selected threshold. The centres locate image features only. The observations cannot determine penetration, direction, timing or cause.

## Registration and reproduction

[ABC04 provenance](OUTSIDE.md#abc04) · [Dutch gallery and duplicate check](NOS-FRONT.md) · [Camera fit](evidence/abc04/pose.json) · [Accepted and rejected matches](evidence/abc04/pose-matches.csv)

I matched local image descriptors to the nine-camera mounted nose and estimated a centred pinhole camera with unknown focal length. The fitted focal length is 891.73 px. Of 223 spatially separated candidates, 197 project within four pixels. In five tests withholding vertical strips of ABC04, 197 also meet that threshold in aggregate. The held-out median error is 1.13 px and the 90th percentile is 9.11 px. Excluding every point seen in H18 still predicts 156 of those 160 points within four pixels. Checks share the original reconstruction. The threshold and camera model are analysis choices. Published interpretations and diagram lines supplied no constraints.

Run at the project root with NumPy, SciPy, OpenCV and the project’s Node dependencies. The archived images are needed only for repeating the full NOS duplicate search described in [NOS-FRONT.md](NOS-FRONT.md).

```sh
python3 scripts/abc04-pose.py
python3 scripts/nos-front.py
python3 scripts/abc04-damage.py
python3 scripts/bulkhead-check.py
python3 scripts/oblique.py
node scripts/build.mjs
node scripts/check-cockpit-state.mjs
node scripts/check-skin-contact.mjs
```
