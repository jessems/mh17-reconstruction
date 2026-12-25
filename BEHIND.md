# MH17 | What is behind the cockpit openings?

**[Check for a second contact](aircraft.html#rearpath)** · [Interactive photos and 3D lines](rear-path.html) · [Evidence and calculations](REAR-PATH.md). A line joining two dark marks passes through P10 in the main model. Three fastener centres also pass the same test. No opening has a verified second contact.

**[Test the view from behind](index.html#/story/rear)** · [Method and limits](REAR-CHECK.md). Select any of 17 sites. The post appears to stand between the camera and T02 in J075. The crosses are calculated positions. They do not identify a second contact.

[Compare the photographs](behind.html) · [Open the 3D workspace](aircraft.html#cockpit) · [Outer sheet](CAUSE.md) · [Discrepancies PHOTO-46 to PHOTO-48](INCONSISTENCIES.md)

**[Follow-up on P11](P11.md)** · [Rotate the three viewing regions](p11.html). The sightlines from the front diverge behind the sheet. The part of the strip measured from behind falls outside those front views through P11 in the main fit.

**A fastened strip may block the view of the three openings from behind.** I could not identify a corresponding back rim or a second damaged layer for any of them. A separate set of close-ups shows a folded object in a channel. I could not connect that channel to these openings or determine what the object is made of. The three openings remain unpaired. This adds no impact count, projectile path or cause to the model.

These are two separate tests. I used photographs, image coordinates, camera fits from the photographs and file metadata. I excluded proposed paths, damage classifications, diagram arrows and descriptions of what the object was. The source of a photograph identifies where to check it. It does not decide what it shows.

## 1 · Can the rear cameras see the same sheet?

Open **Rear views** and select **Front J007**. The three marked centres come from the edges of visible openings on the outer sheet. The mint circles in the rear views are predictions. **None is an observed rear hole.**

[Donetsk 120](https://www.flickr.com/photos/jeroenakkermans/14542229457/) and [Donetsk 121](https://www.flickr.com/photos/jeroenakkermans/14728682365/) show the assembly from behind, four seconds apart by the camera clock. The [outline and detail comparison](REVERSE.md) supports the identification of the assembly. The full frames [J058](evidence/paths/J058.jpg) and [J075](evidence/paths/J075.jpg) give the context. I opened the originals for the [first crop](evidence/behind/J058.png) and [second crop](evidence/behind/J075.png). The rear photographs show a diagonal strip with a row of round heads. Daylight is visible beneath parts of the assembly. Its presence does not tell us what sits immediately behind an individual opening.

The test uses parallax. If the two cameras see the same spot on the strip, its neighbours predict where it will move in the other photograph. A point at a different depth can line up with that spot in the first image and separate from it in the second. I compared two predictions for the second image using exactly the same starting pixel in the first.

* **Mint circles** project the centres measured from the front into each rear camera.
* **Gold crosses** take the first rear prediction and move it with the visible strip. I fitted that mapping using texture on the strip alone.

| Mark | J058 prediction | J075 prediction | J075 moving with strip | Separation in J075 |
|---|---:|---:|---:|---:|
| Wide P10 | 769, 714 | 487, 498 | 525, 502 | 38.5 px |
| Below P10 | 776, 780 | 486, 540 | 539, 544 | 53.3 px |
| Narrow P11 | 655, 682 | 380, 482 | 435, 488 | 55.9 px |

Coordinates are native crop pixels from the top left. Separations use the unrounded coordinates. The same strip mapping predicts nine manually selected round centres with 2.3 px median error and 4.4 px maximum. Their surroundings may contribute to the texture fit. The small errors check the mapping locally. They do not validate the larger step from the front of the assembly to its back.

### Where the estimate can fail

**Try “Withheld point” first.** I left a pale feature on the upper dark edge out of the camera fit. Its projected position missed the reading by 70.9 px in J058 and 38.0 px in J075. The 15 fitted controls themselves have median errors of 30.5 and 9.7 px, with maxima of 79.5 and 57.2 px. They mostly lie away from the openings. Torn edges have thickness, and it is easy to select different parts of an edge from opposite sides. The two cameras' errors can move together. A single missed point cannot supply an error bar on the separation.

There is another extrapolation. In J058, P10 projects 29.5 pixels outside the convex hull of the matched texture. The lower opening is just 3.9 pixels inside it. **P11 is the best place to look again**, 26.8 pixels inside the hull with the largest separation in this fit.

I triangulated the strip texture using both rear cameras and fitted a plane through it. With all 15 landmarks, a line of sight from either rear camera reaches that plane before each predicted centre. That order survives dropping each control in turn and changing both rear focal lengths by up to 10% with all controls. A plane extends past the metal itself. This test cannot show that metal covers every sightline.

In a second fit I retained only the nine landmarks whose largest front error was under four working pixels. At 5% longer rear focal length P10 is almost on the plane. At 10% longer, P10 and P11 switch sides and the lower centre is almost on the plane. That last fit also worsens the median reprojection error of the strip texture from 1.2 to 6.4 native pixels. It is a weaker fit. These settings test sensitivity and carry no probability weights.

**Consequence.** The strip is a plausible obstruction. The images do not resolve whether a second layer was struck, left intact or absent there. The separation in the table measures a difference between image predictions. It cannot be converted into a direction of travel.

### How to repeat the geometry

1. Use the existing [front camera matrices](evidence/aircraft/cameras.json) and [end readings](src/cockpit-damage.json) from J007, J012 and J015. Triangulate each end by minimizing squared image error, then average the ends in 3D. The earlier P06 mapping, proposed damage lines and rendered mesh play no role.
2. Independently triangulate the [shared landmarks](src/behind.json) from the available front views among J007, J008, J010, J012, J014 and J015. Solve each rear pose using the same 15 points. Start with SQPnP, then minimize reprojection error with a soft L1 loss at three working pixels. Bright points behind the openings were excluded from the camera fit.
3. All eight source files report 4608 × 2592, 4.1 mm and a 23 mm equivalent focal length. I carried the front calibration into the rear views as a testable assumption. At 1024 × 576 the principal point is (512, 288), the fitted focal length is 720.335 px and the radial coefficient is −0.02818. The [registration table](evidence/behind/registration.csv) uses working pixels for front errors and native pixels for rear errors.
4. Match RootSIFT descriptors inside the saved J058 mask to J075 with a nearest-neighbour ratio below 0.8. A four-pixel RANSAC filter retains 85 of 107 descriptor pairs after local contrast equalization. Collapse repeated coordinate pairs to 82 and refit a projective map. The [original contrast run](evidence/behind/rail0.csv) and [equalized run](evidence/behind/rail1.csv) differ by less than 0.2 px in each reported separation.
5. The [33 camera and texture trials](evidence/behind/sensitivity.csv) include one row per opening per trial. A fraction between zero and one places the plane between the camera and centre. The head checks, fitted matrices and camera residuals are in [results.json](evidence/behind/results.json).

## 2 · Can a loose object be traced back to a specific edge?

The [published photo gallery](https://www.prosecutionservice.nl/topics/m/mh17-plane-crash/prosecution-and-trial/court-session-26-june-2020) shows a [cover held against the assembly](evidence/behind/gal5.jpg), [the cover held aside](evidence/behind/gal6.jpg) and [an exposed channel](evidence/behind/gal7.jpg). A gloved hand and straight cut edges are already visible. A folded surface inside has green areas, an elongated orange mark and smaller orange spots. The [separate photograph of a loose object](https://strafdossiermh17.om.nl/uploads/2021/12/prop-uit-sponning-cockpitraam-slide-37.jpg) has a similar arrangement on a blue background. None of these images shows the object arriving, or an undisturbed connection to a particular opening in the July field photos.

**Check for a duplicate.** The [other published channel image](https://strafdossiermh17.om.nl/uploads/2021/12/prop-P-6937-10-pag.7-1920x1080.jpg) aligns with the cover-held-aside photograph over a wide area, including the hand. A single projective map fits 1,354 of 1,532 descriptor pairs within the RANSAC selection, with 1,238 distinct coordinate pairs and a median residual of 0.52 px across retained matches. I count these files as one view.

**Check the colour pattern.** In **Channel object**, I rotated the channel crop half a turn and marked [12 candidate pairs](evidence/behind/spots.csv) after seeing both images. Points 1, 3, 4, 6, 7 and 9 set the projective map. The six remaining points miss by 8.3 px at the median and up to 24.0 px in the loose crop. This is an exploratory check. The correspondences were selected by eye, the surface is folded and the choices were not blind.

I then hid neighbourhoods around **all twelve** channel marks and tested the remaining surface. The comparison below uses local red minus blue contrast and grayscale intensity separately. Larger masks remove more of the colour that suggested the match in the first place.

| Exclusion radius | Loose object, colour | Loose object, gray | Second channel view, colour | Second channel view, gray |
|---|---:|---:|---:|---:|
| 11 px | 0.267 | −0.010 | 0.521 | 0.359 |
| 16 px | 0.044 | −0.005 | 0.200 | 0.340 |
| 20 px | 0.021 | 0.002 | 0.178 | 0.363 |

At 11 px only three of 22,801 nearby shifts equalled or beat the unshifted loose-object colour score, including the unshifted position. At 20 px that count rose to 5,843. The striking first result depends on the neighbourhoods of the chosen marks. The second view of the object in the channel retains gray detail across these masks. Its lighting and viewing angle are more similar and its alignment uses local gray texture. It is an easier comparison. Failure to match texture under different conditions does not rule out identity.

The [complete score table](evidence/behind/surface.csv) includes affine fits and four, six, nine and twelve point selections. With only four pairs the largest check error exceeds 238 px. The six-point affine fit gives 0.064 for the 11 px colour test. No score here is a probability of identity.

For reproduction, the filter subtracts two Gaussian blurs at 0.65 and 4 px for both channel crops, and 1.15 and 7 px for the larger loose crop. It operates before masking, so strong spots can influence nearby pixels. I warp the comparison into the channel crop, mask the saved polygon and circles, then compute normalized cross-correlation at zero shift and within ±75 px on each axis. The shifts overlap. The second channel view uses an automatic local alignment with 12 distinct coordinate pairs. No colour, outline or match score establishes chemical composition, how the object got there, or whether it was part of the aircraft.

## What would change the conclusion?

Find a view along the gap at P11 that shows the edge of the outer sheet, the edge of the fastened strip and a distinctive landmark in the same frame. A continuous rim traced between the faces would establish a through-opening in that sheet. It would leave the cause open. A second aligned contact would still require a test of pairing and relative movement. For the channel object, the missing link is a wider image locating the cut section on the field assembly, followed by a recorded removal and material comparison against the surrounding structure. A close-up of a similar loose piece alone cannot supply those links.

## Reproduce the study

The [source inventory](evidence/behind/sources.csv) records original links, crop bounds and SHA-256 digests. The July front images have a [separate register](evidence/aircraft/images.csv). From the project root run `python scripts/behind.py` with NumPy, SciPy, Pillow and OpenCV. The default uses the saved band matches. Add `--archive /path/to/July23.zip` to check both native rear crops against the archive and `--verify-matches` to rerun feature extraction. The saved matches used OpenCV 5.1.0. Other versions may differ. Run `node scripts/behind.mjs` for the offline comparison or `node scripts/build.mjs` for the full workspace and log.

Run `node scripts/check-behind.mjs` after the full build to check file hashes, tab contents, computed separations and 105 simulated viewer states. This exercises the controls with a canvas stub. It does not inspect browser rendering.
