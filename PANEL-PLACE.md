# MH17 | Was the panel bent after July?

**No clear sign of it. The mismatch came from our own matches. Six of twelve details had been marked in the wrong place on the front photograph. With corrected matches, one rigid panel fits both front photographs to about 1 pixel, and its size comes out at 0.54 metres per July unit.**

![Earlier marks and the corrected fit](evidence/panel-place/before-after.jpg)

[Left-out openings](evidence/panel-place/left-out.csv) · [Left-out regions](evidence/panel-place/regions.csv) · [Sizes tried](evidence/panel-place/sizes.csv) · [Earlier details](evidence/panel-place/earlier-details.csv) · [Matches](src/panel-place.json)

## What went wrong

Earlier work placed the July panel on the cockpit using nine matched details. They missed by about 16 pixels at any size. We looked at each one again.

- "Sill" is a hole in the window strip. Its front mark was on the sheet beside the strip.
- "Upper" is a slot in the panel. Its front mark was on a separate piece of metal behind a yellow frame.
- "Notch", "wedge", "single" and "large" were also marked on the wrong feature. All six miss by 14 to 39 pixels.

## The corrected fit

We matched 18 openings and nine window screws in H16, and 13 of those openings in H12. The July shape was not allowed to bend. Position, angle and size were free.

| Test | Typical miss | Largest miss |
|---|---:|---:|
| All matches | 1.0 px | 2.7 px |
| Each opening left out | 1.1 px | 3.0 px |
| Six openings in the red area left out | 1.4 px | 3.1 px |
| Four openings at the top left out | 2.2 px | 3.4 px |
| Window screws left out | 1.4 px | 2.7 px |

Pixels refer to the 1,800-pixel copy of H16 and the 1,200-pixel copy of H12.

## The size agrees with the window screws

| Metres per July unit | Overall miss |
|---:|---:|
| 0.495, smaller trial | 5.2 px |
| **0.542, best fit** | **1.4 px** |
| 0.567, from the [window screws](PANEL-SCALE.md) | 2.6 px |
| 0.620, larger trial | 7.7 px |

Leaving out any opening or region keeps the size between 0.538 and 0.544. The two methods use different rulers and agree within 5%. They share the same hangar cameras and the same metre scale, so an error there would affect both.

## What changes on the cockpit

- The panel's openings move by up to 14 cm from the frontal trial and up to 55 cm from the larger trial.
- The [hidden-region test](JOINT.md) no longer favours parallel paths over a shared point. The two are now about level.

## What this does not show

- **The side photograph needs a joint solution.** Predicting it from the front pair alone misses other parts by about 46 pixels. [Solving all three together](SIDE-CAMERA.md) removes most of that and moves the panel by about 2 cm.
- **One control gave no support.** We tested whether 24 unmatched openings fall on dark spots more often than a shifted copy of the pattern. They do not. Shadows and other marks are too common for that test to tell.
- One reader made these matches and saw earlier fits while doing so. Two later readers, given no labels or earlier results, [matched the openings the same way](BLIND-MATCH.md).
- One H12 match, P13, missed by 11 pixels and was judged a wrong mark. It is kept in the match file and left out of the fit.
- Small bends of a centimetre or so would not show.

## Reproduction

```sh
python scripts/panel-place.py H16_ORIGINAL.jpg
```

The photograph is only needed for the dark-spot control.
