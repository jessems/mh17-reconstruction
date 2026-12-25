# MH17 | What the original pixels add at P06

[Open the comparison](photo-archive.html#native) · [Earlier gap measurement](GAP.md) · [Nearby surface test](RELIEF.md) · [Discrepancies PHOTO-40 to PHOTO-43](INCONSISTENCIES.md)

**The apparent gap in photo 114 sits between two bright traces.** In the reduced photograph a column goes dark for three rows. Across the same band in the original, two brightness peaks remain visible in every row with a darker strip between them. Following the brightness of one reduced column cannot tell us whether a physical object broke there.

I also found two small bright spots near the right edge of the dark area that fit the nearby plane closely across three photographs. Other choices fit too. I cannot identify a unique point inside the patch, assign its depth or use it to infer a trajectory.

## What I opened

I read four JPEG members from the [23 July archive](FLICKR.md) supplied by the user. Each original is 4,608 × 2,592 with orientation 1. I verified the original digests and reproduced all four 1,024 × 576 working JPEGs byte for byte. The ZIP remains read-only on secondary storage. Only the relevant lossless crops and measurements were added to this project.

| Jeroen Akkermans, 23 July 2014 | Camera time | Original crop | Reason for opening |
|---|---|---|---|
| [110](https://www.flickr.com/photos/jeroenakkermans/14542021030) | 13:53:34 | [J012](evidence/native/J012.png) | Check the faint pair near the right edge |
| [111](https://www.flickr.com/photos/jeroenakkermans/14726319534) | 13:53:39 | [J007](evidence/native/J007.png) | Check the same area from another angle |
| [112](https://www.flickr.com/photos/jeroenakkermans/14542234227) | 13:53:47 | [J015](evidence/native/J015.png) | Test whether the wider view can settle the match |
| [114](https://www.flickr.com/photos/jeroenakkermans/14542042599) | 13:54:02 | [J008](evidence/native/J008.png) | Resolve the apparent gap and inspect the right edge |

Times are as recorded. [File hashes, member names and crop offsets](native-sources.csv) allow the original pixels to be traced. Coordinates count from the top left with integer pixel centres. To map a working coordinate to the original, multiply by 4.5 and add 1.75. This follows from scaling the edges of the image and measuring centres half a pixel inside them. It applies to these four unrotated images.

## 1. What happened to the gap?

In **Gap in 114**, drag the slider across the 14 original rows. The amber rectangle shows the footprint of one working pixel. The bars show the 21 green values across the selected original row. **Hide marks** removes the overlays. **Context** locates the close-up on the surrounding panel.

In the [earlier test](GAP.md), the predicted line crossed column 574. That column maps to 2584.75 in the original. I sampled original columns 2575 through 2595 across the band of reduced rows 191 through 193. Assigning a centre exactly on a row boundary to the row below gives original rows 859–872 inclusive. A resizing filter also draws information from outside these nominal footprints.

| Reduced row | Green in columns 573, 574, 575 | Nearest original row | Left peak | Darkest point between peaks | Right peak |
|---:|---|---:|---|---|---|
| 191 | 64, **59**, 78 | 861 | 71 at 2580 | 19 at 2584 | 122 at 2587 |
| 192 | 62, **35**, 73 | 866 | 72 at 2581 | 25 at 2586 | 96 at 2590 |
| 193 | 54, **29**, 58 | 870 | 73 at 2582 | 29 at 2586 | 98 at 2591 |

The nearest original column, 2585, reads 29 at row 866. The darkest point is one column farther right. The display keeps the reference column fixed so that a shift of the trough remains visible.

I chose two windows after inspecting the original, columns 2577–2583 and 2585–2594. I recorded the largest value in each, choosing the leftmost position on a tie. I checked both against their immediate neighbours and measured the minimum between them. On every row the trough sits at least **37 green levels below the weaker peak** on a 0–255 scale. The minimum differences in red and blue are 35 and 38 levels. The channels share image information.

To check whether the two windows forced this result, I also took the two highest interior local maxima from the entire 21-column green profile without splitting it. Both positions agree on every row. Four resize filters preserve the darker middle on the same three reduced rows before the final JPEG encoding. The original camera JPEG can itself contain processing and compression effects. [Original profiles](native-profiles.csv) · [Resize checks](native-resize.csv)

This explains the failure of a single-column brightness test. Two image traces could be edges of one feature, separate features, or lighting changes. The photos leave the material, contact and physical continuity unresolved.

## 2. Can the bright spots identify a physical point?

In **Bright spots**, compare the two coloured rings across 110, 111 and 114. **Other spot in 114** changes only the lower choice in that photograph. The enlarged crops show actual original pixels. The displayed errors use 1,024-pixel working coordinates so they can be compared with the earlier [five-site plane checks](relief-checks.csv).

I selected three search boxes after inspecting the images. Their upper-left coordinates and widths by heights in the original files are (1983, 1627) 28 × 24, (427, 1787) 34 × 35 and (2609, 893) 28 × 36. I smoothed the green channel with a Gaussian of standard deviation 0.85 original pixels. A candidate is the maximum in a 5 × 5 window, at least 40, and more than 10 above the minimum in a 9 × 9 window. This produced 5, 6 and 10 candidates respectively. The wider [peak inventory](native-peaks.csv) includes six other smoothing choices and both remaining colour channels.

I tested all 300 triples against the existing camera matrices and nearby plane, keeping both fixed. For each triple I placed a single point on that plane to minimise the total squared image error. I used the largest of the three distances for comparison. I also allowed the point to move off the plane. The largest error among the five previously omitted reference sites was 0.8648 working pixels. This is a comparison scale. The photos supply no statistical confidence threshold.

| Selected after the search | Original 110 | Original 111 | Original 114 | Largest miss on nearby plane, working px | Range over eight camera fits |
|---|---|---|---|---:|---:|
| A, upper | 2004, 1637 | 449, 1806 | 2627, 914 | 0.35 | 0.20–0.50 |
| B, lower | 2006, 1641 | 448, 1813 | 2630, 919 | 0.42 | 0.33–0.66 |
| C, alternate lower | 2006, 1641 | 448, 1813 | 2628, 928 | 0.47 | 0.33–0.60 |

**Twelve triples** fit on the plane within the comparison error. Thirty fit with a free point. Requiring an upper and lower triple with the upper point strictly higher in every image still leaves **ten ordered pairs** on the plane. That rule does not require a common shape. Several assignments reuse pixels. The peaks in 110 merge locally when smoothing increases to 1.25 pixels. These are exploratory choices and the fit cannot establish identity. [All triples](native-triples.csv) · [Ordered pairs](native-pairs.csv) · [Camera sensitivity](native-fits.csv)

## 3. Can photo 112 settle the match?

I tried matching the original 114 directly to the original 112. The [earlier reduced-image comparison](GAP.md) retained only four direct pairs and used intermediate views. Here I used texture in a 1,800 × 1,750 crop starting at (1840, 150) in 114 and a 1,150 × 1,150 crop at (0, 740) in 112. I varied the extraction scales because the same area occupies fewer pixels in 112.

I used SIFT at scale pairs (0.33, 1), (0.5, 1), (0.25, 1), (0.33, 0.5) and (0.66, 1), each at nearest-neighbour distance ratios 0.72 and 0.80. I suppressed duplicate locations within two original pixels in either image, then fitted a projective plane mapping with MAGSAC and a five-pixel threshold in 112. This assumes the local area follows the mapping of the surrounding texture. The tear can violate that approximation.

One setting left three pairs, too few for a map. Nine retained 5–16 matches. The nearest retained feature in 114 is **285.6 original pixels** from the test position. I projected the old sample at (574, 192) and the top and bottom of its three-row band through each map.

| Maps compared | Farthest predictions apart in original 112 | Height of the mapped three-row band |
|---|---:|---:|
| All nine | 68.24 px | 3.92–8.22 px |
| Four whose matched points surround the target in 114 | 4.45 px | 4.02–4.16 px |

The extreme prediction uses five matches whose largest fitting error rounds to 0.55 pixels. It places the target at (202.48, 1243.24) outside the area suggested by the other maps. The target in 114 lies outside the convex hull of those five locations. A small fitting error at distant features gives little assurance here.

The viewer keeps that estimate in **All fits**. **Surrounding fits** shows just the maps with the test position inside the convex hull. Even there the predictions span slightly more than the height of the region under investigation. This comparison describes sensitivity to the mapping. It cannot rule out a match using better local evidence. [Correspondences](native-matches.csv) · [All ten settings and maps](native-fourth.csv)

## Reproduction

Run [the original crop and measurement script](scripts/native.py) and [fourth-view comparison](scripts/native-fourth.py) after the [earlier plane fit](RELIEF.md). Both accept the Flickr storage directory as their optional first argument. The [independent check](scripts/check-native.py) needs only the stored project files. It verifies the crops, profiles, peak positions, point fits, pair count and projected locations separately. [Build instructions](README.md#reproduce-the-measurements)

I used the photographer's supplied files and image geometry. The 3D aircraft remains a locator. These results add no measured flight path, fragment direction or source position.
