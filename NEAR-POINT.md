# MH17 | Do the small marks fan out from a nearby point?

**Not reliably. A point about 1.8 m away fits the combined angles, but it disappears when the same marks are measured in photograph J015.** We do not adopt it.

> **Later result:** a [second piece of the cockpit](RING-STRIP.md), not used here, has streaks where this point predicts them, to about 1°. Parallel paths miss by 64°. J015 disagrees [mostly because of its steep view](STEEP-VIEW.md), and the marks it could barely reach lie on [creased metal](REAR-CREASE.md). It is open again rather than ruled out.

A [third surface](GREY-SKIN.md) now tests both versions of the point. They predict the angles of seven roof gouges, but only the refitted point comes close to reaching the outside of the roof.

## What first looked convincing

We hid one area of the panel at a time and predicted the angles of its [small marks](SMALL-MARKS.md). Higher scores are better.

| Model | Score on hidden areas |
|---|---:|
| Shared point | 413.6 |
| Slope that changes smoothly, no physics | 410.6 |
| One fixed slope | 376.4 |
| Parallel paths | 373.8 |

The point beat parallel paths in six of eight areas. Its fitted position was close to the cockpit, 1.8 m from the panel's centre. [Table](evidence/small-marks/models.csv)

Two warnings were already there. A smooth change with no source did about as well. And a distance that short would be a striking claim to rest on one bent sheet.

## What broke it

We took marks seen in two photographs and used the angles from one photograph, then the other. The marks are identical, so the answer should be too.

| Same marks | Angles from | Gain over parallel paths | Distance of the point |
|---|---|---:|---:|
| 544 | J007 | 21.1 | 1.5 m |
| 544 | J015 | −0.1 | 63 m, effectively parallel |
| 396 | J012 | 15.1 | 1.5 m |
| 396 | J015 | 1.3 | 4.7 m |

J007 and J012 agree with each other. J015 does not see the fan. [Table](evidence/small-marks/same-marks.csv)

The slopes themselves differ. Over the 544 shared marks, J007 has the angle turning by 17° per metre towards the tail and 30° per metre upwards. J015 gives 6° the other way and 12°. The panel is only about a metre long, so a camera or sheet error of several degrees is enough to matter.

## Could an error create a point?

We simulated marks with known sources and added a slowly wandering angle error, eight runs each.

- With no such error, the method works. A source at 1.8 m came back at 1.6 to 2.1 m, and parallel paths never gained more than 3.
- With a 5° error, parallel paths gained up to 9, and a source 5 m away gained up to 35.
- With a 10° error, parallel paths gained up to 73. The real gain was 35.

So the gain needs a real fan or a regional angle error of about 5° to 10°. The photographs' disagreement means we cannot exclude an error. [Table](evidence/small-marks/simulations.csv) · [Other splits of the data](evidence/small-marks/trials.csv)

The openings do not settle it. The point misses their long axes by 20.5° on average and parallel paths by 21.4°.

## What survives

The marks' [shared slope](SMALL-MARKS.md) does not depend on the photograph. For 190 long marks seen in all three, the average slope is 153°, 155° and 160°, a spread of 7°.

## Limits

- We have not found out which photograph is right. J015 views the front of the panel at a steep angle, while J007 and J012 view the rear that way.
- Distances assume the marks lie along straight paths. We have not shown that.
- The bent panel is placed as one rigid piece.

## Reproduction

```sh
python scripts/spray-break.py WORK
python scripts/spray-pairs.py WORK
```

**Next question:** [do the same small marks appear on neighbouring pieces](NEIGHBOUR-MARKS.md), and with the same slope? Marks on a surface facing another way could separate a spray from rubbing or airflow, and would give far more leverage on direction than this one panel.
