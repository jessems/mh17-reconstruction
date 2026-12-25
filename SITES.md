# MH17 | Where the photographs were taken

[Open Wreckage sites](photo-archive.html#sites) · [Smaller offline viewer](sites.html) · [Both terrain meshes](Sites.glb) · [Discrepancies SITE-01 to SITE-06](INCONSISTENCIES.md)

**The main use is to check where a photograph could have been taken and which features existed before the crash.** A part can shift between its first contact with the ground and a photograph. These data cannot recover the first contact, determine the sequence of separation or establish a direction of flight for an individual piece.

## What to look at

1. Select **1 Road junction**. Switch between QuickBird and WorldView-1 for 20 July 2014 without changing the viewing angle. Both show a large dark area on either side of the track just west of the road. I cannot see the same outline in October 2012. The two July views support its visibility that day. The long interval, different seasons and uncertain alignment leave its onset and cause open.
2. At **2 Southern field**, bright features follow the road. Their presence in a later photograph cannot establish what each one is or how it arrived. Cloud obscures parts of the 21 July view.
3. At **3 Roofs**, the parallel pale rows already appear in 2012. This rules out counting the whole pattern as newly scattered material.
4. Choose **November · GPS area** to compare the extent of the recorded coordinates with the surrounding relief. Then choose either July ground scene. Toggle **Photo**, **Photo + points**, **3D points** and **Only 3+ views**. Watch which details lose support. Dragging a photo switches to the free 3D view.

The numbered markers select areas for inspection. None labels an identified aircraft part. This is a pilot covering two terrain windows and two unlocated local scenes. The photo scenes could be elsewhere. I used no published trajectory, assigned piece coordinates, launch estimates or breakup model as constraints.

## How the maps were made

I used the original scenes and dates from [DigitalGlobe via Aviation Week, 21 July 2014](https://aviationweek.com/defense-space/space/update-digitalglobes-after-images-mh17-crash-site). The [download manifest](evidence/sites/source-hashes.csv) identifies the files and SHA-256 digests. The October 2012 JPEG is embedded in the article. [QuickBird on 20 July](https://aviationweek.com/sites/default/files/uploads/2014/07/MH17_QB_20JUL2014_a.jpg) supplies the reference image.

**Location.** I manually picked [12 correspondences](evidence/sites/controls.csv) on a 1,000-pixel copy and an Esri World Imagery reference mosaic. The latter supplied reference coordinates only. The mosaic used Web Mercator tiles at zoom 16 starting at column 39799 and row 22742 with a crop offset of 180 and 190 pixels. I fitted a rotation, a single uniform scale and two translations by least squares. This assumes small image distortions over the window. The reference imagery has its own registration and date uncertainties.

I reserved six checks. The initial six-control solution missed those checks by 6.29–27.44 m. I excluded the largest residual among the controls **after seeing the errors**. The western field edge could be a changed boundary or a bad match. Its discrepancy increased from 38.77 to 56.36 m with the five-control fit used here. The six checks then missed by 3.14–13.00 m. One check worsened. [Both sets of errors](evidence/sites/checks.csv) remain available. These numbers describe selected landmarks and do not establish a uniform error bound.

**Alignment across dates.** For each comparison, I matched SIFT features to a 600-pixel QuickBird image, required a nearest to second-nearest distance ratio at most 0.76 and kept candidates separated by at least four pixels in each image. I fitted a separate similarity transform with a three-pixel RANSAC threshold. Medians describe the retained features on the 600-pixel images.

| Image | Matches kept / proposed | Median residual | Kept in western half |
|---|---:|---:|---:|
| [October 2012 · WorldView-1](evidence/sites/oct12-matches.csv) | 20 / 42 | 0.70 px | 20 |
| [20 July 2014 · WorldView-1](evidence/sites/wv1-matches.csv) | 90 / 106 | 0.73 px | 53 |
| [21 July 2014 · WorldView-2](evidence/sites/jul21-matches.csv) | 127 / 148 | 0.94 px | 48 |

The older matches cluster near the repeated roofs. A small fit error there gives little protection against displacement near the road. I would not use a pixel subtraction at the junction to measure a change in area. The same-day views come from different instruments, with no assumed ordering within the day.

**Elevation.** The [Copernicus GLO-30 surface tile](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N48_00_E038_00_DEM/Copernicus_DSM_COG_10_N48_00_E038_00_DEM.tif) samples about 21 m east–west and 31 m north–south here. It includes vegetation and structures. I bilinearly interpolated the samples onto 65 × 65 vertices per window. Each side spans about 1.50 km. The viewer uses a single surface for all dates. Individual dents, debris, scars and July changes in height are unresolved. The default vertical scale is 1×. The optional 4× view magnifies relief. Display sidewalls end at arbitrary heights of 193 and 262 m. The scale bar describes horizontal distance parallel to the screen.

- [Hrabove grid](evidence/sites/surface.csv) spans 205.85–274.25 m. Its centre is about 48.1342° N, 38.6369° E.
- [November grid](evidence/sites/november.csv) spans 275.13–320.33 m, centred on the most common recorded position, about 48.1228° N, 38.5575° E. Its colours and five-metre contours derive only from elevation. No aerial photograph from November is implied.
- [Sites.glb](Sites.glb) places the two windows in one local frame, about 6.03 km apart centre to centre. The intervening land is unmodelled. X points east, Y up and Z south, in metres relative to the first centre and an elevation of 250 m. The export uses a local spherical approximation, the July 20 texture on the first grid and elevation colours on the second. It leaves out unlocated photo points. [Transforms and markers](evidence/sites/ground.json) are available for inspection.

## What the cameras establish

I inspected original EXIF headers from the [three supplied archives](FLICKR.md). [All 311 photo records](evidence/sites/locations.csv) use A for 20 July, J for 23 July and N for November. None of the 212 July photos supplies a GPS position. Of 99 November photos, 97 have coordinates. The values fall at three whole-arcsecond positions used 70, 24 and 3 times, with just four distinct GPS timestamps across 10 and 12 November. A reused fix can be stale. The symbols show recorded camera metadata only. I used neither the recorded altitude nor the local camera clock to position a piece.

I grouped overlapping views on the 1,024-pixel working copies. For the two July sets with useful overlap I verified the corresponding 4,608 × 2,592 originals against their hashes and made 2,048 × 1,152 working images. I selected the 23 mm equivalent zoom and the stored upright orientation. Each group has a separate camera fit with a shared focal length, fixed image centre and one radial distortion coefficient. Initial focal length in pixels was 2048 × 23 / 36. The reconstruction assumes the matched details were stationary. Bent metal, repeated fasteners, moving vegetation and uncertain lens calibration can all violate the fit.

| Scene | Registered / selected | Triangulated | Kept | Three or more distinct photos | Two photos |
|---|---:|---:|---:|---:|---:|
| Roadside panel near P06 | 9 / 11 | 1,682 | 1,644 | 533 | 1,111 |
| Fenced yard | 3 / 15 | 373 | 337 | 13 | 324 |

COLMAP matched image features and jointly fitted cameras and points. I kept a point when at least one pair of viewing lines separated by 3° or more using the acute angle and no reprojection missed its recorded feature by over two pixels. These are screening choices. Neither threshold establishes correct identity. Five roadside tracks each have two detections in one photograph. I retained both residuals and counted each photograph once. The full camera solve includes the duplicates. See SITE-06.

The panel dominates the roadside matches. The yard includes buildings and trees. The 1,024-pixel trial also produced a separate three-camera yard group J003 / J035 / J043. It did not join the displayed solution at 2,048 pixels. I did not bridge this gap by eye. Preliminary farm and pile trials returned only pairs. The models have independent origins, rotations and unknown scales. Their point counts describe matched image features, with no count of fragments or impacts implied.

[Camera matrices](evidence/sites/cameras.json) transform local coordinates into camera coordinates, with right, down and forward positive. For a transformed point (X, Y, Z), divide X and Y by Z and multiply by the focal length times (1 + k times the squared radius), then add the principal point. Compare that pixel with the [observations](evidence/sites/observations.csv). The [point table](evidence/sites/points.csv) includes rejected points and their residuals. The photo overlay projects only retained points observed in that frame. Its legend counts the whole scene. The full viewer shows four selected roadside photos and all three yard photos at up to 1,024 pixels. The compact viewer uses smaller previews.

**Best next check.** Find a wider, dated photograph that includes the P06 panel, the pole and identifiable road or building geometry. Fit multiple fixed landmarks to the map and reserve others to check the placement. A second date with the same landmarks could test whether the panel moved. An earliest known photographed position still needs physical evidence before it can be called a landing point.

## Reproduction

From the project root, the saved tables and assets suffice for the offline viewers and terrain export. The independent check uses NumPy and Pillow.

```sh
python3 scripts/check-sites.py
python3 scripts/site-glb.py
node scripts/build.mjs
node scripts/check.mjs
node scripts/inline.mjs
```

This older workflow needs [the photo albums](FLICKR.md), a ground-data cache and the COLMAP dependencies. The portable photograph check does not run this solve. The scene step uses the cached COLMAP solutions when present. A new solve in a fresh working directory can differ in track selection and arbitrary coordinates. The saved inputs, matrices and observations preserve the actual run. The terrain script reads the exported locations. Comparing raw imagery fetched at a different date requires checking the hashes again.

```sh
W="${MH17_RESEARCH:-research}"
F="$W/flickr"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
python scripts/site-scenes.py "$F"
python scripts/site-terrain.py "$F/ground"
python scripts/check-sites.py "$F/ground"
```

The last command also checks the cached files and independently interpolates all 8,450 elevations. The other checks recompute the control fits, date residuals, GPS offsets, all 4,955 feature reprojections and the viewing angles. They check calculations, leaving visual correspondence and physical interpretation open.

DigitalGlobe imagery via Aviation Week. Ground photos by [Jeroen Akkermans](https://www.flickr.com/photos/jeroenakkermans/albums/72157645471359080/). Esri World Imagery supplied reference landmarks. Original image rights remain with their owners.

Terrain produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. The licensor and entities responsible for the programme and data assume no liability. [Copernicus licence and reuse conditions](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf)
