# Can a rear photograph show what P10’s upper edge is attached to?

The sampled rear strip and the upper edge of P10 occupy separate locations in every one of the 32 tested camera placements. That strip could nevertheless conceal part of the edge. Neither photograph identifies the back face of the edge itself.

## Which photographs cover this part?

The [reverse-view search](REVERSE.md) identified Jeroen Akkermans’ Donetsk 120 and 121 as views of the reverse of this assembly. I checked their [native crop hashes](evidence/behind/sources.csv) and inspected the predicted area in [J058](evidence/behind/J058.png) and [J075](evidence/behind/J075.png). The rear crops show a diagonal assembly, a row of projections and a dark area above round heads. The predicted locations do not reveal a distinct matching back rim. The earlier [search of 311 derivatives](reverse-screen.csv) could miss another angle. The [separate channel close-ups](BEHIND.md) lack a verified registration to this boundary.

## Does a rear sightline pass through the sampled strip?

I used stations 24–38 on the [five-photo upper edge](FIVE.md), the zero-offset J007 rays and the winning heights. For each [rear camera placement](REARLINE.md) I projected those same 15 points into each native crop. I then triangulated the 82 distinct [strip texture pairs](evidence/behind/rail1.csv) with that placement. All image coordinates are native crop pixels from the upper left.

| Main fit | J058 | J075 |
|---|---:|---:|
| Station 24 | (761, 685) | (479, 478) |
| Station 38 | (748, 715) | (466, 498) |
| Inside the image hull of texture samples | 0 of 15 | 4 of 15 |
| Fraction of distance from camera to arc where the fitted plane intersects | 0.901–0.917 | 0.939–0.950 |
| Crossings within the fitted plane’s sampled area | 0 of 15 | 5 of 15 |
| Largest position change across camera placements | 90.2 px | 46.4 px |
| [Withheld fold miss](evidence/rearline/registration.csv) | 72.4 px | 36.8 px |

The J058 predictions lie 14–45 px beyond the texture hull. Transferring them to J075 by the strip homography differs from projecting the arc directly by 36–44 px. This comparison extrapolates beyond the matches, and the withheld landmark misses are comparable to the discrepancy.

To check depth order, I fitted a plane through the 82 samples by minimizing squared perpendicular distance. A crossing of this plane between the camera and P10 is possible at all stations in both cameras for 30 of the 32 fits. Restricting the plane to the convex hull of the projected samples leaves only four fits with even one station crossing inside that area in both views. In the main fit J075 stations 34–38 pass that test. Station 34 clears the boundary by only 0.001 reference spacing. Fitting the plane smooths out depth variation, explaining why the count differs from the image hull. A hull can span empty space and the strip can extend outside it. These calculations do not establish occlusion or a clear sightline. [Per-station results](evidence/arc-back/projections.csv).

## Could the measured strip itself be the upper edge?

One unit is the [July reference spacing](TRACE.md). In the main fit the arc has heights +0.202 to +0.266 toward the front cameras. The triangulated samples range from −2.700 to −1.162. The nearest sample lies 2.476 spacings from the 14 straight segments joining the arc stations.

I also allowed every location inside the complete 3D convex hull of the measured strip samples. This deliberately fills gaps between samples without extending beyond them. The minimum separation is 2.430 spacings in the main fit and 0.450 across all 32 placements. The smaller gap occurs near station 34.32 with the nine-control fit at 105% focal length. The nearest actual sampled point across all fits is 0.530 spacings away at station 38 with nine controls and 110% focal length. Two fits give overlapping height intervals but still separate the features laterally. [Nearest points and hull distances](evidence/arc-back/nearest.csv).

These are conditional distances. The fits reuse photographs and registrations, so the smallest tested gap is no universal bound on the physical gap. The test cannot exclude an unmeasured part extending from the strip toward the opening.

## Can another rear feature identify this edge?

I searched larger windows around the predictions, including neighbouring projections, heads and dark material beyond the sampled strip. The windows extend from (470, 440) to (1040, 980) in J058 and (270, 300) to (710, 670) in J075. The search used reciprocal RootSIFT matches with distance ratio below 0.8 at full, three-quarter and half size, with and without local contrast enhancement. I kept the better match when two fell within 5 px in either photo. Of 1,173 candidates, 415 remained.

I excluded matches within 5 px of any previous rear camera texture pair, strip pair or measured round centre in either image. I required the triangulated point to project within 2 px of each rear reading. In the main placement, 300 [texture pairs](evidence/arc-back/texture.csv) passed both checks. The closest to a common station still missed by 38.59 px in the worse view. Low-contrast and smooth edges can elude this detector.

The [best apparent match across all camera choices](evidence/arc-back/best.csv) is near a projection along the fastener row at (690.4, 635.7) in J058 and (459.6, 457.4) in J075. It was selected after searching the fits. This feature agrees across the two rear cameras to within 1.01 px in the nine-control 110% fit but misses the front arc in three dimensions by 0.600 spacing there.

| Placement | Closest station to [pair 147](evidence/arc-back/candidate.csv) | Worse image miss |
|---|---:|---:|
| Nine controls, 110% focal length | 31 | 5.65 px |
| Nine controls, 105% | 30 | 30.85 px |
| All controls, 100% | 28 | 83.33 px |

## What precision would distinguish edge from sheet?

I substituted the [local sheet heights](evidence/five/arc.csv) on the same J007 rays. In the main fit the [separation between predictions](evidence/arc-back/discrimination.csv) is 6.03–14.70 px in J058 and 4.00–9.64 px in J075. For a known station, a combined position error smaller than half the separation guarantees the nearer of the two predictions wins. At median separation that means about 6.05 and 3.99 px respectively. The withheld fold misses greatly exceed those margins. They measure errors at one different landmark and cannot set an error bar here.

Even in the placement most favourable to pair 147, the sheet prediction comes within 8.74 px in the worse image. The few pixels of improvement with the raised edge cannot identify which physical surface the pair belongs to. A clear rear view of the same boundary remains unverified.

## Reproduction

Run [scripts/arc-back.py](scripts/arc-back.py) from the project root using NumPy, SciPy and OpenCV. The script minimizes squared distance from each segment to the convex hull’s half-spaces, constraining the segment parameter to [0, 1]. The pair index starts at zero after sorting and removing duplicate pixel tuples.
