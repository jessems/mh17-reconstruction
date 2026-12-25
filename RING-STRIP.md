# MH17 | Do marks on a second placed piece point to the same spot?

**On this piece, yes. A point fitted only to the roadside panel predicts the streaks on a strip beside the nose ring to within about 1°, while parallel paths miss by 64°.** It is not settled, and what made the marks is unknown.

> **Later result:** the photograph that disagreed, J015, [sees the front of the panel too steeply](STEEP-VIEW.md). Read only from good views, the point misses this strip by about 6° instead of 1°.

[The strip in both photographs](evidence/ring-strip/match.jpg) · [The streaks we measured](evidence/ring-strip/streaks.jpg) · [The outline used on the 3D model](evidence/ring-strip/outline.jpg)

## A second piece with a known place

Photographs N087 and N088, recorded on 12 November 2014, show a red, blue and grey strip attached to a curved metal ring. The hangar photograph shows the same strip mounted beside the front of the nose, on the aircraft's left. The paint line, three paint chips, a hole, two gouges, several fasteners and the rounded lower end all match.

Thirteen matched details line up to a median of 5 pixels, or 6 when each is left out in turn. The strip spans about 110 by 300 pixels there.

The piece is on the 3D model as a flat sheet about 24 by 35 cm. Only the part visible in N088 is drawn. Its position along the aircraft is uncertain by about 15 cm.

## Which way its streaks run

A program found 80 long dark marks on the grey paint. Close up, some are dents with bare primer showing. Of these, 78% lie within 20° of one line.

Round fasteners corrected the camera angle in the close view, and the strip's squashed shape in the hangar view gave the way it faces. On the aircraft, its streaks run almost straight up and down. The [roadside panel's](SMALL-MARKS.md) slope is only about 25° from the aircraft's length, although the two pieces face directions only about 20° apart.

## Parallel paths do not fit both

Two slopes on two surfaces always give some shared direction. Here it would hit the panel and the strip about 8° and 20° from square. Hits that direct should leave round marks, not long streaks. So one set of straight, parallel paths is a poor explanation for both pieces.

## The test

The models were fitted to the roadside panel before this strip was found. Nothing was adjusted for it.

| Model from the panel alone | Predicted | Observed | Miss |
|---|---:|---:|---:|
| Nearby point | 91° | 92° | 1° |
| Slope that changes smoothly, no source | 109° | 92° | 17° |
| One fixed slope | 155° | 92° | 63° |
| Parallel paths | 157° | 92° | 64° |

Resampling the strip's marks, fasteners and matches gives 88° to 98° for the observed angle. Its position along the aircraft is uncertain by about 15 cm, which moves the miss to between 1° and 6°. Of random points outside the skin within 6 m, 4% come within 5°. [Table](evidence/ring-strip/predictions.csv)

The point also predicts glancing hits on the strip, 72° from square. That suits long streaks.

## Where the point is

Fitting both pieces together leaves it almost where it was: about 0.9 m behind the nose tip, 1.5 m to the left of centre and 1.1 m above the model's zero height. That is under two metres from each piece. Resampling areas of the panel gives 0.7 to 1.2 m, 1.3 to 1.5 m and 1.0 to 1.2 m. [All fits](evidence/ring-strip/positions.csv)

Those ranges cover sampling error only. They leave out errors shared by every fit, such as the cameras and the shape of the bent panel.

## What still disagrees

We [withdrew this point earlier](NEAR-POINT.md) because photograph J015 showed no fan. That has not gone away.

| Angles from | Marks | This point compared with parallel paths |
|---|---:|---:|
| J007 | 1,143 | 35 better |
| J012 | 995 | 35 better |
| J015 | 620 | 16 worse |

The strip gives independent support, but it does not explain J015. A point fitted from J015's angles alone misses the strip by 52° to 82°. [Table](evidence/ring-strip/photographs.csv)

## Limits

- **This is not yet the position of an explosion.** It is the spot from which straight paths would best match the small marks on two pieces.
- We assume straight paths, one event, and pieces that had not moved. Marks made as the wreck broke up could break all three.
- What made the marks is still unknown.
- The strip gives one slope, so it is one test and not eighty.
- The large openings [do not clearly prefer the point](NEAR-POINT.md): it misses them by 20.5° on average and parallel paths by 21.4°.
- The way the strip faces has two mathematical answers. We took the one facing outward to the left, where the strip is mounted.

## Reproduction

`WORK` holds the grey July originals.

```sh
python scripts/ring-strip.py N088.jpg
python scripts/ring-strip-test.py N088.jpg
python scripts/two-surfaces.py WORK N088.jpg
python scripts/ring-strip-mesh.py N088.jpg X16.jpg
```

[The steep-view study](STEEP-VIEW.md) checks J015. [The red part of this strip](RED-STRIP.md) supplies one more angle, sensitive to how the sheet bent.
