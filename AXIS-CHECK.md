# MH17 | Does the long axis follow the path?

**Sometimes the longest direction across a dark opening is far from the projected approach, even when a solid object went through. A visible opening can also remain when the object failed to get through.** Those two problems affect attempts to work backwards from an MH17 photograph.

[Compare both faces of 34 panels](index.html#/story/axis-check) · [Test records](evidence/axis-check/tests.csv) · [All six cutoffs](evidence/axis-check/paired.csv) · [Earlier tracings](evidence/axis-check/tracings.csv) · [Group counts](evidence/axis-check/selection.csv)

## An experiment we can check

Take one sheet of metal where the experimenters recorded what struck it, the mounting angle and what came out. Cover that information. If we used just the photographed shape, would its widest spread point along the approach projected onto the sheet?

We used [Ruggeri and colleagues, NASA/TM–2015-218484](https://ntrs.nasa.gov/citations/20160000816), a separate laboratory series. The photographs on [PDF page 79](https://ntrs.nasa.gov/api/citations/20160000816/downloads/20160000816.pdf#page=79) show the two faces of DB223. Compare the photographs with [Table 1, PDF page 8](https://ntrs.nasa.gov/api/citations/20160000816/downloads/20160000816.pdf#page=8). The row gives a measured exit speed. At a brightness cutoff of 75 the selected patches have axes **59.0° and 62.6° from vertical**. Two earlier AI readers traced the same left photograph, giving 57.4° and 51.5°. Four readings here represent **one physical test**.

Why vertical? The [fixture description, PDF pages 6–7](https://ntrs.nasa.gov/api/citations/20160000816/downloads/20160000816.pdf#page=6) gives a horizontal rotation axis across the short dimension. Project a line along the barrel onto a tilted panel and it runs along the long dimension of the sheet. We assume this is vertical in the photographs. The crop, upright labels and ruler cards cannot independently establish the orientation of the fixture. We have no calibration for camera tilt or rotation. All measured angles below refer to **image vertical**, and the physical interpretation depends on that assumption. Reversing either axis makes no difference.

## Three ways of selecting the same experiments

We extracted **all** 34 pairs, including tests where the object stopped. Nine panels were within 1° of square to the nominal path. Its projection there is zero or very short, so we leave these out of directional comparisons. The 25 tilted panels include ten outside the earlier sample. The reported outcome describes full passage of the object, a different question from whether a hole is visible.

| Tilted panels selected | Tests | Both faces below 22° | Both above 50° | Which exceeded 50° on both faces |
|---|---:|---:|---:|---|
| Visible opening in the earlier study | 15 | 10 | 3 | DB209, DB223, DB224 |
| Full passage reported | 14 | 10 | 2 | DB223, DB224 |
| Exit speed given as a number | 12 | 9 | 1 | DB223 |

These counts use the same cutoff of 75 throughout. The 22° and 50° splits come from gaps in the earlier readings. Both the cutoff and the splits are exploratory. The earlier [two readings of one face](KNOWN-DAMAGE.md) fall below 22° in 12 of 15 and above 50° in three. Restrict those readings to numeric exits and the counts become 11 and one of 12.

- [DB209, page 41](https://ntrs.nasa.gov/api/citations/20160000816/downloads/20160000816.pdf#page=41) has a visible hole. The block did not fully pass through according to Table 1. In [DB200, page 22](https://ntrs.nasa.gov/api/citations/20160000816/downloads/20160000816.pdf#page=22) the block lodged. The program still finds 49,622 and 28,209 connected dark pixels at 75.
- DB214 has passage recorded but no numeric exit speed. [DB224, page 82](https://ntrs.nasa.gov/api/citations/20160000816/downloads/20160000816.pdf#page=82) has an exit described in words. The axes there are 85.0° and 89.2° from vertical at 75. The rolled metal is visible. Try moving the cutoff from 60 down to 45. On the right the selected area shrinks from 31,997 to 4,649 pixels and the angle changes from 88.8° to 1.7°.
- [DB221, page 73](https://ntrs.nasa.gov/api/citations/20160000816/downloads/20160000816.pdf#page=73) shows why a long axis can be poorly defined. At 75 the left patch has a ratio of only 1.017 between the spreads in its two principal directions. The pixel calculation gives 50.0° after rounding, just under 50° before rounding. The traces give 21.3° and 15.3°.

| Cutoff, pixel value strictly below | 45 | 60 | 75 | 90 | 105 | 120 |
|---|---:|---:|---:|---:|---:|---:|
| Both faces exceed 50°, 14 reported passages | 0 | 1 | 2 | 1 | 1 | 1 |
| Both faces exceed 50°, 12 numeric exits | 0 | 0 | 1 | 0 | 0 | 0 |
| DB223 left, degrees | 43.1 | 56.6 | 59.0 | 45.7 | 47.2 | 49.5 |
| DB223 right, degrees | 32.8 | 38.1 | 62.6 | 66.8 | 67.2 | 65.9 |

The count of large misses in the strict group changes with the cutoff. It would be misleading to quote a universal failure rate. The cameras, tears, folds and object orientations vary, and even the two faces can show different boundaries. Brightness selects shadows, dark background and printed dots as well as openings. At high cutoffs some selections reach a photo border. The program keeps those failures visible.

## A pencil-and-paper check

For a circular rod sweeping straight through a flat plane, the footprint stretches in the projected direction of travel. Now try a rectangular cross-section. Turn the test block through 90° about its length so its 31.75 mm side lies across the slope. The 20.83 mm side along the slope stretches to 20.83 / cos(30.6°), about 24.2 mm. The footprint is still longer **across** the path. This counterexample needs no tearing or photographic error.

For other rolls the program rotates the rectangle, stretches the vertical coordinate by 1 / cos(tilt), then takes the long axis of the resulting area. This idealisation ignores pitch, yaw, sheet thickness and deformation. It gives 82.5° for DB223, but also 78.8° for [DB207](https://ntrs.nasa.gov/api/citations/20160000816/downloads/20160000816.pdf#page=37), where the two patches are only 1.6° and 1.5° from vertical at 75. The ideal shape cannot correct a measured angle. For DB214 and DB227 we leave unmeasured rolls blank. The older shape model used the nominal roll for those two.

## Repeat from the public PDF

Run these commands from the project directory with Python 3.11 in a new environment. The first analysis needs only the report and the programs. The optional comparison additionally reads the archived outlines and their tile transforms.

```sh
python -m pip install -r reproduction/requirements.txt
python reproduction/run.py axis --fetch --check
python reproduction/run.py axis --cache-only --traces --check
```

1. [The extractor](reproduction/axis/measure.py) verifies the input through the [source register](reproduction/sources.json), reads the table, then finds pairs of embedded images by their dimensions and the test identifier on the page. Left and right always mean printed position. The earlier readers used the face without the dot pattern, on the right for DB199.
2. Convert each full-size photograph to 8-bit grey with Pillow. Join adjacent pixels below the cutoff, including diagonal neighbours. Keep the largest connected region across the whole photograph. Equal areas would favour the first in reading order. No one supplied a rectangle around the damage.
3. Subtract the average pixel position and find the direction of greatest mean squared spread. With horizontal x to the right and vertical y down, the angle from horizontal is half of atan2(2 cov(x,y), var(x) − var(y)). Fold into 0° to 90° from vertical. The displayed length-to-width ratio is the square root of the larger variance divided by the smaller. Line length is for display.
4. Inspect [all 408 measurements](evidence/axis-check/components.csv) and the [exact selected pixels](evidence/axis-check/masks.json). Each entry in that file is a base64 PNG crop in table order, with its top left given by the row. The photographic previews are reduced separately. The [second implementation](reproduction/axis/verify.py) labels horizontal runs, adds integer moments and checks every area and angle plus the displayed masks.
5. With `--traces`, [undo each tile transform](reproduction/axis/annotations.py) and integrate area moments over triangles of the polygon. The 30 angled readings agree with the earlier [direction table](evidence/known-damage/holes.csv) to its printed precision. This checks arithmetic on existing choices of edge. Nobody has independently retraced an MH17 opening in this step.

## What follows for MH17?

It is useful to ask whether an orientation measured on one piece predicts another. Those [tests of the panel](PREDICTION.md) remain comparisons of surface patterns. A successful prediction alone cannot establish a material path or an origin in space. A physical direction would be better constrained by matching two contacts at known separation or by measurements of the same event from another source. This separate test series gives no incident speed, object identity, direction of travel or distance for MH17.
