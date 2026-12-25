# MH17 | Front bulkhead and cockpit photographs

**The three dark marks on the exposed bulkhead recur in the new front-right photograph. Their predicted positions miss by much the same amount as nearby fittings.** The comparison supports identifying the same patch of sheet across the photographs. It does not establish three through-holes, identify an entry or exit side, or give a trajectory.

[ABC04](evidence/aircraft/ABC04.jpg) · [Bulkhead close-up](evidence/nos-front/NOS08.webp) · [H16](evidence/aircraft/H16.jpg) · [H12](evidence/aircraft/H12.jpg) · [Measurements and 3D estimates](evidence/nos-front/bulkhead.json) · [Raw errors](evidence/nos-front/predictions.csv)

## What the additional photographs add

[NOS published the gallery on 13 October 2015](https://nos.nl/artikel/2062824-onderzoeksraad-presenteert-wrak-mh17). The [source register](evidence/nos-front/sources.csv) lists the eight wreckage photographs, their credits, full published WebP links, sizes, asset IDs, archive paths and SHA-256 hashes. The ninth frame shows people at work. The date is the publication date. The WebP files are the largest 16∶9 versions listed in the gallery. The underlying camera files remain unverified.

| Photo | What is visible | Comparison with the collection |
|---|---|---|
| [NOS01](evidence/nos-front/NOS01.webp) | Interior looking forward. The right windscreen gap appears above the diagonal support on the right. Mesh and supports obscure some edges. | No equivalent crop found in the references screened. The photograph does not show clear reverse faces of all three bulkhead marks. |
| NOS02 | Right cabin, door and windows aft of the cockpit. | Archive only. No equivalent crop found. |
| [NOS03](evidence/nos-front/NOS03.webp) | Wider right side and nose with the supporting structure exposed. | No equivalent crop found. |
| NOS04 | Front-right view from the [ABC News gallery](https://www.abc.net.au/news/2015-10-14/mh17-the-images-that-illustrate-the-downed-planes-fate/6852698). | [ABC04](evidence/aircraft/ABC04.jpg), 904 aligned features, grayscale correlation 0.9966. The ABC file includes more below the nose. |
| [NOS05](evidence/nos-front/NOS05.webp) | Two right side windows on a detached section. | [D295](evidence/cockpit-state/D295.jpg), 594 aligned features, 0.9956. |
| [NOS06](evidence/nos-front/NOS06.webp) | Detached left window frame and nearby damaged sheet. | [D381](evidence/dsb33.jpg), 777 aligned features, 0.9907. |
| [NOS07](evidence/nos-front/NOS07.webp) | Right windows, roof and front windscreen. | [D590](evidence/aircraft/D590.jpg), 623 aligned features, 0.9916. |
| [NOS08](evidence/nos-front/NOS08.webp) | Exposed front bulkhead. | [D609](evidence/aircraft/D609.jpg), 764 aligned features, 0.9918. |

The four closer views NOS05–08 provide larger pixel samples of previously held photographs. Counting them again would falsely add camera baselines. The new interior and wide side views are visual references without fitted cameras. The gallery credits Edo Tams / BLNDR for the first four and the Dutch Safety Board for the next four. No published interpretation of damage enters this comparison.

I compared the eight files with [267 reference entries](evidence/nos-front/screen-references.txt), including JPEGs in the project, archived press pictures and images embedded in the DSB and NLR PDFs. Several entries contain the same photograph. I limited the long side to 760 pixels, matched up to 1,300 SIFT features per image with the nearest-to-second-nearest distance ratio below 0.74, and fitted a rotation, uniform scale and translation with a two-pixel tolerance. The [screening table](evidence/nos-front/screen.csv) lists fits with at least eight candidates, six retained matches, scale between 0.25 and 4, and at least 5% reference overlap. The correlations use the overlapping grayscale images after alignment. The five clear duplicates each have hundreds of matches and a correlation above 0.99. This screen can miss severe crops, perspective changes and other reproductions.

## Three dark regions on the bulkhead

I read the approximate dark centres from the photographs. The two larger features lie beside a green fitting on the viewer’s right. The smallest lies below the second. In ABC04, the [small spot](evidence/abc04/damage-components.csv) covers only a few pixels and its appearance changes with the brightness threshold. Its identification is less secure.

| Mark | NOS08 | H16 original | H12 | ABC04 |
|---|---|---|---|---|
| Upper | 1327, 209 | 3076, 1810 | 767, 370 | 1158, 304 |
| Middle | 1308, 382 | 3038, 2124 | 756, 455 | 1164, 358 |
| Lower | 1285, 469 | 2997, 2284 | 743, 499 | 1162, 388 |

The origin is the upper left, x right and y down. I divided the original 5184 × 3456 H16 positions by 2.88 for the 1800 × 1200 working camera. I mapped NOS08 into D609 coordinates with an affine transform from SIFT features, excluding keypoint centres within 45 NOS08 pixels of the three marks. Of 2,349 candidates, 2,279 were retained with a 1.5-pixel tolerance. Their median residual was 0.20 D609 pixels. The larger WebP supplies the readings for the existing D609 camera.

I held each camera fixed at the [mounted nose solution](evidence/aircraft/cameras.json) or the [ABC04 fit](evidence/abc04/pose.json). For each mark I omitted one photograph, triangulated an apparent centre by minimizing the sum of squared image errors in the other three views with equal weight per working pixel, and projected it into the omitted photograph. This tests consistency under the chosen cameras. The image poses already depend on shared features. The marks were visible when selected. None of these tests is blind.

| Omitted view | Upper miss | Middle miss | Lower miss | Median miss of 13 controls |
|---|---:|---:|---:|---:|
| ABC04 | 4.58 px | 5.16 px | 4.15 px | 4.65 px |
| D609 | 2.71 px | 3.09 px | 2.97 px | 2.89 px |
| H12 | 1.19 px | 1.44 px | 0.39 px | 1.53 px |
| H16 working | 0.77 px | 1.65 px | 0.95 px | 0.92 px |

The control features include the red disc, green ring, bar, rim fittings and fasteners on or near this sheet. For H12, H16 and ABC04 I reused the [13 control picks](evidence/abc04/damage-picks.csv) from the separate image transfer test. I located the corresponding NOS08 features by inspecting the image and checking the suggested neighbourhoods from H12 and H16 projections. These controls and the original cameras are shared dependencies. The dark centres were read separately and differ by up to one pixel per axis between the two tests.

**The offset matters.** All 13 control projections fall left of the ABC04 picks. Their median signed displacement, predicted minus selected, is (−4.64, −1.49) pixels. The three targets fall 4.53, 5.08 and 4.03 pixels left. The upper and middle targets lie slightly below their picks, whereas the median control displacement points up. The discrepancy is only partly shared.

As a [diagnostic](evidence/nos-front/baseline.csv), I subtracted the median control displacement in each axis. The three ABC04 residuals become 2.17, 2.43 and 0.80 pixels. Comparing each control against the remaining 12 gives a median residual of 2.23 pixels. In the opposite test, D609 control displacement is (+1.53, +2.46) pixels. All three D609 target errors are within 0.21 pixels of that displacement. This agreement does not imply subpixel physical accuracy. Both the control positions and camera estimates have uncertainty. I kept the original projections unchanged.

The shift can reflect local camera error, perspective, surface relief, how features were picked or changes in the mounted pieces. This test cannot distinguish those explanations. A dark centre can move with viewpoint and lighting even when the rim stays fixed. The 3D estimates use arbitrary mounted-model units. Multiple camera rays to the same mark do not locate a second contact along a physical path.

## Reproduction

Run `python3 scripts/nos-front.py` from the project root with NumPy, SciPy and OpenCV 5.1.0. The [script](scripts/nos-front.py) verifies the project copies and recreates the bulkhead positions, cross-checks and baseline table. For the additional duplicate screen run `python3 scripts/nos-front.py "${MH17_RESEARCH:-research}" --screen` with PyMuPDF installed and the archive mounted. This also verifies all eight archived files. The capture of the NOS gallery HTML is at `outside/nos-front/nos.page` under the archive root.
