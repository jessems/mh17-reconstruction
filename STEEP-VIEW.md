# MH17 | Why does one photograph disagree about the small marks?

**Mostly because it sees the front of the panel too steeply. Where the metal is seen nearly square-on, the photographs agree that the slope changes across the panel, which parallel paths do not reproduce.** A nearby point fits the angles, but it has a new problem: many marks sit where it could barely reach.

> **Later result:** the metal in that area is [creased](REAR-CREASE.md). With the crease undone, the point can reach the marks. That removes the objection without adding support.

[Measured slopes on the panel](evidence/steep-view/map.png)

## Where the photographs part ways

We had three photographs of the roadside panel. J007 and J012 showed the [small marks](SMALL-MARKS.md) fanning out from a nearby point, and [J015 did not](NEAR-POINT.md). We added three more that had not been used: J008, J009 and J014.

Comparing the same marks in pairs of photographs shows a pattern. Towards the rear, the slopes agree within about 3°. At the front, J015 looks at the metal about 50° from square, and it reads the slope 3° to 5° flatter than J007 and J012. J014 is equally steep there and errs the same way.

Image blur explains part of this. Removing it cuts the difference between J007 and J015 from 5° to 3°, but does not improve agreement overall. We have not found the rest of the cause.

## Using only good views

We applied one rule to all six photographs: keep a mark only where it is seen within 35° of square, and use the squarest view.

The measured slope then runs from about 142° at the front to 168° near the upper rear. Parallel paths predict 154° to 157° everywhere, even after allowing for the panel's curves.

| Model, fixed before this study | Typical miss across 15 patches |
|---|---:|
| Smooth change, no source | 5.1° |
| Nearby point | 5.2° |
| Parallel paths | 8.8° |
| One fixed slope | 8.9° |

[Every patch](evidence/steep-view/cells.csv) · [Misses](evidence/steep-view/misses.csv)

J015 no longer stands against the point. Its good views score the point 11 worse than parallel paths, with a range from 55 worse to 31 better, so they do not decide. Its steep views score it 48 worse. [Table](evidence/steep-view/frozen.csv)

The three new photographs score the point 140 better than parallel paths, with a range of 59 to 217. Most of that comes from J008, which sees the front steeply, so it is weaker support than it looks. J014 alone shows no preference.

## The new problem

We hid one area at a time, refitted the models and predicted that area.

| Model | Score on hidden areas |
|---|---:|
| Nearby point, angles only | 734 |
| Smooth change | 724 |
| Parallel paths | 684 |
| One fixed slope | 682 |
| Nearby point, with a penalty for metal facing away | 559 |

The last row comes from one area near the rear edge. With that area hidden, the refitted point leaves 105 of its 424 marks on metal facing away from it. Nothing travelling straight from there could hit them. [Table](evidence/steep-view/hidden-areas.csv)

Using all areas, the point can just see that metal, at 84° to 87° from square. Few marks would be expected at such a grazing angle. Yet it is among the most densely marked metal that J015 sees well, with 42 to 57 marks per square decimetre. Across the panel, density shows no clear match to what the point predicts in any of the three original photographs. [Table](evidence/steep-view/density.csv)

There are three ways out, and we cannot choose between them:

- The metal bent there after it was marked.
- The marks did not travel in straight lines from one spot.
- There was no such point.

## What this does to the point

Refitting it from good views moves it to about 0.6 m behind the nose tip, 1.5 m left of centre and 1.3 m up. It still predicts the [strip beside the nose ring](RING-STRIP.md), but less closely: a 6° miss instead of 1°. Changing the angle limit or leaving out a photograph gives misses of 6° to 16°, and smaller sets of photographs 1° to 18°. Parallel paths still miss by about 65°. [All fits](evidence/steep-view/refits.csv)

So the changing slope is better established, and the point is still open.

## Limits

- We chose the 35° limit after seeing where the photographs disagreed. With limits of 25°, 30° and 45°, the smooth change still beats parallel paths, by 41 to 54.
- The smooth change beats parallel paths in five of the eight hidden areas, not all of them.
- No photograph sees the whole panel well. The front rests on J007 and J012, and the rear mostly on J015.
- Marks need not be spread evenly around a source, so density alone cannot rule a point out.
- The panel is measured in its bent state. We do not know its shape when it was marked.
- What made the marks is still unknown.

## Reproduction

`WORK` holds the six grey July originals and the output of `small-marks.py`.

```sh
python scripts/steep-view.py WORK N088.jpg
python scripts/steep-view-map.py
python scripts/point-reach.py WORK N088.jpg
```

**Next question:** [was the metal near the rear edge bent after it was marked](REAR-CREASE.md)? Flattening the panel back to a cockpit curve would show whether a nearby point could then reach it.
