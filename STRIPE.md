# MH17 | Does the pale stripe identify a path through P11?

[Interactive aircraft reconstruction](aircraft.html#stripe) · [Standalone comparison](stripe.html) · [Original stripe study](TRACE.md) · [Discrepancies PHOTO-88 to PHOTO-91](INCONSISTENCIES.md)

**The evidence supports a line on or very close to the bent panel. I would no longer use its apparent alignment with P11 as positive evidence for a projectile path.** The extension really does project inside the same opening in four photographs. But a line where there is no comparable visible stripe passes that test too. The measured rear strip provides no verified second strike.

This finding concerns a detached panel photographed beside the road on 23 July 2014, conditional on the [identification of the piece](COCKPIT.md). The calculations use the original Jeroen Akkermans photographs and camera fits derived from photographs. They introduce no published damage classifications, trajectories, source locations or assumptions about responsibility. The panel could have deformed before or after the marks appeared. These tests cannot exclude a grazing contact or establish the cause of the crash.

## Three checks on the interpretation

| Test | Result | What it changes |
|---|---|---|
| [A real second stripe and an unmarked control](TRACE-COMPANION.md) | Two brightness peaks separated by a darker valley recur at all 60 sampled positions across four views. A mirror line the same distance away on the opposite side has no comparable bright mark. It still overlaps all four P11 outlines. | The overlap is a weak discriminator. |
| [Local material with the main stripe masked](TRACE-SURFACE.md) | The angle of the main stripe changes from 8.57° against a broad reference plane to 0.99° against 70 neighbouring texture patches. Including a fourth view gives 1.20°. | Most of the apparent tilt can be explained by the local shape of the sheet. A mark on that sheet and a grazing contact both remain possible. |
| [A separate strip behind the opening](TRACE-CONTACT.md) | In the main fit an infinite line through the stripe misses the convex hull of 82 paired rear details by 2.29 row spacings. Only one of 32 camera placements gives an intersection. | The apparent crossing in one photo does not establish a second contact. The test covers the measured patch alone. |

The studies use different tests on shared photographs. Repeating a fit many ways measures sensitivity. It does not create independent observations.

## Try the control

In the viewer choose **Magnify stripes** and toggle **Overlay** to inspect the two pale marks in the four original crops. Pick **Mirror**. The gold line moves away from the second stripe by an equal distance on the opposite side of the longer one. The violet segment shows where it projects inside P11 in all four photographs.

The two stripes are separated by about 0.1094 of a row spacing under a parallel fit. To define the mirror, take the shortest offset vector from the long fitted line to the parallel short one and reverse it. The mirror uses the same direction in space as the long stripe. It was constructed to test specificity and is not a third observed mark.

| Line tested | Length of segment projecting inside all four outlines, in spacings |
|---|---:|
| Long stripe | 0.689 |
| Mirrored control | 0.590 |
| Short stripe with direction constrained parallel | 0.279 |
| Short stripe with direction free | 0.010 |

One spacing is the median of the three separations between four adjacent round centres on the panel. The lengths measure a common projection into an apparent void. They are neither penetration depths nor distances travelled through the panel. The parallel fit is a deliberate test. With a freely fitted direction, 12 of the 18 four-view versions of the short line have zero overlap. See the [short-line measurements](evidence/trace-companion/fits.csv).

## How wide is the apparent alignment?

I repeated the offset experiment independently by turning it into a two-dimensional section problem. Let A be the first fitted station on the long stripe, u its unit direction and v the unit offset toward the parallel short stripe. The point at distance t along a line translated by s is A + t u + s v. This describes the plane swept by all parallel trial lines.

1. In each front camera, correct the lens distortion at the traced P11 vertices. Intersect those viewing rays with the swept plane. All intersections are in front of the cameras. Use the actual outline order to retain concavities.
2. Represent the resulting polygons in (t, s) coordinates. At any fixed s, intersect the four sets of interior intervals in t. Their combined length gives the viewer's graph. This does not require the panel itself to lie in the swept plane.
3. Changes in the active polygon edges can occur at vertices and edge intersections. Split the sweep there. The interval endpoints vary linearly between the resulting breakpoints. The [piecewise calculation](evidence/trace-window/slices.csv) reproduces the [independent offset sweep](evidence/trace-companion/translation.csv) at all 601 sampled positions within 0.00001 spacing.

Shared intervals persist across a continuous range of about **−0.2302 to +0.1882 spacing** toward the second stripe. At the exact limiting offsets the overlap shrinks to a point. The width, 0.4184 spacing, is about 3.8 times the separation of the stripes. Different directions of translation give different ranges. The [other two sections](evidence/trace-window/slide.csv) shift within the broad reference plane or orthogonally to both that sideways shift and the line.

## Can the opening alone select a direction?

I also tested a weaker condition. Allow an arbitrary point anywhere in the stripe's fitted region in every image and a second point projecting somewhere inside the opening. There is no requirement to match the whole stripe in this calculation. I took a convex enclosure of the corrected image samples for each region, intersected their viewing cones, and bounded the projected direction between the two resulting volumes. All differences have positive local x when taken from hole to stripe. The extreme y/x slopes therefore occur among differences of vertex pairs. The width parameter expands every image pick by a square before taking the convex enclosure of its four corrected corners.

| Per-coordinate expansion | Four-view bearing range in the broad panel plane |
|---|---:|
| 0 px | 21.40° to 41.51° |
| 1 px | 19.93° to 42.47° |
| 2.5 px | 17.50° to 43.93° |
| 3 px | 16.62° to 44.41° |

These are [outer bounds](evidence/trace-window/bearing.csv) for the stated construction. They include points that may be in empty space. The 34.53° long-stripe bearing lies inside all four ranges. The nominal 44.04° P11 tip bearing falls just outside at 2.5 px and inside at 3 px. Omitting the fourth outline already moves the upper bound to 44.04° at 2.5 px. The small difference cannot decide which way anything moved. This test holds the camera geometry and nominal P11 bearing fixed.

## What the rear view adds

In J075 the projected point on the extension nearest the fifth selected round centre is 4.53 native pixels away. Reusing that exact 3D point in J058 gives a 76.76 px miss. The [full parallax table](evidence/trace-contact/parallax.csv) also includes the opposite choice of first camera. A separate texture pair with a first-view miss below 0.03 px misses by about 78 px in the second view. That example was deliberately selected for close agreement in one image.

In **Test the rear strip in 3D**, the violet segment joins the closest points on the extended line and the convex hull around the measured stereo points. A hull includes the space between points. Missing it excludes a meeting with the modeled region. Hitting it would still require evidence of physical damage. The one crossing, **Nine 110%**, occurs within the fitted length of the original stripe and uses the same camera placement that [reverses the depth order elsewhere](REARLINE.md). There is no separate observed contact at that crossing. No result here rules out contact with unmeasured material.

The strongest next evidence would be a distinct contact on a second surface that can be located independently of these stripes. It should select a line over the nearby controls, reproject to the same point in multiple views and have a defensible spatial relationship to the first panel at the time of damage.

## Reproduction

Use the project Python environment with the original field crops available. The larger surrounding images and the local feature readings are preserved in [the surface study](TRACE-SURFACE.md). Refit the original line first if needed using the [original reproduction steps](TRACE.md).

```sh
python scripts/trace-companion.py
python scripts/trace-surface.py
python scripts/trace-contact.py
python scripts/trace-window.py
node scripts/build.mjs
node scripts/inline.mjs
node scripts/check-stripe.mjs
node scripts/check-trace.mjs
```

[Section calculation](scripts/trace-window.py) · [3D coordinates and fitted placements](evidence/trace-window/model.json) · [Viewer source](src/stripe.html) · [Verification](scripts/check-stripe.mjs)
