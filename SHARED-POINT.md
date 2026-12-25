# MH17 | Could two views through P11 show the same point?

**The two green patches at P11 could line up with a point near the sheet. A deliberate pairing of different marks also yields an intersection.** The geometry tests a proposed match. It cannot tell us whether an object was there, whether light passed through the sheet or whether the point remained visible.

[Try both pairings](index.html#/story/shared) · [How we found the later view](LATER.md) · [All distances](evidence/later-check/slot-bounds.csv) · [Check the arithmetic](reproduction/later/check_visibility.py)

| Early view [J015](https://www.flickr.com/photos/jeroenakkermans/14542234227/) | Long-lens view [J016](https://www.flickr.com/photos/jeroenakkermans/14542022738/in/album-72157645471359080) |
|---|---|
| ![Hook and narrow slot in the earlier view](evidence/later-check/J015.png) | ![Lower mark and slot both show green in J016](evidence/later-check/J016.png) |

P11 is the narrow slot on the right. The fitted viewing directions at the slot are about 45.6° apart. Imagine looking at a small opening from two sides. An object just behind it may be visible from both positions. As the object moves further back, the two lines of sight through that opening separate.

## What we assume

Suppose **one stationary point relative to the metal** contributed to the green area in each view. The cameras must then both project that point onto the selected pixels, allowing for measurement error. This assumes the local shape stayed fixed. Different points on a larger surface, changing reflections, material that moved, or vegetation visible from one angle alone could all break that assumption.

Use the [five early camera fits and the J016 fit](LATER.md). Define zero depth by a plane through 13 nearby round marks. Positive depth is behind that plane, away from both cameras. One unit is the median of three adjacent centre distances in the row r1–r4. This keeps the result independent of the overall aircraft scale. The 13 marks themselves range from −0.079 to +0.069 units from the fitted plane. Zero is approximate.

In J015 apply the [earlier P11 rule](REAR-SLOT.md). Remove a two-pixel margin inside the traced slot and retain pixels where green exceeds red and blue by at least eight levels. In J016 use the right-hand green group found by the [box search](LATER.md). This picks 271 pixels in J015 and 51 in J016. The comparison circles in the previous chapter cover a different area in J015.

## How far behind the plane?

In this table we use the local correction measured on five screw heads. An allowance of zero means that a point anywhere inside a selected pixel square counts. Larger allowances expand each square on both axes in both original photographs. Their native pixel scales differ.

| Extra allowance on each axis | Depths compatible with the two patches | Does one spacing behind fit? |
|---|---|---|
| 0 px | −0.308 to +0.161 | No |
| 2.5 px | −0.526 to +0.412 | No |
| 4 px | −0.634 to +0.549 | No |
| 8.5 px | −1.010 to +0.961 | No |
| 9 px | −1.043 to +1.002 | Yes, just |

These are [sets of possible depths](evidence/later-check/slot-intervals.csv), without a preferred position inside them. A positive endpoint is the furthest a common point could be in that calculation. **It is not a measured layer separation.** We have no independently established error limit. The 2.5-pixel choice repeats an earlier trial and nine pixels is near the largest shifted centre errors in the [later-view checks](evidence/later-check/projections.csv). Neither is a confidence bound.

Changing the cameras matters. With no local correction or extra allowance, the furthest depth in the main fit is +0.093. With the correction and no extra allowance, three of the 43 pinhole choices give ranges wholly in front of the reference plane. At 2.5 extra pixels the furthest depths across the 43 adjusted choices range from +0.166 to +0.461. At nine pixels, 27 of 43 admit a point one spacing behind. These trials reuse the same evidence.

## Try to make the test fail

Choose **Different marks**. Keep the J015 slot and replace the J016 slot with the green patch at Below P10. The camera rays still overlap. With the same local correction and no extra allowance the overlap is **1.904 to 2.569 spacings behind**. Two separate openings might give two views of a more distant point. A possible intersection alone cannot establish that they did.

Choose **Green cutoff 15**. J016 now has no qualifying pixels at P11. There is no depth test to run. Choosing the full outline in J015 and a dark area in J016 instead gives a furthest depth of 0.191 at zero allowance. The green test depends on exposure and image processing.

A distinctive pattern that can be followed from the background into the slot, then predicted in a third photograph, would make a stronger test. J014 has no qualifying green pixels inside the earlier slot outline. [Visibility depends on angle](REAR-SLOT.md), so that absence alone cannot settle what J015 and J016 show.

## Check one calculation

Each selected pixel is a square extending half a pixel from its centre. Join neighbouring squares in the same row to make strips. Keep the gaps. J015 gives 31 strips and J016 gives 11. That makes 341 pairs. At zero allowance with the screw correction, 62 pairs overlap in space. The strips have unequal widths. Their count has no probability interpretation.

For each pair the camera equations give eight inequalities, four per rectangular strip. The [first calculation](reproduction/later/visibility.py) intersects triples of boundary planes and checks every resulting corner against the eight limits. The [second calculation](reproduction/later/check_visibility.py) instead eliminates the two coordinates along the sheet using integer arithmetic. It recovers the allowed depths with exact fractions for the stored camera coefficients. Both methods share the readings, camera model and pixel selection.

From the project or kit root run the first command with the [geometry environment](REPRODUCE.md). The last command alone needs only Python 3.11 and the saved results. The middle command compares the new CSVs with the published tables.

```
python reproduction/run.py later --check
python reproduction/compare.py rerun/later/run.json
python -S reproduction/later/check_visibility.py evidence/later-check --full
```

The [camera matrices and strips](evidence/later-check/slot-models.json) let others test the bounds without using our fitting code. The [implementation notes](reproduction/later/README.md) describe the units, masks, alternatives and an example you can check by hand.

Jeroen Akkermans, [23 July photographs](https://www.flickr.com/photos/jeroenakkermans/albums/72157645471359080/), [CC BY-NC-SA 2.0](https://creativecommons.org/licenses/by-nc-sa/2.0/). We cropped the photographs and added optional overlays.
