# MH17 | Did the marks look the same later that day?

**The same three positions can be found in another field photograph. Two contain small green patches. The hook stays dark.** That is a check on what the marks looked like on the ground. The photographs alone leave open whether we see through a gap, into a fold, or light reflected by material inside.

[Compare nine views](index.html#/story/later) · [Public files and hashes](evidence/later-check/sources.csv) · [Repeat this test](index.html#/reproduce/later)

**Follow-up.** [Can both views show one point through the slot?](SHARED-POINT.md) Try [the same slot and a deliberately different pairing](index.html#/story/shared).

## Look before measuring

Find the large hook on the left, then the smaller mark just below, then the slot to the right. We call these P10, Below P10 and P11. The position of the torn edge and the bright area beside the slot help with orientation.

| Early close-up [J012](https://www.flickr.com/photos/jeroenakkermans/14542021030/) | Long-lens view [J016](https://www.flickr.com/photos/jeroenakkermans/14542022738/in/album-72157645471359080) |
|---|---|
| ![Hook, lower mark and slot in J012](evidence/later-check/J012.png) | ![Dark hook and two green areas in J016](evidence/later-check/J016.png) |
| 23 July 2014, 13:53:34 | 23 July 2014, 15:39:04 |

The EXIF clocks differ by **1 hour 45 minutes 30 seconds**. They record camera times with no external check of clock accuracy. Both files are 4608 × 2592 pixels. Their lens settings are 4.1 and 38.6 mm. The second photo shows the sheet in the distance, near the edge of a foreground obstruction. The quoted focal lengths describe the camera. They give no distance to the sheet on their own.

In the [larger crop of J016](reproduction/later/photos/J016.png) follow the sloping sill from left to right. Find the loose loop, two large openings above it on the right, the red paint boundary and the pair of small marks where that boundary meets the far edge. Compare these with [J015](reproduction/rear/photos/J015.jpg). The foreground hides much of the other half. A frame taken 14 seconds later, [J011](https://www.flickr.com/photos/jeroenakkermans/14542022718/in/album-72157645471359080), shows part of the same sheet. [Inspect the blur](reproduction/later/photos/J011.png). We could not reliably read three separate positions there.

## Can the larger pattern predict the three positions?

We saw the marks before building this test. It is a retrospective check. **The three readings in J016 stay out of the camera fit and the correction.** No earlier aircraft placement, impact direction or proposed cause goes in.

1. Use 13 features across five earlier photographs to solve for the cameras and points. These are the [same 2D readings](reproduction/rear/points.csv) as in the [rear-view study](REAR-CHECK.md). The three marks are absent from that set of 13. Fit each target separately from its outlines in J007, J012 and J015. The main point is the centre of area of trace A. A centre can move when the visible edge changes.
2. Use 17 [other readings in J016](reproduction/later/readings.csv) to solve for the long-lens camera. The lens label gives 216 mm on a 35 mm camera. Assuming a 36 mm frame width gives 27,648 pixels of focal length. The sensor centre is assumed to be the image centre. Try different lens settings below.
3. Project the three positions. Measure error in **native J016 pixels**. Coordinates below start at zero in the upper-left pixel of the [980 × 920 crop](reproduction/later/photos/J016.png). Add 1610 to x and 870 to y for the original JPEG.
4. Keep this first result. As a second estimate, compare the projected and observed centres of five screws on the sill above the marks. The original projections are all high and to the left. Add the median offsets, **8.33 pixels right and 4.85 down**, to each prediction. This assumes locally similar error across the gap from the screws to the marks. It worsens the match at several distant landmarks.

| Position | First prediction | Hand reading | Initial miss | With local shift |
|---|---|---|---:|---:|
| P10 | 45.75, 418.87 | 54, 424 | 9.71 | 0.29 |
| Below P10 | 65.84, 451.71 | 74, 453 | 8.26 | 3.56 |
| P11 | 120.96, 428.10 | 129, 431 | 8.54 | 1.97 |

[Predictions](evidence/later-check/projections.csv) · [Landmarks and screws](evidence/later-check/controls.csv) · [All six ways of matching the readings](evidence/later-check/assignments.csv)

Even before the shift, swapping any two labels makes the fit much worse. The root mean squared miss is 8.86 pixels for this order and at least 31.32 for any other. This checks the arrangement of the three selected marks. It does not measure the odds of finding another similar group elsewhere.

### How much confidence does the alignment deserve?

- **Distance from the landmarks.** The three initial predictions lie 28–81 pixels beyond the polygon enclosing the 17 landmarks. Leave each landmark out in turn. The median miss is 4.06 pixels and the largest is 21.05. Errors out by the marks could be larger.
- **Nearby detail.** Leave each screw out of the correction and predict it from the other four. The largest miss is 2.46 pixels. Project [13 nearby round marks](src/cockpit-damage.json) without using them in the fit. At 11 of 13 the centre becomes darker relative to its surroundings after the shift. The median contrast changes from −1.50 to +3.52 levels. This is a weak local check. Two sites get worse and reflections may brighten a real centre. [Individual results](evidence/later-check/local.csv)
- **Other choices.** Use both sets of traces, each with a centre of area and a bounding-box centre. Repeat for [51 camera and alignment choices](evidence/later-check/fits.csv). The largest adjusted misses are 8.22, 8.88 and 9.09 pixels, in table order. The four centre definitions and 51 choices reuse the same photographs. They give no statistical error bound.

## What colour is actually in J016?

Use the [original rectangle](evidence/later-check/box-0.png) with x from 25 through 174 and y from 365 through 499 in the crop. We chose this box after inspection. It includes all three marks, much of the neighbouring metal and neither the sill nor the vegetation beyond the torn bottom edge. The arithmetic ignores the hand centres.

- Use the [existing P11 test](REAR-SLOT.md). A green pixel must have green at least eight levels above **both** red and blue on a 0–255 scale. Separately, call a pixel dark if the mean of its three channels is below 100.
- Join pixels touching along a side or a corner. Keep groups with at least eight pixels. The box, minimum area and darkness threshold are exploratory. The two tests may overlap.
- Compare **every** surviving group centre with all three predictions. Here each prediction has a different nearest group.

| Test | Area | Centre in crop | Nearest site | First miss | With local shift |
|---|---:|---|---|---:|---:|
| Dark | 381 px | 54.78, 425.08 | P10 | 10.96 | 1.53 |
| Green | 96 px | 74.78, 454.69 | Below P10 | 9.43 | 1.97 |
| Green | 51 px | 129.88, 431.63 | P11 | 9.59 | 1.45 |

[All distances](evidence/later-check/distances.csv) · [Each retained RGB value](evidence/later-check/pixels.csv) · [Counts including small groups](evidence/later-check/counts.csv)

The hook is visibly darker. The brightest green excess in the lower group is 24 levels and in the slot it is 14. Raise the green cutoff to 15 and **only the lower group survives**. At cutoff 8, both groups remain after adding Gaussian blur with standard deviation 2 pixels. At 3 pixels only the lower one remains. At 5 both disappear. Changing the dark cutoff from 100 to 140 gives three groups. [Change one setting at a time](index.html#/story/later) under **Pixels** or [inspect the full sweep](evidence/later-check/patches.csv).

## Compare other photographs

The earlier views guard against a simple story in which a new green object appeared between the first and last photograph.

| [J015](https://www.flickr.com/photos/jeroenakkermans/14542234227/) · 13:53:47 | [J014](https://www.flickr.com/photos/jeroenakkermans/14728386872/) · 13:54:53 |
|---|---|
| ![Green visible in the slot in J015](evidence/later-check/J015.png) | ![The three sites in the more oblique J014 photograph](evidence/later-check/J014.png) |

Use a circle centred on each hand reading with radius 16% of the distance between the hook and slot in that photograph. This roughly accounts for scale. Perspective, the edges of the openings and nearby metal can change what falls inside. Here are the green counts at cutoff 8. Each row has a different sample size.

| View | Pixels per circle | P10 | Below P10 | P11 |
|---|---:|---:|---:|---:|
| J012 | 3,017 | 0 | 20 | 0 |
| J007 | 9,125 | 0 | 25 | 0 |
| J015 | 3,297 | 1 | 16 | 341 |
| J008 | 1,513 | 0 | 0 | 0 |
| J010 | 341 | 0 | 0 | 0 |
| J013 | 261 | 0 | 0 | 0 |
| J060 | 249 | 0 | 0 | 0 |
| J014 | 681 | 0 | 0 | 0 |
| J016 | 457 | 0 | 96 | 51 |

In J012 and J007 all the selected green pixels near the lower mark have mean brightness at least 140. Bright rims can contribute. In J016, 53 of the 96 lower pixels and 42 of the 51 slot pixels are darker than 140. Neutralising the median colour in a band just outside each circle leaves 99 and 34 green pixels. The [complete table](evidence/later-check/discs.csv) includes other radii, cutoffs, group sizes and local references. The older [slot test](REAR-SLOT.md) used the slot outline and removed an edge margin, so its pixel counts differ.

Light through a gap is one possible explanation. The post lies in a different position relative to the marks in these views. **J014 is a warning.** The marks lie to the left of the visible post there too, yet the green patches disappear. We do not know which surface the rays reached behind the edge. Paint, reflection, different exposures, JPEG colour sampling and blur remain alternatives. Adjacent pixels share information. A hundred green pixels are one small patch, not a hundred independent observations.

An identifiable background detail that continues through a mark, with the right displacement between views, would be much stronger. Nothing here fixes a path through the aircraft, dates a perforation to flight or identifies the object that made a mark.

## How the photograph was found

The [album register](FLICKR.md) contains 125 photographs from 20 July, 87 from 23 July and 99 from November. Search the complete working frames using J012, J075, J015 and J014 as references, excluding each reference against itself. This gives **1,240 pairs**. The search includes surrounding scenery. It can suggest a photograph to examine without establishing which part matches.

J015 against J016 gives 42 candidate matches, of which 34 fit one perspective map within the screening rule. The matched area in J016 spans about 6,797 square pixels at 1024-wide resolution. J015 against J011 gives 13 retained matches. J012 also flags J016. **None of these feature matches is used in the later camera fit.**

No 20 July or November frame passed this screen. The best counts were seven and six respectively. A known [close-up of another part of the assembly, J006](PATHS.md), scored only four. Absence from the results cannot establish that the sheet was missing or undamaged at an earlier date. [Every scored pair](evidence/later-search/search.csv)

## Rebuild or challenge it

Use Python 3.11 and the [geometry environment](reproduction/requirements-geometry.txt) from the [reproduction guide](REPRODUCE.md). Start with the included crops.

```
python reproduction/run.py later --check
python reproduction/later/verify.py evidence/later-check --images
```

The first command refits the cameras and measures the images. The second uses ordinary arithmetic to reproject the saved points and a separate flood fill to count the unblurred patches. It needs only Pillow in addition to Python. For the projections alone, leave off `--images`.

To rebuild the crops and check camera metadata, supply the ten original files in the [source table](evidence/later-check/sources.csv) or the complete July 23 ZIP. To repeat the search as well, supply all three albums. Use fresh output locations when repeating the search.

```
python reproduction/run.py later --work from-camera --originals path/to/july23.zip --check
python reproduction/later/search.py --originals path/to/albums --out new-search --check
```

For independent readings, copy [design.json](reproduction/later/design.json) and [readings.csv](reproduction/later/readings.csv) into a fresh directory. Replace the coordinates and run `python reproduction/run.py later --readings my-folder --work alternate --check`. The earlier camera and outline readings remain shared. [Exact implementation notes](reproduction/later/README.md)

Photographs by [Jeroen Akkermans](https://www.flickr.com/photos/jeroenakkermans/albums/72157645471359080/) under [CC BY-NC-SA 2.0](https://creativecommons.org/licenses/by-nc-sa/2.0/). Crops and analysis by this project. The blur variants are labelled separately.
