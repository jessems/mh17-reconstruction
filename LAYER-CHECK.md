# MH17 | Are both edges at T02 on the same plane?

**The upper edge at T02 stands out towards the cameras. The green edge and a round detail beside it sit farther back. A single flat tracing loses this difference. The photographs still allow both a bent sheet and overlapping pieces.**

[Change the viewpoint](index.html#/story/layer-check) · [Readings in pixels](reproduction/layers/points.csv) · [Fitted coordinates](evidence/layer-check/coordinates.csv) · [Run the calculation](reproduction/layers/measure.py)

## Why the distinction matters

At T02 two readers followed the dark region. A third included a green patch. At the working scale their [widths](WIDTH-CHECK.md) run from 15.0 to 16.5 mm for the smaller outline and 32.3 to 35.5 mm for the larger. This is the one site that changes the count below 18.4 mm when we leave out reader A.

We can check what each outline actually encloses. The little round detail D on the green patch sits **19 to 34 pixels inside** reader A’s outline in three photographs. It sits **14 to 20 pixels outside** the other two outlines. These are the [shortest distances to the traced edges](evidence/layer-check/trace-test.csv), rounded to whole original pixels. The difference is large enough to see with the overlays turned off.

If the green patch were simply a change of colour on a locally flat surface, the same plane should predict all three details as we move around the panel. If they sit at different depths, a nearby detail should slide relative to a farther one. We can look for that change without knowing the length of the aircraft or identifying a projectile.

## Start with two photographs

Find the downward corner of the **upper edge U**, the downward corner of the **green edge G** and the **round detail D**. Use the two circular marks L and R to set a local direction on each photograph. The letters describe appearances. They do not assume a function for any of these marks.

| July image | U, in crop pixels | G, in crop pixels | U relative to G along L to R |
|---|---:|---:|---:|
| [J007](reproduction/layers/crops/J007.png) | 488, 242 | 464, 286 | +16.1% |
| [J009](reproduction/layers/crops/J009.png) | 857, 543 | 925, 637 | −11.6% |
| [J012](reproduction/layers/crops/J012.png) | 327, 152 | 308, 182 | +23.0% |
| [J014](reproduction/layers/crops/J014.png) | 302, 200 | 322, 232 | −11.8% |
| [J015](reproduction/layers/crops/J015.png) | 415, 176 | 434, 217 | −5.2% |

For example, in J007 the displacement from L to R is (210, −60). From G to U it is (24, −44). Multiply the corresponding components and add. Divide by the squared length of L to R. This gives (24 × 210 + 44 × 60) / (210² + 60²) = 0.161. In J009 the order along the row reverses. Perspective can also shift positions on a flat surface, so this observation motivates a 3D test.

## A new local reconstruction

We fit the five views from scratch using **twelve surrounding round marks**. We withhold U, G and D from the camera fit. No published accident reconstruction, old camera matrix, panel placement, screw spacing, aircraft drawing or opening outline enters the fit. The earlier disagreement directed us here. We inspected these photographs and earlier camera projections during exploration and revised several candidate matches. This is an exploratory remeasurement by the project, with no blind reader or fresh sample.

1. The [crop records](reproduction/layers/design.json) give the top-left pixel to add to each reading. Pixel (0, 0) is the centre of the first sample. The full files measure 4608 × 2592. Their metadata give 4.1 mm and a 35 mm equivalent of 23 mm. We approximate the focal length by 4608 × 23 / 36 = 2944 pixels. We start with square pixels, a centred lens and no distortion. This is a model choice. The equivalent value need not describe this crop exactly.
2. Use the surrounding marks to estimate a flat mapping between each pair involving the starting photo. Resolve the two possible orientations of each mapping by looking for agreement on the plane they share. This supplies starting positions. Then let every mark move independently in 3D and adjust all cameras together to minimise squared distances to the original readings. The first camera fixes the coordinate axes. The first control's depth fixes the arbitrary size. The [camera program](reproduction/layers/cameras.py) gives the equations.
3. Reproject the controls into the photographs. The root mean square miss is **1.36 original pixels** across 60 positions. This measures agreement with the input. It says little about the true depth on its own.
4. Fit a reference plane to six surrounding points A1, A2, L, R, B1 and B4. The normal points towards the cameras. Express heights as fractions of the 3D distance between L and R. This length is only a local unit. The use of circular marks as reference points allows for the possibility that some of them are raised or sunk relative to the metal.
5. Intersect the separate sightlines to U, G and D. Refine their 3D positions to minimise pixel errors. The [fit](evidence/layer-check/fit.json) and [per-image errors](evidence/layer-check/reprojection.csv) include the inputs to that last step.

| Point | Height relative to L–R span |
|---|---:|
| U, upper corner | +13.6% |
| G, green corner | −4.2% |
| D, round detail | −5.1% |

The signed difference **U minus G is 17.9% of the L–R span**. A linear intersection of the rays gives 17.9% too. The separation *along* the plane is 14.6%. A plane passing through both points would therefore have to tilt by at least arctan(17.9 / 14.6), about 51°, from the reference plane. This is a constraint on two present-day positions. It does not trace a fold, establish that metal connects them, or measure a flight path.

## Can we predict a photograph we did not use?

For each view, keep its twelve camera controls but hide all three target readings. Use the other four views to find where each point should land. Compare three explanations. The first puts every point on the reference plane. The second lets U and G move together to a new parallel plane. The third lets each point find its own depth. All errors below are medians across the five held-out predictions, in native pixels.

| Target | Reference plane | One shared height for U and G | Separate depths |
|---|---:|---:|---:|
| U | 29.00 | 18.71 | 1.91 |
| G | 8.86 | 19.08 | 1.22 |
| D | 11.05 | — | 0.75 |

The separate fit predicts the target more closely in all 15 comparisons with the reference plane and all ten with the shared height. [Check every miss](evidence/layer-check/omitted.csv). These are repeated uses of five exposures. They do not supply 25 independent trials.

**The surrounding panel is uneven too.** We removed each round mark from the control fit and tried to predict it from the other views. We started that fit at the full solution, with the omitted point removed. Separate depths did better in 48 of 60 [control predictions](evidence/layer-check/control-omissions.csv). The median miss fell from 5.37 to 2.19 pixels. The marks themselves range from roughly −5% to +5% of the reference span in these fits. G and D lie near the lower end of that range. U lies well beyond it. A gain from allowing depth alone cannot identify a separate layer.

## A different photographer

We used [Bülent Kılıç’s field photograph C](evidence/layers/field.jpg) to test the result in another exposure. C contributes no point to the five-camera solution. Its camera is unknown. We align the small region with a local affine map using the twelve round marks. For each output coordinate we fit a constant plus right and down position. The second model adds the fitted height. We compare the predictions with [separate readings](reproduction/layers/points.csv) on the C crop. C was visible during this check.

| C target | Flat map miss | With height |
|---|---:|---:|
| U | 7.41 px | 2.40 px |
| G | 2.20 px | 0.60 px |
| D | 3.26 px | 1.25 px |

The omitted controls in C have median misses of 1.47 and 1.28 pixels. The remaining U error is comparable to the largest control error of 2.63 pixels. A lower-resolution boundary can look convincing at the wrong place. The simple pixel rule below picks G **8.4 pixels** away from the manual reading in C. Treat the small G improvement cautiously. [C results](evidence/layer-check/other-photo.csv) · [With extra controls](evidence/layer-check/extra-controls.csv)

## Ways to break the result

- **An incorrect pairing.** Keep J007 fixed. Swap the two corners in any subset of the other four photographs and refit. Across ten target positions the chosen correspondence misses by 1.56 pixels RMS. The next closest of the [16 assignments](evidence/layer-check/swaps.csv) misses by 14.7. This tests only exchanges of U and G. A different physical corner or a moving silhouette is still possible.
- **The fit getting stuck.** An early attempt using a local affine approximation found conflicting depths. We therefore [retained the alternative starts](evidence/layer-check/trials.csv) of the perspective fit. Starting from each of the five views with the most consistent normals produces the same answer. Another starting orientation reverses the depth order, with camera-control error 4.78 pixels and target error 14.95 pixels. Some fits put points behind cameras. The main solution has the smallest control error among the tested starts.
- **The reference marks.** Removing one whole view and refitting the cameras gives 15.6%–18.3%. Five choices of local plane give 16.7%–18.0%. Leaving out one round mark from two different starting photos gives 13.0%–18.3%. Omitting A2 or L3 from the J007 start gives large misses. The J012 start reduces them. L and R set the unit after fitting even when one was omitted from camera calibration.
- **The lens.** Fifteen trials with focal lengths from 2304 to 3800 pixels and radial coefficients −0.05, 0 and +0.05 give 15.9%–19.1%. These choices are sensitivity checks, without probabilities attached.
- **The edge selection.** We [move U and G](evidence/layer-check/perturbations.csv) in opposite directions along the projected normal in each photograph. A three-pixel shift chosen to shrink the difference leaves 15.0%. A shift the other way gives 20.8%. This tests a specified bias. Other errors remain possible.
- **Direct pixel readings.** In each [search box](reproduction/layers/design.json), take the continuous dark run through one fixed row in each column. Trace its top and bottom. Smooth along columns and pick the lowest point on each edge. The [coordinates](evidence/layer-check/edges.csv) come from the crops, without the manual corner positions. At a brightness cutoff of 75 the five views give 18.1% and 1.64 pixels RMS. At 50 several runs disappear or end at a different edge. The answer falls to 4.5% with a 12.89 pixel miss. See [all eight cutoffs](evidence/layer-check/cutoffs.csv). We selected the windows and tried the cutoffs after seeing the images.

## What the photographs leave open

A flat, unchanged painted area would be a poor explanation for **both** edges together. The observations also fit a raised or torn lip above a lower surface. The lower surface could belong to the same folded sheet, a backing piece or another exposed part. Its colour and its round detail do not establish material, thickness, attachment or a complete opening through several layers. Neither earlier tracing can be converted into the size of a contacting object. A registered view of the other face, or a view along an exposed cross-section, could distinguish these accounts. We have not made the same test at T01.

We [looked for the opposite face](REAR-CHECK.md) in two photographs taken from behind the assembly. One sightline probably meets a concrete post first. In the other photo some placements fall outside the frame. Neither observation resolves the choice between a fold and a separate piece.

## Public images and reproduction

The five numbered photographs are by **Jeroen Akkermans**, published on Flickr under [CC BY-NC-SA 2.0](https://creativecommons.org/licenses/by-nc-sa/2.0/). [J007](https://www.flickr.com/photos/jeroenakkermans/14726319534/) · [J009](https://www.flickr.com/photos/jeroenakkermans/14542018920/) · [J012](https://www.flickr.com/photos/jeroenakkermans/14542021030/) · [J014](https://www.flickr.com/photos/jeroenakkermans/14728386872/) · [J015](https://www.flickr.com/photos/jeroenakkermans/14542234227/). Their camera timestamps span 79 seconds on 23 July 2014. The supplied PNGs retain the decoded pixels of rectangular crops. JPEG previews are resized and recompressed. The crops and annotated versions of those five images carry the same licence. [Photo register](reproduction/photos.csv) · [Extraction and checks](reproduction/layers/images.py)

C is credited to **Bülent Kılıç, AFP**, published by [TIME](https://time.com/3032691/investigators-examine-shrapnel-like-holes-in-mh17-debris/). Its [source record](reproduction/sources.json) and [date evidence](FIELD-CHECK.md) are separate. It does not carry the licence of the Flickr set. We used crop (1130, 250) of width 210 and height 179 pixels. Its fractional manual readings come from a fourfold enlargement, converted back with pixel-centre alignment. Their decimal places record that operation.

Use Python 3.11 in the project folder. The first run uses the supplied crops and the saved C photograph. The second can confirm and crop the five original JPEGs from a folder or ZIP, and retrieve C from its public address. It needs only the five specified originals, in any order.

```sh
python -m pip install -r reproduction/requirements.txt
python reproduction/run.py layers --check
python reproduction/run.py layers --originals /path/to/photos --fetch --check
```

Add `--traces` to do the optional outline comparison after fitting. Change a copy of [the readings](reproduction/layers/points.csv) and the [design](reproduction/layers/design.json), then pass their folder with `--readings` and choose a fresh `--work` path. Omit `--check` for changed readings. The [second calculation](reproduction/layers/verify.py) checks the recorded result, including the linear triangulation. It shares the new camera estimates.
