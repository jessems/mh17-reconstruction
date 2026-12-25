# MH17 | Can the photographs give a source distance?

[Interactive viewer](photo-archive.html#photos) · [Third view and separate layer checks](LAYERS.md) · [Photo A](evidence/010.jpg) · [Photo B](evidence/dsb33.jpg) · [Measurements](photo-matches.csv) · [Register](INCONSISTENCIES.md)

**No independent distance follows from the matched marks.** The two photographs show the same face of a torn panel. The important distinction is between two observations of one opening and two different intersections along a path.

## Correction and evidence boundary

I previously used lines already drawn in [NLR Figure 24](evidence/023.jpg) to estimate an apparent convergence distance of 7.1 m from the nose tip. The lines encoded the investigators’ direction estimates. Fitting them again, changing camera models or successfully reconstructing synthetic images cannot make the input directions independent. I withdraw that number as a physical finding. The earlier 18 cm residual measures the drawing-based fit and gives no uncertainty on the physical source.

The following calculation uses the pixel data from two unmarked photographs. The reports identify where the photographs were obtained. No interpretation from the reports enters the correspondence, projection or contrast tests.

| Input | Publication and original image | Size in pixels | JPEG SHA-256 |
|---|---|---:|---|
| A | [NLR Fig. 12, PDF p. 19](https://onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=19), object 64 | 999 × 836 | `fe4967750a8e75cb1cb2872746e7904ce38982ea6587e3661ed40f479bf4781e` |
| B | [DSB Fig. 33, PDF p. 79](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=79), object 381 | 1224 × 842 | `6b791a853d1e937b8d046396c84f25222b95eb8ea483aae0e00c702f5d4850b2` |

The 3D locator uses a nominal aircraft outline and a rough placement near the window sill. Neither the outline nor the scale on the left of B is used to register the photographs. The display places the selected mark on the shell for navigation. No flight path or physical depth is assigned to it.

## What is visible

A projecting upper strip, the change in direction at the sill, the rows of fasteners, a jagged central tear, irregular openings and the boundary of the red paint occur in the same order in both views. The background visible at several marks changes between the pictures. An irregular rim can be seen around some features. A dark patch alone cannot distinguish a penetration, an empty fastener position, shadow or material behind a tear. There is no count of fragments in this analysis.

## Check that the locations recur

I picked 13 alignment landmarks C01–C13 and 14 additional features P01–P14 in both full-size images, using x to the right and y down from the top left. The [point register](photo-matches.csv) gives all coordinates. The selections were manual and made with both photographs visible. The second group was withheld from fitting. This is a consistency check of the proposed matches, without blind validation or an independently sampled error distribution.

For an image point `a = (x, y, 1)`, calculate `(u, v, w) = H a` and predict `b = (u/w, v/w)` in B. Fit the eight free coefficients of H with its bottom-right coefficient set to one by minimising summed squared distances in B at the 13 controls. The projective mapping is exact for a plane under ideal pinhole cameras. It is an approximation on a bent, torn panel. Repeat with a simpler affine map and omit each control in turn. No result is converted to metres.

| Test | Median error | RMS error | Largest error |
|---|---:|---:|---:|
| 13 alignment landmarks | 2.80 px | 3.96 px | 8.55 px |
| 14 withheld marks | 2.39 px | 3.12 px | 6.15 px |
| Same 14 marks with affine mapping | 2.51 px | 3.56 px | 5.78 px |

The largest withheld discrepancy is at P07. Omitting a single alignment point can shift a prediction by as much as 6.61 px at P01. Curvature, lens effects, occlusion, a changed background or an uncertain centre can all affect the residual. There is no basis for interpreting it as a trajectory angle or depth. The two mappings have similar median errors and different local errors.

## Why the apparent shapes matter

At P11, A has a narrow dark slot at (769, 282). The projective map predicts (627.91, 314.34) in B. The green feature I picked in B is centred at (627, 314), a difference of 0.98 px. The affine mapping misses it by 5.07 px. The subpixel agreement of one fit does not establish subpixel accuracy.

In a 25 × 25 pixel window centred on each manual reading, 153 pixels in A and zero in B are darker than grey level 55 on an 8-bit scale. The [contrast test](photo-contrast.csv) repeats this for window widths 17, 25 and 33 pixels and cutoffs 35, 55 and 75. All nine settings give some dark pixels at P11 in A and none in B. The windows cover different physical areas and lighting conditions. These counts test how the image measurement responds to contrast. They cannot compare physical hole areas. The outline of a dark region is unreliable as a proxy for impact angle.

## The missing measurement

Even if the 3D positions of all the marks were known exactly, any candidate source S distinct from a mark X defines a line through S and X. For each proposed S, the unknown direction can simply be chosen along that line. The measured positions alone supply no error by which to rank those sources. A second camera looking at X gives another sightline to X. Its optical axis says nothing about the object's travel.

A verified corresponding strike Y on a distinct layer at known separation would give a candidate path through X and Y if the object travelled straight between them. Even one such line leaves the position along it open. At least two independently supported, nonparallel paths in a common pre-damage coordinate system would permit a convergence test. Deflection, deformation, uncertainty in the matching and finite source extent would still have to be checked. No such pair of paths was established from this material.

The [measurement script](scripts/photographs.py) reads only the two image files, checks their hashes and writes the point register, the contrast table and [viewer data](src/photo.json). The [isolation check](scripts/check-photos.py) repeats the work with all prior model files absent. See [PHOTO-01 through PHOTO-04](INCONSISTENCIES.md) for the correction and unresolved evidence.
