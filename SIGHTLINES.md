# MH17 | Can the same opening occupy one position in three photographs?

**[Compare the timber-jig photographs](aircraft.html#sightlines)** · [Test all 18 axes](sightlines.html) · [Findings and measurements](JIG-TIPS.md). Three photos distinguish the two lower marks. Two tracings of the same opening change its bearing by 11°. A common physical origin remains unresolved.

**[Inspect the two close readings](aircraft.html#sightlines)** · [Camera tests and source pixels](SIDE-BUNDLE.md). The AP front photograph places two readings in one dark patch. Fitting the side camera without window symmetry reduces much of the discrepancy. The three openings still lack reliable positions in the aircraft frame.

[Interactive photographs](sightlines.html) · [Aircraft workspace](aircraft.html#sightlines) · [All twelve landmarks](evidence/sightlines/solutions.csv) · [Discrepancy log](INCONSISTENCIES.md)

**The original camera maps disagree even when each opening can move freely in space.** For P10, P11 and the opening below P10, the two frontal readings can be reconciled within one working pixel per coordinate. Including the side view raises the required tolerance to about 27 pixels. Relaxing the shell constraint alone cannot repair this mismatch. That narrows the problem to camera registration, the window assumptions, landmark correspondence or a change in what the photographs show. It does not distinguish among them.

## Why the earlier side fit could look convincing

The [placement check](ORIGIN.md) used the side photograph H03 to position the July panel. Its three withheld opening centres missed by less than 2.3 pixels in H03. That result concerns one image. The front photos tested a longer chain involving the aircraft shape and the field panel. To separate those effects, this test discards the July shape, the shell, the shared-origin construction and even the distances between openings.

For each of the twelve retained marks visible in all three photographs I used its [existing image picks](src/cockpit-state.json). The [side map](src/sill-registration.json) uses seven approximate window corners, two extrapolated, and assumes corresponding left and right windows have the same fore-aft and vertical coordinates. Holding a point fixed in H03 then determines those two coordinates while leaving its lateral position free. The amber line in each frontal view is where that family of positions projects. Its distance from the reading is a lower bound on the miss in that view if the H03 reading is exact.

| Opening | H12 distance to line | H16 distance to line | Front pair only, free fit | All three, free fit |
|---|---:|---:|---:|---:|
| P10 | 57.75 px | 71.87 px | 0.48 px | 27.33 px |
| Below P10 | 56.99 px | 71.99 px | 0.95 px | 27.41 px |
| P11 | 58.43 px | 72.51 px | 0.18 px | 27.69 px |

The last two columns give the **smallest permitted error in each horizontal or vertical coordinate**, shared across the included photos. They are square half-widths, distinct from distances to a line or a radial error. H03 and H12 use their 1200-pixel-wide images. H16 uses the 1800-pixel working camera. I divided the original H16 readings by 2.88 and displayed detail from the native crop. Equal pixel weighting is a choice. The two front views have a narrow baseline, so compatible pixels can still give poor depth estimates.

### Could this be a general offset?

All twelve frontal readings in each photo lie above the lines derived from H03. I held out the three openings together, fitted a linear trend in H03 column and row to the signed line distances at the other nine marks and predicted the shifts at the openings. Remaining absolute differences are 3.3–8.2 px in H12 and 4.0–10.1 px in H16. When I left out each of the nine controls in turn, the median absolute errors at those omitted controls were 13.3 and 18.8 px. The largest was 37.7 px. The [offset tests](evidence/sightlines/offsets.csv) show why a smooth adjustment can make a few marks look better without validating the alignment. I kept the original positions.

### How much does the side camera matter?

[All 38 settings](evidence/sightlines/sensitivity.csv) use the same opening observations. Ranges cover the three targets. The tests share photographs and do not define a confidence interval.

| Test | Smallest through largest required tolerance |
|---|---:|
| Original side map | 27.33–27.69 px |
| Omit one of seven H03 corners | 26.67–30.40 px |
| Repeat with each of 13 intact-camera alignment variants | 16.58–54.83 px |
| Fit an affine camera using all three spatial coordinates, with and without each corner | 30.38–39.16 px |
| Centred perspective fit, nine focal lengths from 600 to 20,000 px | 24.50–30.58 px |

For each intact-camera variant I moved the right window references and transformed both front cameras consistently before refitting the H03 map. The three-coordinate affine and perspective checks mirror the right-side landmarks onto the left. Each perspective trial uses one starting pose. Other camera solutions may exist. The smallest error occurs after dropping the inlet reading on the 2003 photograph. No evidence justifies selecting that variant solely to improve agreement.

**Registration without the windows failed.** I also tried the [ABC04 descriptor procedure](scripts/abc04-pose.py) on H03 against the frozen nose model. Only [four of 47 candidates](evidence/sightlines/h03-rejected.csv) supported the automatic fit within four pixels. I rejected the camera. The present test therefore still relies on window correspondence. A separately calibrated left-oblique photograph showing the three openings and multiple identifiable points away from the sill would be particularly useful.

## A check against the aircraft before the crash

The earlier [whole-aircraft study](WHOLE.md) and [front-pair comparison](COCKPIT.md) have separate right windscreen guides. I projected both and the [revised guide with ABC04](OBLIQUE.md) into the [1997 photograph of 9M-MRD](evidence/airframe/Z97-nose.png), keeping the intact camera and eight side-window alignment points fixed. The four frontal corners were withheld from that alignment.

| Guide | Upper outboard | Upper inboard | Lower inboard | Lower outboard |
|---|---:|---:|---:|---:|
| H12 and H16 | 33.62 | 8.49 | 22.23 | 6.90 |
| H12, H16 and ABC04 | 5.02 | 6.57 | 10.10 | 2.90 |
| Earlier rim study | 3.49 | 8.46 | 14.04 | 1.73 |

All four misses decrease in original Z97 pixels when adding ABC04 to the front pair. The separate rim study does better at both outboard corners. Its manual picks differ slightly and include D616. In [D616](evidence/aircraft/D616.jpg), the largest miss falls from 13.03 to 3.27 px for the two guides whose corner fits exclude D616. See [all readings and projections](evidence/sightlines/intact-check.csv). These checks share cameras and features. They support improved right-side depth, with no direct constraint on the opposite sill.

## Checks from the additional cockpit photographs

- [Interior and exterior windscreen](INSIDE-WINDOW.md) — The short spur ends between two continuing mesh wires. Transferring the apparent tip from outside misses by 7.26 px. The exact physical correspondence remains uncertain.
- [Wide right side](NOS03.md) — Small errors on six window readings coexist with alternative camera directions when one is omitted. NOS03 remains a visual reference.
- [Bulkhead offset](PLATE-CAMERA.md) — Removing tracks seen in H18 improves the fit at the front plate and worsens it in a neighboring strip. Camera selection affects the apparent discrepancy.

None supplies a matched second contact for a specific opening. The [trajectory display](skin-contact.html) retains its conditional placement. The amber lines in the new comparison describe the cameras only.

## Numerical check and reproduction

For a camera matrix with rows U, V, D and a homogeneous point X, the predicted column is UX / DX. For a reading u and trial half-width b, require both (U − uD)X ≤ b DX and its negative ≤ b DX. Repeat for the row and every camera. With positive depth these are linear inequalities. I bisected b from 0 to 256 px for 21 steps, checking feasibility with HiGHS. The solutions table stores a feasible example for each bound. Its arbitrary depth is not a recovered object position.

For an independent two-view check, each image supplies two homogeneous equations. Their four-by-four determinant must vanish for one common point. It is affine in each image coordinate separately, so the extreme values within the four intervals occur at their 16 corners. At a radius 0.001 px below each feasible pair result, [both extrema have the same sign](evidence/sightlines/pair-check.csv). H03 and H16 already give the three-view bound for each target to that precision. The numerical precision tests the calculation only.

Run from the project root with NumPy, SciPy, OpenCV, Node and ImageMagick. The analysis uses existing picked coordinates and saved camera solutions. No published interpretation enters the fits.

    python3 scripts/check-h03.py
    python3 scripts/sightlines.py
    node scripts/build.mjs
    node scripts/check-sightlines.mjs
