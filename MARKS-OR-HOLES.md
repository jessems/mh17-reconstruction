# MH17 | Which came first, the small marks or the openings?

**We cannot tell from these photographs.** Marks are about as common beside the openings as elsewhere, but the raised edges are too low to have sheltered many. Areas that appear to be exposed inside three openings give no clear answer either.

![Dark spots found on the metal inside three openings, and around them](evidence/marks-or-holes/under-layer.jpg)

*Orange outlines the metal showing inside each opening. Red circles are dark spots found by the program. Photograph J009: Jeroen Akkermans, 23 July 2014, cropped.*

## Why the order matters

If the [small marks](SMALL-MARKS.md) and the openings were made together, one cause might explain both. We looked for an order that does not depend on the [nearby point](NEAR-POINT.md).

## Looking at the edges

We viewed 22 panel openings in the sharpest photograph that sees each one well. We found no streak that clearly runs unbroken over a bent edge, and none clearly cut by one. Most edges are only a few pixels wide.

## Looking for shelter

If raised edges were there first, they should have shielded the metal just behind them. We counted marks 3 to 15 mm from 15 openings, beyond each end and along the sides. We then slid the same shapes to unbroken metal nearby.

| Marks per area | Openings | Unbroken metal, usual range |
|---|---:|---:|
| Upper front end against sides | 1.22 | 0.66 to 1.36 |
| Lower rear end against sides | 0.88 | 0.64 to 1.35 |
| Upper front end against lower rear end | 1.39 | 0.64 to 1.66 |

Nothing stands out. But this test could not have found much. The [measured edges](RIM-RELIEF.md) would hide only 1% to 6% of the marks at the ends. The count would notice a loss of half the marks about 83% of the time, and a loss of 30% only 45% of the time. **Finding no shelter therefore says nothing about the order.** [Table](evidence/marks-or-holes/shelter.csv) · [Each opening](evidence/marks-or-holes/openings.csv)

## Looking at material visible inside the outlines

At T01, T02 and H2 we selected areas that look like material exposed behind a torn edge. This is an assumption in the following test. The [five-view check at T02](LAYER-CHECK.md) shows a difference in depth across the opening. It leaves the attachment of the green patch open. If the areas really were shielded before a tear, marks on them could help establish an order. To the eye they look clean.

The count disagrees. We compared it with the same shapes slid over nearby skin.

| Opening | Dark spots found | Expected from the skin | Chance of so few |
|---|---:|---:|---:|
| T02 | 9 | 6.5 | 77% |
| T01 | 7 | 4.8 | 77% |
| H2 | 1 | 7.3 | 12% |
| Total | 17 | 18.6 | |

Only H2 looks clean, and one patch of skin in eight is as clean by chance. A stricter setting finds 7 spots against 14 expected, and a looser one 22 against 23. The answer depends on the setting, so we draw none. [Table](evidence/marks-or-holes/under-layer.csv)

## Limits

- The three exposed patches together cover about 5 square centimetres.
- The program cannot tell a small mark from dirt, scratches or torn metal. The spots on T01 and T02 may be any of these.
- The metal underneath is darker and may carry other paint. A hit there could look different or not show.
- The red and blue paint is too dark for the mark finder, so openings there add little or nothing.
- The openings need not all have the same age.

## Reproduction

`WORK` is the folder used by `steep-view.py`.

```sh
python scripts/marks-or-holes.py WORK N088.jpg
python scripts/under-layer.py WORK
```

**What would settle it:** a close photograph of a raised edge at about 0.05 mm per pixel, lit from the side. That is roughly twice as sharp as our best view of these openings.
