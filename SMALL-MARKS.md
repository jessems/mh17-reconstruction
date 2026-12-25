# MH17 | Do the small streaks point the same way as the openings?

**Broadly, yes. We measured 1,219 small marks that repeat between photographs. The long ones share a slope, running from high at the front to low at the back, and most openings follow it.** We do not know what made the small marks.

[See the marks on two photographs](evidence/small-marks/marks.jpg) · [Close-up of the front and rear](evidence/small-marks/close-up.jpg) · [Every mark](evidence/small-marks/marks.csv)

## Are they real?

A program picked out small dark marks on the pale paint in three original roadside photographs. It measured each one on the panel's surface, correcting for the camera angle. We kept marks found at the same place, within 5 mm, in at least two photographs.

| Photographs | Marks matched | Angle difference, long marks | Same test with the pattern shifted 2 to 5 cm |
|---|---:|---:|---|
| J007 and J012 | 902 | 3.0° | 177 matches, 31° |
| J007 and J015 | 505 | 5.3° | 105 matches, 29° |
| J012 and J015 | 377 | 4.6° | 84 matches, 31° |

The length-to-width ratio repeats too, with a rank correlation of 0.67 to 0.80. After shifting it is under 0.05. [Table](evidence/small-marks/repeat.csv)

## Which way do they lie?

Take the 471 marks over 2.2 times as long as they are wide. Their shared line slopes down towards the tail, about 25° below the aircraft's length. Of these, 61% lie within 20° of it. Random angles would give 22%.

That line was then compared with 22 openings on the panel, none of which were used to find it. The openings miss it by a median of 19° and an average of 21°. Random angles would average 45°. P01, P12, V1 and E01 miss by more than 40°. [Table](evidence/small-marks/openings.csv)

A line has no arrow. The marks fit travel down and back, or up and forward.

## Do they change along the panel?

At the very back, marks are longer and better aligned. The typical ratio is 2.6 there and 1.8 at the front. [Table](evidence/small-marks/along-panel.csv)

This looked like a spray hitting the front squarely and skimming the rear. **That idea did not pass its test.** One ratio everywhere predicted hidden areas slightly better than a shared point or parallel paths did. A smooth change along the panel did better than all three, but it says nothing about the cause.

## A second piece

A strip beside the nose ring has [similar streaks running almost straight up and down](RING-STRIP.md). One set of parallel paths does not explain both.

## Limits

- **The cause is unknown.** Fragments, burnt residue, paint chips, dirt, airflow and rubbing could all leave small dark marks. A shared slope does not choose between them.
- **Mud can look the same.** On [another piece](NEIGHBOUR-MARKS.md) the same method mostly found mud specks. Those were much less aligned, 0.20 to 0.43 against 0.64 here.
- The marks were chosen by brightness and shape. Some will be chips, fasteners or stains.
- Only pale paint was searched. The red and blue bands and areas near large holes were left out.
- The openings and small marks share one panel and one placement, so an error there affects both.
- The settings were chosen while looking at these photographs.

## Reproduction

`WORK` holds the grey originals of J007, J012 and J015.

```sh
python scripts/small-marks.py WORK
python scripts/spray.py WORK
python scripts/small-marks-check.py WORK
```

**Next question:** the slope seems to change slightly across the panel. [Do the marks fan out from a nearby point?](NEAR-POINT.md)
