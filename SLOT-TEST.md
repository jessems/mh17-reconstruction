# Are the two P11 edges in J008 where the other photographs predict?

![Native July crop, Jeroen Akkermans](evidence/p11/J008.png)

The photograph resolves a dark band with two brightness transitions. Their strongest gradients give a width closer to the four-view edge fit. A brighter threshold moves the boundaries far enough to reverse that result. We cannot identify the physical lip or infer its motion from these pixels alone.

## Where do the edges land?

I projected the seven [P11 sections](LIP-SLOT.md) into [J008](evidence/p11/sources.csv). The first model keeps the heights estimated from J007, J012, J015 and J014. The comparison model keeps both in-plane coordinates fixed, setting heights to the local plane through 89 texture patches outside the slot. This plane spans a gap in the samples. J008 was outside the four-view edge fit. The camera pose, sampling direction and search windows still depend on the reconstruction.

The two centre projections agree with the [skin registration](SKIN-MAP.md) before its translation. I measured once across the translated edge points at (−6.5, −2) and kept those readings fixed throughout. The table shows median absolute perpendicular error in native pixels at Gaussian smoothing σ = 1.3 px.

| Image shift (px) | Four-view points | Plane points | Four-view intersections | Plane intersections |
|---|---:|---:|---:|---:|
| 0, 0 | 4.04 | 1.91 | 4.31 | 1.88 |
| −6.5, −2 | 1.75 | 3.41 | 1.87 | 3.70 |
| −6.5, −0.5 | 1.31 | 3.78 | 2.12 | 3.75 |
| −8, 0 | 2.15 | 4.69 | 2.31 | 4.63 |

Point errors use all 14 observations, ignoring motion parallel to the slot. Intersections linearly interpolate the projected edges at the measured transects, keeping the ten readings covered by both models at every translation. Neither comparison extrapolates a curve. [Results across smoothing settings](evidence/slot-test/variants.csv).

At (−6.5, −2) the four-view point error improves at 11 of 14 readings. The central upper error drops from 4.22 to 0.88 px while the lower error rises from 0.85 to 2.50 px. Upper readings at +0.1 and +0.2 miss by 7.75 and 4.25 px. Registration matters enough to change which model is closer. [Individual readings](evidence/slot-test/edges.csv).

## What does the width add?

Even if a common translation moves both edges across the image, it leaves their separation perpendicular to the slot unchanged. Motion along the slot can still change which part is sampled. The seven projected sections are oblique in J008, so matching upper and lower section indices would measure a diagonal. Only a short stretch admits crossings of both curves in both models under all shifts.

I used six transects at two-pixel intervals across this common 10 px stretch. At (−6.5, −2) the four-view median predicted width is 19.31 px and the plane prediction is 23.07 px.

| Reading, σ = 1.3 px | Median width | Median absolute four-view error | Median absolute plane error |
|---|---:|---:|---:|
| Strongest gradient | 19.88 | 1.04 | 3.20 |
| Grey level 75 | 8.09 | 11.52 | 14.96 |
| Grey level 100 | 15.48 | 3.55 | 7.51 |
| Grey level 125 | 19.61 | 0.43 | 3.39 |
| Grey level 150 | 23.72 | 4.36 | 0.70 |

The gradient median stays between 19.81 and 19.88 px for σ = 0.8, 1.3 and 2.0 px. At σ = 1.3 across all translations its median absolute errors are 1.04–1.70 px and 3.04–3.20 px respectively. Changing the definition of the edge has more effect than these registration changes. [Widths](evidence/slot-test/widths.csv) · [Summary](evidence/slot-test/width-summary.csv).

## Can one common rotation explain the difference?

I measured the median slope between all distinct pairs of samples along each side, converted to degrees clockwise from the slot axis. The two long spans cover different parts of the image. A shared rotation would move both angles the same way.

| Longest shared span, σ = 1.3 px | Upper (39 px) | Lower (38 px) |
|---|---:|---:|
| Strongest gradient | +3.73° | −7.81° |
| Grey level 125 | +2.98° | −4.41° |
| Grey level 150 | −0.44° | +1.53° |
| Four-view prediction at (−6.5, −2) | +1.26° | +1.44° |
| Plane prediction at (−6.5, −2) | −3.98° | −2.42° |

Both models miss the gradient angles in opposite directions on the two sides. Over just the shared 10 px stretch the upper gradient runs at −26.57°, compared with −6.00° and −4.26° for the two models. The gradient may jump between details. This discrepancy limits the interpretation of the close width match. Adjacent samples overlap and cannot be counted as independent confirmations. [Angles by span](evidence/slot-test/directions.csv) · [Samples](evidence/slot-test/direction-samples.csv).

## What if each side sets its own brightness threshold?

For each side separately I took the midpoint of two median grey values, one 0–2 px from the centre line and the other 15–19 px out. I then located the first outward crossing of that midpoint. This rule uses neither model width as a target. It still assumes the inner and outer samples represent the dark band and its surroundings. Paint, shadows, a bright rim or detail behind the opening could violate that assumption.

| Inner and outer windows (px), σ = 1.3 px | Median width | Upper angle | Lower angle |
|---|---:|---:|---:|
| 0–2 and 15–19 | 16.77 | +6.21° | −4.25° |
| 2–5 and 15–19 | 17.75 | +4.97° | −5.10° |
| 0–2 and 13–16 | 17.54 | +4.50° | −4.15° |

Across these windows and all three smoothing settings the median width is 16.67–17.82 px. Both predictions are wider. With the first window pair and σ = 1.3, the median absolute width errors are 2.54 px for the four-view fit and 6.35 px for the plane at (−6.5, −2). Over the short 10 px span the upper angle becomes +1.19° instead of the gradient’s −26.57°. The near match of gradient widths therefore cannot settle which brightness transition corresponds to the metal edge. These measurements give no reliable additional trajectory.

## Reproduction

Run [scripts/slot-test.py](scripts/slot-test.py) from the project root with NumPy, OpenCV and SciPy. It checks the J008 crop hash and projects the two models with the [TRACE camera](evidence/trace/model.json). All coordinates use the native P11 crop, origin at top left. The tangent is the normalized mean of the two end-to-end projected edge vectors, 46.59° clockwise from image right. The positive normal points down and left. [Projections and readings](evidence/slot-test/model.json).

The script bilinearly samples grey levels every 0.125 px then smooths each profile. It looks for the strongest darkening on the upper side and brightening on the lower side within 14 px of each registered point. Width and orientation use separate profiles centred on a line through (97, 76) parallel to the tangent. The width transects run from −2 to +8 px along this line. Orientation uses one-pixel intervals. Search up to 18 px on each side for the strongest signed gradient, or take the first outward crossing of the stated grey value within 20 px. Missing crossings are recorded as NaN. The sampling interval does not imply subpixel measurement accuracy.
