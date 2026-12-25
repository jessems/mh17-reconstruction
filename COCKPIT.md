# MH17 | What the cockpit photographs establish independently

**[Does the P10 edge join the sheet?](aircraft.html#continuity)** · [Compare the shapes](continuity.html) · [Photographs and five rounds of tests](CONTINUITY.md). A dark spot repeats in four photos. The edge descends toward the sheet, but the visible detail stops short of establishing a join.

**[Inspect the P10 edge in five photographs](aircraft.html#arc)** · [Standalone 3D comparison](arc-check.html) · [Five rounds of checks](FIVE.md). Four photos support a common boundary along part of the J007 trace. Individual photos also contain competing edges. The lower opening and P11 remain ambiguous.

**[Compare the edges with the surrounding sheet](aircraft.html#skinmap)** · [Rotate the surface and inspect five photos](skin-map.html) · [Measurements and limits](SKIN-MAP.md). The upper arc of P10 stands out after accounting for local curvature. Aligning J008 by exterior texture reduces two edge discrepancies. Neither measurement establishes a trajectory.

**[Check for a second contact](aircraft.html#rearpath)** · [Interactive photos and 3D lines](rear-path.html) · [Evidence and calculations](REAR-PATH.md). A line joining two dark marks passes through P10 in the main model. Three fastener centres also pass the same test. No opening has a verified second contact.

**[Compare the timber-jig photographs](aircraft.html#sightlines)** · [Test all 18 axes](sightlines.html) · [Findings and measurements](JIG-TIPS.md). Three photos distinguish the two lower marks. Two tracings of the same opening change its bearing by 11°. A common physical origin remains unresolved.

**[Inspect the two close readings](aircraft.html#sightlines)** · [Camera tests and source pixels](SIDE-BUNDLE.md). The AP front photograph places two readings in one dark patch. Fitting the side camera without window symmetry reduces much of the discrepancy. The three openings still lack reliable positions in the aircraft frame.

**[Do the three camera views agree?](sightlines.html)** · [Evidence and calculations](SIGHTLINES.md). With the earlier window-based camera map, the left sill discrepancy survives even when each opening can move freely in 3D. The right windscreen guide with ABC04 also fits the 1997 photograph more closely than the frontal pair alone.

**[New cockpit angles](cockpit.html#oblique)** · [Front bulkhead](cockpit.html#plate) · [Measurements and limits](OBLIQUE.md). Adding ABC04 reduces the median error at three right windscreen corners in D590 from 13.9 to 4.8 px. The left sill and possible shared origin remain unresolved.

**[Check the stripe in 3D](aircraft.html#stripe)** An unmarked control line also lines up with P11. The visible stripe follows the local sheet closely and has no verified second contact on the rear strip. [Standalone viewer](stripe.html) · [Methods and limits](STRIPE.md)

**[Can the cockpit openings constrain a path?](aircraft.html#trace)** The extension of a pale stripe projects inside P11 from four angles. Its bearing differs from the long axis of the opening. [Standalone viewer](trace.html) · [Measurements and limits](TRACE.md)

The [surface marks study](TEXTURE.md) follows a grey pattern from the round mark below the gap toward the lower corner. The photos support a tilted local surface but leave its attachment unresolved. [Compare the photographs in 3D](aircraft.html#texture).

The [sheet continuity test](JOINS.md) checks for a visible connection around three openings and asks whether both edges could share a plane. [Open the photographic and 3D comparison](aircraft.html#joins).

The [comparison of nine openings](REPEAT.md) tests whether the depth pattern at one gap recurs elsewhere on the roadside panel. [Rotate the fits and check the photographs](aircraft.html#repeat).

[Rotate the reconstruction](cockpit.html) · [Aircraft workspace](aircraft.html#state) · [Photograph register](evidence/cockpit-state/sources.csv) · [Discrepancies PHOTO-57 to PHOTO-61](INCONSISTENCIES.md)

**The cockpit shows local breaks in several places as well as large tears and separation of whole sections.** A roadside photograph already shows the distinctive group of openings below a window sill. A separate lifting photograph shows a long split and an opening in the roof above two side windows. Both front windscreens show breaks in the mounted assembly. One continuous tear through a single panel cannot account for all those observations.

The photographs establish a damaged state and a limited sequence of observations. They do not identify the initiating event. Several local strikes could account for the separated breaks. The photographs also allow damage from structural failure, contact with other debris, ground contact or handling. Some combination is possible. A single event can cause many breaks. Counting visible gaps would not count impacts.

## What can be put in order?

The [fracture study](FRACTURES.md) follows three apparent junctions through different photographs. In the [interactive comparison](aircraft.html#fractures), the two ends of the diagonal line up much more reliably than the apparent interruption between them. None of the three locations establishes which break came first.

| Evidence | What was already visible | Limit on timing |
|---|---|---|
| [J012 beside the road](evidence/aircraft/J012.jpg) and [J007 closer in](evidence/aircraft/J007.jpg), 23 July 2014 | The sill, separated elongated breaks, ragged upper slot and torn lower margins appear together on a detached assembly. | This pattern predates the display. The first field image already shows wreckage on the ground. |
| [L08 during lifting](evidence/cockpit-state/L08.jpg) | Two side windows remain together below a split roof. Sky colour is visible inside an irregular opening above them. | The damage is visible by this lifting operation. The image does not date the split relative to ground contact or the start of lifting. |
| [D295 detached section](evidence/cockpit-state/D295.jpg), [D590 mounted](evidence/aircraft/D590.jpg), [H16 front](evidence/aircraft/H16.jpg), [H03 side](evidence/aircraft/H03.jpg) | Distinctive roof and sill features recur. Both front window areas show damage. More material is visible between the red areas in H03 than in J012. | The arrangement on supports records a later assembly. A gap there need not be a gap in flight. The photographs do not independently date the front window breaks. |

The rows group observations. They do not establish which side failed first. The window frames, glazing, folds and paint help identify the pieces. Identifying the roadside panel with the aircraft’s left side and the lifted section with its right side depends on their correspondence to the displayed cockpit. Left and right are from the perspective of someone facing forward inside the aircraft.

## The July panel and the mounted side view

> **Later result:** the large misses in H16 and H12 below came from [details marked in the wrong place](PANEL-PLACE.md).

I selected 20 candidate landmarks, triangulated each from four or five field photographs and checked its projection back into each image. I used the [July cameras](evidence/aircraft/cameras.json) and kept 13 with a maximum error of six working pixels. These include the irregular upper opening, the [P10](P10.md) and [P11](P11.md) group and features in the red paint. A reading at the apparent centre of a void locates a feature approximately. It does not imply that material exists there.

To check the match to H03 I omitted each mark in turn. I fitted a 3D-to-image affine map from the other 12 points and predicted the omitted position. This map allows shear and different scales. It tests a pattern of positions and cannot establish a rigid physical join. All views were available during selection, so this is an internal check.

| Target | Marks | Median miss | Largest miss |
|---|---:|---:|---:|
| H03, side | 13 | 1.22 px | 6.55 px |
| H16, full-resolution front | 12 | 39.14 px | 90.24 px |
| H12, second front | 12 | 13.48 px | 36.32 px |

The targets differ in resolution and viewing angle. In the side view the misses for P10 and P11 are 1.22 and 0.30 pixels. Fitting a planar image transform from J012 instead gives a 3.12-pixel median across all 13 marks. Reducing the field cutoff to four pixels retains ten marks and gives a 1.05-pixel median for the 3D fit. Raising it to 12 admits three more and the median jumps to 13.62 pixels. One proposed edge misses by 109 pixels. The thresholds were explored after viewing the data. I retained all rejected readings, including two very poor initial picks labelled `small` and `twin`. The side match is useful for local identification. I kept the July geometry separate from the displayed cockpit.

[Raw picks](src/cockpit-state.json) · [3D estimates and exclusions](evidence/cockpit-state/positions.csv) · [Image errors](evidence/cockpit-state/readings.csv) · [Omitted features](evidence/cockpit-state/transfer.csv) · [Sensitivity](evidence/cockpit-state/sensitivity.csv)

## Is the upper slot really open?

| J007 | J012 |
|---|---|
| ![Green detail toward the right in the upper slot](evidence/cockpit-state/J007.png) | ![Green detail toward the middle](evidence/cockpit-state/J012.png) |
| J015 | J014 |
| ![Green detail toward the left](evidence/cockpit-state/J015.png) | ![Very little green in an oblique view](evidence/cockpit-state/J014.png) |

The green area shifts across the opening even when the rim is aligned. That is consistent with a changing view past the metal into a space behind it. A fixed patch of green paint on the same plane would stay in approximately the same place under unchanged illumination. Colour alone cannot identify the background or exclude changes in shadow, reflection or obstruction.

I used the original July photographs and fitted three rim landmarks in four views. I intersected the sightline of each selected pixel with their plane, then projected it into J007. The main test excludes three pixels around the traced boundary. The green channel must exceed red and blue by at least ten levels in an 8-bit image. The median horizontal position in J007 coordinates is 283 pixels for J007, 220 for J012 and 143 for J015. The corresponding counts are 3,775, 2,912 and 2,748 pixels. J014 has only 51. Adjacent pixels are correlated.

In all 36 combinations of three planes, three margins and four colour thresholds, the first three medians keep the same order. J007 and J015 differ by 124–183 pixels. For comparison, two other marks missed by 18 and 63 pixels when transferred from J015 to J007 with the main plane. The more oblique J014 gives misses of 44 and 107 pixels. The plane is an approximation. I did not use these colour patches as a common physical point or calculate a flight direction from them.

[Rim fits](evidence/cockpit-state/rim.csv) · [Alignment checks](evidence/cockpit-state/alignment.csv) · [All colour selections](evidence/cockpit-state/slot.csv)

## A second section seen during lifting

The two adjacent frames, the turn and junction in the long tear, the streaks above the windows and the irregular opening form a recognisable pattern in L08 and D295. [D595](evidence/cockpit-state/D595.jpg) and [D611](evidence/cockpit-state/D611.jpg) show the roof from other angles. These last two are visual checks only.

I sampled the middle of the larger opening and compared it with the backdrop and nearby white sheet in each photograph. Each value is the median of a five-by-five-pixel square, in red, green and blue order. The backdrop sample is at column 40 on the same row. The sheet sample is 38 pixels left of the feature.

| Photograph | Opening centre | Backdrop | Nearby sheet |
|---|---|---|---|
| L08 at (359, 73) | 65, 147, 208 | 60, 131, 195 | 237, 237, 237 |
| D295 at (804, 183) | 132, 161, 145 | 130, 161, 145 | 238, 236, 234 |

This change from blue to green, together with the folded boundary, supports an actual opening. A smaller break near a streak also follows the backdrop less closely. Both are closer to the background than the sheet by ordinary RGB distance for three sample widths and three sheet offsets in each view. A nearby round mark illustrates why distance alone is insufficient. Its outdoor centre is dark brown at three pixels wide. At seven pixels wide the comparison favours the sheet. I left that mark unclassified. [All colour samples](evidence/cockpit-state/color.csv)

The roof geometry uses D590, the original of H16 and where visible H12. Eleven of 13 selected points fit within three working pixels. The other two are in the tables. Fitting the main opening in all three views gives a maximum error of 1.1 working pixels. Excluding D590 and predicting it from the two frontal views misses by 28 pixels. Excluding the main opening when predicting its position from the other marks gives errors of 8.6 pixels in L08 and 16.4 pixels in D295. For the smaller break these rise to 18.5 and 54.9 pixels. This limits confidence in specific matches and depth. [Omitted cameras](evidence/cockpit-state/omissions.csv)

## What the front windows can tell us

I outlined one conspicuous gap in each windscreen and divided its image area by that of a quadrilateral approximating its own frame. In [H16 at full detail](evidence/cockpit-state/X16-front.png), the selected diagonal gap on the aircraft’s left covers 10.0% and the upper gap on the right 4.7%. In [H12](evidence/aircraft/H12.jpg) the same comparison gives 10.4% and 3.8%. The upper gap on the right appears bright in H16 and dark in H12. Simply counting dark pixels would be misleading.

The left selection stays larger even if its boundary shrinks by three working pixels and the right selection expands by three. Stretching each frame to the same rectangle gives the two views an intersection divided by union of 0.84 on the left and 0.74 on the right. These tests concern two selected gaps. Other breaks, displaced glazing, missing pieces and differences in angle prevent a total damage or energy estimate.

[Frame guides](evidence/cockpit-state/guides.csv) · [Projected areas and boundary changes](evidence/cockpit-state/windows.csv) · [Overlap](evidence/cockpit-state/overlap.csv)

## How do the edges sit relative to surrounding material?

At a larger opening near the sill, [two visible corners](EDGE-DEPTH.md) sit behind the surrounding marks when viewed from outside. The diagonal beside the opening has no secure depth direction. Neither the original curvature nor the appearance of the matching reverse face is established. [Compare the photographs and rotate the points](aircraft.html#depth)

## What would change the reconstruction?

The strongest next test would be to identify a second physically distinct surface behind a specific opening, match both faces and check that their relative positions were preserved. Deformation at a verified contact, recovered foreign material or a documented cross-cut where one fracture interrupts another could help distinguish mechanisms or put two events in order. The [rear views](BEHIND.md) and [P10 depth test](P10.md) have not supplied that link. A line joining unrelated holes has no evidential direction.

## Inputs and reproduction

The analysis uses photographs already in the collection. Some photographs were extracted from report PDFs. No report conclusions, damage classifications, drawn trajectories, recorder interpretation, assumed source, intact fuselage model or weapon geometry was used. The [existing camera solutions](AIRCRAFT.md) use image correspondences from the field and mounted assembly in separate coordinate systems. One older camera input, D616, includes annotated lines. The calculation here takes no measurements from those lines or from D616 itself. Shared camera estimates, prior image selection and the physical display are dependencies. The two frames cannot supply a common in-flight scale or pose.

The [source register](evidence/cockpit-state/sources.csv) records links, hashes and native crops. X16 is the 5,184 × 3,456 source for H16. The viewer uses compressed copies and deterministic subsets of the point clouds. Missing points indicate gaps in coverage. Frame guides connect triangulated corners and provide orientation only. The [analysis script](scripts/cockpit-state.py) checks saved files before measuring. With NumPy, SciPy, Pillow and OpenCV installed, run from the project root.

```sh
python scripts/cockpit-state.py
node scripts/build.mjs
node scripts/inline.mjs
node scripts/check-cockpit-state.mjs
```

Add `--archive /path/to/July23.zip` to the first command to verify the four original JPEG hashes and compare each native crop pixel for pixel. The [viewer check](scripts/check-cockpit-state.mjs) recomputes the transfer summaries and polygon ratios and checks the embedded copies, selection results and interactive controls.
