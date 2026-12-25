# MH17 | Can we follow a path through two layers?

[Follow-up with the working photographs](PATHS.md) · [Inspect the new comparisons](photo-archive.html#paths)

[Inspect the marks](photo-archive.html#layers) · [All combinations](layer-tests.csv) · [Manual readings](src/layer-readings.json) · [Discrepancy log](INCONSISTENCIES.md)

I later checked [four external images](OUTSIDE.md). Their feature matches are separate from the outline tests below.

**I could not identify two distinct points that one object demonstrably struck.** On the window frame, the same notch and brown patch can line up with either of two upper marks. One of those upper marks can also line up with two marks much farther away. The photographs admit multiple alignments and give no defensible direction of travel or source distance.

## Evidence and limits

I used the photographs in the following sources. The feature names and outlines are my own readings. The reports' arrows, paired-hole labels, reconstructed lines, angles, material identifications and proposed source locations played no part in selecting a numerical direction. No direction or aircraft model enters the calculations. Seeing the source publications prevents a claim of blind selection.

| ID | Image used | Source and handling |
|---|---|---|
| F | [Frame, 1836 × 1192](evidence/layers/nlr-020-70.jpg) | [NLR Fig. 15, PDF p. 20](https://onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=20), embedded JPEG |
| G | [Frame detail, 1080 × 360](evidence/layers/frame-g.png) | [TNO Fig. 3.5, PDF p. 8](https://onderzoeksraad.nl/wp-content/uploads/2023/11/edde09c73ca4appendix_y_tno_report_en.pdf#page=8). I joined the [upper](evidence/layers/tno-008-38.jpg) and [lower](evidence/layers/tno-008-39.jpg) JPEG strips, then kept columns 1560–2639 and rows 76–435 without scaling. The arrow outside the crop was excluded. I used no scale from the tape. |
| D | [Torn area, 557 × 520](evidence/layers/dsb-122-602.jpg) | [DSB Fig. 47, PDF p. 122](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=122) |
| E | [Exposed surface, 860 × 962](evidence/layers/nlr-017-50.jpg) | [NLR Fig. 9, PDF p. 17](https://onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=17) |
| A and B | [Panel A](evidence/010.jpg) and [panel B](evidence/dsb33.jpg) | [NLR Fig. 12, PDF p. 19](https://onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=19) and [DSB Fig. 33, PDF p. 79](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=79). The [original alignment](PHOTOGRAPHS.md) supplies the A and B readings. |
| C | [Field photograph, 2000 × 1345](evidence/layers/field.jpg) | [Bülent Kılıç / AFP via TIME](https://gcp-na-images.contentstack.com/v3/assets/bltea6093859af6183b/bltc423c74d90d6d144/69869d34cd804d5789ccc1b7/malaysia-airlines-ukraine-crash8.jpg). The embedded caption dates the picture to 23 July 2014. |

Coordinates are pixels from the upper left, with x increasing rightward and y downward. The numbers below describe the stored images. Decimal places help reproduce the arithmetic. They do not measure the precision with which a torn edge can be read.

## The window frame

I located the same fastener rows, breaks and ledge in F and G. Sixteen [control pairs](layer-points.csv) fit an eight-parameter projective image mapping by least squares. They give a root mean square error of 0.96 px in G. With each control omitted in turn the median error is 0.88 px. One early fastener choice was wrong. With K06 omitted, the corrected and original choices miss by 1.20 and 69.45 px. Both are retained in the readings.

Seven features were kept out of that fit. Their outline centres have a median error of 1.69 px and a maximum of 3.06 px in G. An affine mapping gives a median of 4.23 px. This supports identifying the same portion of the frame. A projective mapping approximates a flat surface. It gives no measured layer spacing, precise camera pose or restoration of deformed material. **The line tests use the two original sets of outlines separately, without this mapping.**

I grouped seven visible regions by their positions in the images.

- The upper group contains a central opening C1, an irregular tear R1 and a round mark R2.
- The ledge group contains a dark mark C2 and a notch R3.
- The lower group contains brown patches C3 and R4. Their cause is unknown. Another brown area lies across the dark strip below C3 in F. G does not clearly show that lower edge, so I did not count it as a second matched feature.

These labels specify neither material depth nor time order. The groups were selected by inspection. The twelve combinations exhaust this selection only. Many other marks are visible.

### What a straight path would require

In an ideal pinhole camera, a straight line and the camera centre define a plane. Its intersection with the image plane is a line. A line through the camera centre projects to a point. Consequently, if the original contacts were collinear, the pieces have retained their relative positions, the projection is undistorted and the chosen regions contain the actual contacts, a line must touch all three regions in each image. Material motion, loss, lens distortion, an incorrect pairing or deflection can invalidate those conditions. No original geometry was assumed to have survived.

For each hand-traced outline I used its convex hull. This allows a line to graze an edge and includes concavities. I also tested the area centroid alone, a 75% copy scaled about that centroid, and the enclosing rectangle. For a proposed line `n · p = b`, each region projects onto an interval from its smallest to largest vertex projection. A common value of `b` must lie in all three intervals.

I normalised the components of `n` so their absolute values sum to one. Expanding a region by up to `r` pixels horizontally and vertically extends its interval by `r` at each end. For each orientation the minimum required expansion is therefore

```
r = max(0, largest lower endpoint − smallest upper endpoint) / 2
```

I minimised this over all orientations. With `n = (q, ±(1−q))` and `0 ≤ q ≤ 1`, the endpoint gap is piecewise linear. It suffices to check the endpoints and all values at which two projected vertices exchange order. The optional dashed lines show one minimising line per photograph. A zero means a line can touch all three regions. The two best lines need not describe the same physical contacts.

| Selection | Minimum expansion in F | Minimum expansion in G | Observation |
|---|---:|---:|---|
| C1, C2, C3 | 1.47 px | 0.34 px | Sensitive to small changes in the edges |
| R1, R3, R4 | 0 | 0 | The irregular tear fits |
| R2, R3, R4 | 0 | 0 | The adjacent round mark fits too |
| R1, C2, C3 | 0 | 0 | The same tear also fits the centre marks |
| R2, C2, C3 | 0.45 px | 0 | The two views differ at zero expansion |
| R1, R3, C3 | 0.97 px | 1.26 px | A small expansion admits another match |

The [complete table](layer-tests.csv) contains all 24 individual fits. Only **three of twelve** combinations pass in both images with the traced outlines. With centres alone none passes. With 75% outlines only R2, R3, R4 passes. Expanding the full outlines by two pixels admits six. Using rectangles also admits six. I chose 75% and two pixels to illustrate sensitivity. Neither is a calibrated error bound. These combinations share features and cannot be interpreted as independent trials or probabilities.

R2 is 3.20 px in F and 3.16 px in G from the midpoint of two nearby fasteners, using the separately picked row coordinates. An ordinary fastener position is plausible. Perspective can move a midpoint, and a regular position alone cannot identify the mark.

## Can another photograph supply a second contact?

**D and E.** In D a dark opening near (318, 256) and a notch near (261, 247) lie within a larger torn area. Its outline does not identify a first contact point. In E a broken edge exposes a surface bearing a curved mark. I cannot distinguish a second through-hole there. D and E show separate details and were never paired.

**Field view C.** I fitted A to C and B to C independently using the original 13 panel controls. The median errors of the 14 [withheld locations](layer-field.csv) are 6.94 and 7.04 px in C. The largest disagreement is P14. My initial reading at (449, 900) misses by 30.97 and 29.85 px. The adjacent tear at (421, 913) misses by 2.70 and 1.06 px. I found that alternative after seeing the prediction, so the reported errors retain the original choice.

For P07, a 25 × 25 window contains 204, 1 and 118 pixels below grey level 55 in A, B and C. For P11 it contains 153, 0 and 132. Viewpoint, lighting, background and the area covered by each window vary. A dark region visible through an opening cannot be identified as a second strike by contrast alone.

**Engine inlet.** I compared the [DSB rear image](evidence/layers/dsb-060-280.jpg) from [Fig. 17, PDF p. 60](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=60) with the [other rear image](evidence/031.jpg) in [NLR Fig. 29, PDF p. 30](https://onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=30). For this [separate provenance check](scripts/inlet-views.py) I excluded red pixels with a margin, then fitted a scale and translation on the top and bottom strips. Scale 1.630 and translation (73.80, −0.38) px give [grey-level correlation 0.978](inlet-comparison.json) on the withheld middle region, 0.975 at the tear and 0.975 in the background. I counted one effective viewpoint. The [front image](evidence/029.jpg) and rear close-up lack a surveyed common coordinate frame. A printed circle cannot verify a pairing.

## What would support a trajectory?

A separately identified pair of contacts in measured, restored geometry would define a local axis. Travel sense would still need evidence such as displaced material on known faces. A change in direction at the first contact could make the axis differ from the incoming path. A source location would require independent, nonparallel incoming paths in a shared coordinate system and a test of whether they are consistent with a common origin. The present evidence leaves those steps unresolved. The 3D locator shows no inferred physical path.

[Reproduction commands](README.md#reproduce-the-measurements) · [Measurement code](scripts/layers.py) · [Isolated rebuild and independent angular check](scripts/check-layers.py) · [Numerical output](src/layers.json)
