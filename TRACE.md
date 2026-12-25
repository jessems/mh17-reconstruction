# MH17 | Can we trace a path through the cockpit openings?

**[Check the stripe in 3D](aircraft.html#stripe)** An unmarked control line also lines up with P11. The visible stripe follows the local sheet closely and has no verified second contact on the rear strip. [Standalone viewer](stripe.html) · [Methods and limits](STRIPE.md)

[Aircraft reconstruction](aircraft.html#trace) · [Standalone viewer](trace.html) · [Four photographic overlays and picks](src/trace.json) · [Discrepancies PHOTO-85 to PHOTO-87](INCONSISTENCIES.md)

**One line is worth following.** A pale stripe beside the narrow opening P11 can be fitted in three dimensions. Its extension passes through a small volume that appears inside P11 from four different viewpoints. That volume can include empty space in front of the sheet. We have no verified second contact, continuous score into the rim or indication of which way anything travelled.

The scope is the cluster under one window sill. Its placement on the left side of the cockpit depends on the [identification of the roadside panel](COCKPIT.md). I used the original July field photographs, the camera solutions from that set and our own measurements. No published path, classification, drawn rod, proposed origin or undamaged aircraft model entered the calculation. The association of the stripe with any impact is an open question.

## What the viewer shows

Choose **Panel** to see all three openings. Select a photo number to see P11 and the pale stripe. Each detail is an original-resolution crop. Hide the measurements to inspect the pixels. Gold dashes extend beyond the selected bright region. In the 3D view choose **Edge on** to see why a point can project inside the opening and still lie above the nominal surface. The violet point is a geometric example, with no physical object identified there.

Choose **Three paths** and move the tilt slider. Green represents measured surface axes and gold represents illustrative straight lines at an imposed tilt. **Face on** shows that changing the tilt leaves the projected orientation unchanged. No arrow is assigned. The flat outlines use J007 for context. The 3D tips have the heights fitted from the photographs. The orientations chart reports a surface projection only.

## What makes P11 interesting

Four crops, [J007](evidence/trace/J007-long.png), [J012](evidence/trace/J012-long.png), [J015](evidence/trace/J015-long.png) and [J014](evidence/trace/J014-long.png), show an elongated pale mark beyond P11. Where two marks run alongside each other I followed the longer one. I chose the search areas after inspecting the images. The [source table](evidence/trace/sources.csv) includes the Flickr filenames, native crop bounds and hashes. Four other views are retained for inspection [J008](evidence/trace/J008-long.png), [J010](evidence/trace/J010-long.png), [J013](evidence/trace/J013-long.png) and [J060](evidence/trace/J060-long.png). I excluded them from the line fit because the short, foreshortened or faint traces made the choice of stripe less clear. J009 puts the region outside the frame.

The reference plane follows the [13 round centres](CAUSE.md). Positive depth is toward the front cameras. One spacing is the median of the three separations along r1 through r4. The surface is visibly distorted. The plane is a coordinate reference and supplies no surveyed position for the metal before damage.

1. In each crop I marked rough endpoints of the longer stripe and an interior range of columns away from the flared ends. In each column I located the brightest row within four pixels of the guide, averaging the column and the two beside it. This gives [235 observations](evidence/trace/ridge.csv). Adjacent samples share pixels.
2. I removed the fitted radial distortion. For a proposed spatial line, the camera centre and the line define a plane. Its intersection with the ideal image gives a straight projected line. I minimized the sum over views of the mean squared perpendicular distance to those image lines. Each photo has equal total weight. The two rough endpoint estimates set the stations used to parametrize the line. Its four transverse coordinates are free. No opening or target point constrained the stripe.
3. I repeated the fit omitting each camera while retaining its image for a prediction check. This is an internal test with shared calibration and manually chosen regions. It checks the projected direction and offset. It does not identify corresponding particles of material along the stripe.
4. For each traced P11 polygon I intersected the candidate 3D line with planes through the camera and each corrected polygon edge. I kept intersections on the finite edges, sorted them along the line and tested the intermediate intervals for inclusion in all views simultaneously. The first three polygons predate this test. I traced the fourth in J014 after seeing the prediction. Its edge is less distinct. The [intervals](evidence/trace/intervals.csv) retain the three-view result separately.

| View | Stripe columns | Fit RMS, native-scale corrected px | RMS when omitted | Bright columns between rim and fitted stripe | Longest interruption, columns |
|---|---:|---:|---:|---:|---:|
| J007 | 88 | 0.55 | 0.92 | 28 of 81 | 29 |
| J012 | 55 | 0.70 | 1.02 | 18 of 36 | 12 |
| J015 | 65 | 0.51 | 0.58 | 22 of 50 | 21 |
| J014 | 27 | 0.57 | 0.63 | 9 of 22 | 13 |

The fitted stripe runs at **34.53°** on the reference plane. The line between the two P11 tips is at **44.04°**. Their projected difference is **9.51°**. In the fitted 3D coordinates the acute angle is **14.86°**. Neither quantity measures an impact angle. The closest distance from the stripe line to the finite tip span is 0.086 spacing. That span joins two points on the rim and crosses a void. It is a geometric comparison, with no material assumed along it.

A segment **0.751 spacing** long projects inside all three earlier outlines. Including J014 leaves **0.689 spacing**. The ends of the four-view overlap sit **0.079 and 0.182 spacing toward the cameras** from the reference plane. A point near its middle lies at least 6.44 corrected pixels inside every traced polygon. This is a test of visibility in projection. There is no measurement of a second layer there.

In [90 variants](evidence/trace/sweep.csv) I changed the search radius to 3, 4 or 5 px, averaged 1, 3 or 5 columns, trimmed either zero or four columns at each end and used all four views or omitted one. All 90 lines retain some four-view overlap, between 0.585 and 0.720 spacing. The projected angle difference ranges from 9.41° to 9.94° with the original tip span fixed. The tests share the calibration, guide choices and hole readings. They do not cover uncertainty in the shape before damage, and the range is not a confidence interval.

## Is there an unbroken mark?

I sampled the fixed fitted line at one-column intervals, beginning where it leaves each traced rim toward the stripe. I compared the mean grey level at offsets −1, 0, +1 pixels with both flanks at 4 to 6 pixels on either side, perpendicular to the local projected line. A column is bright if the centre exceeds **both** flank means. I did not search for a new peak between the rim and the fitted portion.

Within the selected stripe 232 of 235 columns pass. Between that selection and the rim, only 77 of 189 pass. The selection procedure favours a bright core. The useful finding is the interruption in each individual image. See [column values](evidence/trace/contrast.csv) and [thresholds at 0, 5 and 10 levels](evidence/trace/bridge.csv). A bend, reflection, shadow or change of material can also interrupt brightness. We cannot infer a physical gap from this alone.

## Can the three openings point to a common origin?

[Interactive origin fit](aircraft-origin.html) · [Minimum rotations and possible distances](ORIGIN.md). The three span axes can meet if each turns by 0.655°. An allowance of 1.31° already permits arbitrarily distant points on both sides.

A single point admits infinitely many paths. Even if the long axis of each opening is assumed to record the tangent component of travel, a possible line through its centre C has direction u cos α + n sin α, where u follows the surface axis, n is the panel normal and α is unknown. Reversing the direction leaves the line unchanged. This assumption itself could fail for irregular objects, tearing or folded rims.

I tested a further hypothesis that the three paths were straight and shared an origin while the sheet had this geometry. On a shared local plane their projected lines should meet. The following check uses the three openings in [J007](evidence/cockpit/J007.png), [J012](evidence/cockpit/J012.png) and [J015](evidence/cockpit/J015.png) without the pale stripe. The endpoints are the [earlier independent readings](src/cockpit-damage.json). For the boundary comparison I used the area centroid and principal axis of each rectified outline.

| Method | P10 | Below P10 | P11 | Position of projected crossing along mean axis, spacings |
|---|---:|---:|---:|---:|
| 3D tips from three photos | 46.65° | 46.43° | 44.04° | −28.68 |
| Outline in J007 | 42.73° | 41.79° | 47.96° | +14.44 |
| Outline in J012 | 39.61° | 37.63° | 46.30° | +10.33 |
| Outline in J015 | 50.34° | 43.42° | 50.38° | +10.43 |

The [least-squares crossing](evidence/trace/axes.csv) minimizes squared perpendicular distances to the three infinite lines. Coordinates are measured from the group centroid along the mean axis, with positive toward increasing local x and y. For the three-view span fit, extending just two at a time gives **+197.43, −20.39 and −40.52** spacings. The omitted line misses by 9.93, 0.84 and 0.92 spacings respectively. All [pair results](evidence/trace/pairs.csv) are retained. Near-parallel lines cross very far away and small rotations can move the crossing to the other side. The midpoint of the extreme bearings is 45.34°. Turning each span at most 1.31° would allow parallel axes.

The nominal crossing moves to the opposite side when measuring the full rims. Its distance and even its side are unstable. No source location follows. The analysis cannot establish that three objects, one object or any particular cause produced these openings.

## What would make a real trajectory measurable?

A second independently identifiable contact in a different layer, located relative to the first at the time of damage, would constrain a line. A third observation could test straight travel or deflection. Direction requires separate evidence of order. The [rear photographs](BEHIND.md) have yet to establish such a pairing. A strong test would be to predict the stripe's intersection with a separately reconstructed piece before examining its damage, then check for a corresponding contact and competing alignments.

## Reproduce

Run from the project root in the project Python environment. Supplying the archive regenerates the eight native crops, verifies the hashes of the originals and checks the three larger panel crops against them. Without that flag the script uses the saved crops.

```sh
python scripts/trace.py --archive /path/to/2014-07-23-site-aff182ac595a.zip
node scripts/build.mjs
node scripts/inline.mjs
node scripts/check-trace.mjs
```

[Analysis](scripts/trace.py) · [Camera and line coordinates](evidence/trace/model.json) · [Image measurements](evidence/trace/image.csv) · [Viewer](src/trace.html)
