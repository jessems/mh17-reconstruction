# MH17 | Does the right edge below P10 stand above the sheet?

**[Inspect the P10 edge in five photographs](aircraft.html#arc)** · [Standalone 3D comparison](arc-check.html) · [Five rounds of checks](FIVE.md). Four photos support a common boundary along part of the J007 trace. Individual photos also contain competing edges. The lower opening and P11 remain ambiguous.

[Compare all three openings with the local surface](SKIN-MAP.md) · [Interactive photo and alignment checks](skin-map.html). The original camera fits below are preserved for comparison.

**The right boundary of the dark region fits closer to the front cameras than the surrounding sheet.** The fitted median offset is +0.145 spacing. The extra view J008 still misses by 7.30 native pixels when omitted from fitting, enough to question whether all five pictures show the same physical edge. A rolled rim, occlusion and the changing silhouette of a deeper object remain plausible. The images cannot establish that this boundary is attached metal or assign a direction of travel.

[Inspect the five projections](evidence/lip-lower/overlay.svg) · [Original crop register](evidence/rear-lower/sources.csv) · [Earlier pale edge study](REAR-LOWER.md)

![Measured boundaries and two sets of projections](evidence/lip-lower/overlay.svg)

## What the comparison measures

The [earlier comparison of nine openings](REPEAT.md) tested individual points, including S1 at this location. The [pale boundary](REAR-LOWER.md) separates light and dark detail inside the left part of this opening. Here I follow the boundary on the **opposite side**, where the dark area meets a thin bright band. These positions need not share a depth.

I used native July crops and the existing [image-based July camera and reference plane fit](evidence/trace/model.json). Positive depth is toward the front cameras. One unit is the median spacing between consecutive circular marks in the upper row. Each photograph has a manually chosen seed inside the dark area. I followed the eight-connected region below grey level 80 on a scale of 0–255. In each row I recorded the right edge of its last pixel. The calculations use these discrete readings. The overlay joins them for display.

I selected rows 56 through 78 in [J007](evidence/rear-lower/J007.png) after inspecting the images. They cover the outer arc away from the left pale interior. For each reading, follow its viewing ray and vary depth from −0.400 to +0.400 at intervals of 0.005 spacing. In each other photograph measure the distance to the nearest recorded boundary position. Minimize the largest of those four distances. No fixed tip or matching row number is required. This also means the method can follow a different part of a silhouette in each photo.

The [median worst miss](evidence/lip-lower/profiles.csv) falls from 13.07 native pixels on the reference plane to 3.11 pixels when depth varies. The 23 best depths range from +0.130 to +0.170 spacing. Thresholds 60 and 100 give median offsets of +0.145 and +0.150. Adjacent rows overlap in information. These are exploratory fits.

## Omit one photograph at a time

I kept J007 as the starting view and fitted depth with the other three available photographs before checking the fourth. [All predictions](evidence/lip-lower/held.csv) share previously estimated camera positions.

| Omitted view | Median miss on sheet, px | Median miss with fitted depth, px |
|---|---:|---:|
| J012 | 4.32 | 0.50 |
| J015 | 12.52 | 3.03 |
| J008 | 12.76 | 7.30 |
| J014 | 10.10 | 2.62 |

The fitted depths improve all four medians. In J008 the pale patch is largely missing and the outline is different. Its larger residual cautions against demanding a single common rim at high precision.

## What if the boundary or sheet is uncertain?

I expanded every reading by the same allowance per coordinate. For each J007 row I intersected its viewing cone with the convex envelopes of the expanded readings in the four other views. I used the corrected corner rays and linear optimization to find minimum and maximum depths. This permits intermediate positions between readings where there may be no actual edge. It is a permissive consistency test. It differs from the radial distances above.

| Allowance per coordinate | Rows requiring positive depth | Range across all 23 rows, spacings |
|---|---:|---:|
| ±2.5 px | 23 | +0.107 to +0.178 |
| ±4 px | 23 | +0.060 to +0.198 |
| ±6 px | 21 | −0.002 to +0.223 |
| ±8 px | 0 | −0.058 to +0.247 |

[All row bounds](evidence/lip-lower/rows.csv) · [View omissions](evidence/lip-lower/omissions.csv)

For the [local reference checks](evidence/lip-lower/controls.csv) I combined the source rows into a single wider envelope. I tested the plane of all 13 surrounding circular marks, each one-mark omission and 20 triangles of these marks whose projected footprints contain all 23 fitted points. At ±4 pixels the smallest offset remains +0.040 spacing across these references. At ±6 some planes admit zero. The control positions and cameras were fixed. Local curvature between references and their own reading errors are not bounded.

Run [scripts/lip-lower.py](scripts/lip-lower.py) with NumPy, SciPy and OpenCV from the project root. It checks the hashes of the five native crops and saves the [overlay coordinates](evidence/lip-lower/model.json) in each 160 × 108 crop, with the top-left pixel centre at zero.
