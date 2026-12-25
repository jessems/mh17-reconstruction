# MH17 | Can we recognise the marks on the front plate in ABC04?

[ABC04 original](evidence/aircraft/ABC04.jpg) · [H12](evidence/aircraft/H12.jpg) · [H16 working copy](evidence/aircraft/H16.jpg) · [Manual readings](evidence/abc04/damage-picks.csv) · [Separate 3D test](evidence/nos-front/bulkhead.json)

**The two larger dark marks are plausible repeat sightings. Their separation is better predicted than their individual positions by the 3D fit.** The smallest mark occupies only four pixels in ABC04 at the main brightness threshold. I would use these landmarks to test camera alignment. Darkness alone does not establish a through-hole, a flight direction or a connection to the openings on the side of the cockpit.

## What can be picked out

In [ABC04](evidence/aircraft/ABC04.jpg), find the exposed yellow plate at the nose, then look just to the right of its vertical black bar. The two larger dark regions straddle a small pale green fitting vertically. Below them is a much smaller speck above the red disc. All coordinates are in the original 1417 × 945 image, with x increasing right and y down from the upper left. Left and right in this description refer to the picture.

| Target | ABC04 centre, px | Width × height at grey <120 | Dark pixels | Miss from X16, px | Miss from H12, px |
|---|---:|---:|---:|---:|---:|
| Upper | (1157.5, 303.5) | 6 × 7 | 30 | 5.79 | 5.82 |
| Middle | (1163.5, 358) | 8 × 9 | 48 | 1.66 | 1.05 |
| Small | (1161.5, 387.5) | 2 × 2 | 4 | 1.16 | 0.64 |

The last two columns use an image-to-image projective map. Each map was fitted to [13 other landmarks](evidence/abc04/damage-picks.csv) on or around the plate. X16 is the 5184 × 3456 source of H16. The three targets were excluded throughout. All images were available during selection. The maps use no camera solution, drawn paths, damage labels or assumed original shape.

The [brightness check](evidence/abc04/damage-components.csv) counts the connected dark pixels containing the nearest pixel to the pick, choosing the darker pixel on ties and allowing diagonal neighbours. Across grey thresholds 80, 100, 120 and 140 on a 0–255 scale, the upper and middle counts range from 26 to 32 and 37 to 56. The small count ranges from zero to four. These are image features. Their apparent areas include the effects of light, perspective and compression.

## Where the models disagree

Both projective maps place the upper mark around x = 1163, almost six pixels to the right of its observed centre. A nearby tab on the rim also misses to the right by 6.28–6.74 pixels when withheld. [Withholding each of the 13 controls](evidence/abc04/damage-controls.csv) gives median and maximum errors of 2.51 and 7.61 pixels from X16, and 2.33 and 6.28 from H12. The control errors are large enough to caution against interpreting the upper mismatch as movement of the sheet. Parts of the hardware may protrude. A single projective map assumes an effectively flat patch and can also be affected by lens distortion and errors identifying small fittings.

I tested both projective and affine maps from each front view with all controls, each control left out individually, the six rim controls removed together, and four pieces of hardware removed together. Across [64 variations](evidence/abc04/damage-tests.csv) the upper prediction stays at least 2.18 pixels from the nearest pixel centre in its selected dark region. The middle prediction is always within 0.67 pixels of a selected dark pixel. These variants share manual choices. The table also includes a separate X16-to-H12 check.

The [3D test](evidence/nos-front/bulkhead.json) triangulated the marks from H12, H16 and D609 with ABC04 withheld from the target fits. It puts the upper and middle marks 4.58 and 5.16 pixels away, both to the **left** of the observations. The upper mark therefore misses on opposite sides in the two methods. Subtracting the predicted upper position from the predicted middle position removes any common translation. This checks the spacing and orientation of the pair without moving either camera.

| Prediction into ABC04 | Measured upper-to-middle vector, px | Predicted vector, px | Difference in vectors, px |
|---|---:|---:|---:|
| Projective map from X16 | (6, 54.5) | (1.32, 55.04) | 4.71 |
| Projective map from H12 | (6, 54.5) | (1.16, 54.51) | 4.84 |
| 3D with ABC04 target observations omitted | (6, 54) | (5.45, 54.22) | 0.59 |

The two studies used slightly different manual readings. Each row compares its own picks. The 3D fit uses one additional view. Both checks reuse photographs, and the 3D camera was fitted elsewhere on the reconstruction. This is an internal comparison. The [other pairs](evidence/abc04/damage-vectors.csv) involving the small speck give 3D vector differences of 1.73 and 2.15 pixels, comparable to its entire width in ABC04.

## Consequences for the trajectory study

ABC04 shows the opposite side of the cockpit from the [roadside panel](COCKPIT.md). I could not identify P10, P11 or the opening below P10 in this view. These front-plate marks supply no verified second contact for any [existing line](ORIGIN.md). The photographs alone do not establish whether any of the three features are penetrations, or when they formed.

Run `python3 scripts/abc04-damage.py` from the project root with NumPy and OpenCV. The [script](scripts/abc04-damage.py) reads the saved picks, checks the ABC04 and H12 image hashes and verifies the recorded H16 source hash against the inventory. It uses the separately saved bulkhead predictions only in the final vector comparison.
