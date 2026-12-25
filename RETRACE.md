# MH17 | How much do hand-drawn outlines change the results?

**The lead of small elements over cannon-size holes survives new tracings. The difference between the Buk element sets and plain blocks does not: it is smaller than the error.** Two readers retraced all 17 scored openings without seeing the earlier outlines.

> **What changed after this study.** The [shape test on known holes](KNOWN-DAMAGE.md) preferred blocks even for bullet holes. The ranking describes how well a template fits. The [width audit](WIDTH-CHECK.md) also withdrew a proposed size limit. The original single-trace comparisons to ideal geometric cuts and the later nine-reading test use different data and different thresholds.

[Compare the outlines](retrace.html) · [Scores with error ranges](evidence/retrace/scores.csv) · [Agreement per photograph](evidence/retrace/agreement.csv)

## What was measured

Each reader traced 60 anonymous tiles: 17 openings in J007, J012 and J015, plus nine synthetic openings with a known outline. A cross inside the opening showed which one to trace. The readers knew only the tracing rule: follow the line where the intact sheet stops, and leave out bright bent metal.

The readers were two separate runs of an AI model. They are not trained human examiners, and they may share habits. Both noticed that some tiles showed the same opening. One reported seeing the project's name and file list at the start. The blinding was therefore good but not complete.

| Pair | Median overlap | Median long-axis difference | Axis differs by over 10° |
|---|---:|---:|---:|
| Reader A and reader B | 91% | 1.1° | 6 of 51 |
| Earlier outline and reader A | 82% | 2.1° | 10 of 51 |
| Earlier outline and reader B | 82% | 2.1° | 8 of 51 |
| Reader A and the synthetic truth | 95% | 0.5° | 0 of 9 |
| Reader B and the synthetic truth | 94% | 0.7° | 0 of 9 |

The results depend on what counts as the edge. At T01 and T02 reader A included a green patch that reader B left out. In a [fresh five-view fit at T02](LAYER-CHECK.md), the green corner and upper corner sit at different depths. The fit cannot tell whether the material is continuous. Below P10 in J015, both new readers stopped at a strip that the earlier outline had included. That turns the long axis by about 40°.

## Effect on the shape scores

We repeated the [shape comparison](PROFILE-ORIGIN.md) for all three readings, with two search seeds each. The score is the overlap with the photograph left out of the fit. Ranges cover 95% of 4,000 resamples of neighbourhoods, readings and seeds.

| Family, frontal scale | Score | Earlier | Reader A | Reader B | Difference from 9N314M |
|---|---:|---:|---:|---:|---:|
| 9N314M set | 68.4% | 70.8% | 67.2% | 67.2% | |
| 9N314 set | 69.0% | 71.8% | 66.9% | 68.2% | +0.6 (−1.1 to +2.4) |
| Three plain blocks | 68.9% | 71.6% | 67.2% | 68.0% | +0.5 (−0.7 to +1.7) |
| Three small discs | 62.8% | 64.1% | 62.3% | 62.0% | −5.6 (−9.2 to −2.5) |
| 20 mm round | 44.1% | 46.0% | 43.3% | 43.0% | −24.3 (−31.3 to −18.8) |
| 30 mm round | 29.8% | 30.1% | 31.8% | 27.4% | −38.6 (−49.5 to −26.5) |

At the 25% larger scale the 20 mm circle still trails by 15.5 points (10.4 to 22.6). The three leading sets stay within 0.2 points of each other.

## Effect on the direction fit

Using only these 17 openings, the best shared point moves by 0.2 to 0.4 m between readings. Tracing error is not what makes the origin jump by tens of metres in the [joint fit](JOINT.md). The choice of openings does that. With one neighbourhood hidden, the average miss is 21° to 22° for a shared point and 19° to 22° for parallel paths, so neither wins.

## What this does not show

- The error range covers tracing, the search and which openings were sampled. The scores at the [corrected panel size](PANEL-SCALE.md) keep the same order. The range does not cover partly hidden openings or a wrong model of how sheet metal breaks.
- A mixed set may choose a different element for each opening. That freedom raises its score against a single calibre.
- Tested on [damage of known cause](KNOWN-DAMAGE.md), the score could not identify the object. A good score remains a measure of shape agreement, not a probability.

## Reproduction

`WORK` is any empty folder, and `ARCHIVE` is the July 23 photograph archive. Needs NumPy, SciPy, OpenCV, Shapely and g++.

```sh
python scripts/retrace.py tiles ARCHIVE WORK
python scripts/retrace.py collect WORK
python scripts/retrace-score.py agree
python scripts/retrace-score.py bearings
python scripts/retrace-score.py fit readerA 0
python scripts/retrace-score.py stats
python scripts/retrace-view.py WORK
```

Run `fit` for `earlier`, `readerA` and `readerB` with seeds 0 and 1 before `stats`. To add a reader, save their outlines as `WORK/readings/NAME.json` before `collect`; the scoring script then needs its count of three readings raised. The [readings](evidence/retrace/readings.json) and [tile key](evidence/retrace/tiles.csv) are kept. The rerun of the earlier outlines reproduced the published 71.1%, 71.9% and 71.7%.
