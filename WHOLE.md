# 9M-MRD | Building an aircraft coordinate system

[Open the intact reference](aircraft.html#whole) · [Compact reference](whole.html) · [Intact reference mesh](evidence/airframe/9M-MRD.glb) · [Inconsistencies](INCONSISTENCIES.md)

**What is reconstructed?** The exterior gives us a common reference in metres. The first experimental placement uses the window rims of the cockpit as mounted in the hangar. One aft photo has a possible location based on its paint. The roadside panel and yard fragment have their own local models. No result here establishes where individual pieces were in flight, their shape before damage or a trajectory.

The later [crash-site mesh study](FIELD.md) reconstructs three separate field surfaces. The July MRD photograph has an opening at the opposite end of the lettering from D792. They remain separate observations.

## Inspect the evidence

1. In **3D model**, select **Cockpit**. The coloured points and lines come from the [photographic model](AIRCRAFT.md). The translucent shell comes from the reference geometry. Both near and far points are visible through it. **Reference** removes the shell. **Show whole plane** puts that fit in context. **Omit one landmark** switches to the most changed of the 13 camera refits below.
2. Select a point to see its sample number and source photographs. In [the full study](aircraft.html#whole), **Open sample in 3D** opens the same sample and working images in the original unscaled model. Click **Intact reference** to return. The compact viewer gives source links. **Cockpit fit** compares the actual readings on the display and intact images.
3. Under **Photo fit**, choose a dated photo, adjust opacity and select any check to magnify the mismatch. Crosses mark readings and rings mark model predictions. **Photo only** hides the model and all annotations.
4. Under **Aft marking**, change the date or side and compare the unaltered order of the lettering and opening. Clear **Alignment checks** to remove marks. **Locate on model** highlights the 2013 lettering position. No recovered skin is drawn there.

## What sets the shape

I used [Boeing D6-58329, rev E, section 2.2.1, p. 2-8](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/777-200-200ER-300_Rev_E.pdf#page=20) as a dimensional reference for the 777-200 family. This document is an airport planning drawing. It supplies nominal dimensions and outlines. It cannot certify the exact surfaces of this particular airframe. The mesh was generated locally. No prebuilt aircraft mesh, report damage map, published trajectory, source location or breakup interpretation entered the fit.

| Quantity | Value | Basis |
|---|---:|---|
| Nose to aftmost tailplane tips | 63.73 m | Dimension line |
| Nose to fuselage end | 62.94 m | Dimension line |
| Wingspan | 60.93 m | Dimension line |
| Horizontal tail span | 21.53 m | Dimension line |
| Barrel diameter | 6.20 m | Dimension line |
| Wingtip front and rear | 39.94 and 42.06 m aft | Dimension lines |
| Nacelle position | 20.3 m aft, 9.61 m off centre | Rounded longitudinal choice within drawn engine options, nominal lateral dimension |

The origin is the nose station on the barrel axis, with X aft, Y to aircraft right and Z up. The tip of the nose is below this axis. The GLB uses [X, Z, −Y] in metres. The [mesh program](src/airframe-model.mjs) and the viewer share geometry. The GLB contains the intact reference and guides. The tentative placement is separate in [cockpit.json](evidence/airframe/cockpit.json).

The [input table](src/airframe.json) stores 20 manual cross-section readings as horizontal pixel, upper ordinate, lower ordinate and plan half-width in the drawing rendered at 1,224 × 1,584 pixels. X is (u − 356.8) × 62.94 / 541.4. Heights use (1006.4 − v) / 8.6. Widths scale to a 3.1 m maximum radius. I interpolated the measured limits linearly and used ellipses between them. Wing and stabilizer stations use the plan and elevations. The auxiliary [clearance elevation on p. 2-10](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/777-200-200ER-300_Rev_E.pdf#page=22) shows the third door more clearly.

**Modelling choices.** Symmetry of the primary surfaces, section curvature, wing thickness, fairings, nacelles, intake detail, stylised paint, doors, window spacing and glazing are approximate. Landing gear, deployed flaps, changing wing loads and individual fasteners are omitted. The two painted registration guides use different historical views. No simultaneous two-sided configuration is asserted. The drawn window guides never enter the cockpit similarity fit.

## Test 1 · Four intact photographs

[All image sources, checksums and sizes](evidence/airframe/sources.json) · [All manual picks](src/airframe.json) · [Fit matrices](evidence/airframe/fits.json) · [Individual residuals](evidence/airframe/checks.csv)

| ID and working image | Camera side | Checks omitted from camera fit | Error in working pixels |
|---|---|---|---|
| [N13](evidence/airframe/N13.jpg) · 23 Dec 2013 | Left | Doors 2 and 3, tail cone | 5.7, 3.6, 4.5 |
| [Z03](evidence/airframe/Z03.jpg) · 6 Jul 2003 | Right | Doors 2 and 3, tail cone | 2.8, 8.0, 8.9 |
| [Z98](evidence/airframe/Z98.jpg) · 10 May 1998 | Left | Door 2, tail cone, both wingtip ends | 2.5, 4.6, 16.7, 20.7 |
| [Z97](evidence/airframe/Z97.jpg) · 14 Dec 1997 | Right | Doors 2 and 3, both wingtip ends | 10.1, 9.3, 17.4, 16.5 |

I estimated a distinct perspective camera for each photograph using the nose, first and last doors, two fin corners, inlet and near tailplane tip where visible. For a position relative to [31.5, 0, 0], project its components along the camera right and down axes. Multiply by a common scale and divide by 1 minus the component toward the camera times inverse range. Add the image offset. The [solver](scripts/airframe-fit.py) minimizes ordinary squared pixel differences for the fitted landmarks. The seven parameters are two image offsets, scale, azimuth, elevation, roll and inverse range. The camera is approximate and lacks a separate lens distortion term.

Z03 reaches the inverse-range bound of 0.012 per metre. Its inferred range is unreliable. The wing checks are the weakest and some tips are indistinct. Wing shape, camera model, focus and manual picks can all contribute. All four photos were available while developing the reference. The checks test omitted camera observations, with no claim of blind validation.

## Test 2 · Can the mounted cockpit fit in this frame?

[Corner pairs](src/airframe-cockpit.json) · [Native Z97 crop](evidence/airframe/Z97-nose.png) · [Native Z03 crop](evidence/airframe/Z03-nose.png) · [Mounted view](evidence/aircraft/D590.jpg) · [Errors](evidence/airframe/cockpit-checks.csv)

The local 3D [window readings](evidence/aircraft/windows.json) come from D590, D616 and H12. I picked the eight corners of two right-side windows on Z97 and Z03. I kept both camera fits fixed and solved for a single rotation, positive uniform scale and translation that minimize the 16 image differences. The cameras use the same intact aircraft reference. The cockpit fit does not constrain points to lie on its interpolated surface.

The resulting scale is about 1.69 metres per local unit. Four readings on the front window were withheld in Z97. The misses are **1.7, 3.5, 8.5 and 14.0 pixels** of the original 5,186-pixel-wide image. Its centre-post corner gives the largest miss. The corresponding Z03 edge is too indistinct to count as another check. The 1997 and 2003 photos predate the event by years. This comparison assumes the identified openings refer to corresponding features across dates. Mounting, deformation, camera bias and picking different edges of the seals could all affect the result.

For each of 13 trials, I dropped one landmark from one whole-aircraft camera, refitted that camera and repeated the similarity fit. The scale ran from 1.66 to 1.72 m per local unit. The largest displacement among the 12 corners was **0.307 m** when the 1997 nose pick was omitted. This measures sensitivity to those particular choices. It gives no upper bound or statistical confidence interval for placement.

The [display points](evidence/airframe/cockpit-points.json) store one-based local sample number and rounded XYZ in millimetres for compact rendering. The numerical precision is for encoding only. Each of the 2,101 samples passes all available 3 px omitted-view checks in the original hangar fit. The selection includes potential display hardware. Sample 960 had a residual of 3.000003 px which rounded to 3.0 in the earlier CSV. The export now preserves extra precision at that threshold. The underlying local coordinates are unchanged.

## Test 3 · The registration on the aft skin

[Wreckage D792](evidence/airframe/D792.jpg) is the original embedded photograph on [PDF p. 153](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=153). It shows lettering across separated surfaces with an opening on the left. Only the photograph was used from that page.

* [Z98 left](evidence/airframe/Z98-detail.png) puts the letters ahead of the rear door. [N13 left](evidence/airframe/N13-detail.png) puts them behind the door. [Z03 right](evidence/airframe/Z03-detail.png) shows them behind the door on the opposite side. Only N13 shows an opening to the left of the letters in the picture.
* I solved for the point on the visible side of the reference ellipse projecting to the centre of the lettering. The 2013 left-side estimate is 51.47 m aft of the nose. Dropping one camera landmark at a time gives 50.89–51.57 m. The 1998 left-side estimate is 47.45 m. These estimates locate paint in each photograph. They do not establish the position of a detached piece.
* The observed horizontal lettering extent goes from 106 px on the N13 crop to 211 px on D792. I scaled both axes by 211/106 and translated using the left end at mid-height. No rotation, perspective correction, individual piece adjustment or extra alignment was applied. The red upper edge missed by 2.3 px, the blue boundary by 8.6 px and the top centre of the opening by 19.2 px in the 609 × 534 wreckage image. The boundary readings use the lettering centreline and are partly correlated. They are descriptive checks.
* **Candidate only.** The order and stripe support the left aft region. The opening identity, movement between pieces and the right-side layout at the loss date remain unresolved. [X12](evidence/airframe/X12-detail.png) was excluded because its paint reads 9M-MRG even though the catalogue title says 9M-MRD.

## Next constraint to seek

Obtain another independent close view that ties the centre post, outer window and a known structural dimension together. Test it against the existing 13 alternate placements before any refit. For the aft group, look for a line of fasteners crossing the painted boundary, with a second identifiable edge in a different view. A paint-only match cannot determine all three rotations of a separated panel. Until those tests, the cockpit stays provisional and the aft fragments stay off the mesh.

## Credits and reproduction

[Masakatsu Ukon, N13](https://commons.wikimedia.org/wiki/File:Malaysia_Airlines_Boeing_777-200_9M-MRD_NRT_%2816073510797%29.jpg) and Aero Icarus’ [Z03](https://commons.wikimedia.org/wiki/File:244ag_-_Malaysia_Airlines_Boeing_777-2H6ER,_9M-MRD@ZRH,06.07.2003_-_Flickr_-_Aero_Icarus.jpg), [Z98](https://commons.wikimedia.org/wiki/File:24cv_-_Malaysia_Airlines_Boeing_777-2H6ER;_9M-MRD@ZRH;10.05.1998_%285016239182%29.jpg) and [Z97](https://commons.wikimedia.org/wiki/File:2bl_-_Malaysia_Airlines_Boeing_777-2H6ER;_9M-MRD@ZRH;14.12.1997_%285016237100%29.jpg) were resized, cropped and re-encoded. These photos and derivatives carry [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/). [Wiki.cullin, X12](https://commons.wikimedia.org/wiki/File:Malaysia_Airlines_Boeing_777-2H6ER_%289M-MRD%29_at_Hong_Kong_International_Airport.jpg) is CC0. D590 and D792 are photos from the Dutch Safety Board report. Interactive marks are separate from the source files.

The full-resolution Flickr reserve is unchanged. The extra intact source files live in the research volume under `flickr/intact`. The [source preparation script](scripts/airframe-sources.py) reads the cached files and PDF. It is optional when using the stored working images. The fits and viewer rebuild offline from this project with Python, NumPy, SciPy, Pillow, Node and esbuild.

```sh
python scripts/check-aircraft.py
python scripts/airframe-fit.py
node scripts/build.mjs
python scripts/check-airframe.py
node scripts/check.mjs
node scripts/inline.mjs
```
