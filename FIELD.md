# MH17 | Three surfaces reconstructed from crash-site photographs

[Open the field models](wreckage.html) · [Combined GLB](Wreckage.glb) · [Compact viewer](wreckage-preview.html) · [All studies](aircraft.html) · [Evidence register](INCONSISTENCIES.md)

**The three objects are partial surfaces photographed on the ground.** Sixteen July photographs taken by Jeroen Akkermans supply the camera observations and colour. No intact aircraft geometry, display arrangement, damage map or published part assignment enters these fits. The viewer displays each piece at a convenient size. The GLB contains three independently movable objects. Their distances, orientations and relative sizes in that file have no physical significance.

| Field subject and 3D export | Photos | Depth samples | Surface triangles | Texture source |
|---|---:|---:|---:|---|
| [Roadside panel](evidence/wreckage/panel.glb) | 9 | 5,181 | 14,635 | [J010](evidence/aircraft/J010.jpg) |
| [Folded MRD section](evidence/wreckage/marking.glb) | 3 | 86 | 9,491 | [A072](evidence/wreckage/A072.jpg) |
| [Ribbed structure in a yard](evidence/wreckage/yard.glb) | 4 | 653 | 14,608 | [J046](evidence/aircraft/J046.jpg) |

These are observations of three photographed groups. One group may contain several components. The triangle count measures how finely the surface is drawn. More triangles add no measurements. None of the meshes supplies a measured thickness, back surface or closed volume. The grey reverse in the viewer and GLB is a display convention. It uses the same vertices with opposite winding.

## Inspect a point

Start with **Shaded relief** to see the geometry without the photograph. Rotate by dragging, shift-drag to pan and scroll to zoom. Use **Front** for the texture camera direction. **Together** rotates the groups about their own centres. **Depth support** colours a triangle according to its average vertex distance to the nearest depth observations in the texture image. Teal is close. Amber saturates at about 8% of the image width. This describes sampling density only.

Select a group and a point. The nearest measured sample has a ring on the object, with a separate ring at the recorded pixel in each contributing image. Switch images using their IDs. **Detail** magnifies the area and **Source** opens the original photo page. The texture image is also accessible if the selected point was measured in other views. Coordinates refer to 2,048 × 1,152 working frames. In the compact edition the selectable points and triangles are subsampled.

The number following “Point” indexes the corresponding file below, starting at 1. Each record gives a local 3D position, texture-image position, patch index, input identifier and image observations. An integer origin refers to the earlier photographic point table. Other identifiers contain a zero-based row of hand picks or candidate matches.

[Roadside samples](evidence/wreckage/panel-anchors.json) · [MRD samples](evidence/wreckage/marking-anchors.json) · [Yard samples](evidence/wreckage/yard-anchors.json) · [Photographs, dates, Flickr links and hashes](evidence/wreckage/sources.json)

## How the surfaces were made

The starting point is a feature visible in at least two photographs. With a camera model, each observed pixel defines a sightline. Triangulation estimates the position where the sightlines agree best. The distance between cameras and their global positions are unknown, so each independent reconstruction retains an arbitrary scale. The reference photograph supplies colour. Its pixels alone supply no depth.

**Roadside.** I used the earlier [July camera fits and point observations](AIRCRAFT.md). Of the 5,181 retained measurements, 5,147 come from the existing local model and 34 are additional hand correspondences. I used the original J010 photograph to include more of the painted lower area. The upper edge and centre have much stronger coverage. The panel is left in its bent configuration. Material seen between the two red areas in a later mounted photograph was excluded.

**Folded MRD section.** [A072](evidence/wreckage/A072.jpg) gives an overview. [A005](evidence/wreckage/A005.jpg) sees the sheet with two openings. [A006](evidence/wreckage/A006.jpg) sees the lettering and the blue fold. I estimated two camera poses relative to A072 from the [manual readings](src/field-mrd.json), using an essential matrix with robust sampling, then minimizing a robust approximation to epipolar distance. All three show the same camera model and 23 mm equivalent setting as the July 23 wide views. The assumed focal length of 1,441 pixels and radial term of −0.022 approximate the two July fits. These July 20 cameras have no independent calibration. The image centre is fixed.

Each camera pair has its own unknown baseline. For seven features picked in both pairs I divided the depth from A072–A006 by the depth from A072–A005. Five readings give ratios of 0.495–0.500. Two on the rib give 0.538 and 0.552. I used the median of all seven, 0.4997, to scale the second translation. This is a relative camera baseline ratio. It cannot yield an aircraft dimension. The three surface patches share this tentative frame and remain unjoined. Only 38 hand matches and 48 automatic matches survived the geometric and spatial filters. Each has two observations. The shape of the missing connection is unknown.

