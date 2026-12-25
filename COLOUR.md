# MH17 | Can we see the background through the sheet?

**The three marks by the window come closest to the background colour among 14 areas dark in both July photographs.** The ranking changes when we select dark areas in only one July photo. A gap is plausible. The colour cannot tell us what opened the sheet.

[Compare all 14 areas](index.html#/story/colour) · [Read the values](evidence/colour-check/groups.csv) · [Repeat the test](index.html#/reproduce/colour)

[Compare a later July view](LATER.md) · [Can the same point explain the colour at P11?](SHARED-POINT.md)

## The observation and its limits

[A July close-up by Bülent Kılıç](evidence/colour-check/C.png) and [one by Jeroen Akkermans](evidence/colour-check/J.png) show a hooked dark mark below the window, a smaller one below it and a narrow slot to the right. We call them P10, Below P10 and P11. In [photo B](evidence/dsb33.jpg) parts of the same locations are pale green. So is the area around the entire piece.

One explanation is that the camera can see through **some of the outer sheet**. If the whole change were a uniform green tint from lighting or the camera, we would expect the neighbouring sheet to shift towards that colour too. In this comparison the match is concentrated at particular dark sites. Local reflections, another coloured surface behind a bent edge and edits to the picture are harder to rule out. B is a published JPEG. We do not have a raw camera file for it or a record of all processing.

Even if light comes through a gap, we still need to distinguish a tear, an empty fitting, local damage and other possibilities. The photographs cannot show from colour alone how many layers are open, whether anything crossed them or when the marks formed.

## Reverse the selection

The [first test](FIELD-CHECK.md) chose green pixels in B and looked for darkness in the two July photographs. That choice guarantees that the selected area looks green. This time the code finishes choosing areas in July before reading any of B’s colours.

1. Use [13 landmark pairs](reproduction/field/anchors.csv) to align each July view to the coordinates of B. We keep the [same fit](FIELD-CHECK.md), including its flaws. A plane is an approximation for this torn piece.
2. Search a wider section of sheet. In B it spans columns 440–719 and rows 235–349, or 32,200 positions. At each position read the two July images. The large white rectangle under **Locate** shows the search box.
3. Keep positions darker than 60 in both views. Brightness is 0.299 red + 0.587 green + 0.114 blue, on a scale from 0 to 255. Between pixels we interpolate from the four neighbours. Join touching cells, including diagonal neighbours. Keep every group of at least 12. Fourteen pass. The other 37 groups are smaller.
4. Assign names using [one point per mark in each July image](reproduction/field/colour.json). A group gets the name if it comes within ten pixels of that point in each selected view. The two closest cells can differ. Names do not affect the selection or the scores. Numbered groups retain their scan numbers, including gaps left by small discarded groups.
5. Now inspect B. Use the two [background rectangles](reproduction/field/design.json) above and below the sheet from the earlier study. The channel medians of all 15,700 pixels together give red 152, green 172 and blue 145. Use ordinary straight-line distance in those three numbers. Each area's score is the median of its pixel distances. A small score means a close match. These are differences in decoded image values. They are not calibrated measures of light or human perception.

**We had already seen the pictures** and knew the three locations. We chose the box, labels and thresholds with that knowledge. Reversing the selection tests how the calculation behaves. The photographs, earlier decisions and scene are shared. The alternatives below show dependence on those choices. There is no new independent sample of damage here.

## Two pixels anyone can check

In [the viewer](index.html#/story/colour/P11) choose **Read a pixel** and **P11 example**. Count from zero at the top left. At (627, 314) in B, the positions in the July images have brightness 23.57 and 35.27. Both qualify. In B this pixel is (157, 172, 151). Its three differences from the background are 5, 0 and 6. Square them, add and take the square root. The distance is √61, about **7.81**.

What counts as close? For illustration we take the distance that includes 95% of the two background rectangles. Ties put 15,018 of 15,700 pixels inside or on that boundary, at √48 or **6.93**. Our first pixel falls just outside. Try (624, 310). It is dark in both July photos. Its value in B is (156, 170, 145). That gives √20, about **4.47**, inside. A third point at (624, 312) fits the background but fails the July darkness rule in C. [All positions including failures](evidence/colour-check/samples.csv) · [Maps into C and J](evidence/colour-check/transfers.csv).

## How local is the match?

| July selection | Size in B | Median distance | Median 3–8 pixels away | Inside the background range |
|---|---:|---:|---:|---:|
| Below P10 | 48 | 8.57 | 28.43 | 16 of 48 |
| P11 | 48 | 10.48 | 37.05 | 9 of 48 |
| P10 | 163 | 16.67 | 50.85 | 14 of 163 |
| Area 43, next closest | 25 | 26.53 | 57.25 | 0 of 25 |

The other ten groups also have no pixels inside that narrow range. **Most pixels in each named area fall outside it.** A position near an edge may mix colours, or project onto the wrong material. A high rank alone would be weak evidence for a gap. Area 43 also looks more like the background than its surroundings do. The other groups are comparisons, with no assumption about what made them.

The local band uses the distance to the nearest selected cell. It stops at the edge of the search box and may include other marks. All three named areas remain closer than their bands with either background rectangle alone, and for bands of 1–3, 3–8 and 8–13 pixels. The strict count can give a different impression. At P10, 14 of 163 pixels are in range, compared with 28 of 254 immediately around it. [All band and background choices](evidence/colour-check/settings.csv) · [Reference colours](evidence/colour-check/background.csv).

## Try to lose the result

Choose **Show a failure**. Keep only J and raise the cutoff to 100. At a cutoff of 60 the 239 cells of P10 are separate from a group of 57 just below. At 100 those two groups and 78 more cells form a single area of 374 pixels. P10 falls to seventh out of 16. Its median distance is 42.8. The nearby band comes closer at 30.8. The local comparison can reverse.

We used [20 alignments](FIELD-CHECK.md), including an affine map, omissions of landmarks and the alternative placement of one point. For each, try brightness below 40, 60, 80 and 100. These 80 settings reuse the photographs and many of the same marks. We count a success only when each name applies to one distinct group and all three groups beat every remaining group. A tie across the boundary, a split or a missing name counts against the result. Ranks use the six decimals in the table.

| Source of the dark areas | Three distinct labels | All three closer than their bands | Three closest to the background |
|---|---:|---:|---:|
| Both photos | 68 of 80 | 68 of 80 | 63 of 80 |
| C alone | 60 of 80 | 60 of 80 | 40 of 80 |
| J alone | 70 of 80 | 50 of 80 | 10 of 80 |

For the two-photo rule, all 12 ambiguous results come from the strictest cutoff. At the main cutoff of 60, all 20 alignments find three distinct labels and 19 put those three first. **The counts measure sensitivity to our choices. They give no probability that the sheet was open.**

### Does brightness alone explain the ranking?

After inspecting the main scores, we tried three other ways to compare pixels. All preserve the first three places in the main setting. With both July photos and all 80 settings, the three groups come first in the following counts.

- **50 of 80 with brightness alone.** Compare the arithmetic averages of the three channels. We use equal weights here so that the next test removes exactly the same quantity.
- **55 of 80 after subtracting each pixel's average** from its three channels. This removes an equal additive shift. At the main setting P10 scores 11.43 and area 43 scores 11.78. The gap between them is small.
- **62 of 80 with colour proportions.** Divide each channel by the sum of all three. This cancels a common positive multiplier. Pure black has undefined proportions and is assigned thirds. There are no pure black pixels in the 14 selected areas.

The change in B is local, and part of the pattern survives removing brightness. The change is less specific to these three marks when the definition of a dark area changes. [All 240 settings](evidence/colour-check/sensitivity.csv) · [All retained groups](evidence/colour-check/all-groups.csv) · [Exact pixel spans for the main alignment](evidence/colour-check/pixels.csv).

## Repeat or change it

The [source records](reproduction/sources.json) give hashes and file sizes. The [July study](FIELD-CHECK.md) gives the provenance of the three exposures. C is [Bülent Kılıç / AFP via TIME](https://time.com/3032691/investigators-examine-shrapnel-like-holes-in-mh17-debris/). J is a [reposted crop](https://www.metabunk.org/sk/14542021030_ed13e2a92c_o_2014-07-31_14-26-18_2014-07-31_14-26-21.jpg) of [donetsk 110 by Jeroen Akkermans](https://www.flickr.com/photos/jeroenakkermans/14542021030/), the same exposure as J012, under [CC BY-NC-SA 2.0](https://creativecommons.org/licenses/by-nc-sa/2.0/). The viewer crops both and adds lines for measurement. B is the embedded image numbered 381 in the [Dutch Safety Board PDF on page 79](https://www.mot.gov.my/en/Documents/MH17.pdf#page=79). Its date and full processing history are unverified. We use no conclusions, labels or trajectories from the publications.

With Python 3.11 the first line checks pixel lists and rankings using only the supplied tables. Install the packages to rerun from photographs. Omit `--fetch` to use the supplied image files offline.

```sh
python reproduction/field/check_colour.py evidence/colour-check
python -m pip install -r reproduction/requirements.txt
python reproduction/run.py colour --fetch --check
python reproduction/record.py --project --cache rerun/inputs rerun/colour/run.json
python reproduction/compare.py rerun/colour/run.json
```

[The second program](reproduction/field/check_colour.py) uses a different alignment solver and a separate pixel search. It checks all 32,200 positions, the selected cells for twelve combinations with the main alignment, the reference colours and the bands of the main comparison. For the other alignments it checks the rankings from the tables. [The measurement program](reproduction/field/colour.py) computes all of them.

To challenge the result, copy `anchors.csv`, `design.json` and `colour.json` from `reproduction/field` into a fresh folder. Change the landmarks or the search box. Use `--readings my-folder --work changed` with the measurement command. The smallest useful new evidence would be a clear image through a mark at an identifiable object with edges that continue on either side of the sheet. That would give a stronger test of an open sightline than colour alone.
