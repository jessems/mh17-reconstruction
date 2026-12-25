# Does the timber-jig pair resolve the depth of the sill?

**The close photographs show a consistent three-mark pattern from different viewpoints. The local pattern alone gives little evidence for depth.** A flat image transformation fitted outside the entire group predicts the three approximate centres to within 0.91 pixel in the smaller picture. The direction along which depth could be measured changes substantially when seven matches on a single background feature are removed.

## Which photographs overlap on the metal?

The [archive inventory](evidence/left-bridge/inventory.csv) identifies four original image files or embedded rasters. I worked directly with the pixels. The labels refer to image objects in the archive, without using accompanying interpretations.

* [u20 and tno9](evidence/jig-geometry/u20-tno9.csv) show the timber structure from a distance. All 69 matches accepted by a whole-image projective transformation fall above the sill, mainly on the hall windows and wall. Their maximum rows are 343 and 308 respectively. This apparent agreement supplies no direct match on the openings.
* [nlr64 and nlr96](evidence/jig-geometry/nlr64-nlr96.csv) show the sill at 999 × 836 and 634 × 784 pixels, on PDF pages 19 and 26. A whole-image projective fit accepts 124 of 172 candidate pairs. Seven matches cluster on a metal detail visible through the upper opening in nlr64 around (300, 85). In nlr96 it appears around (450, 215). Those features fall 161–172 pixels from their positions predicted by the dominant map. The visible overlap of foreground and background changes too. This is evidence against one photograph being a simple crop or rescale of the other. It cannot determine a metric camera baseline. The seven matches sample one small area and could share error.

## Mask the entire opening group

I excluded a rectangle around the three marks from both sides of the fit. In nlr64 the region runs from (650, 230) to (800, 325), in nlr96 from (447, 327) to (515, 369). For the reference test I used surrounding features inside (500, 105) to (940, 380) in nlr64. The robust projective fit retained 63 of 70 candidates. This is a two-dimensional map with eight free parameters. No panel shape was supplied.

| Mark | nlr64 reading | nlr96 reading | nlr96 prediction | Miss |
|---|---|---|---|---:|
| P10 | 695, 260 | 463, 342 | 463.82, 342.38 | 0.91 px |
| Below P10 | 710, 297 | 470, 358 | 470.76, 358.19 | 0.79 px |
| P11 | 769, 282 | 499, 351 | 498.67, 351.07 | 0.34 px |

These [rough readings](evidence/jig-geometry/targets.csv) are independent hand estimates of apparent centres. A centre need not correspond to a precise material point. Repeating the projection with the [separate rim readings](evidence/jig-rims/model.json) and the same matrix gives 0.91, 1.38 and 1.10 px. Variation between clicks is comparable with the residuals. Twelve explored [control rectangles](evidence/jig-geometry/planes.csv) gave misses between 0.34 and 1.90 px with the first readings. These ranges are sensitivity checks.

Nine of ten [automatic feature pairs](evidence/jig-geometry/features.csv) in the withheld nlr64 region missed by 0.26–0.92 px. The tenth pairs (776, 292) near P11 to (215, 423), a miss of 295 px. I retained that failure. The median over all ten is 0.63 px. Most good pairs cluster around P10 and the lower opening. They do not trace the entire P11 rim.

## How much stereo information survives?

I also fitted a fundamental matrix outside the same two rectangles. A point in the first image then projects to a line of possible locations in the second view. A small perpendicular miss still leaves position along this line unconstrained. I shuffled the candidates 40 times, then repeated the same procedure with the seven matches from the distant patch excluded. Each row below gives the median over those runs. Angles are image directions at P10, measured from positive image x towards increasing row, modulo 180 degrees.

| Candidates | Inliers | Withheld feature distance to line | Distant patch distance to line | P10 line angle |
|---|---:|---:|---:|---:|
| All 162 outside the mask | 130 | 0.40 px | 0.37 px | −1.67° |
| Remaining 155 | 124 | 0.37 px | 87.30 px | 16.25° |

The [80 fits](evidence/jig-geometry/stereo.csv) use the same underlying readings. The change of about 18° quantifies sensitivity to one patch. It is neither a camera separation angle nor a trajectory. The near agreement on the sill persists under competing geometries. More widely distributed, independently identified features at different depths and camera calibration would be needed for reliable 3D relief. The two exposures can help identify marks without relocating the panel on the later display.

## Reproduction

Run [scripts/jig-geometry.py](scripts/jig-geometry.py) with NumPy and OpenCV after the [archive extraction](LEFT-BRIDGE.md). The script checks each source SHA-256 against the inventory. Feature matching uses reciprocal nearest neighbours with RootSIFT, a 0.78 ratio in the forward direction and duplicate suppression within 3 and 1.5 pixels respectively. This differs from the exploratory archive search. OpenCV USAC_MAGSAC uses thresholds of 3 px for the global homographies, 2 px for the local maps and 1.5 px for the fundamental matrices. Reported line distances use the second image only. No annotations or support positions were selected as camera controls for the local map.
