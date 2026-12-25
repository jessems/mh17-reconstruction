# MH17 | Can the rows below P06 locate the mark on the back?

[Interactive test](photo-archive.html#rows) · [Thin detail at P06](STREAK.md) · [First rear comparison](REVERSE.md) · [Outside grid](PATHS.md) · [Discrepancy log](INCONSISTENCIES.md)

**The rows do not narrow the search reliably.** A pattern that brings the two rear estimates closer together fails a check on the outside, where we can see the mark. I kept the previous search area. I could not identify the reverse rim of a hole, and P06 still has no assigned trajectory.

## A check where the answer is visible

Imagine drawing the nine fastener-like sites below the tear on a transparent sheet. If we slide that pattern around until its dots cover strong light and dark details in another picture, does it point to the right place above the rows?

I started with [Donetsk 110](evidence/paths/J012.jpg). The oblique [Donetsk 114](evidence/paths/J008.jpg) shows the same outside face. In 114 I picked the irregular patch near (581, 205), the round mark on its right near (597, 209) and a small feature above near (599, 164). I could not separate the left mark from the torn edge confidently enough to score it. The [new readings](src/row-readings.json) complement the [existing ones](src/path-readings.json). All positions are pixels right and down from the upper left.

| How the estimate moved from 110 to 114 | Miss at middle | Miss at right | Miss above |
|---|---:|---:|---:|
| Match texture across the wider panel | **1.96 px** | 4.15 px | 3.70 px |
| Match nine selected lower sites directly | 9.22 px | 6.06 px | 4.18 px |
| Slide the grid to maximise local contrast | 34.76 px | 30.70 px | 26.52 px |

The middle is a visual reading of a dark patch. Its exact centre and physical cause are uncertain. The errors measure distances to that reading. None measures a hole diameter or depth.

- **Wider panel.** I inverted the [existing 114 to 110 fit](path-matches.csv) from 77 retained pairs. In six refits I excluded nearby feature centres using three progressively larger rectangles in both images and fitted in both directions. The middle miss ranged from 1.99 to 3.61 pixels. The original feature selection and patches may still depend on nearby pixels. This was a sensitivity test on known photographs.
- **Lower sites.** I fitted an eight-parameter projective map between the nine proposed corresponding sites, leaving P06 out. This assumes a roughly planar patch. The root mean square error at the sites was 1.78 pixels. I [left out each row in turn](row-omissions.csv). The largest miss on the omitted sites was 4.44 pixels. Extending the fit above the rows to the middle mark gave misses from 5.19 to 12.33 pixels. The panel bends and the readings may lie at different depths.
- **Local contrast.** The shift that improved contrast moved **all nine predictions farther** from the selected sites in 114. Their [median miss](row-sites.csv) rose from 8.78 to 37.71 pixels. Even the average contrast rank of rows left out of the search rose from 0.54 to 0.66. The search can reward a torn edge, shadow or opening in the wrong place.

The [other outside checks](row-checks.csv) matter. In [111](evidence/paths/J007.jpg) the six-site fit missed the middle by **1.59 pixels**, closer than the wider match at 3.27. In [photo A](evidence/010.jpg) those distances were 6.06 and 3.87 pixels. The wider comparisons to 111 and A use the earlier masked matches via A. The cameras and scales differ. The comparison is within each photograph.

## What happens on the back?

I could not identify nine corresponding fasteners on the actual back surface in [120](evidence/paths/J058.jpg) or [121](evidence/paths/J075.jpg). I therefore tested whether the repeated pattern of light and dark alone could improve the [previous estimates](REVERSE.md). I projected the outside grid into each view and searched for a shift separately. I then transferred the estimate from 120 to 121 using the same 103 rear texture pairs as before.

| Method | Difference between the two estimates in 121 | Miss at the visible middle in 114 |
|---|---:|---:|
| Original image maps | 7.26 px | 1.96 px |
| Shift using average brightness on rings | 3.54 px | 34.76 px |
| Shift using local contrast along spokes | 10.77 px | 34.76 px |

The first column of distances measures agreement between two estimates. Only the second uses a visible external check. The methods share images and landmarks. Across [12 contrast settings](row-rear.csv) the rear disagreement spanned 3.54 to 12.91 pixels. Selecting the smallest number would conceal the failure on the outside. A view showing the same exposed sheet from behind with identifiable landmarks on both sides of the mark would directly test the correspondence.

## Measurement details

I fitted a two-column grid to the nine sites in 110. One unit is one row or column spacing, with the first measured row numbered 1. I [tested 121 positions](row-offsets.csv) from −0.5 to +0.5 units on each axis in steps of 0.1, including zero. I applied the same shift to every point in grid coordinates before projection. Sites had to stay within the photograph at every shift and radius. This left five sites for the pixel search in 111, where six were available for the manual fit.

At each site I sampled the unadjusted greyscale image along 16 evenly spaced spokes using bilinear interpolation at six radii from zero to 0.20 grid units. Local contrast is the median brightness range along a spoke. Ring contrast is the range of the six mean brightness values across spokes. I also tried the overall standard deviation and the median largest single step along each spoke. I repeated all four rules at outer radii 0.15 and 0.25. For each site I ranked its 121 scores from 0 to 1 with ties averaged. I used the shift with the largest mean rank across sites. Scores describe image contrast only.

[Search results](row-search.csv) include the starting photo as a self-check and both indirect rear transfers. [Omitted row tests](row-withheld.csv) select the shift on the remaining rows and score the omitted row. These are related tests with shared readings. Selection was exploratory. The method cannot identify hidden or shadowed holes by their absence.

[Reproduction steps](README.md#reproduce-the-measurements) run the [measurement](scripts/row_transfer.py) and [independent numerical check](scripts/check-rows.py). The latter fits the maps in centred coordinates and samples the image pixels directly. The [Flickr photographs](evidence/paths/inventory.csv) are the reduced copies. The source of [the unmarked photograph A](PHOTOGRAPHS.md) is recorded separately. No report interpretation, assigned trajectory, 3D scale or source position enters this test.
