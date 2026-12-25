# MH17 | Where does the gouged grey skin belong?

**The seven gouges in N007 are on the cockpit roof above the right windscreen. The nearby point predicts their angles to about 8° on average, but the first version of that point lies behind the metal at all seven marks.** The refitted point lies almost along the surface. We cannot establish a direct path from it.

[Compare the gouges on the 3D roof](index.html#/story/grey-skin) · [Read the seven measurements](evidence/grey-skin/gouges.csv)

## Following the metal from the field to the roof

![The opening, paint lines and scuff in the field and on the recovered roof](evidence/grey-skin/match.jpg)

*Follow the large opening (1), the ends of two narrow paint lines (2 and 3) and the scuff (4). The pair of gouges at the seam includes A (5, blue). The photographs turn relative to one another. N012 by Jeroen Akkermans, D595 by the Dutch Safety Board and X16 by Peter Dejong for AP. All are crops.*

The [earlier study](NEIGHBOUR-MARKS.md) measured the gouges in close-ups. The wider photograph [N012](https://www.flickr.com/photos/jeroenakkermans/16866101795/) shows both the seam and the large opening. That opening is already on our [roof model](ASSEMBLY.md). The [whole front photograph](evidence/aircraft/H16.jpg) shows how the sheet joins the right window frames. Right means the aircraft’s right, on the left when looking at the nose.

We matched the texture of N007 and N011 to N012. Leaving out one accepted feature match at a time, the median misses were 1.4 and 1.2 pixels in the 4,608-pixel photograph. The 383 and 108 matches include nearby details of the same marks. They are a check on the image alignment. [Match coordinates](evidence/grey-skin/close-ups.csv)

For a first check across dates, we used five centres in N012. Four are in gold above. The fifth is a round mark at the far left of N012. We fitted a perspective transformation as if the patch were flat and predicted the other centres. No gouge angle or proposed source went into the match.

| Photograph | Other centres | Median miss |
|---|---:|---:|
| [D595, roof detail](evidence/cockpit-state/D595.jpg) | 9 | 9.9 px |
| [X16, front](evidence/cockpit-state/X16-roof.png) | 8 | 11.6 px |
| [D590, oblique](evidence/aircraft/D590.jpg) | 8 | 7.9 px |

The sheet bends, and some edges have folded between views. The match identifies the patch more reliably than any one edge. [All readings and errors](evidence/grey-skin/identification.csv)

## One earlier mark was misplaced

![The paint line ends at H in gold, with the old readings in blue](evidence/grey-skin/pit.jpg)

*Gold circles mark the end of the paint line. Blue circles mark the earlier readings. X16 by Peter Dejong for AP, H12 from AD.*

The end of the upper paint line in N012 is gouge H. In the X16 crop it is at x = 982. The earlier roof “pit” reading was at 1,019, near the torn edge. A similar shift affects H12. Matching H in X16 and D590 predicts the end in [H12](evidence/aircraft/H12.jpg) within 0.5 pixel. The old 3D fit places it 12 pixels away.

We replaced that landmark for this study and also tried leaving it out. The earlier opening fits retain their original inputs for comparison. H is the same feature as the pit in D590. Counting both would duplicate it. [Position check](evidence/grey-skin/pit.csv)

## A photograph left out

![Blue circles predict positions on the lifted roof. Gold dots mark the readings.](evidence/grey-skin/lift.jpg)

*The roof being lifted, L08, RTL / ANP. The crop is enlarged. Errors use original pixels.*

We registered N012 to D590 with all 13 centres visible in both and placed the N007 endpoints on the curved roof. We held [L08](evidence/cockpit-state/L08.jpg) out of that reconstruction. Ten other roof landmarks set its camera. The seven predicted centres missed the readings by **2.8 pixels on average**, with the largest miss 4.1 pixels. The centres span about 40 pixels across.

Reassigning the seven names all 5,040 ways gave a typical mean miss of 25.5 pixels. Only the original order did as well as 2.8 pixels. This checks the layout within the chosen patch. We had already inspected the pictures, so it is neither a blind identification nor a probability of finding such a pattern anywhere on the aircraft. [Camera trials](evidence/grey-skin/lift.csv)

## Can the nearby point reach the gouges?

![Seven original gouge readings on N007](evidence/grey-skin/seven.jpg)

*N007, Jeroen Akkermans. Gold lines are the previously recorded endpoints. Neither end has an assigned direction of travel.*

We kept the [first point](NEAR-POINT.md), the [point refitted using better views](STEEP-VIEW.md) and the [parallel direction](RING-STRIP.md) fixed. All three came from the roadside panel. For each gouge we projected the proposed path onto the surface and compared it with the long line. Then we checked which side of the surface it came from.

| Panel prediction | Mean angle error | Mean elevation above the surface | Marks facing away |
|---|---:|---:|---:|
| First point | 7.8° | −6.3° | 7 of 7 |
| Refitted point | 7.7° | about 0° | 3 of 7 |
| Parallel paths | 35.8° | +49.2° | 0 of 7 |

A path at zero elevation grazes the metal. A negative angle puts the proposed point on the inside of the local plane. A straight approach from there would meet the back of that patch. Positive elevation allows an outside approach locally. Other parts of the aircraft might still be in the way.

**The angles and the side of approach tell different stories.** The first point gives a good slope from the wrong side. The refit ranges from −0.9° to +0.5°. We cannot recover the roof shape at the time of damage that precisely.

## How much the answer moves

- **Roof shape.** Leaving out five groups of roof controls in turn puts the refit between 3.4° below and 1.2° above the surface on average. Anything from zero to seven marks faces away. A flat patch through six nearby positions measured in two views gives +1.0°. Omitting H gives +0.1°. The first point stays below in all these cases.
- **Intact reference.** The [nominal outline](WHOLE.md) puts the roof 11 to 13 cm lower at the same aft and right coordinates. Turning the marks with that surface gives −3.1° for the first point and +2.8° for the refit. The drawing uses simplified cross sections. It cannot settle which surface is right.
- **Photograph alignment.** With only the five anchors the first point misses by 10.5°. Dropping all seven gouge centres from the flat transformation leaves the test area beyond the remaining controls. The miss rises to 22.9°, against 55.2° for parallel paths. A pinhole camera oriented on the seven other centres, using the focal length recorded in N012, gives 6.9° against 35.3° on the fitted local planes. The exact 8° depends on the method.
- **Repeated readings.** A, B and C appear in N011 too. The first point misses those three by 11.9° in N007 and 14.5° in N011. C alone changes from 19° to 30°. It is hard to pick its ends. These are three repeated readings, not three more tests.
- **Fasteners as a separate check.** The earlier camera correction used round fastener heads. Comparing angles to the seam in N007, the roof method agrees within 2° for H, I, J and K. It gives angles 6° to 11° smaller for A, B and C near the torn edge. That difference is comparable to the mean error of the point prediction. [Angles to the seam](evidence/grey-skin/seam.csv)
- **Choice of panel photographs.** Changing the viewing angle cutoff for the panel from 25° to 45° changes the mean elevation from +7.8° to −0.7°, while the mean angle error stays close to 8°.

[All geometry trials](evidence/grey-skin/trials.csv) · [Other panel refits](evidence/grey-skin/panel-refits.csv)

## What this leaves open

The [next study](ROOF-CURVATURE.md) fits the roof to pre-crash photographs and follows each line past the windscreen. Its surface differs from the mounted one used here.

One reader chose long gouges before this placement. Seven marks close together on a single bent patch give one local comparison. Some endpoints extend beyond the area bounded by the roof matches. The 3D detail uses a rectangular crop of N012 on a smooth surface. Its border is just the edge of the picture.

N015 overlaps the large opening and N060 overlaps the round mark. Their transfers are less secure, and several endpoints require extrapolation. The table includes them for inspection. We did not pool them with N007 or assume the paint chips in N014 and N082 belong to this patch.

The gouges could have formed at a different time or by a different process from the small marks. This test does not identify a cause or locate an explosion. The [earlier roof test](ROOF-TEST.md) used the outline of the large opening and a point fitted to other openings. That result concerns a different measurement and a different prediction.

## Reproduction

Use the [November originals](FLICKR.md) named N007.jpg, N011.jpg, N012.jpg, N015.jpg and N060.jpg in one folder. The script verifies the hashes in the [source readings](src/grey-skin.json), uses the [previous endpoints](src/neighbour-marks.json) and reuses the project’s camera fits. It needs Python, OpenCV, NumPy and SciPy.

```sh
OPENBLAS_NUM_THREADS=1 python scripts/grey-skin.py FOLDER
node scripts/hub.mjs
node scripts/check-hub.mjs
```

[Source photographs and credits](evidence/cockpit-state/sources.csv) · [Measured lines in 3D](evidence/grey-skin/model.json) · [Calculation](scripts/grey-skin.py)
