# Does the upper edge of P10 project above its surroundings?

**[Inspect the P10 edge in five photographs](aircraft.html#arc)** · [Standalone 3D comparison](arc-check.html) · [Five rounds of checks](FIVE.md). Four photos support a common boundary along part of the J007 trace. Individual photos also contain competing edges. The lower opening and P11 remain ambiguous.

[Compare all three openings with the local surface](SKIN-MAP.md) · [Interactive photo and alignment checks](skin-map.html). The original camera fits below are preserved for comparison.

**The right part of the apparent upper rim fits a raised arc in three July views.** In J007 the fitted height over the 60–80% section of that arc is +0.25 to +0.27 of the reference spacing. A fourth image aligns closely at the chosen smoothing level. A fifth image disagrees by several pixels. The result concerns a visible boundary. An overlapping fragment, a changing silhouette or an edge of the sheet could produce it. No original position, motion or impact direction follows.

![Comparison of predicted and observed edges](evidence/lip-top/check.svg)

## A different check from the bright strip

The [earlier study](P10.md) used individual landmarks on the lower bright edge and the upper pale patch. Here I followed the upper boundary between the bright outer surface and the darker opening, from the left end around the top and down the right side. The [native J007](evidence/cockpit/J007.png), [J012](evidence/cockpit/J012.png) and [J015](evidence/cockpit/J015.png) crops are from Jeroen Akkermans’ July photographs. The [crop register](evidence/p10/sources.csv) gives the hashes. I checked that overlap pixels match exactly.

I resampled the first 9, 8 and 7 vertices respectively of the [existing upper traces](src/cockpit-damage.json) at 401 equally spaced positions per photo. I tried both that manual trace and an intensity-based refinement. The refinement takes the largest brightness drop between samples one pixel either side of a trial centre along the inward normal. I searched six pixels each way in quarter-pixel steps after Gaussian smoothing at σ = 1.3 px. A bright glint or shadow may influence the result.

Holding one photo fixed, I sampled 41 positions along its trace. For each viewing ray I tried depths from −0.65 to +0.65 in increments of 0.0025 of the [July row spacing](TRACE.md), positive toward the front-view cameras. At each depth I measured the distance to the nearest trace sample in each other photo and minimized the larger distance. The test allows correspondence to move along the outline. It does not force the three views to identify one material point or impose a smooth 3D edge. The reported bounds are extremes of passing grid samples and may span gaps.

I focused on positions 24–32 of 0–40 after inspecting the profiles. The left part gives ambiguous depth and includes zero in several samples. The chosen nine positions are adjacent and correlated. The percentage is measured separately in each image, so changing the anchor can test a slightly different part of the edge.

| Anchor, refined | Best depths | Smallest passing depth at 4 px | Worst-view miss when flat |
|---|---:|---:|---:|
| J007 | +0.252 to +0.270 | +0.157 | 11.6–15.8 px |
| J012 | +0.250 to +0.272 | +0.192 | 17.6–22.4 px |
| J015 | +0.245 to +0.260 | +0.192 | 17.9–28.3 px |

The manual J007 arc gives +0.242 to +0.282. With J007 fixed, even the eight-pixel allowance in both other views gives a minimum of +0.072 across the nine refined samples. I also measured signed distances to planes refitted through the nearest 5, 7, 9 or all 13 reference centres at each fitted location. All passing samples at four pixels remain at least +0.105 above those planes. This tests local slope and support selection. It leaves curvature between controls and calibration uncertainty unresolved.

[All profiles](evidence/lip-top/profiles.csv) · [Local planes](evidence/lip-top/planes.csv)

## Two unused edge traces

I projected the J007 solution and its zero-depth alternative into [J014](evidence/p10/J014.png) and [J008](evidence/p10/J008.png). Neither supplied edge measurements to the fit. Both images were familiar, their camera fits share data and I inspected the projections before choosing the final test. I measured brightness two pixels outside minus brightness two pixels inside along the projected manual zero-depth curve’s normal. I also searched ±15 px for the strongest such difference. The sign of the shift is positive toward the brighter exterior.

| View, σ = 1.3 px | Median contrast at fitted arc | At flat prediction | Shift to strongest contrast from fitted arc |
|---|---:|---:|---:|
| J014 | 129 | 3 | −0.25 to +0.50 px |
| J008 | −6 | 1 | −8.25 to −4.50 px |

The J008 median shift is −6.50 px. At σ = 2 px a competing J014 edge wins at three of nine stations, shifting by −10 to −11.75 px. The strong J014 agreement at the main setting is therefore insufficient to identify the same physical edge from every angle. No association between this arc and the lower bright strip was imposed.

[All contrast checks](evidence/lip-top/checks.csv) · [Model and predictions](evidence/lip-top/model.json) · [Calculation](scripts/lip-top.py). Run `python3 scripts/lip-top.py` from the project root with NumPy, SciPy and OpenCV.
