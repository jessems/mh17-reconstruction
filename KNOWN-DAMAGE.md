# MH17 | Do our methods work on damage of known cause?

**The outline score prefers blocks even on holes made by bullets. In three of 15 selected angled tests, both tracings are over 50° from image vertical. [Only one of those three has a numeric exit speed](AXIS-CHECK.md). We withdraw the proposed size limit after [checking how the widths were calibrated](WIDTH-CHECK.md).**

[Example photographs](evidence/known-damage/examples.jpg) · [Each hole](evidence/known-damage/shape-only.csv) · [Direction results](evidence/known-damage/holes.csv) · [Sources](evidence/known-damage/sources.csv)

## The test material

- **Blocks.** In a [NASA test series](https://ntrs.nasa.gov/citations/20160000816), a hardened Inconel 718 block of 20.83 × 31.75 × 55.88 mm was fired at 3.2 mm sheets of 2024-T3 aluminium, square-on and at 31° and 45° from square-on. The earlier study selected 18 photographs with visible openings. That includes DB209, where the report records no full passage. The old footprint calculation used nominal zero roll for DB214 and DB227, whose rolls were unmeasured.
- **Rifle bullets.** John G. Avery’s [AGARDograph 238, PDF pages 18–19](https://archive.org/download/DTIC_ADA109290/DTIC_ADA109290.pdf#page=18) shows .30-calibre armour-piercing bullets fired through 2.3 mm 7075-T6 aluminium. We used the six holes it shows, from 827 to 2,550 feet per second.

Neither source has anything to do with MH17. For the blocks, two AI readers traced rotated tiles without labels, using the [same rule as before](RETRACE.md). Their outlines overlap by 95%. The bullet holes are solid black in the scan, so a simple threshold outlined them.

## Can the shape score name the object?

No. Here each family gets the true impact angle, and size is ignored.

| Hole made by | Round shape | The true block | Bow-tie | Mix of other blocks |
|---|---:|---:|---:|---:|
| Block, 18 holes | 70% | 85% | 84% | 86% |
| Bullet, 6 holes | 76% | 80% | 80% | 84% |

- **Blocks also win on bullet holes.** The mix beats the round shape on four of six. Only the fastest square-on shot, which left a clean round hole, and by a hair the 40° shot favour round.
- **The wrong blocks win on block holes.** A mix of three blocks that were never fired scores as well as the real one.
- **The bow-tie is not distinguishable** from a plain block of the same overall size.

Flexible shapes can turn to fit any ragged hole. A higher overlap for small-element sets on MH17 is therefore not evidence of what made the openings.

When the fit must also find the flight direction and uses real sizes, as in the [MH17 study](PROFILE-ORIGIN.md), the true block scores 81% to 84%. The mix scores 85% to 87%. The fit with the true block puts the flight square-on, 31° and 45° away from the real direction.

## Does hole size say anything?

We had proposed a minimum ratio of 0.92 between hole width and object width from 24 examples. **That inference was wrong.** In the original [shape table](evidence/known-damage/shape-only.csv), the column named `narrowest` divides by the width of the block on the 18 NASA rows. On the six bullet rows it divides by the width of a different printed hole. Those ratios cannot be pooled.

[Measuring the ruler on each NASA photograph](WIDTH-CHECK.md) puts the smallest ratio near one in this particular set. It provides no general bound. On the MH17 panel we can ask how the count changes with a [chosen width threshold](index.html#/story/width-check). We cannot use these tests to rule out a particular object.

## Does the long axis give the flight direction?

The fixture in [the NASA report](https://ntrs.nasa.gov/api/citations/20160000816/downloads/20160000816.pdf#page=7) tilts about a horizontal axis. A path along the barrel therefore projects along the panel’s long dimension. The test assumes that dimension is vertical in the photograph. We take the acute angle between that line and the long axis of the area inside the outline. Reversing a line leaves the angle unchanged.

We left out three nearly square-on tests with tilts at or below 1°. There is little or no projected direction in those cases. For the other 15, the [two traces of each exposure](evidence/known-damage/holes.csv) give the following results.

| Tests | Count | Reader C | Reader D |
|---|---:|---:|---:|
| Closest group | 8 | 0.3°–6.8° | 0.6°–7.1° |
| Middle group | 4 | 18.0°–21.3° | 15.3°–20.3° |
| DB209 | 1 | 54.6° | 61.1° |
| DB223 | 1 | 57.4° | 51.5° |
| DB224 | 1 | 88.3° | 87.7° |

The groups describe gaps in this sample. The mean errors are 20.4° and 20.1°. Uniformly random axes would average 45°. The largest misses recur even with a second tracing. In DB224 the two readers outline almost the same area, yet the long axis is almost perpendicular to the reference. A [pattern across many openings](PREDICTION.md) is worth testing. We cannot convert these 15 examples into a calibrated uncertainty for one MH17 feature.

A [new measurement of both faces](AXIS-CHECK.md) includes all 34 panels, separates the different exit records and changes the rule for finding an edge. The large errors are sensitive to those choices.

## Which way do the edges bend?

NASA measured the sheet after four of the angled shots that we checked, DB217, DB221, DB223 and DB224. In all four, the sheet around the hole was pushed away from the shooter on both measured sides. The side that moved further was the upstream side in two shots and the downstream side in the other two. A lopsided rim therefore does not show which way along the surface the object went.

The [MH17 panel](RIM-RELIEF.md) has openings with raised edges and others with sunken ones. These four shots offer no example of raised edges facing the shooter. That does not settle which side the MH17 objects came from, because faster impacts and later bending can lift an edge too.

## What this does not show

- The tests cover specific materials, thicknesses, objects and speeds. We have no measured speed for the MH17 contacts and no comparison here with tearing in the absence of impact.
- Each panel supplies one measured photograph. Repeated tracings share the same pixels. The bullet sample is small.
- For DB199 we selected the right-hand image, the side without the dot pattern. The rest use the left-hand image. This selection is recorded in the [image list](reproduction/widths/blocks.csv).

## Reproduction

For the [width audit](WIDTH-CHECK.md) use `python reproduction/run.py controls --fetch --check` after installing [its requirements](reproduction/requirements.txt). For this earlier shape comparison use the same two PDFs and the saved anonymous tile tracings [C](reproduction/widths/readings/readerC.json) and [D](reproduction/widths/readings/readerD.json). The older scripts write into `evidence/known-damage`. Work on a copy.

```sh
python -m pip install -r reproduction/requirements.txt opencv-python-headless==5.1.0.95 shapely==2.2.0
python reproduction/sources.py NASA AGARD --fetch --cache WORK/inputs
mkdir -p WORK/pdf
cp WORK/inputs/NASA.pdf WORK/pdf/nasa_oblique.pdf
cp WORK/inputs/AGARD.pdf WORK/pdf/ADA109290.pdf
python scripts/known-damage.py extract WORK
python scripts/known-damage.py tiles WORK
python scripts/known-damage.py score WORK
python scripts/known-damage.py bullets WORK
```

The [traced outlines](evidence/known-damage/outlines.json) are kept in millimetres.