**Yard.** The [existing three cameras](evidence/aircraft/cameras.json) were supplemented with [J030](evidence/wreckage/J030.jpg), a longer lens view. The original three-camera solution stays fixed. Matching the new photograph to existing 3D ties supplied 95 candidate observations. I tried focal lengths from 2,790 to 3,300 working pixels with robust perspective pose estimation, then refined orientation, translation, focal length and one radial coefficient. The refinement penalized deviations from 2,950 px and zero distortion with scales of 180 px and 0.04. The final 71 retained observations give a median reprojection miss of 1.60 px and fitted focal length of 3,195.5 px. Some refer to the same 3D tie. [Pose and input correspondences](evidence/wreckage/J030-pnp.json). The final surface uses 277 earlier samples, 358 automatic matches and 18 manual readings. Insulation and folded material are included as photographed. Individual stiffeners are often clearer in the texture than in the depth measurements.

**Selection.** Additional automatic matches use square-root-normalized SIFT descriptors. The frozen [yard candidates](evidence/wreckage/yard-candidates.json) and [MRD candidates](evidence/wreckage/marking-candidates.json) give the two image coordinates and nearest-neighbour distance ratio. I used a ratio below 0.82, a ray angle of at least 4°, positive depth and a maximum image miss of 1.8 working pixels. [Additional manual readings](src/field-picks.json) use a 5.5 px limit and exclude ambiguous correspondences. Older point samples require at least 5° and a maximum fitted miss of 1.25 px. [Roadside](evidence/wreckage/panel-review.json), [MRD](evidence/wreckage/marking-review.json) and [yard](evidence/wreckage/yard-review.json) review rows give target view, zero-based reading, maximum miss, ray angle and initial acceptance. Further filters remove points outside [hand-traced regions](src/field-regions.json), implausible local depths and close duplicates. Retaining an observation does not prove the feature identity.

**Surface interpolation.** I projected each retained position into the texture view and fitted inverse depth locally from up to 18 neighbours. A robust second pass downweights outliers. I limited the distance to the closest and third-closest samples, applied median cleanup and smoothing, traced the mask boundaries and triangulated each patch separately. The mesh rejects large jumps, long edges, triangles crossing masked areas at the tested locations and small isolated clusters. The mesh includes interpolation and limited extrapolation near boundaries. Large openings were traced by hand. Smaller holes may appear only in the texture. Some edge pixels show vegetation or background. These surfaces cannot be used to infer individual impact directions.

## What survived a withheld-area test

I divided texture coordinates into square blocks about 4.7% of image width and assigned blocks to five groups. For each group I withheld its samples from surface fitting, rebuilt the mesh and tested where the excluded locations were still covered. For each testable point I intersected the texture-image ray with the reconstructed triangle, projected it into the other contributing photographs and kept the largest miss. Each table entry summarizes those per-point maximum misses. The cameras, existing match selection and masks were held fixed. This checks interpolation within the study, with no independent physical scale.

| Group | Tested / retained | Median miss | 90th percentile | Largest miss |
|---|---:|---:|---:|---:|
| Roadside | 5,036 / 5,181 | 1.88 px | 7.81 px | 88.78 px |
| Folded MRD | 60 / 86 | 15.89 px | 65.29 px | 125.55 px |
| Yard | 636 / 653 | 2.32 px | 9.50 px | 41.57 px |

[Per-point results](evidence/wreckage/surface-checks.csv) include blank errors when the withheld area lost coverage. The MRD shape is especially uncertain. Its 26 missing checks and large remaining errors make precise joins unreliable. Additional views of the fold and the exposed rib would be most useful.

## What can be placed on the aircraft?

The roadside sill and several slots have candidate matches in the [earlier panel comparison](src/aircraft-match.json). The 3D pose in the aircraft remains unverified. With the letters upright in A006, the visible opening lies beside the D. In [D792](evidence/airframe/D792.jpg) the opening lies beside the 9. The two cannot safely be identified as the same piece by paint alone. No aircraft station was assigned to the ribbed structure. [FIELD-01 through FIELD-03](INCONSISTENCIES.md) retain these discrepancies.

## Audit and rebuild

The [solver](scripts/field-mesh.py) uses the frozen camera inputs, descriptors’ candidate pixel pairs and manual readings. [Local cameras and relative scale](evidence/wreckage/calibration.json) and [the GLB exporter](scripts/wreckage.mjs) preserve the transformations. The saved mesh vertices are X right, Y down, Z forward in each reference camera followed by U and V texture fractions. GLB nodes centre and uniformly rescale each local object, reversing Y and Z. Each node records the local centre, scale and photo links. The layout translation is separate. One reverse primitive supplies only the grey display tint.

The [image preparation step](scripts/field-images.py) is optional with the stored working files. It reads the July ZIPs from the secondary research volume, checks the source hashes and regenerates the selected pictures and textures. All calculations after that work offline.

```sh
python scripts/field-mesh.py
node scripts/build.mjs
python scripts/check-field.py
node scripts/check.mjs
node scripts/inline.mjs
```
