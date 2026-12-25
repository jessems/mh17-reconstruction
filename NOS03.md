# MH17 | Does the wide side photograph constrain the cockpit?

[Right side, NOS03](evidence/nos-front/NOS03.webp) · [Source register](evidence/nos-front/sources.csv) · [Side window readings](evidence/nos03/readings.csv) · [Calculation](scripts/nos03.py)

**NOS03 shows the right side windows in context. Their shape alone leaves the camera placement ambiguous.** I excluded this view from the 3D fit. The photograph does not supply a reading of the opposite sill or an independently identified contact on an existing path.

## A small error can hide conflicting camera placements

I read six approximate rim locations within 57 × 50 pixels of the 1408 × 792 published frame. They are four positions on the outer side window and two lower corners on the middle side window. The two upper positions on the outer frame are approximate because its rim curves. The [readings](evidence/nos03/readings.csv) give zero-based group and point indices into the [previous 3D rim estimates](evidence/aircraft/windows.json). I used the retained points without moving them.

I tried seven focal lengths with the principal point at the image centre, square pixels and zero distortion. Each [trial](evidence/nos03/trials.csv) starts with OpenCV SQPnP and refines rotation and translation by nonlinear least squares. No intrinsic calibration is available. The six-point fit gives a root mean square miss of only 1.39–1.78 px across the whole range. Leaving out the forward lower corner of the middle side window, reading 5 at (1186, 323), gives a different result.

| Focal length in pixels | All six, RMS miss | Reading 5 omitted, miss | Starting from all six, diagnostic miss |
|---:|---:|---:|---:|
| 600 | 1.78 px | 15.97 px | 0.95 px |
| 1450 | 1.48 px | 12.02 px | 0.36 px |
| 3200 | 1.39 px | 10.78 px | 0.16 px |

The last two columns fit exactly the same five observations. Their [camera directions](evidence/nos03/branches.csv) differ by 140–145° as seen from the mean 3D rim position. One solution effectively looks from the opposite side. The same instability occurs when omitting reading 0. A physically informed choice can reject a pose on the wrong side. The last column uses the omitted corner in initialization, so it cannot provide a separate prediction. These disagreements tell us about camera ambiguity and give no evidence of physical movement of either window.

## Can other points settle the ambiguity?

I repeated the [ABC04 image matching procedure](scripts/abc04-pose.py) against all nine mounted nose cameras, using NOS03 as the query. There are [32 candidate pairs](evidence/nos03/automatic.csv). The unconstrained camera search found just four within four pixels, with a median miss of 388 px across all candidates. All four apparent matches fall outside even a generous nose rectangle spanning x = 1030–1260 and y = 190–520. Eight candidates fall inside that rectangle. None of those eight supports that automatic pose. At most three of the 32 candidates agree within four pixels with any one of the seven six-reading fits. I retained the failed matches for audit.

A wider distribution of unambiguous common features around the roof, band and lower skin or a calibrated original could provide a stronger test. The trial camera centres use arbitrary model units.

Run `python3 scripts/nos03.py --extract` at the project root with OpenCV 5.1, SciPy and NumPy to regenerate the matches and tables. Omit the flag to reuse [saved candidates](evidence/nos03/matches.json). The script checks the NOS03 file against its source register. No published interpretation sets the geometry.
