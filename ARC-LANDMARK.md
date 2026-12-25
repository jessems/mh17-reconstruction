# Can a visible mark connect P10 to the surrounding sheet?

A bright streak appears to leave the P10 edge near station 27. A short dark dash lies beside its path, and a small darker spot lies farther down. The [J007](evidence/arc-landmark/J007.png), [J012](evidence/arc-landmark/J012.png) and [J015](evidence/arc-landmark/J015.png) panels show the hand readings in green, gold and cyan respectively for streak, dash and spot. [J014](evidence/arc-landmark/J014.png) and [J008](evidence/arc-landmark/J008.png) instead show nominal three-view predictions. All panels pair a 5× pixel enlargement with an overlay. Original Jeroen Akkermans image links, hashes and crop offsets are in [sources](evidence/p10/sources.csv).

I marked each feature in three native crops, then measured a centre using squared positive contrast against the median of a circular aperture, reversing contrast for the two dark marks. The table uses a 4 px radius and reports the range for radii 3–6. Least squares fits each point to the three image coordinates with fixed July cameras, no constraint tying the features to each other or to the local sheet. J014 and J008 were inspected but excluded from these fits. Their predictions are nominal P10 crop pixels. Heights use local spacing units.

| Candidate | Nearest J007 station and distance | Height | Range | J014 | J008 | Worst omitted fit view |
|---|---|---:|---:|---|---|---:|
| Streak start | 27, 3.62 px | .225 | .218–.226 | 79.26, 62.42 | 131.20, 61.26 | 3.62 px |
| Dash | 33, 21.08 px | .178 | .172–.179 | 88.61, 74.72 | 144.14, 79.25 | 3.90 px |
| Spot | 36, 24.53 px | .140 | .136–.143 | 91.80, 85.86 | 148.70, 103.13 | 2.35 px |

The spot is the most repeatable of these candidates under the initial manual readings. Its maximum omitted-view error increases from 0.78 to 2.35 px with the 4 px measurement. The streak may be a reflection. The three locations differ along and away from the rim. Their descending fitted heights alone cannot establish continuity.

Run `python -B scripts/arc-landmark.py` with NumPy, SciPy and OpenCV from the project root. [Initial readings](evidence/arc-landmark/readings.csv) and [aperture sensitivity](evidence/arc-landmark/refine.csv) include XYZ, coordinates and omit-one-view errors.

## Withheld views and reference heights

J014 has a localized dark dot at (92, 86), 0.25 px from the predicted spot. Its gray level is 133 versus a 7 × 7 median of 166. It is at least 28 levels darker than all eight sampled surrounding pixels. The dash is weaker at (89, 73), with 164 versus 178 and only seven levels of separation. The streak prediction lands on a bright ridge without a distinct point. The [tests](evidence/arc-landmark/checks.csv) include the strongest isolation within ±2 px of the rounded prediction using axial neighbours three pixels away and diagonals two pixels away in each axis.

In J008 the spot falls 1.00 px inside the modeled edge. Its predicted gray varies from 66 to 158 across nominal and shifted alignments. The streak and dash are also within 1.01 px of the modeled edge. The J008 photo supplies no secure confirmation in this test. The clearance is a 2D projection relative to the closest sampled rim and changes little when the same shift is applied to both. Visibility depends on the actual surface.

| Radius 4 reading | Above local plane | Below nearest joint rim | J014 clearance | J008 clearance |
|---|---:|---:|---:|---:|
| Streak | .127 | .037 | +2.55 px | −1.00 px |
| Dash | .078 | .062 | +8.66 px | +0.61 px |
| Spot | .032 | .079 | +9.99 px | −1.00 px |

[Local geometry](evidence/arc-landmark/geometry.csv) uses the joint P10 heights and the robust neighbouring plane in `scripts/five.py`, evaluated on each landmark’s J007 ray. Shared cameras and surrounding texture enter this comparison. The declining offsets are compatible with a slope, but each location is closest to a different rim station.

## How distinctive is the dark dot?

The dot's 28-level isolation exceeded all [900 nearby controls](evidence/arc-landmark/controls.csv), whose maximum was 19. Controls were integer pixels 3–20 px from the rounded prediction and more than three pixels outside the nearest modeled edge. They are correlated. On the [same J007 ray](evidence/arc-landmark/alternatives.csv), J014 isolation peaked at height .136 compared with the fitted .140. At heights differing from that fit by more than .05, maximum isolation was 0.16. This comparison uses bilinear sampling, which explains the lower peak of 26.2 versus 28 at the nearest integer pixel.

The [direct path from dash to dot](evidence/arc-landmark/bridge.csv) has no repeatable dark line through its middle. At the midpoint J007 and J012 are respectively 1.7 and 0.7 levels brighter than their darker flank three pixels away. The dash lies away from the rim. A connection to the rim remains uncertain.

## The pale streak

I followed local bright pixels in J007 within ±3 rows of a line drawn through the apparent streak, sampling every four columns. At each point I tested heights 0–.320 in steps of .001. I selected the height maximizing the weakest contrast against both flanks three pixels away among J012, J015 and J014. This is an exploratory joint fit. [Individual results](evidence/arc-landmark/streak.csv) also include each view's own optimum.

- J007 columns 238–254 support a common bright segment at fitted heights .113–.117 with both flanks at least six levels darker in all four views. J012 alone favours other heights, .159–.239.
- At columns 218–234 none of five samples clears even five levels in every view at any common height.
- Closer to the rim, the fitted heights jump from .278–.306 at columns 198–202 to .170–.185 at 206–214.

The outer segment repeats. The interruption and disagreement about depth leave a scratch, paint and a view-dependent highlight unresolved.

## Registration sensitivity

The [stress test](evidence/arc-landmark/perturb.csv) perturbs each training view's horizontal and vertical readings by ±1 or ±2 px, testing all 64 sign combinations at each size. This approximates image translations with fixed cameras and a fixed reference rim. It does not model full calibration uncertainty. The [ranges](evidence/arc-landmark/ranges.csv) are sensitivity checks, with size zero reserved for the aperture sweep.

| Feature | Height at ±1 px | J014 miss at ±1 px | J008 clearance at ±1 px | Height at ±2 px |
|---|---:|---:|---:|---:|
| Spot | .118–.162 | .14–1.42 px | −4.55 to +2.48 px | .096–.184 |
| Dash | .156–.200 | 1.22–2.55 px | −2.98 to +4.21 px | .134–.222 |
| Bright ridge | .203–.247 | 1.07–2.44 px | −4.80 to +2.81 px | .181–.269 |

J014 misses use the most isolated nearby pixels, including the tentative dash and ridge. With aperture changes alone the spot projects within .44 px of the J014 dot. Its J008 clearance stays negative, then changes sign under small registration errors. A claim of definite occlusion would overstate this result. When all three features share each view's translation, even ±2 px leaves the dash .0382–.0386 above the spot. Independent errors in choosing feature centres could change this ordering. No observation here demonstrates an intact material bridge.
