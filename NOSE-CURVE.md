# MH17 | How did the red strip bend?

**The intact photographs suggest a tilt of about 18° at R03. Preserving the distances between neighbouring details also turns the mark by 22° within the sheet.** This reconstruction leaves a 28.1° error for the refitted point and a 43.5° error for the first. The original shape remains uncertain.

[Compare the sheet and the mark in 3D](index.html#/story/nose-curve) · [Read the angle tests](evidence/nose-curve/trials.csv) · [Check the original mark](RED-STRIP.md)

## Why the angle changes

The two candidate points came from the [roadside panel](SMALL-MARKS.md) and its [six-photo refit](STEEP-VIEW.md). We kept both fixed. We also kept the same parallel direction and the same two readings of R03 at 35% loss of red. An error here is the smaller angle between the measured long axis and the predicted line projected onto the sheet. Either end of the mark can lead.

| How we place R03 | First point | Refitted point | Parallel paths |
|---|---:|---:|---:|
| Sheet in the field photos | 24.4° | 12.5° | 54.8° |
| Fit distances on the estimated intact skin | 43.5° | 28.1° | 43.6° |
| Change tilt alone at the same fitted location | 21.2° | 5.8° | 65.9° |

The last two rows put the mark in exactly the same place on the same surface. A surface can face the right way while the mark on it still points in the wrong direction. The tilt control uses the shortest rotation that aligns the two surface normals. In the distance fit we also follow how nine nearby details turn as the folded sheet opens. The two readings differ by 22.3°.

**The refitted point comes closer in this reconstruction, but a 28° miss gives little support for a shared origin.** There is no established link between this pale mark and a particular object, speed, direction of travel or moment of damage. The shape of the sheet at that moment is unknown. Nothing in this fit uses a published source position.

## Where the intact nose curves

![The nose seam and three paint boundaries in the Narita and Hong Kong photographs](evidence/nose-curve/contacts.png)

*White circles mark the seam crossings. Gold dots follow the paint. N13 by Masakatsu Ukon and HKG by Aero Icarus.*

The [Narita view](evidence/roof-curvature/N13-nose.png) shows the aircraft’s left side in December 2013. The [Hong Kong view](evidence/roof-curvature/HKG-nose.png) looks down across the nose in August 2012. It shows the crossings most clearly on the right. We reflected that side across the aircraft centreline. This assumes symmetry of the local shape and paint. We reserved the less distinct left side of the same photograph for a check.

We reused the [whole-aircraft camera](WHOLE.md) for Narita. We oriented the Hong Kong camera on 20 window corners, using the [roof study’s calibration](ROOF-CURVATURE.md) with a focal length of 6,000 pixels. That focal length is weakly constrained. The window corners have a root mean square error of 6.3 pixels.

We followed three colour changes, from white to red, red to blue and blue to grey. Within a narrow search band we found the strongest vertical change in red minus green, blue minus red and green respectively. We fitted a line to each short run. The horizontal seam positions come from [manual readings](src/nose-curve.json). Nearby columns share blur, so each run supplies one slope.

Each image line defines a plane through its camera. Intersecting the planes gives a direction along the paint. To estimate each crossing in space we minimised the sum of squared pixel errors in the two cameras. Their rays do not meet exactly. The upper line misses by 4.6 pixels on average in Narita and 2.7 in Hong Kong.

We passed a quadratic curve through the [three estimated crossings](evidence/nose-curve/seam.csv). We extended short straight lines aft from the seam, interpolating between the two directions at the edges of the red band. On this surface the normal changes by **14.0° from the top to the bottom of the red band at the seam**. The **17.9° tilt at R03** instead compares the field patch with the fitted patch. These are different measurements.

We have only three crossings to constrain the [seam curvature](evidence/nose-curve/curvature.csv). Intermediate bends and the shape further aft remain uncertain. Replacing the curve with the chord across the red band reduces the refitted point’s error to 26.5°.

## Does it predict other photographs?

![Measured paint in gold and predictions in blue for three Zurich photographs and the far side in Hong Kong](evidence/nose-curve/checks.png)

*Gold dots are readings from the images. Blue lines are the predictions before any shift. All four views by Aero Icarus.*

We withheld the paint traces in three other photographs from Zürich. Their cameras had already contributed to the aircraft reference. These tests withhold the paint measurements only. The far side of HKG shares its camera with the near side.

| View | White to red | Red to blue | Blue to grey | Largest slope difference |
|---|---:|---:|---:|---:|
| [Z97](evidence/airframe/Z97-nose.png) | 4.3 px | 2.7 px | 1.0 px | 1.8° |
| [Z03](evidence/airframe/Z03-nose.png) | 7.9 px | 6.7 px | 3.1 px | 2.6° |
| [Z98](evidence/roof-curvature/Z98-nose.png) | 5.5 px | 3.0 px | 0.5 px | 2.0° |
| HKG left side | 3.8 px | 1.0 px | 2.0 px | 5.9° |

The pixel values are mean absolute vertical errors over each visible run of paint. Glare hides the top boundary near the seam in Z98, so its check uses a section farther aft. The fitted slopes travel well between the side views. The absolute positions show a systematic problem. All three Zürich photographs place the top of the red band below the prediction. The red band could be narrower than our fit suggests. Camera errors, changes in paint and the assumption of symmetry can also contribute.

Using the left side of HKG for the paint directions while retaining the near-side crossings changes the three spatial directions by 3.4°, less than 0.1° and 2.2°. The refitted point’s error increases to 31.5°. [All measured pixels](evidence/nose-curve/traces.csv) · [View checks](evidence/nose-curve/checks.csv)

## How we put the small mark back

![Field image N087 with 26 details, five edge samples and the two paint corners](evidence/nose-curve/field.jpg)

*Jeroen Akkermans, N087. Gold circles locate R03 and five samples along the forward edge. Blue joins the details used in the fit. White shows the two paint edges beyond this network.*

1. We used the [triangulated centres](evidence/red-strip/field.json) from N087 and N088. The connected region has 26 photographic details and five samples along the edge, projected onto the plane of the nearby metal. R03 stayed out. We also excluded the doubtful R01 pairing, R28 on a raised tear and the narrow section across the gap.
2. We joined nearby centres into triangles in N087, omitting long or very thin triangles. This gives 77 distances. We [laid the network flat](evidence/nose-curve/unfolded.csv) by minimising squared changes in length divided by original length. R03 falls just beyond the surrounding centres. Its estimated position is about 10 cm down from the white paint and 13 cm across from the seam.
3. We used those distances down and across as a starting position on the fitted surface. Each path starts perpendicular to the seam and follows the curved surface without steering sideways. Simply wrapping the flat coordinates this way changed some lengths by up to 8.9%.
4. We then fixed the five edge samples along the seam. We let the other centres move on the surface to fit the original distances directly. The largest length change fell to 2.2%. No triangle turned over. We transferred the mark using a single rotation, translation and uniform scale fitted to its nine neighbours in the local tangent planes. Their root mean square mismatch was 0.34 mm. This describes the internal fit to reconstructed centres. It gives no assurance of submillimetre accuracy on the aircraft.

The viewer uses the same triangles and N087 pixels in both sheet views. The blue grid shows the estimated surface surrounding the measured patch. The edges of the mesh show where the measurements stop. In the close-up, gold follows the mean axis from both field photographs. The tilt control applies only to the small patch.

**A check on the distances.** Four links join fixed edge samples. We dropped each of the other 73 distances from the final surface fit in turn. The median absolute error in the omitted distance was 2.1%. The worst was 19.9% between R09 and R10, about 2.6 mm over 12.9 mm. The starting layout and field camera fits still used the same data. These are internal checks. [Distances and omissions](evidence/nose-curve/lengths.csv) · [Fitted positions](evidence/nose-curve/fitted.csv)

## Where the reconstruction still fails

**Follow-up.** The [upper corner study](PAINT-CORNER.md) found the same bend in a later close-up. The field angle below uses a long chord away from that bend. The intact angle uses a tangent at the corner. We keep these original readings for comparison. Their difference cannot justify rotating R03.

| Check at the seam | Field estimate | Intact fit |
|---|---:|---:|
| Width of red band | 30.4 cm | 34.6 cm |
| Upper corner between the seam and white/red paint edge | 96.4° | 112.7° |
| Lower corner between the seam and red/blue paint edge | 98.9° | 97.5° |

The field estimates extend local planes to the paint boundaries. The upper corner lies beyond the part measured in both field photos. At the lower corner the planes and angles come closer. Using the width of the intact band to rescale the field distances changes the refitted error to 26.1°.

As a sensitivity check, applying the full upper-corner discrepancy as a rotation of the mark reduces that error to 11.8°. Applying the lower discrepancy gives 29.6°. Neither adjustment has an independent justification. We kept both out of the main fit. A second field angle on the upper corner and the neighbouring fasteners could test the extrapolation. This is recorded as PHOTO-188 in the [discrepancy log](INCONSISTENCIES.md).

Other checks give the following ranges for the refitted point. They measure the effect of individual choices. They do not form a confidence interval.

| Change made one at a time | Angle error |
|---|---:|
| Omit each of 16 field details from the surface network | 27.4° to 28.9° |
| Change the loss-of-red cutoff from 25% to 45% | 28.1° to 29.7° |
| Move any one seam reading horizontally by one pixel | 25.2° to 31.0° |
| Omit each window in the Hong Kong camera fit | 22.7° to 33.0° |
| Change Hong Kong focal length from 1,000 to 12,000 pixels | 27.2° to 36.6° |

[Corner measurements](evidence/nose-curve/corners.csv) · [Summary](evidence/nose-curve/summary.csv) · [All sensitivity tests](evidence/nose-curve/trials.csv)

## Reproduce the study

Run from the project root with NumPy, SciPy, OpenCV and Node.js. The [field script](scripts/red-strip.py) saves the stereo centres. The [nose script](scripts/nose-curve.py) uses the archived crops, frozen camera records and [measurement settings](src/nose-curve.json). It writes the tables, plates and [3D comparison](evidence/nose-curve/model.json).

```sh
python scripts/red-strip.py
python scripts/nose-curve.py
node scripts/hub.mjs
node scripts/check-hub.mjs
```

The original images and credits are recorded in the [intact aircraft catalogue](evidence/airframe/sources.json), [Hong Kong record](src/roof-curvature.json) and [field catalogue](evidence/census/sources.csv). The higher-resolution scan of Z97 shows the same exposure and supplies no extra camera.

### Repeat the complete sequence in a separate folder

The [five-step runner](reproduction/ring.py) starts from the saved photographs, control coordinates, field matches, earlier cameras and placement records. It regenerates the red strip, nose curve, paint corner, local tilt and rim comparison without reading those five fitted models. This checks the calculation given the earlier inputs.

```sh
python -m pip install -r reproduction/requirements-geometry.txt
python reproduction/run.py ring --check
```

The result goes to `rerun/ring`. To regenerate the field crops and matches as well, supply the original N087 and N088 files or their album with `--originals`. Add the verified X16 original to `rerun/inputs` with `python reproduction/sources.py X16 --fetch` before that run.
