# MH17 | How large is the roadside panel?

**A row of 13 window screws puts one July unit at about 0.57 metres. Trial estimates span 0.52 to 0.58. A [separate fit](PANEL-PLACE.md) to the front photographs gives 0.54, which we now use.** The two methods share some of their calibration.

![The same 13 screws on both sides of the cockpit](evidence/panel-scale/screws.jpg)

[Size estimates](evidence/panel-scale/scale.csv) · [Screw gaps](evidence/panel-scale/screws.csv) · [Opening counts](evidence/panel-scale/narrow.csv) · [Outline scores](evidence/panel-scale/scores.csv)

## The ruler

The July photographs give the panel's shape but not its size. Earlier work took the size from nine details matched between July and the hangar. That gave 0.495 when the size was free and 0.620 when an earlier value was kept, a gap of 25%.

The panel still carries the bottom strip of the rear left cockpit window. The matching window on the right is mounted in the hangar, and the two sides mirror each other. Both strips have 13 screws and a shorter gap at the front corner. None of the nine disputed details is used.

- **July.** Three photographs give an average gap of 0.0860 units between screws 2 and 12. The gaps vary by 0.5%. Leaving out one photograph changes the average by 0.14% at most.
- **Hangar.** The size in metres comes from two photographs of the intact aircraft in which this same right window was measured. That step is described in the [aircraft coordinate study](WHOLE.md).

## The result

| Method | Screw gap | Metres per July unit |
|---|---:|---:|
| Screws on a flat window plane, one photograph | 47.7 mm | 0.555 |
| Screws located from two hangar photographs | 49.2 mm | 0.572 |
| July row laid over the hangar row, straight part | 49.4 mm | 0.574 |
| **Average** | **48.7 mm** | **0.567** |

Leaving out one window corner at a time moves the first estimate between 0.533 and 0.566. With the known uncertainty in the metre scale, the range becomes 0.523 to 0.584.

**One attempt was rejected.** Laying all 13 screws over the hangar row gave 0.458 and missed by 2.4 pixels. The strip is bent at both ends: screws 1, 2 and 13 sit about half a gap off the line in the July photographs alone. Using only screws 4 to 12, which are straight, the miss falls to 0.6 pixels.

## What changes

| | Smaller trial | In use | Larger trial |
|---|---:|---:|---:|
| Metres per July unit | 0.495 | 0.542 | 0.620 |
| All nine widths below 18.4 mm | 13 of 17 | 13 of 17 | 10 of 17 |
| All nine widths below 21.16 mm | 14 | 13 | 13 |
| All nine widths below 27.6 mm | 15 | 15 | 14 |
| Outline score, 20 mm round | 44% | 47% | 50% |
| Outline score, best small-element set | 69% | 68% | 66% |

- **Width.** Use the largest width among three traces in each of three views. The thresholds reproduce the earlier arithmetic of multiplying 20, 23 and 30 mm by 0.92. The [width audit](WIDTH-CHECK.md) found that multiplier has no physical justification. The table measures sensitivity to scale. The [interactive comparison](index.html#/story/width-check) allows other thresholds.
- **Outlines.** The 20 mm round trails the 9N314M set by 21 points, with a range of 15 to 28. The three leading sets stay within one point of each other. This score [cannot identify the object](KNOWN-DAMAGE.md).
- **Lengths.** Millimetre values in older notes at the "frontal scale" should be raised by about 10%. P10's raised edge becomes about 4.5 mm.

## A conflict, now explained

The nine details used before preferred a smaller panel and missed by about 16 pixels. Several had been [marked in the wrong place](PANEL-PLACE.md). With them corrected, the size from the front photographs falls inside the range given by the screws.

## What this does not show

- All three estimates share one hangar photograph and the same metre scale. They are not independent.
- The metre scale was checked on this window alone. One intact-aircraft photograph shows its bottom edge 7% shorter than predicted and the other 7% longer. That second photograph alone would allow a size of 0.604, where 12 of 17 fall below the 18.4 mm cut.
- The left and right windows are assumed to be mirror images. The strips match in count and spacing, but no left-hand strip was measured directly.
- The screws were picked by hand, by one reader.

## Reproduction

```sh
python scripts/panel-place.py
python scripts/panel-scale.py
python scripts/retrace-score.py fit readerA 0 --measured
python scripts/joint.py
```

Run `fit` for `earlier`, `readerA` and `readerB` with seeds 0 and 1, then run `panel-scale.py` again to collect the scores. The [screw positions](src/panel-scale.json) are in original pixels.
