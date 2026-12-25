# MH17 | Can the photographs trace one fragment through two layers?

[Follow-up on P06 from behind](REVERSE.md) · [Interactive inspection](photo-archive.html#paths) · [Manual readings](src/path-readings.json) · [Photo inventory](evidence/paths/inventory.csv) · [Discrepancy log](INCONSISTENCIES.md)

**No unique through-path is established.** The clearest advance is a test of the rounded part of a tear. Separate fits in two views place a predicted fastener position inside it. A second result links three views of the same damaged panel. Neither establishes two separate contacts caused by one object. The 3D viewer therefore contains no new trajectory, source location or travel arrow.

## Evidence boundary

I used the 1,024-pixel derivatives from [Jeroen Akkermans’s supplied albums](FLICKR.md). J indicates the 23 July set and N the November set. The three digits are inventory positions. The [manifest](evidence/paths/inventory.csv) records each Flickr ID, camera time, working path and hash. The full-resolution archives stayed in reserve. I also measured the pixels of [unmarked photograph A](evidence/010.jpg) from [the earlier panel comparison](PHOTOGRAPHS.md). No report's proposed paths, classifications, angles, dimensions or source positions entered the tests.

The origin is the top left of each stored photograph. Coordinates increase to the right and down. All outlines, point choices, row indices and candidate groups are my readings. I chose them after viewing the photographs. Withholding points from a fit is a consistency check, with no claim of blind selection or a calibrated probability. The decimal places describe arithmetic on those picks.

## 1. Which pictures overlap?

I compared each of [068](evidence/paths/N068.jpg), [069](evidence/paths/N069.jpg), [072](evidence/paths/N072.jpg) and [091](evidence/paths/N091.jpg) against all 310 other working photographs. I also compared each remaining November reference to non-anchor photos among its next eight frames in camera-time order. The [screen](path-screen.csv) contains 1,240 directed reference comparisons and 696 additional comparisons. This search covers all albums for the four references. It is not an exhaustive comparison of every pair in the albums.

The [screening code](scripts/screen-paths.py) computes SIFT features, normalises each descriptor by its sum and takes the square root. It keeps distinct coordinates whose best descriptor distance is below 0.76 times the next best. With six or more pairs it tries a projective fit with a four-pixel tolerance. The four references have at most 5, 4, 5 and 5 retained pairs respectively. Four general point pairs can determine a planar map with no independent check. Small counts, repeated rivets, a narrow overlap and a change of face can all mislead this search.

* **Correction to my earlier proposal.** I called 069 an adjoining section of 068. The camera times differ by seven seconds, but the direct comparison retains only four pairs in either direction. The visible stud row, cracks and torn edge do not establish a common boundary. The [prior identification of 068 as H](FLICKR.md) stands. The frame features R1–R3 are already counted.
* **072 and 091.** In 072 the broken upper edge overlaps a plate with several openings. In 091 a bent strip is visible in a gap. A shadow, exposed layer or torn edge does not establish a second penetration. I could not identify a shared set of controls across these two photos.
* **Repeat views.** The same screen retained 316 pairs for 028/030, 44 for 026/025 and 13 for 034/027. The first and last show recurring groups of openings on a face. Seeing the same opening against a different background gives another view of it. It adds no second point of contact.

## 2. Does the tear follow an existing fastener position?

[025](evidence/paths/N025.jpg) and [026](evidence/paths/N026.jpg) show the same yellow joint. Follow the orange stain, the fitting to the left, the folded upper tip and the nut beside the lower edge. The irregular opening continues across a bend. The two lobes could be parts of a single tear.

A straight row with equal physical pitch would project to image coordinates `p(t) = (a + b t) / (1 + c t)`, where `t` counts positions, `a` and `b` are two-component vectors and `c` describes perspective. This is a conditional model. It follows by projecting a point moving in equal steps along a 3D line and dividing by its camera depth. I fitted the five parameters to heads or stud bases away from the tear. I held the numbering outside the gap fixed and tested zero, one and two intervening positions. In 025 the two unlike fittings interrupt the row at indices −6 and −2. I skipped their centres and retained their slots. The closer view 026 avoids that indexing choice.

| Image | Reference points | RMS with zero | RMS with one | RMS with two | Predicted position with one | Offset from rounded lobe | Largest shift on omitting a control |
|---|---:|---:|---:|---:|---|---:|---:|
| N025 | 7 | 22.52 | 1.50 | 12.26 | (690.2, 281.6) | 1.24 | 1.23 |
| N026 | 4 | 11.58 | 0.83 | 5.53 | (449.7, 268.8) | 2.95 | 1.78 |
| N069, separate row | 4 | 34.58 | 6.68 | 27.42 | (323.1, 459.6) | 6.90 | 11.94 |

All distances are pixels in the named photograph. RMS is the root mean square distance to the fitted controls. See [all fits](path-pitch.csv). The one-position prediction falls 20.1 and 31.2 px inside the upper lobe outlines in 025 and 026. Fitting uniform spacing directly in the images instead gives (703.1, 286.2) and (434.1, 262.7), still within the broad outlines. The two photos describe one feature. The weaker 069 prediction sits only 6.8 px inside its lobe, less than the 11.9 px sensitivity to control selection.

**Physical interpretation.** The rounded part is compatible with a fastener seat. Fastener loss, tearing from an existing hole and an impact at or near a fastener remain possible. The fit cannot tell whether a fastener was present at the time or explain the irregular extension. I do not assign a separate strike to the rounded part.

## 3. Can the two edges be placed on a common surface?

For [the registered detail](evidence/paths/registered.jpg) I aligned 026 to 025 with a projective map, excluding 026 keypoint centres in x = 350–641, y = 212–512. The fit retained 66 of 88 texture pairs with 1.02 px RMS. The displayed crop starts at (542, 147) in 025. **Compare in place** superimposes the registered detail on the reference. **Context** restores both original working images.

| Check point | Difference in 025, masked fit | Difference using all candidate regions |
|---|---:|---:|
| Three head centres | 0.88, 1.81, 2.11 px | 0.71, 2.80, 3.18 px |
| Curled upper tip | 9.35 px | 8.15 px |
| Opening in the nut | 16.67 px | 14.83 px |
| Lower tip | 22.73 px | 21.04 px |

A map that aligns one area misses the lower edge. The mismatch is consistent with relief around a fold. The lower tip is beyond most fitted texture, where extrapolation, lens distortion and edge picks matter. The two tips and nut are not additional impact points. The folds expose edges in different orientations. We cannot restore their earlier positions or tell which way an object travelled from these views. The offsets are image parallax and other registration errors, never a measurement of movement during the crash.

## 4. What does the July intermediate view resolve?

The July photos [110 / J012](evidence/paths/J012.jpg), [114 / J008](evidence/paths/J008.jpg) and [115 / J006](evidence/paths/J006.jpg) show a red circular detail below a pale one, the irregular opening beside them and a narrow gap to the right. This is the area where the earlier [J and K crops](OUTSIDE.md) were difficult to reconcile.

| Mapping | Retained / candidates | RMS of retained pairs | Red-detail error in target |
|---|---:|---:|---:|
| 115 → 110 | 4 / 11 | No redundant controls | No prediction used |
| 115 → 114 | 28 / 81 | 1.09 px | 0.50 px |
| 115 → 114, red area excluded | 22 / 75 | 1.07 px | 0.45 px |
| 114 → 110 | 77 / 100 | 1.23 px | 9.41 px |
| A → 110, local area excluded | 104 / 140 | 1.36 px | 1.86 px |

The photo between them provides a convincing regional match. The 114 → 110 correspondence is concentrated away from the red detail. The red, pale and edge marks miss by 9.41, 7.63 and 8.84 px respectively. A chain of these fits cannot transfer precise depths or settle the [P14 discrepancy](LAYERS.md). I retained both the jagged opening and the nearby round recess C09 as possibilities. Neither can be assigned to a particular point along the broken outer edge.

For these [detailed comparisons](path-matches.csv) I used all detected SIFT features at contrast threshold 0.018, the square-root normalisation above, a 0.78 distance ratio, distinct rounded point coordinates and a three-pixel MAGSAC fit. I refitted the retained coordinates by least squares for sets of at least six. The masks exclude source keypoint centres only. Their surrounding descriptor patches may overlap a masked region. In 115 the red-area exclusion spans (486,165) to (576,255). In A the exclusion spans (300,245) to (425,545). These settings differ from the broad screen. The resulting counts measure feature matches, never independent physical observations.

I compared the [42 projected features](path-probes.csv) to every listed target in each fit. The proposed counterpart is nearest in all 42 cases across [268 comparisons](path-alternatives.csv). The positions, labels and candidate lists were chosen while inspecting both photographs. These checks concern the identity of a feature across photographs. A path requires a link between *different* features.

## 5. Which of the three marks inside P06 deserves closer inspection?

Near the sill a tear exposes green metal. Two small round dark spots flank an irregular dark centre. I extended two apparent fastener columns from lower on the panel into this area. The model assumes the selected rows are regularly spaced on one plane, an imperfect approximation across visibly bent metal. All three marks were withheld from the grid fit. Each of the two predictions was checked against all three marks, including the swapped choices.

| Image | Grid controls | Left to left | Right to right | Middle to nearer prediction | Largest shift with one control removed |
|---|---:|---:|---:|---:|---:|
| [A](evidence/010.jpg) | 9 | 5.64 | 1.21 | 14.23 | 6.49 |
| [J012](evidence/paths/J012.jpg) | 9 | 2.90 | 1.92 | 10.55 | 5.43 |
| [J007](evidence/paths/J007.jpg) | 6 | 3.75 | 0.87 | 16.79 | 20.20 |

The flanking spots lie closest to the two predicted positions. The [affine alternative and omitted-control fits](path-grid.csv) show how sensitive extrapolation is, especially in J007. The observations are of the same pattern. No independence across exposures is assumed. A dark middle mark could be a recess or shadow. Its location away from the predicted columns does not demonstrate a hole.

## 6. Can a third mark distinguish a straight path?

In [049](evidence/paths/N049.jpg) I held fixed a near opening in the fabric-covered edge and a dark opening on the plate behind. I compared three possible third regions in the upper strip. The small fleck, raised tab and round comparison feature are inspection regions. None is established as a third impact.

A straight line in space projects to a line in an ideal pinhole photograph, or a point when viewed end on. I used the [same line test](LAYERS.md) on the convex hull of each traced region. It finds the minimum equal horizontal and vertical padding for some undirected line to touch all three. A failure can also reflect bending, a change of direction, lens distortion or selection of the wrong edge.

| Third region | Centres only | 75% outlines | Traced outlines | 125% outlines |
|---|---:|---:|---:|---:|
| Small fleck | 10.92 | 4.07 | 1.74 | 0.00 |
| Raised tab | 19.59 | 10.79 | 7.88 | 4.96 |
| Round comparison | 5.12 | 0.00 | 0.00 | 0.00 |

[Padding in pixels](path-strip.csv) is a geometric sensitivity test. The comparison feature passes at the traced size. The fleck also passes with expanded outlines. Their clearance gives no confidence level. No inference depends on calling the round feature a fastener.

## What would change the conclusion?

Even for known image points on two surfaces, the spatial positions along camera rays are unknown. With camera centre at the origin and ray directions u and v, the possible segment is `b v − a u` for unknown positive depths a and b. Changing their ratio changes the axis. Reversing the segment leaves the photographs unchanged. Restoring a deformed joint adds further unknowns.

The [follow-up search](REVERSE.md) found two reverse views of the assembly. They leave the **irregular middle mark at P06** unresolved. We still need an unobstructed view of the back of that specific sheet, tied to the same fastener rows, plus a side view with a scale showing the joint and its intact spacing. That could distinguish an aperture from a shadow. A paired contact would still need material evidence linking the edges or an independent third contact. The visible lips alone do not establish travel sense.

## Reproduce

Run the commands in [README](README.md#reproduce-the-measurements). The [detailed analysis](scripts/paths.py) reads the working images in this project. The [independent check](scripts/check-paths.py) profiles the perspective coefficient separately, verifies residuals and nearest alternatives, and samples 200,001 line directions. The [collection screen](scripts/screen-paths.py) needs the 311 derivatives and their inventory on secondary storage. No step reads the reserved ZIPs.
