# MH17 | Was the rear of the panel bent after it was marked?

**If the small marks came from the nearby point, yes.** The metal has a real crease near its rear edge, and undoing it lets the point reach the marks there. We cannot date the crease without assuming the point, and this test gives no new evidence for the point itself.

![The creased band in J015, with small marks per square decimetre](evidence/rear-crease/band.jpg)

*The shaded band is where the metal turns away. The numbers are small marks per square decimetre. Photograph: Jeroen Akkermans, 23 July 2014, cropped.*

## The metal is creased

[The last study](STEEP-VIEW.md) found many marks near the rear edge of the roadside panel where the [nearby point](NEAR-POINT.md) could barely reach. We looked at the shape of the metal there.

Going towards the tail, the direction the skin faces should change smoothly. Near the rear edge it does not:

| Metres behind the nose | 2.86 | 2.94 | 3.02 | 3.10 | 3.18 |
|---|---:|---:|---:|---:|---:|
| Degrees turned towards the nose | 27 | 25 | **14** | 21 | 34 |

The band runs from top to bottom. It makes the sheet hollow just behind it, while intact cockpit skin bulges outward. Two random halves of the measured 3D points show it, as do points seen by J015 and points not seen by it. [Table](evidence/rear-crease/crease.csv)

## Undoing the crease

We replaced the rear of the panel with three guesses at its earlier shape, turned the marks with the metal, and repeated the hidden-area test.

| Shape of the rear | Marks facing away from the point | Typical angle from square in the band |
|---|---:|---:|
| As measured | 105 | 85° |
| Smooth curve through the whole panel | 1 | 78° |
| Smooth curve from the front part only | 0 | 74° |
| Maker's outline drawing | 5 | 77° |
| Control: bent as far the wrong way | 103 | 92° |

The first column hides the area and refits the point. The second uses the point as first published. So the objection from the last study depends on the crease. [Table](evidence/rear-crease/surfaces.csv)

Slopes alone do not favour either shape. The point scores 734 with the crease and 731 to 733 without it.

## Were the marks there first?

If the crease came first, marks from the point should be scarce where the metal turns away and common just behind it. A real spray would hardly change by itself over 10 cm.

The opposite is true. J015 shows 21 to 23 marks per square decimetre in front of the band and 43 to 52 inside it. J014 shows 10 to 19 and 33 to 37. [Table](evidence/rear-crease/density.csv)

| Pattern | Mismatch, J015 | Mismatch, J014 |
|---|---:|---:|
| Point, metal already creased | 306 | 242 |
| Point, metal still smooth | 86 | 75 |
| Marks spread evenly, no source | 40 | 40 |

Lower is better. A point acting on creased metal fits very badly. **But spreading the marks evenly beats the point in both cases.** So density does not support the point. It only says that the point and an earlier crease do not go together.

## What this changes

- The marks near the rear edge no longer rule against the point.
- The point is still open. It fits the slopes about as well as a smooth change with no source, and misses the [second piece](RING-STRIP.md) by about 6° when refitted from good views.
- If the point is right, this part of the panel was marked before it creased. That would be our first clue to an order of events, but it depends on the point.

## Limits

- J014 and J015 show largely the same marks, so they check the counting and not the pattern.
- Paint brightness varies across the band and may affect how many marks are found.
- We changed only the rear of the panel. The rest may have bent too.
- The maker's drawing gives a nominal shape, not this aircraft's exact skin.
- We assume straight paths from a single point. Marks from rubbing or airflow would not care which way the metal faced.
- What made the marks is still unknown.

## Reproduction

```sh
python scripts/rear-crease.py WORK N088.jpg
python scripts/crease-density.py WORK
python scripts/rear-crease-figure.py WORK
```

**Next question:** [which came first, the small marks or the openings](MARKS-OR-HOLES.md)? Many openings have raised or sunken edges. If the marks continue unbroken over those edges, they were there first. If they stop or bend beside them, the openings were.
