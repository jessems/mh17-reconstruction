# P11 | Can a fourth July view identify the green detail?

[Original P11 study](P11.md) · [Source register](evidence/p11/sources.csv) · [Calculation](scripts/rear-slot.py) · [Sample projections](evidence/rear-slot/pixels.json)

[The long-lens view](LATER.md) supplies a second green selection at P11. [Try both pairings](SHARED-POINT.md) using the same 271 J015 pixels as this study.

**The fourth view does not establish a second damaged surface.** The narrow slot is dark in J014. No pixel inside its traced boundary passes the same green test that selects a patch in J015. Even a genuine background feature visible through the slot in J015 could be hidden in J014. The visibility calculation below tests how much of the patch the second view could see.

| J015, Donetsk 112 | J014, Donetsk 122 |
|---|---|
| ![Green detail in P11](evidence/p11/J015.png) | ![P11 from another July angle](evidence/p11/J014.png) |

Both photographs are by Jeroen Akkermans. The J015 detail above is a smaller window within the [native measurement crop](evidence/cockpit/J015.png). The J014 measurement crop is shown in full. These cameras look at P11 from directions about [17.35° apart](evidence/p11/screen.csv). Their earlier use in [the stripe study](TRACE.md) concerned the surface beside the slot.

## Test the alignment first

The [July model](evidence/trace/model.json) uses J007, J012 and J015 for the two slot tips. Projected into J014, the two points miss the nearest vertices of [the earlier J014 trace](src/trace.json) by [1.46 and 1.52 native pixels](evidence/rear-slot/rim.csv). The tip coordinates in J014 were excluded from that triangulation. This checks local agreement, subject to existing camera and trace errors. The camera fits and photos are shared across studies.

The [two pale spots](src/p11-readings.json) from J007 and J012, paired in vertical order, predict positions (85.47, 79.79) and (85.40, 83.65) in J014. They lie [1.50 and 2.68 px outside the trace](evidence/rear-slot/spots.csv), on the brighter side of the edge. Small shifts of a few pixels matter here. Neither prediction can tie a pale spot to a separate surface inside the slot.

## Could J014 see the green patch?

I used the [earlier J015 outline](src/cockpit-damage.json), eroded by a two-pixel square margin. A pixel counts as green when its green channel exceeds both red and blue by at least eight digital levels out of 255. This selects 271 of 1,284 interior pixels in J015. J014 has **zero of 295** and still zero of 534 with its margin removed. [Colour thresholds](evidence/rear-slot/colour.csv)

For each selected J015 pixel centre I used its distortion-corrected sightline and intersected it with a trial plane parallel to the plane fitted through 13 nearby round centres. One unit is the median of the three adjacent spacings along r1–r4. At each trial depth, I projected the resulting point through the J014 camera, restoring radial distortion. The table counts projections inside the original polygon and, separately, those inside or within 2.5 pixels of the edge. The second column of counts changes only the J014 test. It leaves the J015 pixel fixed.

| Trial distance behind reference plane | Inside J014 | Inside or within 2.5 px |
|---|---:|---:|
| 0.0 | 235 | 271 |
| 0.1 | 146 | 265 |
| 0.2 | 78 | 196 |
| 0.3 | 34 | 114 |
| 0.4 | 5 | 54 |
| 0.5 | 0 | 8 |
| 0.6 | 0 | 0 |

[All sampled depths](evidence/rear-slot/depth.csv). The counts refer to adjacent source pixels. Several may project onto the same destination pixel. This is a potential visibility check, with no model of material between the cameras and trial points.

A separate, more permissive calculation expands **both** image readings by a square allowance and uses convex hulls around the corrected rays. These hulls fill concavities and include gaps between selected pixels. With ±2.5 pixels per coordinate, the furthest possible shared point is 0.745 spacing behind the plane for the J015 green region and 0.987 for the full slot. Omitting one reference centre at a time gives 0.736–0.779 for the green region. [Bounds and plane sensitivity](evidence/rear-slot/bounds.csv). The 2.5-pixel setting follows [the earlier study](P11.md). It is an illustrative tolerance. The bounds describe possible shared visibility only. The green detail could be deeper and visible through the opening in J015 alone.

## Does the colour difference survive a local correction?

I used the surrounding pixels at distances of 3–8, 5–12 and 10–20 native pixels outside each outline as three trial colour references. For each ring I scaled red and blue so their ring medians equalled the green median, leaving green fixed. The same two-pixel interior margin and eight-level threshold then select [275–276 pixels in J015 and zero in J014](evidence/rear-slot/gains.csv). The adjacent skin may itself have colour or mixed illumination. This simple correction cannot reproduce a change in shadow, reflection, occlusion or background. A colour difference supplies no material identification or direction of travel.

Run `python3 scripts/rear-slot.py` at the project root with NumPy, SciPy, OpenCV and Pillow. The script checks both measured image digests, imports the local P11 calibration helpers and verifies that all trial points project back into J015 within 0.0001 pixel. Numerical precision checks the calculation only.
