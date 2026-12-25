# MH17 | Can the width of an opening rule out an object?

**Thirteen of the 17 selected sites have all nine measured widths below 18.4 mm at the fitted scale. That count cannot exclude a 20 mm object.** We withdraw the earlier claim that 24 test holes established a minimum ratio of 0.92 between hole width and object width. The two test series used different denominators.

[Inspect all 153 readings](index.html#/story/width-check) · [Widths by site](evidence/width-check/panel-sites.csv) · [Calculation](reproduction/widths/measure.py) · [Independent checks](reproduction/widths/verify.py)

## What changed

Imagine sliding two parallel straightedges around a traced outline until the gap is as small as possible. That gap is the minimum width we measure. For an ideal round cylinder cutting a flat plane, the short dimension of the cut equals the cylinder diameter. To use that geometry on the recovered sheet, we would also need to know whether the contacting body kept its shape, whether the material moved after contact and whether the trace captures the full opening. The photographs cannot settle those questions.

We checked the transfer from tests of known cause back to the raw publications. The [older code](scripts/known-damage.py) used the same column name for two different quantities. The accompanying note then treated all 24 rows as comparable. This was a mistake.

| Set | What the original number divides | What can be measured |
|---|---|---|
| 18 NASA photographs | Width from an outline, in mm, divided by the stated 20.83 mm width of the block | A ratio for each measured panel, conditional on the scale and edge reading |
| 6 distinct cases in AGARD | One printed hole's width in pixels divided by the width in pixels of a different printed hole | A relative image size. The denominator is a hole too |
| 17 MH17 sites | Width of a traced outline on a local fitted plane, converted to mm | A length conditional on the cameras, sheet plane, scale and edge choice. There is no measured object to divide by |

The earlier 18.4 mm threshold was 20 mm multiplied by 0.92. We retain it as a reference cut so the old arithmetic is easy to check. It has no special physical status.

## The printed comparison

John G. Avery's [AGARDograph 238, PDF pp. 18–19](https://archive.org/download/DTIC_ADA109290/DTIC_ADA109290.pdf#page=18) was published in October 1981. The title and publication pages identify AGARD. An earlier note attributed the publication to the US Navy in error.

On PDF page 18 the top-left hole is about 28.568 pixels across in the 400 dpi rendering used earlier. The bottom-right hole is 31.000 pixels across. Dividing gives **0.9215**. It would equal a ratio to the object's diameter only if the reference hole happened to have that diameter at the same scale. The print does not establish this. A scale is visible on the plate. Our earlier code never used it. We have not assigned a physical unit to its poorly resolved marks.

A direct measurement of the embedded one-bit scan gives 20.936 / 23 = **0.9103**. The two appearances of specimen 9D-114 on consecutive pages give 38.865 and 42.352 native scan pixels, a difference of 9.0%. Reproduction scale, perspective or edge changes could contribute. They illustrate the risk of comparing printed widths between pages. The two appearances count as one specimen. The 0.9215 example itself is within one page.

[Every printed width](evidence/width-check/printed-holes.csv) · [Crop centres and half-widths at 400 dpi](reproduction/widths/plates.csv)

We take the largest 8-connected black component below grey level 128 in each crop. We measure between pixel centres. The native scan has 300 samples per inch of the printed page. The enlarged rendering depends on the PDF library. PyMuPDF 2.3 reproduced the earlier 0.9215, while 1.26.5 gave 0.9044 from the identical PDF. Both reproduced 0.9103 on the original scan. The extra digits help compare programs and have no claim to physical precision.

## The photographs with a centimetre scale

[NASA/TM-2015-218484](https://ntrs.nasa.gov/citations/20160000816) gives the block dimensions on [PDF page 6](https://ntrs.nasa.gov/api/citations/20160000816/downloads/20160000816.pdf#page=6). We used the 18 previously selected panels. No inference rests on the investigators' interpretation of MH17.

- The [page and object register](reproduction/widths/blocks.csv) identifies each image. DB199 uses the image on the right, the side without the dot pattern. Others use the left image. This is an image selection, independent of what the printed side labels imply.
- The [C](reproduction/widths/readings/readerC.json) and [D](reproduction/widths/readings/readerD.json) files are two sets of AI readings of anonymous rotated tiles. Undo the [recorded transformations](reproduction/widths/tiles.json) to return each outline to original pixels. The old pixels-per-mm column is used only to check the prior result.
- Below row 740 find narrow dark components at a cutoff of 125. Fit the six long tick centres to equally spaced positions from 0 through 50 mm. Take the length of the fitted two-dimensional slope as pixels per mm. Check the endpoint distance separately and repeat at cutoffs 105 and 145. The [tick coordinates](evidence/width-check/block-ticks.csv) are published.
- For each convex hull edge, project the outline on its perpendicular and take the span. The smallest such span is the width. Divide by the tick scale and then by 20.83 mm. This uses the photographed ruler as a local scale. Sheet curvature, foreshortening and differences in depth between ruler and opening remain possible.

For example, on [DB218, PDF page 66](https://ntrs.nasa.gov/api/citations/20160000816/downloads/20160000816.pdf#page=66), reader C gives 132.95 pixels. The scale is 6.480 pixels/mm. That gives 20.52 mm and a ratio of 0.985. Reader D gives 20.97 mm and 1.007 on the same photograph. Those are the two readers' smallest ratios. Changing the tick threshold moves C's minimum from 0.9839 to 0.9850. The largest change in scale compared with the earlier whole-card method is 6.2% on DB223.

[All 36 width readings](evidence/width-check/block-widths.csv) · [DB218 outlines and ruler](evidence/width-check/DB218.jpg)

The selected photographs cover one block geometry and particular test conditions. The minimum of that sample supplies no general lower bound for a different contact. A photograph with a visible cut is already a selection. A test that left a closed flap or a barely visible slit could be missed.

## What remains on the roadside panel

The aircraft calculation starts from saved outlines, camera fits and local planes. The [first set of traces](PROFILE-ORIGIN.md) and [two repeat tracings](RETRACE.md) cover J007, J012 and J015. Each camera ray intersects the plane through the site's 3D centre. We measure the minimum width in that plane and multiply by [0.542299 m per model unit](PANEL-PLACE.md). All three tracings of a given exposure share its camera. A repeated outline does not give a new exposure.

The [153 widths](evidence/width-check/panel-traces.csv) reproduce the [older table](evidence/retrace/shapes.csv) within its rounding at the former scale. The [summary](evidence/known-damage/mh17-widths.csv) took the largest of nine readings per site. The current calculation applies the fitted scale before rounding.

| Width cut | Sites where all nine widths are below the cut |
|---|---:|
| 12 mm | 5 of 17 |
| 15 mm | 9 of 17 |
| 16 mm | 9 of 17 |
| 17 mm | 13 of 17 |
| 18.4 mm | 13 of 17 |
| 20 mm | 13 of 17 |

There is a gap between 16.63 and 23.12 mm in the **largest recorded widths** at the fitted scale. This explains why several cutoffs give the same count. It cannot demonstrate two populations of objects. Sites with clear outlines in all three views are an uneven sample of the damaged panel. The figures cannot be extrapolated to every mark on the aircraft.

[Width cuts at six scales](evidence/width-check/thresholds.csv) · [Alternative planes](evidence/width-check/alternative-planes.csv) · [168 checks](evidence/width-check/omissions.csv)

Using neighbouring tie points within 0.085, 0.13 or 0.18 model units to refit the sheet planes gives the same count at 18.4 mm and the fitted scale. We repeat the [existing plane procedure](PREDICTION.md) with its point filters. These are three uses of the same reconstruction. Omitting any one photograph also gives 13. Omitting reader A gives 14. At T02, A included a green area that the other readings left out. That gives 32.3–35.5 mm against 15.0–16.5 mm. The [edge disagreement](INCONSISTENCIES.md) matters more here than the last decimal of the camera scale.

The [five-view test at T02](LAYER-CHECK.md) places the upper and green edges at different depths. The disagreement is about what should be traced. In all three exposures reader A's outline surrounds a small round detail on the green surface, while the others leave it outside. The depth test supplies no reason to treat either tracing as a physical object width.

## Reproduction

Run from the project folder with Python 3.11. The first analysis begins at the two downloaded PDFs and supplied tracing records. The second runs offline on saved aircraft observations. The two checks remain independent of one another.

```
python -m pip install -r reproduction/requirements.txt
python reproduction/run.py controls --fetch --check
python reproduction/run.py panel --check
```

Run `python reproduction/run.py widths --fetch --check` for both. The [reference source records](reproduction/sources.json) are NASA and AGARD. Each generated block image under `rerun/widths/block-photos` shows both tracings and the six selected ticks. The [input list and formulas](reproduction/widths/measure.py) specify the saved MH17 inputs. Repeating this calculation does not rebuild the cameras or validate the manual readings. A fresh reader can challenge either from the [source photographs](FLICKR.md).
