# MH17 | What happens between the bright spots at P06?

[Original-file follow-up](NATIVE.md) · [Three-view follow-up](THREE.md) · [Inspect the pixels](photo-archive.html#gap) · [Previous straight-line test](STREAK.md) · [Discrepancies PHOTO-27 to PHOTO-30](INCONSISTENCIES.md)

**The spots line up across the gap. The brightness reverses inside it.** In photo 114 the same narrow strip is bright, then darker than both neighbours for three rows, then bright again. The earlier test skipped four rows because it looked for strong bright peaks. The fourth row already shows a weak peak.

The picture alone cannot distinguish a single detail with changing lighting from separate aligned features. I cannot identify a wire, establish contact with the dark mark or assign a fragment path.

## The observation that survives changes in the fit

I used the 17 positions called “nearby peaks” in [the earlier selection](streak-peaks.csv), keeping the warmer streak separate. Coordinates start at zero in the top left of [photo 114](evidence/paths/J008.jpg). The last point before the gap and the first after it both fall in column 574, on rows 190 and 195.

If a straight image line crosses these two pixels at the heights of their centres, it must stay in that column in between. I also checked **every** straight line passing within half a pixel horizontally of all 17 sample centres at their respective heights. Such lines exist. At row 192 their horizontal coordinates range from 573.70 to 573.83. Every one rounds to 574 throughout rows 191–194. The half-pixel rule is a test of pixel geometry. The true physical edge could lie elsewhere.

| Row | Left, x573 | Centre, x574 | Right, x575 | Centre relative to both |
| ---: | ---: | ---: | ---: | --- |
| 190 | 77 | 108 | 44 | Brighter |
| 191 | 64 | 59 | 78 | Darker |
| 192 | 62 | 35 | 73 | Darker |
| 193 | 54 | 29 | 58 | Darker |
| 194 | 50 | 62 | 55 | Brighter |
| 195 | 63 | 104 | 50 | Brighter |

These are green values from the working JPEG on a scale of 0–255. Red and blue give the same ordering for the centre against both neighbours. The three channels share image information. Row 191 is the weakest reversal, just five green levels below its dimmer neighbour. The two central reversals are 27 and 25 levels deep. Sampling, lighting, resizing and compression can affect such narrow patterns.

At row 205 the allowable lines fall between x574.95 and x575.38, all at least 5.62 pixels left of the picked middle at x581. **Alignment between the bright spots does not establish a line into the middle.** The dark area is larger than its picked centre. [Bounds by row](gap-bounds.csv) · [Pixel values along fitted lines](gap-pixels.csv)

## How much depends on one point?

I split the previously selected peaks at their first missing row. I fitted column against row by least squares using one group and tested the other. I also read every intervening row within the test group, including rows 199 and 201 which failed the original threshold. A peak here means the nearest predicted pixel is strictly brighter than each immediate neighbour. The earlier selection required stronger contrast.

| Fit in photo 114 | Exact green peaks in test span | Largest horizontal miss at previously selected test points |
| --- | ---: | ---: |
| Seven upper points | 12 of 12 | 0.46 px |
| Omit the last upper point | 2 of 12 | 2.00 px |
| Estimate upper peak centres between pixels | 3 of 12 | 1.25 px |
| Ten lower points, looking up | 6 of 7 | 0.64 px |

The first six points lie in column 573. Row 190 moves one pixel right. That single step gives the line its slope. In **Top down** the fitted line itself rounds to 573 on row 190, beside the selected peak. The viewer shows the measured points in amber and evaluates the bars along the fitted line. **Peak centres** uses the vertex of the parabola through each peak and its neighbours. This is another model of a peak, with no guarantee of extra accuracy.

The reverse fit is steadier. Removing any one lower point leaves every upper point within 0.75 pixels of the prediction. In [110](evidence/paths/J012.jpg) the upper fit predicts both lower peaks. In [111](evidence/paths/J007.jpg) it misses both by one column. Each offers only two previously selected lower points and the physical identity across images remains uncertain. [All fits and omissions](gap-fits.csv)

I slid the same rounded pattern across the image without changing its shape. Only one of 1,021 horizontal placements at rows 195–206 gives 12 peaks in green. Across the frame, 16 of 576,865 placements do, including the original. Comparing two columns away instead yields 286. These [control counts](gap-controls.csv) describe this chosen pattern. I had already seen the photo, the windows overlap and the tests reuse pixels. They give no probability of a physical connection.

## Can another photograph resolve the gap?

I added [Donetsk 112](https://www.flickr.com/photos/jeroenakkermans/14542234227) from Jeroen Akkermans’s 23 July album. The [working copy](evidence/paths/J015.jpg) is a different exposure between [111](https://www.flickr.com/photos/jeroenakkermans/14726319534) and [114](https://www.flickr.com/photos/jeroenakkermans/14542042599) by camera time. I also used [110](https://www.flickr.com/photos/jeroenakkermans/14542021030). All four are 1,024 × 576. [Inventory and hashes](evidence/paths/inventory.csv)

Only four point pairs survived direct matching from 114 to 112, just enough to specify a projective map without a spare check. I instead used two intermediate views, 110 and 111. For each I tried the earlier local alignment and a wider panel match as the first step, then a texture match to 112. I excluded feature centres inside the detail boxes during texture matching. Descriptor patches can extend across those boxes. The local fit uses the earlier middle and nearby references. All four routes assume their mappings extend to the unknown detail.

The four rows cover only 1.18–1.31 pixels along the mapped line. The four estimates for the pixel at (574, 192) are as much as 2.23 pixels apart. Enlarging the exclusion boxes by 10 and 30 pixels gives spreads of 1.89 and 15.67 pixels. At the widest setting one estimate moves above the tear. The spread describes sensitivity to the chosen references. Photo 112 lacks the resolution and registration needed to identify the same dark interval.

[Candidate matches](gap-matches.csv) · [Maps and residuals](gap-models.csv) · [Projected positions and RGB values](gap-locations.csv)

## Reproduction

Run [gap.py](scripts/gap.py) and [check-gap.py](scripts/check-gap.py) after [the previous measurements](README.md#reproduce-the-measurements). Both read working copies. The full-resolution archives stayed in reserve. No published damage classifications or trajectories enter the test.

For each selected point the allowed slope and intercept satisfy two linear inequalities. I evaluated their feasible intersections, then verified the extrema with linear programming. The independent checks also recalculate the predictions, RGB samples, window counts and map transfers. To avoid floating-point noise at exact half columns in two omission tests, I round fitted coordinates to nine decimal places before taking the nearest even integer at ties.
