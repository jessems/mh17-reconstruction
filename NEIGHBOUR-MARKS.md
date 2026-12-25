# MH17 | Do the small marks continue on other pieces?

**We cannot show that they do. The best hangar photograph sees the side pieces too edge-on to measure, and on a second piece of outer skin the small specks look like mud and point in many directions.** That second piece does carry long gouges lying close to parallel.

> **Later result.** The [seven N007 gouges](GREY-SKIN.md) are on the roof above the right windscreen. Their slopes are a separate test from the small specks.

[Gouges in six photographs](evidence/neighbour-marks/gouges.jpg)

## The hangar photograph failed its control

The sharpest front view shows the roadside panel in place, next to the left side window. If it could measure small marks, it should recover the panel's known slope of 155°. It gave 2°.

The camera sees that surface at about 75° from square, which stretches every mark roughly four times along the aircraft. The left window gives 2° as well, and so do the right window, right skin and roof, to within 3°. That agreement comes from the viewpoint, not the damage. [Table](evidence/neighbour-marks/hangar-regions.csv)

The left front window is seen better, at 56°. Its 17 long marks show no shared direction. The nose skin, at 40°, has 18 with a weak one. Neither is enough to use.

## A second piece of skin

Photographs from 10 November 2014 show pale grey outer skin close up. We do not know where it belongs on the aircraft.

Its round fasteners correct the camera angle: each head should be a circle. When a head was left out and predicted from the others, its length-to-width ratio fell from 1.85 to 1.30. A perfect correction would give 1.00, so angles here are approximate. [Table](evidence/neighbour-marks/fasteners.csv)

### The small specks do not share a slope

| Measure | Roadside panel | November skin, seven photographs |
|---|---:|---:|
| Alignment of long small marks (1 is perfect) | 0.64 | 0.20 to 0.43 |

These specks look like dried mud. Their weak preferred angle changes from photograph to photograph. N082 and N014 show the same three paint chips, yet the specks lie 83° from them in one and 48° in the other. [Table](evidence/neighbour-marks/second-skin.csv)

So the program that found the roadside marks also finds mud. Finding many small dark marks means little. What sets the roadside panel apart is that its marks line up.

### The long gouges do

We marked long gouges and torn openings by hand, then corrected for the camera angle.

| Photograph | Marked | Alignment | 95% of random sets fall below |
|---|---:|---:|---:|
| N007 | 7 | 0.98 | 0.64 |
| N011 | 6 | 0.91 | 0.69 |
| N015 | 7 | 0.85 | 0.65 |
| N060 | 4 | 0.99 | 0.84 |
| N014 | 4 | 0.99 | 0.85 |
| N082 | 3 | 0.99 | 0.93 |

N007 and N011 show three of the same gouges beside a seam. Their angles to the seam should match between the two.

| Gouge | N011 | N007 |
|---|---:|---:|
| A | 52° | 45° |
| B | 48° | 46° |
| C | 24° | 33° |

A and B repeat well. C is rougher but within its error range. [Table](evidence/neighbour-marks/gouges.csv)

## Limits

- **Parallel gouges do not identify a cause.** Fragments could leave them, and so could sliding along the ground.
- One reader chose the gouges and was looking for long ones. That favours alignment, and the random comparison does not allow for it.
- Some marks in N014 and N082 are missing paint, not gouged metal. The three in N082 are also in N014.
- The photographs may show more than one piece, so angles are only compared within one photograph or beside the same seam.
- The metal is bent. A few fasteners cannot capture every curve.

## Reproduction

```sh
python scripts/neighbour-marks.py X16.jpg
python scripts/second-skin.py FOLDER
```

`X16.jpg` is the original of the front hangar photograph. `FOLDER` holds the seven November originals, named `N007.jpg` and so on.

[Follow the match to the roof and test the nearby point](GREY-SKIN.md).
