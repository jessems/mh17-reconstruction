# MH17 | Does P11 uniquely select the long stripe?

[Long-stripe study](TRACE.md) · [Interactive view](aircraft.html#trace) · [Picks](src/trace-companion.json) · [Code](scripts/trace-companion.py)

**A nearby line without a comparable bright stripe also passes the four-photograph overlap test.** That control matters because the longer stripe itself is well resolved. Extending its direction through the space seen inside P11 is geometrically possible, but this test alone cannot associate it with the opening.

## A second visible mark

Look just above the middle of the long pale stripe in [J007](evidence/trace/J007-long.png), [J012](evidence/trace/J012-long.png), [J015](evidence/trace/J015-long.png) and [J014](evidence/trace/J014-long.png). In J007 the shorter mark runs from approximately (271, 133) to (295, 138) in the original crop. The small dark spot at the right is excluded. The [source register](evidence/trace/sources.csv) identifies the supplied Jeroen Akkermans photographs and crop hashes.

I selected both ends of the shorter mark separately in all four images. I triangulated the apparent near ends together and the apparent far ends together, conditional on those point identities. The eight [endpoint misses](evidence/trace-companion/endpoints.csv) are 0.21 to 1.27 native pixels. Using just three views and predicting the fourth raises the worst miss to 3.05 px. These checks share the original camera calibration. All views were available when selecting the areas.

I then allowed the shorter line to move sideways from the longer one, first imposing exactly parallel directions and then allowing its direction to change. Neither fit used the opening outlines. With parallelism imposed the stripes are separated by 0.1094 spacing in the local 3D frame. One spacing is the median distance between adjacent round centres along the reference row on this roadside panel. This unit has no surveyed conversion to millimetres.

| View | Median projected separation | Median brightness dip between stripes | Median excess of short stripe over mirrored position |
|---|---:|---:|---:|
| J007 | 12.06 px | 33.8 | 59.9 |
| J012 | 7.97 px | 51.3 | 69.1 |
| J015 | 8.83 px | 39.8 | 62.9 |
| J014 | 5.84 px | 31.2 | 57.2 |

At 15 evenly spaced stations over the central 70% of the shorter mark, I sampled both fitted lines, their spatial midpoint and the position mirrored across the long line. Every midpoint was at least 16 grey levels darker than the dimmer stripe. The shorter stripe was brighter than its mirror at every station. These are [bilinearly sampled grey values](evidence/trace-companion/pixels.csv) on a 0–255 scale. The [60 samples](evidence/trace-companion/profile.csv) overlap spatially and the fits selected bright pixels in those same images. They establish two resolved brightness peaks. They cannot tell whether these are edges of a single surface feature, separate marks, reflections or effects of contact.

## A control for the apparent alignment

I used the fitted offset vector from the long line to the shorter parallel line. I moved the long line the same distance in the opposite direction, preserving its 3D direction exactly. The [mirror](evidence/trace-companion/mirror.csv) is a constructed control. No corresponding impact is implied. I calculated the length along each infinite line for which **the same point in space projects inside P11 in all four photographs**. This includes possible empty space on the camera side of the sheet.

| Line | Common length in reference spacings |
|---|---:|
| Measured long stripe | 0.689 |
| Constructed mirror on the opposite side | 0.590 |
| Short stripe constrained parallel | 0.279 |
| Short stripe with free direction | 0.010 |
| Short stripe through its two triangulated apparent ends | 0.542 |

More broadly, I [translated the long line](evidence/trace-companion/translation.csv) from −0.300 to +0.300 spacing along that same transverse direction, in steps of 0.001. Every tested offset from **−0.230 through +0.188** still has some common overlap. Positive points toward the short mark. The symmetry control and this scan show how much room the four projections allow in one specific direction. These offsets are geometric alternatives, with no frequency or probability interpretation. The test does not perturb the longer stripe's fit to the actual pixels or imply that its measured location can move freely.

The [short-stripe fits](evidence/trace-companion/lines.csv) are more fragile than the main stripe. The parallel fit gives 0.415 px RMS perpendicular error, weighting the views equally. Removing the parallel constraint improves this to 0.386 px, changes the spatial direction by 5.12° and nearly removes the overlap. The visible length of this shorter mark is small relative to the distance extrapolated. The apparent endpoint fit is a different measurement, illustrating the sensitivity to how the ends are read.

## Reproduction and limits

Run `python scripts/trace-companion.py` from the repository root with NumPy, Pillow and SciPy after the [main study](TRACE.md) has produced its model and eight crops. The script verifies the hashes of the four crops it uses. It reads the earlier local frame, long line and camera solutions, and reuses the original P11 outline picks. It reads no published trajectory or damage label.

* The short-line search uses 41 stations along the guide between the two [manual picks](src/trace-companion.json) in each crop. For the primary fit, discard 10% at each end and find the brightest transverse sample within ±2 pixels at ⅛-pixel steps after averaging along the line at offsets −1, 0 and +1 px. Subpixel sampling interpolates the existing image. It adds no resolution.
* In corrected image coordinates I minimize squared perpendicular errors of the [ridge samples](evidence/trace-companion/ridge.csv) from the projection of a straight line. Two stations along the main direction fix the parametrization. A shared transverse offset enforces parallelism. Separate transverse offsets at the two stations allow free direction.
* The [180 fits](evidence/trace-companion/fits.csv) vary search half-width (1.5, 2 or 2.5 px), averaging width (1, 3 or 5 samples), trimming fraction (10% or 20%), omitted view and parallelism. For the 18 four-view free fits, 12 have no common overlap. Including omissions, 57 of 90 free fits miss. All 90 parallel fits retain between 0.246 and 0.320 spacing inside. None independently re-estimates the main stripe, whose direction is still used in parallel fits. The cameras and polygons also stay fixed.
* Each polygon crossing is obtained in corrected image coordinates, converted to a signed 3D station and intersected with all other views' intervals. For the five displayed cases the script independently checks the common length by projecting points spaced 0.0002 unit apart and testing polygon membership. The lengths agree to within a sample step.

A useful next test would predict whether a separately reconstructed second piece distinguishes the long line from both the shorter line and the mirrored control. Until such a feature exists, the available alignment has limited power to establish causation or direction of travel.
