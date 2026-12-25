# MH17 | Which cockpit edges stand above the nearby sheet?

**[Does the P10 edge join the sheet?](aircraft.html#continuity)** · [Compare the shapes](continuity.html) · [Photographs and five rounds of tests](CONTINUITY.md). A dark spot repeats in four photos. The edge descends toward the sheet, but the visible detail stops short of establishing a join.

**[Inspect the P10 edge in five photographs](aircraft.html#arc)** · [Standalone 3D comparison](arc-check.html) · [Five rounds of checks](FIVE.md). Four photos support a common boundary along part of the J007 trace. Individual photos also contain competing edges. The lower opening and P11 remain ambiguous.

[Rotate the measured surface](skin-map.html) · [Aircraft workspace](aircraft.html#skinmap) · [Discrepancies PHOTO-121 through PHOTO-126](INCONSISTENCIES.md)

**The upper arc of P10 is the clearest candidate for a raised boundary.** Its apparent height exceeds the surrounding surface by about 0.16 of the spacing between adjacent marks. Most of the apparent height of the edge below P10 follows a broad rise in the sheet. At P11 small differences change sign under plausible choices of measurement.

One oblique photograph, J008, initially disagreed with both edges at P10. Aligning that photograph using exterior texture farther away reduced both discrepancies. Some error remains in the same direction at every tested point of the upper arc. We still cannot tell whether this is a bent lip, an overlap or a changing silhouette. A raised boundary alone gives neither an impact direction nor a second contact for a trajectory.

## Inspect the photographs

These are July field photographs by Jeroen Akkermans. The reconstruction uses our own measurements and the existing [July camera solution](evidence/trace/model.json). The interactive viewer embeds compressed copies. Each link here opens the corresponding crop at native sampling.

| [J007](evidence/skin-map/J007.png) | [J012](evidence/skin-map/J012.png) | [J015](evidence/skin-map/J015.png) | [J014](evidence/skin-map/J014.png) | [J008](evidence/skin-map/J008.png) |
|---|---|---|---|---|
| ![Front crop](evidence/skin-map/J007.png) | ![Second crop](evidence/skin-map/J012.png) | ![Third crop](evidence/skin-map/J015.png) | ![Fourth crop](evidence/skin-map/J014.png) | ![Oblique test](evidence/skin-map/J008.png) |

Choose **P10 upper arc** and **J008**. Toggle **Texture alignment** to compare the original projection with the estimate from other parts of the panel. Turn off **Marks** to see the source image. At P10 the teal circles show the strongest nearby brightness change along each probe. For **Below P10** in J008 they show the measured right boundary of a dark area. The gold points there use an edge fit that excluded J008. The 3D cloud and the bar chart retain the original multi-photo edge fits. The switch moves predictions only in J008.

## Separate the edge height from the panel shape

One unit is the median adjacent spacing of four circular marks in the upper reference row. Local x runs right and y down in the July frame. Positive z points toward the front cameras. Zero is the fitted plane of 13 reference marks. We have no measurement of this sheet before the crash. A present-day difference from a plane cannot by itself establish deformation during the event.

| Visible boundary | Height over reference | Local prediction | Difference | Range across surrounding fits |
|---|---:|---:|---:|---:|
| [P10 upper arc](LIP-TOP.md) | +0.260 | +0.098 | **+0.162** | +0.137 to +0.181 |
| [Right edge below P10](LIP-LOWER.md) | +0.145 | +0.111 | +0.034 | +0.013 to +0.048 |
| [P11 upper centre](LIP-SLOT.md) | +0.075 | +0.087 | −0.012 | −0.073 to +0.025 |
| [P11 lower centre](LIP-SLOT.md) | +0.135 | +0.107 | +0.028 | −0.047 to +0.038 |

The comparison uses the coordinate-wise median of the nine upper arc picks, the 23 lower rows and each single P11 centre pick respectively. A median position can lie between samples. The [individual edge comparisons](evidence/skin-map/rims.csv) give +0.147 to +0.181 for the nine P10 samples with the main settings. The arc was selected after looking at the data. Its measurements share pixels, cameras and tracing choices. The results apply to that section only. See the [upper arc overlays](evidence/lip-top/check.svg) and [lower edge overlays](evidence/lip-lower/overlay.svg).

For scale, at 273 ordinary surface locations surrounded by matches with a convex hull margin over 0.05, the middle 90% of offsets from the local fit ran from −0.020 to +0.027. The largest positive offset was +0.080. This compares texture with texture. The edge estimates use different measurements and could have larger errors. These [controls](evidence/skin-map/controls.csv) give a descriptive comparison only.

### How much does the panel itself rise?

I took three square samples on a line above the openings and three on a line below. For each line I compared the middle height with a straight chord between the outer heights. The locations were chosen after inspecting the surface.

| Section | Left, x = −1.5 | Middle, x = 1 | Right, x = 3.35 | Rise above chord | Range in 81 tests |
|---|---:|---:|---:|---:|---:|
| Above, y = −1.30 | −0.050 | +0.015 | +0.020 | +0.029 | +0.019 to +0.046 |
| Below, y = +2.45 | +0.045 | +0.210 | −0.115 | +0.247 | +0.224 to +0.260 |

Each square extends 0.20 unit either side of its centre. The [section tests](evidence/skin-map/sections.csv) combine 27 surface settings with horizontal shifts of −0.1, 0 and +0.1. The rise survives these choices. The photographs alone do not establish how much reflects original curvature, later bending, another surface or an error in camera geometry.

## Why J008 matters

I held the J007 image samples fixed and moved the 3D windows along their viewing rays to the measured height, zero, and the negative of the measured height. The table gives median normalized image correlation in four photos omitted from the dense fit. Larger scores indicate closer agreement. The cameras share calibration data and J013 and J060 have very similar viewpoints.

| Photo | Usable patches | Flat | Measured | Opposite |
|---|---:|---:|---:|---:|
| J008 | 225 | **0.258** | 0.217 | 0.156 |
| J010 | 283 | 0.594 | **0.676** | 0.482 |
| J013 | 283 | 0.552 | **0.612** | 0.445 |
| J060 | 283 | 0.579 | **0.642** | 0.470 |

[All checks](evidence/skin-map/held.csv) · [Subgroups](evidence/skin-map/checks.csv)

The original J008 miss at P10 was 6.5 native pixels. Moving the projection by the median vector from the predicted arc toward the measured contrast peaks improved 26 of 33 nearby texture patches. That [exploratory test](evidence/skin-map/shift.csv) uses the edge itself. It suggested a separate test.

### Estimate alignment away from P10

I searched horizontal and vertical translations from −10 to +10 pixels in half-pixel steps in J008. Each candidate used the same set of patches that fit in the image for both flat and measured surfaces over the entire search. I maximized mean patch correlation on 167 locations farther than 1.5 spacings from the P10 arc centre. I then tested 33 locations within 1.25 spacings. The intervening band was unused in this run. No edge picks entered the translation score. This was an exploratory follow-up to a known discrepancy.

The measured surface selected **6.5 pixels left and 2.0 up**. At 30 of the 33 inner locations correlation improved. These patches overlap. The counts are not independent trials.

| Surface and alignment | Median correlation on 33 inner patches | P10 median contrast miss | Lower edge median miss |
|---|---:|---:|---:|
| Measured, original alignment | 0.190 | 6.50 px | 7.30 px |
| Measured, texture alignment | **0.558** | **2.00 px** | **2.37 px** |
| Flat, original alignment | 0.455 | 6.50 px | 7.30 px |
| Flat, own best mean alignment | 0.465 | 6.00 px | 5.83 px |

Only the texture model used to estimate the translation changes between the flat and measured runs. The tested 3D edges are fixed throughout. The upper test re-reads the strongest brightness change within ±15 pixels along the original local normals, now centred at the translated positions. The lower test measures nearest distances to the discrete right boundary at grey threshold 80, using 23 predictions fitted without J008. The two distances have different definitions.

* Across three exclusion radii and mean or median scoring, the measured surface selects −6.5 horizontally and −1.5 or −2 vertically. [Alignment tests](evidence/skin-map/registration.csv)
* The median absolute distance along the original normals to the original peaks falls from 6.50 to 2.18 pixels. Re-reading the contrast at the new positions gives 2.00 pixels. At smoothing σ = 1.3 pixels all nine peaks are still 1.0–3.5 pixels toward the darker side. The offset persists at σ = 0.8 and 2.0. [Probe readings](evidence/skin-map/reread.csv)
* In J014 the main arc aligns within half a pixel at σ = 1.3. At σ = 2.0 another boundary wins at three of nine positions. [Full arc sensitivity](evidence/lip-top/checks.csv)

A single translation explains part of two discrepancies. It may absorb camera, surface or appearance errors. We have kept the camera model and the 18 existing aircraft axes unchanged. Testing a camera fit based on separately identified nearby physical marks would help distinguish misalignment from a viewpoint-dependent silhouette.

## Reconstruct the measurement

1. Verify the [original July files and hashes](evidence/skin-map/sources.csv) against the [photo register](evidence/trace/sources.csv). Extract native crops from the 4608 × 2592 originals. Use the shared July projection with radial distortion and the pixel-centre convention in the script.
2. Project a 320 × 240 grid at 0.02 spacing over trial heights −0.40 through +0.40 in 0.01 steps. Resample bilinearly. Compare 15 × 15 windows with normalized cross-correlation, adding four grey-level units squared to each variance. Match J007 with J015 and separately J012 with J014.
3. Require both best scores to reach 0.55 and exceed alternatives more than 0.08 spacing away by at least 0.08 score. Reject search endpoints and pairs differing by over 0.05 spacing. Require each winning window in every view to clear the [opening masks](src/cockpit-damage.json) by more than four native pixels on the sampled grid. J014 uses wider manual masks in the script. Keep the average of the two heights. This gives 30,802 of 76,800 locations. Other pairings retain 31,347 and 24,949. Points may lie on other structures or raised details. Empty regions have no measured surface.
4. Fit a local plane to accepted samples on a 0.06 grid at radii 0.35 to 1.25 around each target. Scale least-squares rows by exp(−2 × (distance/radius)²), with four solves and residual reweighting at 0.04 spacing. Interpolate across the masked region. Vary window size (9, 15, 21), camera pairing (three partitions), mask margin (2, 4, 7 pixels), and fit (planes out to 1, 1.25, 1.5 or a quadratic out to 1.5). Retain fits enclosing the target in their convex hull for the ranges above. This leaves 79 of 108 for P10 and all 108 elsewhere. [All fits, including extrapolations](evidence/skin-map/surfaces.csv)
5. Check heights within 0.12 spacing of the original marks. Marks l1 and l2 have no retained neighbours. At l3 the texture median exceeds the reference by 0.093. The other ten differ by at most 0.038. [Reference check](evidence/skin-map/reference.csv)
6. For the extra photo checks, sample every tenth grid row and column starting at index five, retain valid grid locations and reject windows outside the photo. Compare mean-subtracted windows normalized to unit length. The alignment search imposes its additional common image bounds.

All ranges describe sensitivity to particular choices. They are not confidence intervals. The exterior fits and the edge measurements use some of the same photographs and the same camera solutions. Material inside the masked regions remains unknown.

### Files and commands

[Dense heights](evidence/skin-map/depth.npz) store heights in 0.005 units with −32768 for missing samples. Pair heights are in 0.01 units before filtering. The [viewer model](evidence/skin-map/model.json) retains every second grid row and column, giving 7,708 display points. The default view exaggerates depth threefold. Choose **True scale** for equal axes.

Run from the project root with NumPy, SciPy, OpenCV, ImageMagick and the project Node dependencies. The [surface script](scripts/skin-map.py) takes an optional `--archive` path to the July ZIP. The environment variable `MH17_RESEARCH` sets the reserve and scratch root.

```sh
python3 scripts/lip-top.py
python3 scripts/lip-lower.py
python3 scripts/lip-slot.py
python3 scripts/skin-map.py
node scripts/build.mjs
node scripts/check-skin-map.mjs
```
