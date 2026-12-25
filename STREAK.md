# MH17 | Does the thin detail lead into the dark mark at P06?

[Original-file follow-up](NATIVE.md) · [Interactive comparison](photo-archive.html#streak) · [Where P06 is on the panel](PATHS.md) · [Rear views](REVERSE.md) · [Discrepancies PHOTO-24 to PHOTO-27](INCONSISTENCIES.md)

[Follow-up on the gap](GAP.md) found three rows of reversed contrast and a fourth with a weak peak. The gap refers to the original bright-point selection.

**The photographs leave the connection unresolved.** In one picture the bright detail looks like a single strand. In two others there are two brightness peaks, and their order reverses. The fainter detail has gaps. In photo 114 the short stretch above the first gap could point to the dark mark. A straight line following all the selected spots misses it at the same tolerance.

Choose **Test gaps** to compare those selections on the same photograph. **Hide marks** removes the overlays. **P06 in 3D** locates the area on the schematic aircraft. I have left the depth, material and trajectory unassigned.

## What the pixels show

I used Jeroen Akkermans’s 23 July 2014 Donetsk photos [110](https://www.flickr.com/photos/jeroenakkermans/14542021030), [111](https://www.flickr.com/photos/jeroenakkermans/14726319534) and [114](https://www.flickr.com/photos/jeroenakkermans/14542042599). The [inventory](evidence/paths/inventory.csv) gives camera times and hashes. All measurements use the 1,024 × 576 working copies. The close-ups preserve the decoded pixels. I did not open the full-resolution archives or use trajectories from a report.

P06 is the group of marks visible inside the tear. The middle is a picked point on an irregular dark patch. Coordinates count from zero, rightward and downward. Nothing is mirrored.

| Working copy | Picked middle | Row | Warm peak x | Nearby peak x | Warm relative to nearby |
| --- | --- | ---: | ---: | ---: | --- |
| [110](evidence/paths/J012.jpg) | 440, 365 | 354 | 436 | unresolved | Both selections occupy column 436 on different rows |
| [111](evidence/paths/J007.jpg) | 87, 403 | 389 | 77 | 81 | 4 px left |
| [114](evidence/paths/J008.jpg) | 581, 205 | 185 | 583 | 573 | 10 px right |

**Pixel rows** shows each row and its two neighbours. The order holds on all three rows in 111 and 114. This observation needs no alignment. The peaks could come from reflections, edges or separate objects.

I chose [search windows](src/streak-readings.json) by eye. The first selection takes the highest green value per row in the largest eight-connected warm group (R ≥ G ≥ B, G ≥ 110, R − B ≥ 12). The other picks the strongest local green peak per row in a second window. It must rise at least 30 above the higher of the two minima within two pixels on either side. Window end coordinates are exclusive. [Sampled points](streak-peaks.csv) and [RGB rows](streak-profiles.csv) retain the readings.

A [separate search](streak-search.csv) drops the second window. It checks both sides, 3 to 12 pixels from the warm peak, for a peak in one column on three consecutive rows, then ranks by summed prominence. Varying the colour, brightness, distance and prominence cutoffs gives 180 settings per image. A pair appears in none for 110, 90 for 111 and 78 for 114. Six in 114 select a nearer peak six pixels away. No detected pair reverses the order within its photo. These settings reuse the same pixels and give no probability of a match.

## Does the change reveal depth?

**Align photos** holds the middle fixed. I fit a linear map of relative coordinates to photo 110 using the right mark, a point above and a lower point on the right. [Transformed row samples](streak-alignment.csv) can land at different heights. I therefore compared the four traces at a [shared height](streak-height.csv), interpolating only between consecutive rows in each unbroken group. Their overlap spans just 1.35 pixels in the main alignment.

At its midpoint the warm peak shifts **9.83 pixels right** from 111 to 114, the other **0.31 pixels right**, at the scale of 110. Omitting each reference in turn and trying a wider photographic alignment gives five comparisons in total. The warm shift ranges from 7.77 to 10.77 pixels, the other from −1.51 to +1.40.

I also shifted the picked middle in each image independently by −1, 0 or +1 pixel along each axis. Of 405 comparisons including the originals, **60 have no common height**. In the remaining 345 the warm shift is larger in magnitude at the midpoint. A change of viewpoint can separate details at different depths. Shifting highlights or mismatched details could do the same. These measurements cannot establish which is in front or whether anything moved physically.

## Could a straight detail meet the middle?

Under pinhole projection, a straight feature reaching a point must line up with it in each view. **Extend lines** fits horizontal position against row. In 114 the warm fit passes 17.47 pixels right of the centre and the other passes 5.91 left. At the right-hand mark’s own height the warm fit passes 4.67 pixels right in 114 but 38.35 left in 111. [All extensions](streak-lines.csv) are image tests.

I then let the line turn and slide, requiring it to touch a disk of radius two pixels around the middle. I allowed a perpendicular miss of one pixel per sample. Both tolerances are choices. The table gives the smallest worst miss in pixels.

| Selection | 110 | 111 | 114 |
| --- | ---: | ---: | ---: |
| Warm streak | 0.18 | 1.52 | 2.88 |
| Nearby peaks, all selected rows | 1.14 | 0.52 | 3.84 |
| Nearby peaks, first continuous group | 0.24 | 0.42 | 0.76 |

In 114 the first seven samples end at row 190. The next is at 195. The final five alone need 1.76 pixels. [Separate groups](streak-runs.csv) show why continuity matters. Enlarging the target radius to six pixels also changes the result for the full nearby selection. A bend, a hidden continuation or contact elsewhere on the patch remains possible.

For each unit normal at 0.01° intervals I projected the samples relative to the target. If the extremes are L and H and the target radius is r, the best allowed offset is the midpoint clamped to [−r, r]. The worst miss is the larger distance to L or H. The [line tests](streak-slack.csv) include six radii and varying selection thresholds. An independent check uses the angles where the extreme points or the offset constraint change. The largest difference across the tests is below 0.004 pixels.

Reproduce with [the measurement script](scripts/streak.py) and [independent checks](scripts/check-streak.py) following the [build instructions](README.md#reproduce-the-measurements).
