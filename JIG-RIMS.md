# MH17 | Do the timber-jig photographs separate the two lower marks?

**Yes, as visible features.** The clearest photograph shows an ochre patch below the broad opening and a narrow dark slot to its right. A band of lighter grey separates them. Two more oblique photographs show the same arrangement at lower resolution. The apparent outlines change with viewing angle and lighting. These images cannot identify which part of either mark is visible in the [AP front photograph](SIDE-BUNDLE.md).

## Find the group

On the damaged silver panel below the window sill, follow the long split downward from the upper dent. Just to the right of the split lies the broad hooked mark labelled P10. A smaller patch lies below it, slightly to its right. The narrow oblique slot farther right is the candidate P11. A pale elongated smudge sits just above the slot. I assigned these names by appearance and relative position. A wrong identification remains possible. No annotation, written interpretation, support position or inferred direction entered the readings.

| Native crop | P10 | Below P10 | P11 | Lower to P11 |
|---|---:|---:|---:|---:|
| [nlr64](evidence/jig-rims/nlr64.png) | 695, 260 | 711, 298 | 768, 282 | 59.20 px |
| [nlr96](evidence/jig-rims/nlr96.png) | 463, 342 | 470, 358 | 498, 350 | 29.12 px |
| [u20](evidence/jig-rims/u20.png) | 1081, 409 | 1092, 421 | 1104, 412 | 15.00 px |

The coordinates are approximate points inside the visible patterns in the full source image, starting at zero at the top left. The [crop origins and source hashes](evidence/jig-rims/model.json) allow direct checks. The first two images are original embedded JPEG objects 64 and 96 on PDF pages 19 and 26 of the local nlr.pdf. The third is the archived [u20 JPEG](https://www.metabunk.org/attachments/original-jpg.13617/). Its superimposed arrows and watermark lie outside the measured crop. The [archive inventory](evidence/left-bridge/inventory.csv) records each input. The wider tno9 image gives too little detail here for a confident additional reading.

## How distinct are the two marks?

I decoded each source directly as 8-bit grayscale. At a threshold of less than 100, the upper limit of the earlier AP tests, I found the connected set of dark pixels containing each reading. The table allows edge and diagonal connections. The nearest separation is the minimum Euclidean distance between pixel centres in the two sets. A dark region may include shadow and miss bright parts of an aperture. The gap between these sets is **not a measurement of metal width**.

| View | Lower pixels | P11 pixels | Nearest separation | First threshold joining them, edge only / with diagonals |
|---|---:|---:|---:|---:|
| nlr64 | 238 | 221 | 41.68 px | 139 / 138 |
| nlr96 | 10 | 7 | 23.77 px | 170 / 170 |
| u20 | 13 | 5 | 12.21 px | 170 / 170 |

The [threshold sweep](evidence/jig-rims/thresholds.csv) shows why a dark contour alone is unreliable. At 100 the P10 reading in nlr96 is too light to be counted. In nlr64, increasing the threshold to 110 expands the P11 region from 221 to 1,321 pixels as it joins adjacent shadow. The join thresholds use all paths inside each stated crop. A larger crop may admit additional paths.

As a second check I sampled the nearest pixel at each column along a straight line from the lower reading to P11. The [middle third of each line](evidence/jig-rims/profiles.csv) has a median grey level of 146, 170 and 174 in table order. The brighter endpoints have values of 77, 98 and 82. Shifting each endpoint independently by up to one pixel on each axis gives [81 combinations per photograph](evidence/jig-rims/offsets.csv). The middle median exceeds both endpoints in 81, 57 and 81 combinations respectively. In u20 the smallest difference is only one grey level. These are sensitivity checks on the same pixels.

## What the checks leave open

The close view supports two separate image features. The smaller views can help locate the group but supply only a few pixels along some edges. They give weak control of exact rim bearings. The light band could include illumination or background effects, and the photographs alone cannot establish continuous material through the sheet thickness. Neither physical trajectories nor positions on the aircraft follow from this test.

Run `python3 scripts/jig-rims.py` from the repository root with NumPy, OpenCV and SciPy. The [script](scripts/jig-rims.py) checks source hashes against the inventory and verifies each native crop against its decoded source. Set `MH17_RESEARCH` if the archive moved. Recreate PDF extracts with [the archive screen](LEFT-BRIDGE.md) if needed.
