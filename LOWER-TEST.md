# How much does the oblique photograph change the lower edge?

**Correcting the alignment of J008 brings the five-photo estimate close to the four-photo estimate.** The right boundary of the dark area below P10 appears about 0.07 mark spacings above the nearby surface. The largest positive offset in the [ordinary surface comparison](SKIN-MAP.md) was 0.080. The two methods measure different features, so the comparison gives a sense of scale only. These tests cannot identify attached metal, distinguish a lip from a silhouette, or establish a trajectory.

## First predict J008 without fitting its edge

I used the [previous lower edge picks](LIP-LOWER.md) in J007 rows 56–78. For each ray I chose the depth that minimizes the largest miss to the nearest right boundary sample in J012, J015 and J014. J008 contributed neither edge samples to that fit nor texture to the [local surface](SKIN-MAP.md). The camera calibration is shared. I repeated the local fit at the coordinate-wise median of the 23 points and at each individual point. Positive offsets point toward the front cameras. A unit is the median adjacent spacing of four upper-row marks.

At grey threshold 80, removing J008 changes the median point's offset from +0.0340 to +0.0744. The 23 individual offsets then range from +0.0625 to +0.0961. The main surface fit uses a robust plane over radii 0.35 to 1.25 spacings. Varying the outer radius from 1 to 1.5 and including a quadratic at 1.5 gives +0.0573 to +0.0779 for the median point. See [surface tests](evidence/lower-test/profiles.csv).

I projected the four-view estimates into J008 and added the indicated image translations in native pixels, positive right and down. I measured shortest distances to the connected right boundary of the dark region, with positive sign to its right at the same image row. Distances run perpendicular to the closest segment or to the closest corner. These are measurements at grey threshold 80 without smoothing.

| Translation | Median signed miss (px) | Median absolute miss (px) | Right of boundary / 23 |
|---|---:|---:|---:|
| None | +7.30 | 7.30 | 23 |
| Original texture (−6.5, −2) | +2.36 | 2.36 | 20 |
| Nearby texture (−8, 0) | +0.55 | 0.69 | 15 |
| Distant texture (−6.5, −0.5) | +2.04 | 2.04 | 21 |
| Tentative marks (−5.5, −2.25) | +3.31 | 3.31 | 23 |

With the nearby translation, the first 12 rows have a median of +0.79 px and the last 11 have −0.39 px. Across grey thresholds 60, 80 and 100 and moving averages of 1, 5, 9 and 13 rows, the signed median spans −0.52 to +2.59 px. **The residual direction depends on the measurement choices.** The rows share pixels and camera errors. The range describes sensitivity, with no assumption of independent trials.

[Summary](evidence/lower-test/summary.csv) · [Nearest segment and foot per row](evidence/lower-test/normals.csv) · [Same-row horizontal and nearest discrete sample](evidence/lower-test/residuals.csv)

## Then let J008 influence the depth

For comparison with the original study, I repeated its depth search at threshold 80 with the translated projections. Each ray tests −0.400 to +0.400 at steps of 0.005. Here the miss for each row is the largest distance to a discrete sample across the comparison photographs. The table reports medians over rows. The four-view row scores only J012, J015 and J014. All five-view rows include J008 in the fit and the score.

| Fit | Median depth | Local offset at median point | Median worst miss (px) | Exact four-view depths / 23 |
|---|---:|---:|---:|---:|
| Four views | +0.185 | +0.0744 | 1.05 | 23 |
| Five, unshifted | +0.145 | +0.0340 | 3.11 | 0 |
| Five, original texture | +0.180 | +0.0693 | 1.40 | 8 |
| Five, nearby texture | +0.180 | +0.0694 | 1.11 | 18 |
| Five, distant texture | +0.180 | +0.0693 | 1.36 | 8 |
| Five, tentative marks | +0.175 | +0.0642 | 1.72 | 5 |

Using the nearby translation but keeping four-view depths fixed gives a five-photo score of 1.12 px. Refitting improves it by only 0.01 px. The unshifted camera pulled every depth away from the four-view solution. These refits measure internal agreement. A translation can absorb multiple kinds of error, and the same physical feature may be hidden in one view.

[Refit comparisons](evidence/lower-test/refits.csv) · [Individual rays](evidence/lower-test/refit_rows.csv) · [Source crops](evidence/rear-lower/sources.csv)

Run `OPENBLAS_NUM_THREADS=1 python scripts/lower-test.py` with NumPy, SciPy and OpenCV from the repository root. The [script](scripts/lower-test.py) checks the unshifted and four-view depth solutions against the earlier results before comparing translations.

## Three additional July views disagree

I compared the nearby-texture five-photo fit with points on the same J007 rays placed on the local surface by iterating the plane fit. The 23 rows span only 4.6–5.2 vertical pixels in each extra photo. For each integer row shared by both predictions, I located the strongest left-to-right brightness rise within four pixels of the interval between them. The table gives median separation along the projected rays and median absolute horizontal misses to that brightness rise, in native pixels. Each pair lists **raised / following the sheet**.

| Native crop | Separation | Original misses | Texture shift | Aligned misses |
|---|---:|---:|---:|---:|
| [J010](evidence/lower-test/J010.png) | 1.36 | 0.59 / 1.73 | (+0.25, −0.50) | 0.61 / 2.01 |
| [J013](evidence/lower-test/J013.png) | 1.21 | 1.59 / 0.49 | (−1.00, −0.75) | 1.02 / 0.61 |
| [J060](evidence/lower-test/J060.png) | 1.22 | 1.57 / 0.35 | (−0.75, −0.50) | 0.93 / 0.36 |

For each view I maximized median normalized correlation with J007 over a ±2 px grid at quarter-pixel steps. I used 53 exterior windows of 15 × 15 samples centred 0.75–1.5 spacings from the lower edge's median point. Each projected window stayed over 7 pixels from both unshifted predictions. Using mean or median and outer radii 1.25, 1.5 and 2 preserved the split.

J010 favours the raised fit. Its boundary is diffuse, with a median peak rise of 29 grey levels per pixel and no grey level below 80 in those original search strips. J013 and J060 show a sharper edge, with rises of 76 and 84, and favour the local surface. Their viewpoints nearly coincide. The brightness peak may differ from the threshold boundary or follow a different object. With only four or five rows in each view, **the additional photos cannot settle whether the boundary stands above the sheet**.

[Crop provenance](evidence/skin-map/sources.csv) · [Unshifted summary](evidence/lower-test/other.csv) · [Original peaks](evidence/lower-test/gradients.csv) · [Texture tests](evidence/lower-test/alignment.csv) · [Aligned peaks](evidence/lower-test/aligned.csv)
