# MH17 | What caused the openings below the cockpit sill?

**[Was there already a fitting at P10?](index.html#/story/spacing)** The [two nearby rows](SPACING.md) lead inside its outline. That makes a break involving an existing fitting worth checking. The structural layout at that point remains unknown.

**[Does the P10 edge join the sheet?](aircraft.html#continuity)** · [Compare the shapes](continuity.html) · [Photographs and five rounds of tests](CONTINUITY.md). A dark spot repeats in four photos. The edge descends toward the sheet, but the visible detail stops short of establishing a join.

**[Inspect the P10 edge in five photographs](aircraft.html#arc)** · [Standalone 3D comparison](arc-check.html) · [Five rounds of checks](FIVE.md). Four photos support a common boundary along part of the J007 trace. Individual photos also contain competing edges. The lower opening and P11 remain ambiguous.

**[Compare the edges with the surrounding sheet](aircraft.html#skinmap)** · [Rotate the surface and inspect five photos](skin-map.html) · [Measurements and limits](SKIN-MAP.md). The upper arc of P10 stands out after accounting for local curvature. Aligning J008 by exterior texture reduces two edge discrepancies. Neither measurement establishes a trajectory.

**[Can the cockpit openings constrain a path?](aircraft.html#trace)** The extension of a pale stripe projects inside P11 from four angles. Its bearing differs from the long axis of the opening. [Standalone viewer](trace.html) · [Measurements and limits](TRACE.md)

[Wider cockpit reconstruction](COCKPIT.md) · [Compare the windows, roof and field panel in 3D](aircraft.html#state)

**Multiple local impacts are a credible explanation. The photographs alone leave the cause open.** Three elongated openings sit close together, with strips of metal between them. They share a broad orientation. A single continuous rip across this face would leave a connected break. Separate impacts could produce the pattern, as could several local failures under a shared load or contact with debris during breakup or ground impact. The photographs do not tell us when the sheet opened, what touched it, or whether all the damage has one cause.

[Field view](evidence/aircraft/J012.jpg) · [3D surface](wreckage.html) · [Measurements](evidence/cockpit/angles.csv) · [Discrepancies PHOTO-44 and PHOTO-45](INCONSISTENCIES.md)

**[Follow-up on the rear views and the channel object](BEHIND.md)** · [Compare the photographs](behind.html). A fastened strip may block the view from behind. I could not pair a second contact or an identifiable piece of foreign material with any of these openings.

**[Depth at the wide opening P10](P10.md)** · [Inspect the marks in 3D](aircraft.html#p10). The earlier lower-left point labelled `flap` nearly coincides with another candidate in J015. Select C to compare them. The bright edge still projects toward the cameras when J015 is excluded. Its connection to the rim remains uncertain.

## Evidence boundary

This test uses six of Jeroen Akkermans’s 23 July 2014 field photographs from the supplied archive. The [source register](evidence/aircraft/images.csv) gives Flickr links and hashes. The [panel match](AIRCRAFT.md) links the sill bend, neighbouring openings and tear to the assembly photographed in the hangar. Placement in the cockpit is conditional on that identification. The field photographs already show the openings before the hangar display. They give no view of the instant the damage occurred.

Only the field photographs and [camera fits from those photographs](evidence/aircraft/cameras.json) enter the measurements. I excluded report classifications, drawn lines, recorder interpretations and the hand-cut holes in our interpolated mesh. The earlier [withdrawn distance](PHOTOGRAPHS.md) plays no role. Each photograph shows another view of a piece already damaged.

## What recurs across views

Open the unscaled crops of [J007](evidence/cockpit/J007.png), [J012](evidence/cockpit/J012.png) and [J015](evidence/cockpit/J015.png). In J007 the wide opening P10 is near (320, 430), a smaller opening is below it near (390, 575), and the narrow P11 is to the right near (650, 480). All three have distinct edges. A strip projects across part of P10. P11 appears dark in J007 and has green detail inside the same rim in J015. The change of background and the recurring edges support an opening in the visible sheet. They say little about any deeper layer.

I selected these marks by eye after seeing the photographs. They cannot establish how common this pattern is elsewhere. I used 13 nearby circular features to approximate the local surface and the line between the first and fourth centres of one row as zero. Angles describe the **long dimension of the visible damage on the sheet**. They have no arrow and give no angle of incidence.

| Opening | Span from three views | Traced outline in J007 | J012 | J015 |
|---|---:|---:|---:|---:|
| Wide P10 | 46.7° | 42.7° | 39.6° | 50.3° |
| Below P10 | 46.4° | 41.8° | 37.6° | 43.4° |
| Narrow P11 | 44.0° | 48.0° | 46.3° | 50.4° |

* **Span.** I picked two apparent ends per mark, triangulated each across the three images, then projected their separation onto the local plane. Repeating the fit with pairs of images gives 43.8–48.3°. The existing camera fit stays fixed. With J015 omitted, predictions for the lower opening's ends miss by 11.61 and 10.74 original pixels. Both can move together while the angle changes little.
* **Outline.** I separately traced each visible boundary, including uncertain folded edges, projected the polygon onto the local plane and measured the axis of greatest spread of its area. This avoids assuming the same two tips are visible in each photo. It assumes a flat patch, an approximation on this bent sheet. The wider 37.6–50.4° range describes sensitivity to view and tracing. It is not a confidence interval.
* **Depth.** The point marked `flap` on the lower left of P10 sits 0.065 reference spacings toward the cameras from the fitted plane. The 13 surrounding centres range from −0.069 to +0.078 spacings. One spacing is the median separation of adjacent centres r1 through r4. The right tip of P10 stands farther out in the fit (+0.164), but falls to +0.072 when J015 is omitted. An edge can also hide a different part of the rim in each view. I cannot assign an entry or exit face.

## Where a strike count could go wrong

[Upper tear in J009](evidence/cockpit/J009.png). Follow the long opening to the circular hole at the right. The edges connect. Counting every lobe as a different impact would require evidence that they formed separately.

[Red panel in J010](evidence/cockpit/J010.png) and [J014](evidence/cockpit/J014.png). Below the irregular opening are two columns of round holes. I fitted the first three, four and five centres of each column at equal image intervals and also fitted five centres with a perspective term. Two steps back up the left column land inside the irregular opening in both views, near (275, 208–214) and (332–337, 498–523). The adjacent right column misses it. This is a conditional prediction. We do not know whether either row continued. Tearing at an existing hole and damage by impact both remain possible.

## What would discriminate between causes?

The [P11 sightline test](P11.md) checks the narrower opening and two neighbouring openings from the front. The green detail still has no reliable match to a specific contact behind the sheet.

Start with P11. Seek an identifiable opposite rim and a second, physically distinct contact on a layer behind it, with the layer spacing and relative positions checked for movement. Compare both faces and look for foreign material embedded in the damaged edges. Compare its composition with nearby intact sheet, fasteners, paint and contamination controls. [NIST describes how X-ray microanalysis can map elemental composition](https://www.nist.gov/publications/electron-excited-x-ray-microanalysis-energy-dispersive-spectrometry-50-analytical). This is a proposed test only.

Embedded foreign material with a matched second contact would strengthen the impact hypothesis. Establishing a common external source would require multiple independently supported paths with consistent timing. Even that would leave the origin of the objects to be established. The [earlier layer search](PATHS.md) has yet to verify one such path.

## Reproduction

[Manual readings, crop bounds and outlines](src/cockpit-damage.json) use native crop pixels, right and down from the top left. The view order is J007, J012, J015. All six source images are 4608 × 2592. The crop origin and half a pixel convert each reading to full-image pixel centres before scaling to the 2048 × 1152 camera frame. The fit undoes radial distortion for ray construction, minimizes squared reprojection error in the original views, then fits the plane by orthogonal least squares. The row fits use (a + b t) / (1 + c t) at integer position t, with c fixed to zero for the linear models.

Run [scripts/cockpit-damage.py](scripts/cockpit-damage.py) from the project root with NumPy, SciPy, OpenCV and Pillow. Pass `--archive` with the path to the 23 July ZIP to verify the original SHA-256 digests and extract the same crops. Without the archive the script uses the saved readings and checks the crop files. Outputs include [angles](evidence/cockpit/angles.csv), [depth and withheld-view errors](evidence/cockpit/checks.csv) and [row predictions](evidence/cockpit/rows.csv).
