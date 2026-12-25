# MH17 | Would someone else make the same matches?

**Yes. Two fresh readers, given the photographs without labels or earlier results, matched the panel's openings the way we had.** Their pairs lie a median 1.8 and 1.6 pixels from our [corrected placement](PANEL-PLACE.md).

## Why this was needed

One reader had made all the matches and could see earlier fits. Half of the previous set turned out to be wrong, so the new set needed an independent check.

## The test

Each reader got two unlabelled crops: a roadside photograph and a front hangar photograph. They listed features they could find in both, about 25 pairs each. We then lifted each roadside point onto the panel model and projected it into the hangar photograph.

| | Reader A | Reader B |
|---|---:|---:|
| Usable pairs | 24 | 25 |
| Median distance from our placement | 1.8 px | 1.6 px |
| Within 3 px | 17 | 21 |
| Within 6 px | 20 | 22 |
| Panel size from their pairs alone | 0.536 | 0.540 |
| Same pairs, shuffled | 76 px | 70 px |

Our own size is 0.542 m per unit. [All pairs](evidence/blind-match/pairs.csv) · [Summary](evidence/blind-match/summary.csv)

Refitting the panel to each reader's pairs moves it by at most 5.8 cm for A and 14.7 cm for B. Nearly all of that is towards or away from the camera, which one front photograph measures poorly. Sideways it moves by about 2 mm.

## Limits

- **Both readers were AI runs.** They may share habits that a person would not have.
- Both used rough arithmetic from pairs they had already made to help find others. Those later pairs are less independent.
- Seven of the 49 pairs disagree by more than 6 pixels. The largest for each reader are a hole in the white area (A, 32 px) and a step in the paint (B, 14 px).
- This checks which features match. It does not check the shared cameras or the metre scale.

## Reproduction

```sh
python scripts/blind-match.py
```

**Next question:** the readers' crops showed hundreds of tiny dark streaks that we had never measured. [Are they real, and do they point the same way as the openings?](SMALL-MARKS.md)
