# MH17 | The right windscreen from inside

[Interior NOS01](evidence/nos-front/NOS01.webp) · [Exterior NOS07](evidence/nos-front/NOS07.webp) · [Photo provenance](NOS-FRONT.md) · [Earlier frame fit](OBLIQUE.md)

**Both views show a broad lobe, a tapering arm and a short downward spur along the upper gap.** In the interior view the spur is separate from two nearby mesh wires. Its exact correspondence across the two surfaces remains uncertain. This test supplies no second contact, depth or travel direction.

## Is the spur a mesh line?

In NOS01 look at the aircraft’s right pane, on the right of the photograph. The broad end sits at the viewer’s right. Two fine dark lines cross the upper gap and extend far below it. The shorter spur sits between them.

I counted contiguous runs below 85 on an eight-bit grayscale image, scanning columns 862–925 of NOS01. On row 201 the runs occupy x = 872, **887** and 919. On row 202 only 872 and 919 continue. Following the two long traces to row 210 gives x = 875 and 922. The short trace at 887 stops at row 201 for thresholds 60, 85 and 110.

In NOS07 the pane appears on the right of a close exterior view, and the broad end of the gap is on the viewer’s left. Between columns 1324 and 1337 a dark projection tapers from six pixels at row 566 to two at row 579 and none at 580 using threshold 85. Its apparent endpoint changes to row 581 at threshold 110. [All sampled rows](evidence/inside-window/profiles.csv) retain threshold-dependent losses of detail. These are image boundaries. Fittings, glass thickness, shadows or occlusion could affect what is visible.

## Can the outside predict the inside?

I marked seven candidate controls away from the tested gap outline. They include two frame turns, an inboard notch, a junction at the upper displaced piece, a small dark triangular feature, and two places along the diagonal slit. Some features lie close to the gap and others are partially covered. I fitted an affine map from NOS07 into the original NOS01 pixel coordinates and separately tried a projective map. Both can reverse orientation. No gap reading entered either fit. The images were visible during selection, so this checks consistency after inspection.

| Withheld landmark | NOS01 observed (x, y) | Affine miss in NOS01 |
|---|---|---:|
| Outside edge of broad lobe | 965, 190.5 | 5.39 px |
| Bottom tip of lobe | 953.25, 201 | 5.64 px |
| Shoulder | 932.5, 187.25 | 10.85 px |
| Spur tip | 887.75, 201.75 | 7.26 px |
| Narrow end near wire | 869.5, 196.25 | 5.66 px |

The vector from broad edge to narrow end is (−95.50, 5.75) px. The affine map gives (−95.01, 5.58), a difference of 0.52 px. Both endpoints miss by similar offsets. The projective fit gives an 8.76 px vector difference. Removing the outer frame turn increases those differences to 12.19 and 26.75 px respectively. The five individual projective predictions have a median miss of 9.36 px compared to 5.66 px for the affine model. The match in overall span depends heavily on the control selection and model.

[NOS07 duplicates D590](NOS-FRONT.md). NOS01 gives a reverse view with a partly hidden frame. Neither map has a calibrated camera centre. Neither determines whether we see exactly the same edge in both views. I would leave the earlier 3D guides unchanged.

## Reproduction

Run `python3 scripts/inside-window.py` with NumPy and OpenCV. The [script](scripts/inside-window.py) verifies both hashes and converts readings from enlarged inspection crops to top-left pixel coordinates with the first pixel centre at (0, 0). For NOS01 I inspected a horizontally reflected 320 × 220 crop from (716, 128) enlarged four times. For NOS07 I used an 800 × 470 crop from (1024, 410) enlarged 1.5 times. Fractional digits record those transformations. They do not imply subpixel precision.

[Original point picks](evidence/inside-window/picks.csv) · [Individual predictions](evidence/inside-window/held.csv) · [All ten pairs per fit](evidence/inside-window/pairs.csv) · [Omission checks](evidence/inside-window/fits.csv)
