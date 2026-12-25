# MH17 | Could we see T02 from behind?

**A concrete post probably blocks the view of the middle of T02 in J075. The other rear photograph, J058, is inconclusive.** Neither view establishes what lies behind the green edge. This matters because an unseen second contact cannot be counted as evidence against a passage.

[Compare the front, back and 3D sightlines](index.html#/story/rear) · [All 17 sites and four details](evidence/rear-check/summary.csv) · [Repeat the calculation](index.html#/reproduce/rear)

## Start with what we can see

In the [front view J012](reproduction/rear/photos/J012.jpg), find the two dark areas just beyond the right end of the sloping window frame. The right-hand one is T02. Follow the upper edge and the green patch below it in [five close-ups](LAYER-CHECK.md). They appear at different depths. A view of the opposite face might show whether this is a fold or an overlapping piece.

Two photos look towards the back of the same assembly. In [J075](reproduction/rear/photos/J075.jpg) a concrete post cuts off part of the assembly from view. In [J058](reproduction/rear/photos/J058.jpg) it also extends up to the top of the frame. The questions are where the T02 sightline crosses each picture and which surface it reaches first.

**The cross on the rear photograph is a prediction.** No matching mark was picked there. The cyan shape is a deliberately small region on the post. The part outside it includes more of the post, other metal and vegetation. Falling outside the marked region tells us little about visibility.

## Where the camera points

| Measured or calculated | J075 | J058 |
|---|---:|---:|
| Main predicted T02 centre in the working photograph | (234.8, 142.7) | (402.1, 15.1) |
| Inside the marked post region | 204 of 204 | 6 of 204 |
| Outside the whole image | 0 of 204 | 22 of 204 |
| Median error on 16 landmarks left out in turn, main fit | 4.0 px | 9.9 px |
| Largest omitted landmark error across the camera choices | 17.2 px | 37.3 px |
| Distance beyond the area enclosed by the 15 rear landmarks | 210.7 px | 184.2 px |

The 204 placements combine four definitions of the centre with 51 camera choices. Many reuse nearly identical geometry. These are **sensitivity checks on the same photographs**. They do not supply independent observations or a probability.

In J075 the nearest of these centres is 20.7 pixels inside the marked region. That exceeds the largest measured landmark miss by 3.4 pixels using unrounded values. The two corners and the round detail on the green patch also land inside in all 51 camera fits. At neighbouring T01 all the centres fall inside too, but the smallest margin is only 4.9 pixels. We have less reason to trust that apparent obstruction.

There is a serious limitation. The landmarks are mostly towards the other end of the assembly. The prediction for T02 is over 200 pixels beyond their boundary in J075. A small angular error can grow with distance. The worst miss on those landmarks **does not set an error bound** on T02. Select **Landmarks** to see the gap and a fold deliberately left out of the fit.

## Is the post in front?

A projected overlap alone cannot tell us which object is nearer. We used small pits and light and dark spots on the post itself. Their positions did not enter the camera fit.

1. Match texture on the post between the two rear photographs. The main rule retains 47 descriptor matches at 46 distinct pairs of locations. A single location can give more than one descriptor.
2. For each pair, draw one sightline back from each camera. Fit a point as close as possible to both lines. Fit a plane through the 46 points. This assumes that the marked face is approximately flat.
3. Draw a line from the J075 camera to the predicted T02 centre. Measure how far along the line it meets that plane. Zero would mean at the camera, one at the site. The main value is about **0.72**, so the post comes first. The four definitions of the T02 centre give 0.63 to 0.84 across the camera choices. Check the [individual positions](evidence/rear-check/projections.csv) and [depth tests](evidence/rear-check/depths.csv).

For a hand calculation use the [camera file](evidence/rear-check/cameras.json). Call the second camera position E, the centre of the fitted post points M, their plane normal N and the T02 position X. A point on the sightline is E + t(X − E). On the plane, its difference from M has zero dot product with N. Therefore t = ((M − E) · N) / ((X − E) · N). The scale cancels. Only interpret the intersection as a possible obstruction where it falls on a visible part of the post.

The matched texture occupies a narrow strip of the face common to both views. The J075 centre prediction is a little above that strip. We extend the fitted plane across that small gap. Corners of the displayed patches are rays intersected with the same plane. They represent the chosen image regions. The 3D drawing supplies no measurements of the post's full size or the aircraft's location in flight.

## A failed texture search

[Check post](index.html#/story/rear) lets you follow each proposed pair at native resolution. The table shows the result with the main camera settings. Misses below use the working photographs, 1,024 pixels wide.

| How the matches were selected | Accepted descriptors | Distinct pairs | Largest miss in J058 |
|---|---:|---:|---:|
| Main, ratio below 0.80 | 47 of 92 | 46 | 1.43 px |
| Stricter, below 0.70 | 28 of 29 | 27 | 1.35 px |
| Half size, below 0.80 | 17 of 25 | 16 | 1.44 px |
| Looser, below 0.90 | 10 of 626 | 9 | 279.09 px |
| Main map applied unchanged to the looser set | 67 of 626 | 64 | 1.72 px |

The looser search produced a poor map. Its post points sometimes give intersections beyond the site or even behind the camera. The same 626 candidates contain at least 67 matches within the tolerance of a single map. This can be checked without fitting anything new by applying the main map. We tried that comparison **after** seeing the failure. It shows that the search missed a better set of matches. It does not prove the identity of each texture pair. [All candidates](evidence/rear-check/texture.csv) · [The maps](evidence/rear-check/maps.json).

## How the locations were calculated

- **Image readings.** Five front views and two rear views enter the calculation. The [375 positions](reproduction/rear/points.csv) come from the [panel census](src/census-panel.txt), the [earlier front and rear matches](src/behind.json), [two sets of outlines](evidence/retrace/readings.json) and [four identifiable details](reproduction/layers/points.csv). We use their 2D coordinates. No earlier 3D points, aircraft placement, published damage labels, proposed paths or accident interpretation enter the fit. The photographs and some matches were already familiar.
- **Origin of the axes.** Coordinates start at the top left corner of a 1,024 × 576 frame. Right and down are positive. Divide a 2,048-wide frame coordinate by two. For a native pixel centre, add any crop origin and 0.5 before dividing by 4.5. All seven [source images](reproduction/photos.csv) are 4,608 × 2,592 pixels.
- **Front.** We use 13 census marks visible in all five front views, separate from the 17 outlined sites and the 15 rear ties. A flat map supplies starting poses only. We fit independent 3D points and camera poses to minimise squared pixel misses. The main root mean square miss is 1.92 pixels. Use the centre of each image as its principal point. The main focal length of 654 working pixels approximates 23 × 1,024 / 36. It is a trial value. All metric scale is arbitrary.
- **Targets.** For each outline we use both its area centroid and the middle of its bounding box. The first area reading is the main example. Three front views locate each centre in 3D. The point at the middle of a visible shape need not be the same piece of material in every view. We separately transfer details U, G, D and T measured in four front views. None determines a camera.
- **Rear.** Triangulate each candidate tie from the front. Locate each rear camera by aligning the resulting 3D points with 15 earlier readings. Start with SQPnP, then refine with a soft L1 loss of scale three pixels. One distinct fold is withheld. For each camera setting, predict every link again without using its rear reading. [Omissions](evidence/rear-check/omissions.csv) · [Fit residuals](evidence/rear-check/controls.csv).
- **Alternatives.** Change focal length and radial distortion, the initial camera and orientation, omit one front or rear reference at a time, include the withheld fold, change the loss and allow a different focal length for the rear views. See the [51 choices](evidence/rear-check/trials.csv). A separate [single-plane transfer](evidence/rear-check/plane.csv) directly from J012 to J075 places T02 at (213.2, 144.6). Its median omitted landmark miss is 5.74 pixels. A single plane is a poor description of the torn assembly.
- **Texture.** Detect SIFT features in the two greyscale [post crops](reproduction/rear/design.json), normalise each non-negative descriptor to sum to one and take square roots. Keep mutual nearest neighbours if the first distance divided by the second in the forward direction is below the chosen ratio. Use RANSAC with a 1.2 working pixel threshold to find a single perspective map. Collapse identical position pairs before triangulation. No texture coordinates entered the camera fit. Both the post and panel locations rely on those fitted cameras.

## Reproduce and challenge

The photographs are by Jeroen Akkermans. The [23 July series](index.html#/reproduce/rear) links each public original, including [J058](https://www.flickr.com/photos/jeroenakkermans/14542229457/) and [J075](https://www.flickr.com/photos/jeroenakkermans/14728682365/). We resized the full images, cropped and converted the post patches to greyscale and added overlays under [CC BY-NC-SA 2.0](https://creativecommons.org/licenses/by-nc-sa/2.0/). Camera times are as stored. No time zone is inferred.

The first command checks the recorded geometry with Python 3.11 alone. It calculates the closest points between two lines, fits a plane by a second numerical method, projects the positions again and checks the tables. It does not search for matches or estimate the cameras again.

```sh
python reproduction/rear/verify.py evidence/rear-check
python -m pip install -r reproduction/requirements-geometry.txt
python reproduction/run.py rear --check
python reproduction/record.py --project rerun/rear/run.json
python reproduction/compare.py rerun/rear/run.json
```

To start with the seven original JPEGs or the album ZIP, use a separate work directory. The program verifies the original hashes, regenerates the working photographs and recovers the post pixels. The image markings are explicit inputs in both routes. A different JPEG library or feature extractor can affect matches. Keep the version record.

```sh
python reproduction/run.py rear --work from-photos --check --originals path/to/photos
python reproduction/record.py --project from-photos/rear/run.json --originals path/to/photos
python reproduction/compare.py from-photos/rear/run.json
```

Copy [design.json](reproduction/rear/design.json) and [points.csv](reproduction/rear/points.csv) into a separate folder to try other landmark locations. Add `--readings my-rear --work trial` to the run command. The strongest new test would be a photograph from behind with identifiable landmarks on both sides of T02. It would reduce the need for extrapolation and could show whether the green edge continues under the upper sheet.
