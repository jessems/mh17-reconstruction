# MH17 | Is there a second contact inside P10?

[Inspect the four views](evidence/rear-p10/comparison.svg) · [Earlier P10 depth study](P10.md) · [Jig camera checks](JIG-TIPS.md)

**A dark speck is consistent with a feature behind the surrounding sheet. The photos leave open whether it is just texture on the pale patch already identified there.** Neither a separate damaged surface nor an association with a particular impact is established.

![Speck and corner projections in native crops](evidence/rear-p10/comparison.svg)

## Two possible readings

I saw a dark speck above the pale corner in [J007](evidence/p10/J007.png) and looked near the position expected at the depth of the earlier corner A in [J012](evidence/p10/J012.png). The search used the expected location. The following fit measures consistency after that selection.

I subtracted a grayscale image blurred at 1.5 pixels from the same image blurred at 4.5 pixels. I centred the candidate S on a local peak of this difference in each crop, at (83, 56) and (52, 42). Using the existing July camera poses and distortion model, I minimized the sum of squared image errors. Distances in 3D are in units of the median spacing of adjacent upper-row circular marks. Negative depth is behind the July reference plane.

| Fit | Depth | J007 miss | J012 miss |
|---|---:|---:|---:|
| Free S | −0.331 | 0.63 px | 0.92 px |
| S fixed at the fitted depth of A | −0.251 | 1.28 px | 2.14 px |

Even holding S at [the depth of A](evidence/rear-p10/same-depth.csv) leaves modest residuals. I also intersected the viewing volumes from the undistorted corners of pixel squares using linear programming. With ±1.5 px on each coordinate, [the depth intervals](evidence/rear-p10/depth.csv) overlap. S ranges from −0.415 to −0.262 and A from −0.279 to −0.230. At ±8 px the allowed locations of S include the sheet plane. These are sensitivity checks conditional on the chosen matches and camera positions.

## Could other marks fit?

* At the original filter scale I found [three J012 candidates](evidence/rear-p10/alternatives.csv) inside the traced opening with peak score above 5, negative fitted depth and less than 3 px radial miss in each photo. The other two lie closer to the rim. The selected pair has the smallest miss of these three.
* The [scale test](evidence/rear-p10/scales.csv) kept the blur ratio at three and searched within four pixels of each pick. At the smaller blur of 2.5 px the J007 peak remains and the J012 peak disappears. Each peak is a local maximum over a 5 × 5 neighbourhood. Lighting, texture and the nearby dark edge could affect the scores.
* In [J015](evidence/p10/J015.png), the free fit predicts (87.46, 44.71), **6.87 px outside the traced opening**. The sheet could hide this position. In [jig view 64](evidence/jig-tips/nlr64.png), the predicted position lies in a broad dark area. The nearest peak above 10 is 6.46 px away. The [other predictions](evidence/rear-p10/views.csv) include nearby peaks in smaller views, but I could not distinguish the speck from the opening itself. Applying the same filter in source pixels across different scales is only a screen. The jig predictions also assume no internal movement since July and use the example camera fitted from surrounding features.

Run [scripts/rear-p10.py](scripts/rear-p10.py) from the project root with NumPy, SciPy and OpenCV. The [July source hashes](evidence/p10/sources.csv), [July plane and cameras](evidence/trace/model.json), [original outlines](src/cockpit-damage.json) and [jig models](evidence/jig-tips/model.json) supply the inputs. The code verifies the eight native July crops. Source image credits are Jeroen Akkermans for the July photos and the archived JPEG objects 64 and 96 for the jig images.
