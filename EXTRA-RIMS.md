# MH17 | Six more openings on the recovered panel

[See all nine on the aircraft](rims.html) · [Tour stop 4](progress.html#openings) · [Original three](ORIGIN.md) · [Earlier paired point checks](REPEAT.md) · [Photo register and hashes](evidence/repeat/sources.csv)

We now have three hand-drawn photo outlines for each of six additional openings on the same detached piece. The earlier [depth study](REPEAT.md) used selected points on these openings. Its S1 and S2 are the opening below P10 and P11. We counted each once. The large torn gap remains a separate [edge study](EDGE-DEPTH.md).

Choose an ID, **Inspect photo**, then J012 or J015. **Compare projection** draws the predicted J007 boundary in dashed teal over the gold hand trace. **Hide mark** reveals the photograph. At aircraft scale the marker indicates the selected centre. **All nine** and **Detail** show the transferred contours.

## How closely does a flat patch reproduce the other views?

The percentages measure the area shared by the projected and hand-traced regions divided by their combined area. The two misses are distances between area centroids in native image pixels. Each photo link opens the original-resolution crop from Jeroen Akkermans’ 23 July 2014 photographs.

| Opening | J007 source | J012 overlap | J015 overlap | Miss in J012 / J015 |
|---|---|---:|---:|---:|
| [H1](progress.html#h1) | [Upper opening](evidence/repeat/high-J007.png) | [80.4%](evidence/repeat/high-J012.png) | [47.6%](evidence/repeat/high-J015.png) | 0.86 / 4.88 |
| [H2](progress.html#h2) | [Broad upper notch](evidence/repeat/high-J007.png) | [93.5%](evidence/repeat/high-J012.png) | [83.4%](evidence/repeat/high-J015.png) | 1.21 / 2.25 |
| [V1](progress.html#v1) | [Vertical opening](evidence/repeat/side-J007.png) | [77.7%](evidence/repeat/side-J012.png) | [55.8%](evidence/repeat/side-J015.png) | 2.85 / 7.00 |
| [V2](progress.html#v2) | [Jagged neighbour](evidence/repeat/side-J007.png) | [80.0%](evidence/repeat/side-J012.png) | [66.1%](evidence/repeat/side-J015.png) | 2.70 / 7.63 |
| [R1](progress.html#r1) | [Paint boundary](evidence/repeat/paint-J007.png) | [78.7%](evidence/repeat/paint-J012.png) | [58.7%](evidence/repeat/paint-J015.png) | 1.17 / 6.84 |
| [R2](progress.html#r2) | [Red panel](evidence/repeat/paint-J007.png) | [84.7%](evidence/repeat/paint-J012.png) | [46.5%](evidence/repeat/paint-J015.png) | 1.77 / 12.59 |

**All six overlap less in the oblique J015 view.** H2 has the most consistent overall outline despite ambiguity about the [small lower notch](REPEAT.md). R2 shows a bright strip along its lower edge in J015 and the largest centre miss. Changes in visibility, non-flat edges, camera alignment and judgement about where the rim ends can all affect the result. [PHOTO-138](INCONSISTENCIES.md) records this. Overlap is a descriptive comparison, with no assigned probability.

## Method and limits

1. I traced the [visible boundaries](src/extra-rims.json) separately after looking at all three views. I followed the apparent rim around material visible inside it, excluding neighbouring fasteners and thin cracks. These choices are especially uncertain at H1 and V2. The vertices are independent samples along each boundary. They have no point-to-point correspondence between views.
2. For each region, the [local reference plane](evidence/repeat/geometry.json) comes from surrounding photo landmarks. I corrected each J007 vertex ray for lens distortion, intersected it with this plane and projected the result through the existing J012 and J015 cameras. The tests share camera fits and reference marks with the earlier work. Neither view is a blind test.
3. I compared the polygons at eight samples per native pixel along each dimension. [Full projections](evidence/extra-rims/model.json) and [measurements](evidence/extra-rims/checks.csv) retain the numerical results. The viewer rounds projection coordinates to the nearest pixel and compresses the photo crops.
4. The [aircraft placement](evidence/extra-rims/placement.json) takes the J007 polygons through the original H03 transformation, then moves each point laterally to the left shell. This is an imposed contact. The original three used their own local surface normal. The seven alternate centres show the effect of leaving out each window landmark. They exclude other uncertainties.

**A location conflict remains.** Lateral rays at the centres and all 36 vertices of H1 and H2 meet a schematic window guide, although the recovered piece shows metal there. The offsets at the centres are about 26 mm to the guide. The [airframe model](src/airframe-model.mjs) deliberately offsets its schematic glazing by 25 mm. This distance is a modelling choice. The viewer hides the guides when examining the group and the upper pair. The opening locations have not been moved to avoid that conflict. See [PHOTO-139](INCONSISTENCIES.md).

We have yet to verify a second contact for any of the new openings. The original three-hole axis study is unchanged. Nine marked openings cannot establish nine impacts.

## Reproduce

Run `python scripts/extra-rims.py` from the project root with NumPy, OpenCV, SciPy and Pillow. The [script](scripts/extra-rims.py) checks the native crops against the archived hashes. Then run `node scripts/build.mjs` to rebuild the [trial placement](scripts/extra-locations.mjs), standalones and workspace. Run `node scripts/check-progress.mjs` with @napi-rs/canvas to test the tour, finder and photo controls.
