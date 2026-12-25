# MH17 | Were the three marks already visible in the field?

**Two photographers recorded the same three separate dark features in July 2014. In another photograph, each location takes on the colour of the pale green background.** The arrangement was already visible before the hangar display. A gap in the visible sheet is a plausible explanation at each site. We cannot date the damage to the flight or count the events that made it.

[Move the pattern on the photographs](index.html#/story/field-check) · [Landmark readings](reproduction/field/anchors.csv) · [Measurement code](reproduction/field/measure.py) · [Second calculation](reproduction/field/verify.py)

The [reverse test](COLOUR.md) chooses every area dark in both field photographs before examining colour in B. [Read the pixels](index.html#/story/colour) and inspect the comparisons that fail.

## Why try a change of background?

A shadow can make a dent look like a hole. If a gap lets the camera see what lies behind the sheet, its interior can change when the background changes. Look just to the right of the long split under the sill. An upper hooked feature, a smaller feature below it and a narrow slot farther right form a triangle. We ask whether the **whole arrangement** recurs when we align on other details.

The photographs show different views of one piece. They supply two sightlines in the field and one in a different setting. The two field views share the scene, vegetation and much of the lighting. The earlier [photograph comparison](PHOTOGRAPHS.md), [jig study](JIG-RIMS.md) and this test share evidence. Counting studies would overstate the support.

## What enters

| ID | Pixels used | Origin and date evidence |
|---|---|---|
| B | [1224 × 842 JPEG](evidence/dsb33.jpg) | [Dutch Safety Board report, PDF p. 79](https://www.mot.gov.my/en/Documents/MH17.pdf#page=79), Figure 33. We extract object 381, a single embedded photograph. The label and scale lie outside the test box. The photograph's exact date and processing history are unverified. |
| C | [2000 × 1345 JPEG](evidence/layers/field.jpg) | [Bülent Kılıç, AFP via TIME](https://time.com/3032691/investigators-examine-shrapnel-like-holes-in-mh17-debris/). Both the embedded caption and the publication identify 23 July 2014. The article carries a 25 July date. |
| J | [1561 × 1037 reposted crop](evidence/outside/donetsk-110-copy.jpg) | [Jeroen Akkermans, donetsk 110](https://www.flickr.com/photos/jeroenakkermans/14542021030/), taken and uploaded 23 July 2014 according to Flickr. [CC BY-NC-SA 2.0](https://creativecommons.org/licenses/by-nc-sa/2.0/). This is a [public crop](https://www.metabunk.org/sk/14542021030_ed13e2a92c_o_2014-07-31_14-26-18_2014-07-31_14-26-21.jpg) of the [same exposure as J012](FLICKR.md). Its pixel coordinates are different. |

The [source register](reproduction/sources.json) gives URLs, sizes, SHA-256 hashes, PDF page and object number. Two hosts supplied the identical PDF. That counts as one photograph. No report classifications, trajectories, captions about the cause, aircraft scale, prior camera fits or marks drawn by investigators enter the calculation. Dates rely on the stated records. A hash establishes which bytes were used. It cannot authenticate a scene or its date.

This is an **exploratory check**. We knew this group from earlier work, saw all three images, chose the box and read the landmarks by eye. The green pixels are selected by a rule. The original choice of where to look was human. The three familiar names P10, Below P10 and P11 describe the left-to-right order after selection.

## Follow one pixel

1. Open B at (627, 314). Count from zero at the top left with x to the right and y down. The red, green and blue values are (157, 172, 151). Green exceeds the larger of red and blue by 15. The main rule keeps pixels with an excess of at least 10.
2. Use the [13 landmarks marked fit](reproduction/field/anchors.csv) to place that pixel in each field photo. The predictions are (929.64, 563.09) in C and (951.04, 544.47) in J. Neither prediction uses a reading of this slot.
3. Compute brightness as 0.299 red + 0.587 green + 0.114 blue on the decoded 8-bit values. Between pixels, take a distance-weighted average of the four surrounding samples by bilinear interpolation. The results round down to 23 and 35. Both fall below 60, so this pixel counts in each photograph. Other pixels miss.

## Repeat across the patch

The box in B covers columns 550–679 and rows 250–349. It sits between the long split, the sill, the hanging wire and the break below. Group touching green pixels, including diagonal neighbours, and keep groups of at least 12 pixels. At the main cutoff exactly three groups occur, with none discarded. The [included pixels](evidence/field-check/islands.csv) are recorded as inclusive runs on each row.

As a colour check, two samples of exposed background pass at all 5,500 and 10,200 pixels. A silver band and a nearby round mark pass at 0 of 1,090 and 0 of 224 pixels. A distant upper strip gives 13 of 1,980. The [box coordinates](reproduction/field/design.json) and [median colours](evidence/field-check/summary.json) make those choices inspectable. Green paint, an underlying layer, lighting, compression or image processing could produce similar colours. Matching the background does not by itself demonstrate transmission through an opening.

For each destination separately, fit a projective map from B by minimising the sum of squared errors at seven sill screws, four neighbouring breaks and two details by the upper flap. The map uses eight parameters. For example, a predicted x coordinate is (a x + b y + c) / (g x + h y + 1). The predicted y has its own numerator and the same denominator. This approximates a locally flat sheet. The panel is visibly bent. We leave five further marks out of the main fit and record [every error in destination pixels](evidence/field-check/alignment.csv).

| Patch in B | B centre | Dark in C | Dark in J |
|---|---|---:|---:|
| Upper | 572.8, 281.6 | 168 / 237 | 109 / 237 |
| Lower | 580.3, 314.2 | 51 / 100 | 75 / 100 |
| Slot | 626.7, 313.3 | 66 / 111 | 71 / 111 |

All the dark samples of each patch belong to one connected dark region of the reprojected grid. Those regions are separate for the three patches in each photo. There are other dark pixels in the box. These counts measure overlap on B's grid. They say nothing about the physical areas of openings or the width of any intervening metal.

## What would a misplaced pattern do?

Take the smallest of the six fractions as the score. This makes a miss on one small feature count even when the upper feature matches well. Move the three patches **together** by every integer x and y shift that keeps them inside the original box. For each placement, use the same two maps and the same score.

| Alignment | Score at prediction | Equal or better, including the prediction | Best shift in B |
|---|---:|---:|---:|
| 13 landmarks | 46.0% | 8 of 3,068 | +2, 0 |
| Same points, affine map | 18.9% | 49 of 3,068 | +2, −1 |
| Omit lower-right point t4 | 1.8% | 212 of 3,068 | −2, +3 |
| Seven sill screws and four nearby surface marks | 46.8% | 14 of 3,068 | +1, 0 |

In the main fit all eight placements fall within 3.17 pixels of the prediction. The best shift scores 56.5%. We keep the prediction as measured. Optimising the shift would use the features we are trying to predict. The [3,068 scores](evidence/field-check/translations.csv) include many overlapping placements of a pattern chosen after viewing the images. The fraction 8/3,068 is **not a probability** of an accidental match.

Across [28 colour and brightness settings](evidence/field-check/sensitivity.csv), the main fit's weakest overlap ranges from 27.6% to 53.2%. Every equally good or better placement stays within 5.39 pixels. We also tagged shifts of 12 pixels or more as a comparison group. This distance is a convenient scale for this pattern. It is not a statistical tolerance.

**The largest weakness is the position of the lower-right corner.** Omitting t4 alone reduces the two slot overlaps to 4/111 and 2/111. Of the 2,631 shifts at least 12 pixels away, 26 now do as well or better. The four nearby checks miss by up to 19.7 pixels in C, compared with 9.0 in the full fit. The sill and nearby surface marks give another usable alignment without t4. They reuse the images and were tried after seeing the failure. The two readings of the ambiguous upper pocket u2, the affine fit and all 13 single omissions are in the table. We cannot recover a precise rim from this match.

## Does JPEG processing matter?

The publisher served two versions of C at the same dimensions. We repeated the calculation with [the other encoding](evidence/layers/field-web.jpg) and all settings held fixed. The six original overlaps and the count of eight qualifying placements survived. One overlap changed by a single pixel in each of 290 shifted placements. In the alternative fit using the sill and nearby marks, the weakest overlap went from 52 to 53 pixels of 111. The count of placements matching or beating it fell from 14 to 13. This source of variation is small beside the effect of removing t4. [Repeat this comparison](REPRODUCE.md) or [inspect the changes](evidence/press-copies/summary.csv).

## What this changes

A display-only origin for the **visible pattern** is hard to reconcile with two field exposures. If we remove B entirely, the two field photographs still show the three dark features, but we lose the change-of-background check. If we remove the date records, the images alone establish appearance in two settings and no calendar date.

The evidence cannot decide whether the features formed in flight, during breakup, on contact with the ground or through earlier handling before photography. A hole in one layer need not pass through another. Neither the number of objects nor a travel direction follows. [Edge relief](DEFORMATION.md) and [possible second contacts](REAR-PATH.md) ask different questions.

## Reproduce and challenge

Run from the project folder with Python 3.11. For the offline run use the same command without `--fetch`. The default output folder is `rerun/field`.

```
python -m pip install -r reproduction/field/requirements.txt
python reproduction/run.py field --fetch --check
```

The [second implementation](reproduction/field/verify.py) finds groups by flood fill, fits centred coordinates with analytic derivatives, interpolates brightness directly and compares exact fractions. It checks every placement. Both implementations share the photographs, JPEG decoder, manual coordinates and design. Independent arithmetic cannot check whether a person chose the right landmark.

For a stronger challenge, copy the [design file](reproduction/field/design.json) and [landmark table](reproduction/field/anchors.csv) to a new directory. Re-read the screws and breaks while covering the three interiors, then pass `--readings my-readings --work rerun-alt` without `--check`. Keep the original table and compare both results. A new unmarked photograph with a distinct, recognisable background detail visible inside each rim would test the gap interpretation more directly.
