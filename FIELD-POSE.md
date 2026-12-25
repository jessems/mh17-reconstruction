# How much can the side photograph tell us about the July panel?

**The three openings land within 2.24 pixels of their readings in [H03](evidence/aircraft/H03.jpg) when all three are left out of the camera fit. A flattened copy of the panel predicts them just as closely.** The photograph supports the local arrangement of marks. It gives little independent evidence for the depths assigned to these openings.

## Predicting a cluster from its surroundings

I used [July triangulations](evidence/cockpit-state/model.json) from the [roadside photographs](FIELD.md). Of the 13 landmarks that passed the [existing six-pixel July screen](COCKPIT.md), I set aside P10, the mark below it and P11 together. The other ten constrain a perspective camera for the later 1,200 × 779 side view. I selected the fit by the root mean square (RMS) of the ten distances between observations and predictions. The test uses no aircraft shell, mirrored structure or front camera. All the photographs were available when the marks were originally identified, so this is an internal test of the proposed correspondences.

| Opening | H03 reading (x, y) | Predicted (x, y) | Miss in px | Miss after flattening in px |
|---|---|---|---:|---:|
| P10 | 655, 310.5 | 653.60, 310.39 | 1.41 | 1.40 |
| below | 659, 321 | 657.44, 320.92 | 1.56 | 1.36 |
| P11 | 678.5, 315 | 676.26, 315.05 | 2.24 | 2.11 |

All three predictions fall to the left of the readings. The vertical differences are at most 0.11 px. The common shift could reflect a local mismatch or the way the marks were picked. An opening centre is an apparent feature and can change with viewpoint.

For the last column I projected all 13 July points orthogonally onto a plane fitted to the ten controls and repeated the camera fit. This preserves their in-plane positions. Control RMS rises from 1.62 to 1.80 px. The test does not establish actual flatness or rule out deformation between the field and display photographs.

## What remains uncertain

The pinhole model assumes square pixels, zero skew, no lens distortion, a central principal point and a rigid arrangement of the ten controls. The fitted focal length is measured in **pixels of this image**. The camera distance uses the arbitrary units of the July reconstruction. The angle runs from the panel normal facing [J012](evidence/aircraft/J012.jpg) to the direction from the control centroid to the camera. It describes viewing geometry only.

| Focal length in px | Distance to centroid | Angle from normal | Control RMS in px |
|---:|---:|---:|---:|
| 1,000 fixed | 5.93 | 27.86° | 1.96 |
| 1,200 fixed | 7.07 | 27.69° | 1.72 |
| 1,571 fitted | 9.20 | 27.37° | 1.62 |
| 2,400 fixed | 13.98 | 26.92° | 1.74 |
| 3,200 fixed | 18.61 | 26.68° | 1.86 |

The best sampled fits in this interval vary more than threefold in distance. Their viewing angles are much closer. The controls occupy only 268 × 171 px and have little depth variation. Their three singular values after centring are 1.963, 0.998 and 0.039 in July units.

* **Influential reading.** Omitting `tear` changes the fitted focal length from 1,571 to 2,981 px. The other nine controls fit at 0.97 px RMS and `tear` misses by 5.38 px. I retained it in the main fit. Across all ten single omissions the worst opening miss on each best fit stays below 2.85 px.
* **Possible crop.** Moving the assumed principal point by combinations of 0 or ±120 px horizontally and 0 or ±80 px vertically gives best fits from 1,235 to 1,848 px focal length. These offsets test sensitivity. The crop is unknown.
* **Alternate directions.** At 600 px focal length, two camera locations on the photographed side differ by 30.0° in direction and fit at 3.57 and 3.66 px RMS. Both fit worse than the main solution. A second local minimum at 1,500 px is 47.4° away and fits substantially worse at 4.54 px RMS. These are examples of alternatives found by the solver. The sweeps give no statistical confidence limits.

**The result stops at the detached panel.** Moving the panel and the fitted camera together by any common rotation, translation and uniform scale preserves the image. An independent connection to measured aircraft features is needed to place either in the aircraft frame. A camera sightline to an apparent opening cannot establish the direction of the object that made it. No trajectory or common origin was updated.

## Reproduce and inspect

Run `python scripts/field-pose.py` from the repository root with NumPy, SciPy and OpenCV. The [script](scripts/field-pose.py) checks the image against the [source record](evidence/cockpit-state/sources.csv). It starts with SQPnP and both IPPE solutions on a temporary plane, then refines rotation and translation by minimizing squared image distances on the training points. Free focal fits start at 450, 1,500 and 6,000 px and optimize log focal length over 300–20,000 px. These are search settings. Results at a bound indicate that the search stopped there. Only fits with positive control depths are retained. The script verifies the withheld points are in front of the camera after ranking.

[All fits](evidence/field-pose/fits.csv) · [Every observation and prediction](evidence/field-pose/errors.csv) · [Camera matrices](evidence/field-pose/poses.json) · [Original readings](src/cockpit-state.json)

Suffixes rank distinct fitted solutions within each trial by control RMS. `from_best_deg` compares camera directions within that trial. In the matrices file, multiply a homogeneous July point by `M`, divide the first two coordinates by the third, multiply by `focal` and add `principal`. For `flat` trials first project the point onto the plane through `origin` with the recorded `normal`.
