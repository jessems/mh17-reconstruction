# MH17 | Testing the panel fit against the rest of the cockpit

[Follow-up prediction test](PREDICTION.md) · [Interactive assembly](assembly.html) · [Workspace](aircraft.html#assembly) · [Textured 3D file](evidence/assembly/cockpit.glb) · [Locations](evidence/assembly/locations.csv) · [Discrepancies PHOTO-150 through PHOTO-154](INCONSISTENCIES.md)

**The photos let us place 21 features outside the detached July panel. Five have measurable outlines. None independently establishes a path to the panel’s closest point.** In two plausible frontal placements, the same 51 extended axes put that point 51 cm apart. This is a sensitivity test of a particular construction. It cannot establish or exclude a common physical source.

> **Later result:** a [corrected fit](PANEL-PLACE.md) puts the panel at 0.54 m per July unit, between the two sizes used here. Several of the nine details used below were marked in the wrong place on H16 and H12. The corrected placement is now the default on the project page.

## Inspect the result

1. Select **Find closest point** to centre the white cross on the July panel. The **51 panel axes** start visible. The white cross minimizes the sum of squared perpendicular distances to those lines. Switch between the two front fits. The panels in the hangar remain fixed. Only the July panel, its axes and the cross move.
2. Pick **Roof · open** and turn on **Compare bearings**. The cyan lines are the long axes of the two outline readings. The dashed gold line is the projection of the direction towards the cross into the local tangent plane. Repeating this on either screen gap or on the upper and middle plate marks shows which observations disagree. Tap a crop to inspect its source.
3. Select **July panel**, then **P10** and **Locate** to inspect the left panel. Use **Reset** and **Entire cockpit** to return. The full viewer uses the recorded July photo readings. The compact viewer projects July positions into J010 for context.
4. Toggle individual surfaces to examine overlaps. The optional nose guide uses the [existing nominal aircraft profile](WHOLE.md). Markers and lines are overlaid through surfaces to keep them selectable. Near coincident points are easier to select from the menu.

The 61 markers comprise 40 previously placed panel candidates, 11 roof landmarks, two screen gap guides, three right sill marks, three front plate marks and two cover marks. They include scuffs, tears and reference features. They are neither a count of confirmed perforations nor 61 additional records to add to the [inventory](CENSUS.md).

## Which data establish the shape?

I used the [working photographs and credits](evidence/aircraft/images.csv), [camera solutions](evidence/aircraft/cameras.json), [ABC04 camera](evidence/abc04/pose.json), [existing observations](evidence/cockpit-state/model.json), [front plate observations](evidence/nos-front/bulkhead.json), [window corners](evidence/aircraft/windows.json) and [new manual measurements](src/assembly.json). The calculation uses no published damage direction, source coordinate or weapon model. D590 and D609 are photographs extracted from a report. D616 has superimposed lines. I excluded tracks containing D616 from the new automatic surface samples. D616 still contributes to the previous camera calibration and some frame coordinates. The three-view left frame readings use the photographed metal edges, without using the line overlays as evidence.

The model describes the photographed hangar arrangement and a separately photographed panel. Mounting, deformation, missing pieces and uncertain scale all limit recovery of the arrangement in flight. Positions use nominal metres aft of the nose, right of the centreline and above the reference datum. Aircraft right appears on the left in a head-on photo. The [scale transfer](WHOLE.md) comes from eight window landmarks in two intact-aircraft views. The [GLB](evidence/assembly/cockpit.glb) uses axes aft, up and left, with the free frontal placement. It contains 12 textured nodes and 9,975 triangles. Counts refer to rendering samples, not independent measurements.

| Surface | Photographic support | Median absolute withheld depth discrepancy |
|---|---|---:|
| Roof | 11 roof landmarks plus 8 window edge controls in the D590 view | 3.5 cm |
| Two right side windows | 1,254 and 211 matched positions | 0.6 and 2.9 cm |
| Right front screen | Four frame guides from H12, H16 and ABC04 | 5.2 cm, only two testable |
| Left front screen | Two overlapping sets of four frame estimates | 19.6 cm |
| Left side frame | Five manually triangulated controls | 3.0 cm |
| Right and front sills | 2,919 and 160 matches | 4.2 and 1.9 cm |
| Plate, detached strip and folded cover | 8,497, 3,018 and 2,691 matches | 1.1, 2.1 and 2.8 cm |
| July panel | [Existing local textured mesh](evidence/wreckage/panel-small.json), inverted from J010 camera coordinates | Tested separately below |

Each new surface uses its own outline. I kept automatic matches with a ray separation of at least 5° and recorded residual at most 1.25 pixels. I fitted inverse camera depth as a linear function of image position for flat guides, or a quadratic for the roof and right sill. The robust loss reduces the influence of large depth residuals. I sampled these surfaces along their boundaries and on an interior grid, triangulated the image coordinates and removed triangles crossing the drawn gaps. Fine tears, folds and some dark areas remain in the photo texture alone. A partly overlapping frame or a gap between patches can reflect the fit.

For [internal checks](evidence/assembly/surfaces.csv), I grouped 85-pixel tiles into five folds, refitted after excluding each fold and compared optical depth at the withheld samples. I skipped underdetermined fits. These errors are relative to recovered photo points with cameras held fixed. They omit common calibration errors and give no guarantee on absolute position. The [location file](evidence/assembly/locations.csv) includes distance to the nearest mesh vertex, which also depends on grid spacing. No marker was forced onto the nominal aircraft skin.

## The same panel can be placed at different depths

The July mesh reproduces its J010 texture coordinates to within 0.001 px after undoing the camera transform. I fitted a rotation, translation and uniform scale directly to nine corresponding features in H16 and H12, keeping the mounted cameras fixed. X16 readings divide by 2.88 to obtain H16 working pixels. I excluded P10, P11 and the mark below P10 from this fit. The check uses their earlier landmark readings. The 40 site positions use the subsequent census centres, which differ slightly.

| Placement | Nominal metres per July unit | Control RMS, px | Held group RMS, px | Closest point, aft / right / up, m | RMS line miss |
|---|---:|---:|---:|---|---:|
| Frontal, scale fitted | 0.495 | 15.09 | 8.37 | 2.70 / −1.93 / 0.46 | 16.0 cm |
| Frontal, earlier scale retained | 0.620 | 18.49 | 9.66 | 3.20 / −2.00 / 0.55 | 20.0 cm |
| Earlier side placement | 0.620 | 102.99 | 84.18 | 3.03 / −1.77 / 0.21 | 20.0 cm |

The frontal check pools Euclidean pixel errors from two working images of different sizes. It measures how well one fit transfers to nearby features. P11 and the mark below P10 are separated by only 1.4 working pixels in H16, so the three marks give limited independent information. Dropping one control at a time moves individual mapped sites by up to 16.8 cm. Fixing scale instead moves one by 63.6 cm. The best fit to the frontal photographs need not describe the actual depth.

I reproduced the previous [17-site result before shell adjustment](evidence/census/convergence.json) using all 51 axes. For a line through x with unit axis d, the perpendicular residual of point p is (I − ddᵀ)(p − x). Solving the summed least-squares equations gives the cross. A common similarity moves that cross with the panel and scales every miss by the same factor. Shrinking the panel explains the smaller RMS completely. Three photo readings of the same rim are correlated. The [earlier control test](CENSUS.md) still applies.

[Control readings and residuals](evidence/assembly/registration.csv) · [Transforms](evidence/assembly/registration.json) · [Closest points including omitted controls](evidence/assembly/closest.csv)

## Checks beyond the July panel

For point features I minimized squared reprojection error across the available working photos except ABC04. ABC04 is an extra oblique check with an already fitted camera. I then omitted each training view in turn where at least two remained. These are retrospective checks on selected correspondences, with no blind validation.

* The splits S1 and S3 miss ABC04 by 0.9 and 1.6 px. Omitting D590 yields much larger errors of 59 and 18 px there. The frontal images alone give weak depth leverage.
* S2 misses D590 by 16.4 px even with that view included. I kept the disputed point in red and excluded it as a control. The cover break C1 fits three views within 1.3 px yet misses ABC04 by 8.6 px. C2 has no ABC04 check.
* The main roof opening fits three images within 1.1 px. With D590 held out, the other two miss it by 28 px.

[Point-by-point checks](evidence/assembly/checks.csv) · [D590](evidence/aircraft/D590.jpg) · [H16](evidence/aircraft/H16.jpg) · [H12](evidence/aircraft/H12.jpg) · [D609](evidence/aircraft/D609.jpg) · [ABC04](evidence/aircraft/ABC04.jpg)

### Do any outlines point towards the cross?

I held all five extra features out of the 51-axis calculation. For each photo I intersected rays through the outline vertices with a plane through the feature parallel to the local fitted surface. The long axis is the leading eigenvector of the filled polygon’s second moments. The screen gaps use the mean of the H16 boundary vertices lifted onto the guide plane. Their photo centres are descriptive. Glass loss need not follow a path.

If an outline’s long axis were the projection of a path, a candidate point would have to lie in the plane spanned by that axis and the surface normal. This permits any tilt and either travel direction. I compared the unsigned axis to the projected bearing towards the cross. Zero means alignment under this assumption. No correspondence between two physical strikes was assumed.

| Feature | Maximum difference across outline axes | Difference from free frontal point | Main limitation |
|---|---:|---:|---|
| Roof opening | 37.8° | 54–88° | The silhouette changes with viewpoint |
| Right screen gap | 10.6° | 20–31° | Broken glazing, 18–34° with guide subsets |
| Left screen gap | 4.2° | 42–47° | Different guide subsets give 15–72° |
| Upper plate mark | 8.8° | 48–57° | Nearly circular, unstable orientation |
| Middle plate mark | 11.8° | 62–74° | Modest elongation and small pixel footprint |

I perturbed every outline vertex independently by up to one working pixel on each axis in 300 trials per photo. The 90th percentile rotation for the upper plate mark reaches 77° in H16. This sensitivity test omits systematic differences in how an edge is drawn. I also refitted the guides by spatial fold and tested the two different left frame control sets separately. The whole screen plane can rotate while both image readings still agree with each other. I therefore kept all five outside the panel solution. These data do not distinguish between different physical causes.

[All view and pose comparisons](evidence/assembly/directions.csv) · [Guide sensitivity](evidence/assembly/sensitivity.csv) · [3D mesh samples](evidence/assembly/mesh.json) · [Features and axes](evidence/assembly/features.json)

The most informative next measurement would be an oblique view resolving both the left window corners and identifiable July panel edges, with an independent length visible. A path would still require evidence linking a rim to a second contact on a separately located layer.

## Reproduction

Run from the project root using Python with NumPy, SciPy and OpenCV, followed by Node 22 with the project's canvas dependency available.

```sh
python scripts/assembly.py
python scripts/prediction.py
python scripts/assembly-view.py
node scripts/check-assembly.mjs
node --max-old-space-size=780 scripts/build.mjs
```

The viewer uses embedded WebP working copies, browser gzip decompression and a depth-buffered canvas. The GLB embeds the original working JPEGs. The source catalogue retains file hashes and credits. The model check decodes the textures, exercises marker and source selections, and checks mesh indices and placement changes. It uses an offline canvas with a simulated document.
