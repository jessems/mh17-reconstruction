# MH17 | Does the shift reach the nose ring?

**Yes, near the paint corner. The field model puts both the break in the metal rim and the start of the paint line too high in the mounted photograph.** Aligning on the break reduces the error at the lip from 30.0 to 3.1 pixels in X16. The far end still misses by 8.0 pixels.

[Inspect the alignment](index.html#/story/ring-shift) · [Check the measurements](evidence/ring-shift/lines.csv) · [Previous tilt test](STRIP-TILT.md)

The [earlier fit](STRIP-TILT.md) came close to the visible length of the white/red boundary, yet put both ends too far left in X16. We asked whether this problem stops at the edge of the painted sheet. A break in the adjacent rim gives us a way to check.

![White follows the paint and gold locates three possible rim matches in N087 and X16](evidence/ring-shift/pair.jpg)

*Left, N087 by Jeroen Akkermans. Right, X16 by Peter Dejong, AP. In each photograph the middle gold circle along the rim marks the break at the bright edge. A nick lies just below it. The fine line to the left is a tentative match.*

## Can a different depth fix it?

A pixel in the field photograph tells us which way to look from the camera. It leaves open how far away the detail is. With both cameras and the placement fixed, every possible depth puts that detail somewhere on a straight line in the mounted photograph. This is its epipolar line. If the observed position misses the line, changing the depth alone cannot fix the match.

We used the [existing camera estimates](evidence/red-strip/strip-cameras.json) to draw these lines directly from N087. This part uses neither the recovered close-up nor a fitted plane for the upper corner. In the viewer choose **Any depth**, then select a detail. The cyan cross shows the closest point on its line.

| Detail | Distance to line in X16 | After aligning on the break |
|---|---:|---:|
| Break at bright edge | 12.7 px | Used to align |
| Nick beside red rub | 16.7 px | 4.0 px |
| Fine transverse line, tentative | 16.8 px | 4.2 px |
| Paint at lip | 11.5 px | 1.2 px |
| Paint at tear | 5.6 px | 7.1 px |

All five readings lie below their predicted lines. We moved the lines together by the shortest shift that puts the break on its line. This leaves the paint at the lip just above its shifted line. The other end of the paint line gets slightly worse. The nick and break are parts of the same damaged area and share errors. We could not identify the two lower holes and diagonal split reliably enough across all views to extend this test down the rim.

In [H12](evidence/ring-shift/H12.png) the break and paint at the lip miss in the same direction by 3.2 and 3.3 pixels. The break is blurred and the two mounted cameras share calibration data. This is a weaker check. Pixel sizes differ between photographs.

**How sensitive is the difference?**

- [Omitting each of 13 placement details](evidence/ring-shift/lines.csv) gives 10.1 to 14.4 pixels at the break and 9.4 to 12.9 at the lip in X16. The two gaps stay within 1.6 pixels of each other across these changes and the field camera variants.
- [Varying the picked centres](evidence/ring-shift/picks.csv) by up to 8 pixels per coordinate in N087 and 3 in X16 gives 7.0 to 18.4 pixels at the break and 5.8 to 17.1 at the lip. These 81 combinations per point test the sign of the error. They do not establish that the two offsets are identical.
- The [eight original X16 controls](evidence/ring-shift/lower.csv) lie farther down near the blue paint. Omitting each from the placement gives a median absolute distance to its line of 0.8 pixels and a maximum of 3.5. Those details still helped calibrate the field pair. A single translation for the whole piece would need to explain both regions.

## What happens to the full position?

![Positions before and after applying the offset at the break to all predictions](evidence/ring-shift/shift.jpg)

*X16 by Peter Dejong, AP. Gold circles mark the rim and white follows the paint. Cyan crosses show the predicted positions. On the right, all predictions move together until the upper rim cross reaches its circle.*

For this test we needed a depth. We used the earlier [corner plane](PAINT-CORNER.md) for the paint, then picked the break and the nick separately in [the recovered close-up D302](evidence/paint-corner/D302.jpg). We kept each N087 pick fixed and chose the depth that comes closest to its D302 pick. The rim details stayed out of the recovered camera fit. We then projected the resulting positions into X16.

| X16 detail | Original error | After moving the predictions |
|---|---:|---:|
| Break at bright edge | 28.0 px | Used to align |
| Nick beside red rub | 36.1 px | 8.1 px |
| Paint at lip | 30.0 px | 3.1 px |
| Paint at tear | 23.5 px | 8.0 px |

The original predictions put the break 22.8 pixels left and 16.3 up, and the start of the paint 25.7 left and 15.4 up. **The same shift helps both.** This test uses the full offset of the predicted break. The first table uses only the offset across its line. They answer different questions.

In **By the break**, open **Vary the recovered camera fit**. The slider changes the focal length used to fit D302 and recomputes both predictions from saved fits. For the selected 925-pixel focal length the break misses its line in D302 by 7.5 pixels, even though the camera fits its controls to 0.87 pixels root mean square. Across [34 camera choices](evidence/ring-shift/depth.csv) with control errors at most one pixel, the aligned lip error ranges from 1.4 to 6.9 pixels and the tear error from 7.7 to 21.4. With the camera fixed, [moving just the break picks](evidence/ring-shift/anchor.csv) on the same grids and by up to two pixels in D302 gives lip errors from 0.8 to 22.2. All ranges are sensitivity tests. None is a confidence interval.

## Do the mounted photographs agree with each other?

![Seven gold rim controls and seven checks in two mounted views](evidence/ring-shift/pair-mounted.jpg)

*Left, X16 by Peter Dejong, AP. Right, H12 from AD. Gold circles mark details used for alignment. White circles mark the remaining picks. Each cyan cross was predicted without its own detail.*

We fitted a rotation, uniform scale and translation from X16 to H12 using seven details along the rim and its fittings. The break, both paint ends, the curled tip of the fold and three white squares stayed out. The squares help locate the fold between mounted views only. We cannot read R03 itself in these views.

- The break misses by 0.95 pixels in H12. Leaving each of the seven controls out in turn gives a median error of 2.2 pixels at the omitted control.
- The paint ends miss by 0.88 and 1.04 pixels. All four details on the fold miss by less than two pixels. Omitting each rim control in turn keeps the paint errors below 1.5 and the fold errors below 2.8.
- Allowing shear and unequal scales gives paint errors of 1.6 and 2.2 pixels with all seven controls. Leaving one out can raise this to 5.6. The controls follow a narrow arc, which gives little support for the extra freedom.

This [two-photo comparison](evidence/ring-shift/mounted.csv) uses only image coordinates. No camera solution enters it. These are two similar front views of the mounted piece. They can agree even if something changed between the field and the display.

## Should we change the 3D placement?

We reran the [original placement](RED-STRIP.md) with one extra observation, the distance from the rim break to its line in X16. We kept the six H03 and eight X16 readings, the same robust loss and the same weight of three for H03. Neither end of the upper paint line entered the placement.

Giving the new distance the weight of one X16 coordinate rotates the fit by 6.0°. The distance from the lip to its line drops from 11.5 to 3.9 pixels, but the corner plane now puts the lip **36.5 pixels** from its observed position. The largest original X16 control error rises from 3.3 to 5.2 pixels. [Placement variants](evidence/ring-shift/refit.csv) · [Original control errors at each weight](evidence/ring-shift/landmarks.csv)

We kept the old placement. The shared error at the upper end could come from the placement, the cameras, a change to the rim and sheet together, or a combination. The photos do not show how R03 sat when it formed. The next useful check is to match intermediate bare rim details in another view and follow the signed errors toward the blue paint. [PHOTO-189](INCONSISTENCIES.md) remains open.

## Reproduce the study

The [input record](src/ring-shift.json) uses the previous field and X16 crop origins, extended to include the rim. Manual matches were made with earlier predictions available. The [field](evidence/ring-shift/N087.png) and [front](evidence/ring-shift/X16.png) crops preserve the original pixel grid. Credits and file hashes are in the [field catalogue](evidence/census/sources.csv), [front-view record](evidence/cockpit-state/sources.csv) and [mounted catalogue](evidence/aircraft/images.csv).

Run from the project root with NumPy, SciPy, OpenCV and Node.js. The [script](scripts/ring-shift.py) uses the bundled images, [shared geometry](scripts/strip_geometry.py) and [previous endpoints](evidence/strip-tilt/lines.csv). To refresh the input crops, pass the directory containing N087.jpg and X16.jpg to the Python command. The [viewer record](evidence/ring-shift/model.json) stores the lines, predictions and observations.

```sh
python scripts/ring-shift.py
node scripts/build.mjs
node scripts/check-hub.mjs
```

### Repeat the complete sequence in a separate folder

The [five-step runner](reproduction/ring.py) starts from the saved photographs, control coordinates, field matches, earlier cameras and placement records. It regenerates the red strip, nose curve, paint corner, local tilt and rim comparison without reading those five fitted models. This checks the calculation given the earlier inputs.

```sh
python -m pip install -r reproduction/requirements-geometry.txt
python reproduction/run.py ring --check
```

The result goes to `rerun/ring`. To regenerate the field crops and matches as well, supply the original N087 and N088 files or their album with `--originals`. Add the verified X16 original to `rerun/inputs` with `python reproduction/sources.py X16 --fetch` before that run.
