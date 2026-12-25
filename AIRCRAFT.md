# MH17 | Aircraft pieces measured from photographs

[Open the model with working JPEGs](aircraft.html#pieces) · [Open inside the complete viewer](photo-archive.html#aircraft) · [Small preview](aircraft-preview.html) · [Image inventory](evidence/aircraft/images.csv) · [Open issues AIR-01 to AIR-04](INCONSISTENCIES.md)

The [field mesh viewer](wreckage.html) now opens three crash-site surfaces with their own [checks](FIELD.md). Select **Photo points** in the integrated viewer to return to this point study.

The [whole-aircraft study](WHOLE.md) separately tests a transformation from the mounted cockpit to an intact reference. All results below stay in the original local frames.

The photographs support a **partial reconstruction**. The first view measures the forward assembly as it stood on a display frame. Two local models measure pieces photographed in the field. Each has its own origin, orientation and unknown scale. The photographs used here do not establish the complete aircraft surface, the positions of every recovered part in flight or the shape of the gaps before impact. I left those areas open.

No aircraft profile, assumed circular section, symmetry rule, assigned damage location, reported trajectory or inferred cause entered this reconstruction. The separate older [illustrative model](MH17.glb) uses a different method and is excluded. The arrangement chosen by the people who mounted the display remains visible in the hangar photographs. Restricting the inputs to pixels cannot independently confirm their placement decisions.

## Inspect a point

1. Drag the model to rotate. Scroll or press + and − to zoom. Shift-drag pans. **Focus** centres the selected point. Arrow keys turn the model and Enter steps to the next sample.
2. Pick a point on the model. The thumbnail row lists its contributing photographs, with the distance between each recorded feature and its projection in working-image pixels. Select any thumbnail to inspect the same point. **Detail** enlarges the area around the ring. **Save JPEG** in the full file saves the exact working image. The external link points to its source.
3. **Photo pose** projects the measured points seen in that camera over a dim copy of the image. The right pane shows the actual recorded locations with **Show photo points** enabled. Select near a measured point there to find it in 3D. Choosing a different photograph in the menu selects a sample supported by that photograph.
4. **3+ photos** removes samples with only two views. **Checks ≤3 px** retains those that pass all eligible omission checks. **Feature matches only** removes the additional local image searches. **Window guides** is an independent annotation layer. Switch it off to see the point cloud alone.
5. **Panel match** compares the July field photograph J012 with the side view H03 and two other photographs. C03, P04, P05, P10, P11 and P06 are [manual comparison picks](src/aircraft-match.json). P06 is a region of interest. These four pictures have no shared 3D transformation in the viewer.

The standalone file works offline. The main viewer has all points and smaller photo previews. The small preview lists its sample count and uses a deterministic subset of points with their original IDs. The model may look thinner there. Photo coordinates always refer to the working JPEG dimensions.

## Coverage

| Local model and export | Registered images | Feature samples | All samples | Seen in 3+ photos | Passing omission checks |
|---|---:|---:|---:|---:|---:|
| [Cockpit on display](evidence/aircraft/nose.glb) | 9 | 1,511 | 37,840 | 2,480 | 2,101 |
| [Roadside panel](evidence/aircraft/panel.glb) | 9 | 1,225 | 18,333 | 3,848 | 2,991 |
| [Yard fragment](evidence/aircraft/yard.glb) | 3 | 178 | 885 | 6 | 6 |

A sample is an estimate from a local image match. Searches from two directions can recover nearby or coinciding points. Counts cannot be interpreted as independent measurements, pieces or holes. Blank areas may reflect poor texture, reflection, occlusion, manual image selection or missing coverage. Small point clusters can include the support structure or background.

**What connects the field and hangar photographs?** The bend in the sill, the spacing of adjacent slots and the surrounding torn edge are visible in both J012 and H03. In the mounted view there is red and blue material below the tear where the July view shows background. That difference makes it unsafe to rigidly merge the whole groups. The images alone leave open which pieces overlap, which surfaces have moved and what material was present in flight. The close-ups D381 and N64 are byte-identical to photographs B and A in the [previous panel study](PHOTOGRAPHS.md). H03, D381 and N64 contribute **no geometry** to the point clouds.

## How I measured the shapes

The [inventory](evidence/aircraft/images.csv) lists 25 photographs with dimensions, SHA-256 hashes and source links. Twenty-one are camera inputs and three are panel comparisons. The [front-right photograph ABC04](evidence/aircraft/ABC04.jpg) is reserved from the original bundle. A [separate camera fit](OBLIQUE.md) now registers it to that frozen model. Its [source check](OUTSIDE.md#abc04) documents the two published crops. I used the photographs embedded in the PDFs without taking spatial constraints from captions or overlays.

- **Cockpit.** I tried 11 views of mounted wreckage. COLMAP registered nine in a connected model with 3,478 initial tracks. D309 and D621 did not join. A separate two-camera attempt produced no 3D points. I excluded alternate crops of the same source picture. The camera fit uses a centred pinhole model with a separate focal length per view. I initialized each focal length to 1.35 times the longer image dimension. Published photos may be cropped or distorted, so effective focal length and depth remain uncertain. I reduced H16 from its archived 5,184 × 3,456 copy to 1,800 × 1,200 for matching.
- **Field.** I used the July 23 [photographic camera solutions](SITES.md) fitted separately for each location. The 2,048 × 1,152 work files were made from the corresponding verified 4,608 × 2,592 originals after screening the smaller copies. Each group shares its own focal length and radial distortion parameter. The [archived Flickr collection](FLICKR.md) remains intact.
- **Selections.** I outlined [candidate areas](src/aircraft-regions.json) on 400 × 280 inspection copies, rescaled the vertices separately along each image axis and eroded the masks by three working pixels. This excludes much of the ground, sky and display hardware. Mask boundaries are selection rules and never become aircraft geometry. The earlier site counts include scenery and use a different angle threshold.
- **Feature matching.** Each ray starts at the fitted camera centre and passes through the measured image feature after undoing modelled distortion. A 3D estimate must project back near those features in the contributing photos. For repeated detections in one photo I use the observation with the lowest residual. I require at least two different photographs, a maximum residual of 2 px and at least one acute ray separation of 4° or greater.
- **Additional samples.** Common feature locations seed a piecewise affine search between images. I use the warp to start local optical flow. I require a forward and return discrepancy below 0.6 px, an adjustment below 14 px, patch standard deviations at least 6 and normalized correlation at least 0.87. I triangulate from the resulting image coordinates, select a mutually consistent set of views and refit using inverse-depth weighting. I require at least 4° separation and at most 1.45 px residual. The 3D output contains no triangles interpolated across missing material.
- **Final filtering.** I reject isolated samples whose sixth-neighbour distance is greater than four times the median for that model. This can remove genuine isolated details. Colours are the per-channel medians of the observed pixel values. All thresholds are analysis choices. Repeated textures, reflectance and uncertain cameras can produce false correspondences.

The [camera matrices](evidence/aircraft/cameras.json) map a local 3D point into right, down and forward camera coordinates. Divide right and down by forward, apply the radial scale 1 + k times the squared normalized radius, multiply by the focal length and add the image centre. The pixel error is the Euclidean distance to the stored observation.

## How well do other views agree?

For each point in three or more photos, I dropped one observation at a time. I solved for the closest point to the remaining rays when at least one remaining pair spanned 4° or more. I projected that estimate into the omitted camera. The cameras and initial match selection still used the whole set. This tests internal consistency and cannot establish survey accuracy. Two-view points have no such test.

| Omission records | Tests | Median px | 90th percentile px | Largest px | Samples with at least one miss above 3 px |
|---|---:|---:|---:|---:|---:|
| [Cockpit](evidence/aircraft/nose-checks.csv) | 7,069 | 0.90 | 2.47 | 9.20 | 379 |
| [Roadside](evidence/aircraft/panel-checks.csv) | 12,377 | 0.65 | 2.48 | 28.65 | 857 |
| [Yard](evidence/aircraft/yard-checks.csv) | 18 | 1.48 | 2.23 | 2.70 | 0 |

The yard result has only six eligible samples. The large roadside miss is sample 400. The viewer reports the largest tested omission for a point, rounded up to a hundredth of a pixel. Reprojection errors on thumbnails use the displayed coordinate precision.

**Window outlines.** I independently picked [locations along visible edges](src/aircraft-rims.json) in three views per outline, triangulated them and rejected entries with more than 6 px maximum fit error. Of 34 entries including two repeated closure points, 28 passed. The cyan segments join adjacent retained picks only. Smooth edges admit multiple matches. Eleven additional H16 comparisons had a median error of 1.39 px and maximum of 6.19 px. H16 supplied a camera pose and was viewed while identifying the edges. Those 11 pixels were excluded from the respective point fits. [All readings and residuals](evidence/aircraft/windows.json) remain available.

## Audit and reproduction

The point tables for the [cockpit](evidence/aircraft/nose-points.json), [panel](evidence/aircraft/panel-points.json) and [yard](evidence/aircraft/yard-points.json) use one-based sample numbers in file order. Each record contains the seed track number (zero for a patch), local XYZ, RGB, angle in degrees, maximum error in pixels and a list of observations. Each observation has a photo ID, pixel x and y, and correlation score (−1 for an original feature, 1 for the reference patch). Each GLB contains points only. Vertex zero corresponds to sample one. GLB extras store the centring and rotation used for display. Units are arbitrary. Use a point-capable viewer.

The saved JPEGs, cameras, masks and original tie tables suffice to repeat the point searches. From the project root with NumPy, SciPy, OpenCV, Pillow, Node and esbuild available, run the following. The first step regenerates the points. The export also creates the previews, window coordinates and three GLBs. The check reprojects all 121,689 observations and regenerates the omission tables.

```sh
OPENBLAS_NUM_THREADS=1 python3 scripts/aircraft-points.py
python3 scripts/aircraft-export.py
python3 scripts/check-aircraft.py
node scripts/build.mjs
node scripts/check.mjs
node scripts/inline.mjs
```

For the earlier camera step, [the hangar script](scripts/aircraft-cameras.py) takes the source directory and a fresh destination directory as arguments. Use the local research folder named by `MH17_RESEARCH`. [Prepare the album inputs](FLICKR.md) first. The separate hangar originals are listed in [the image register](evidence/aircraft/images.csv). [The field script](scripts/site-scenes.py) records the field settings. [The snapshot script](scripts/aircraft-freeze.py) takes the source directory, the hangar solve directory and its selected model number. It writes camera and tie tables, so run it in a separate copy for a new solve. This run used pycolmap 4.2.1 and the nine-camera solution numbered 1. Another run can change the component number, local coordinate frame or tracks.

Photograph credits and original source links are in the inventory and the viewer. The earlier schematic, published flight reconstructions and report conclusions are outside these measurement steps.
