# Local J008 alignment from circular marks

Eleven hand readings in [Jeroen Akkermans’ Donetsk 114](https://www.flickr.com/photos/jeroenakkermans/14542042599/) all lie left of the projected mark centres by 3.64–9.36 native pixels. [The overlay](evidence/mark-fit/marks.svg) shows predictions as crosses and readings as rings. The native [crop](evidence/mark-fit/J008.png) starts at (3330, 0). Projections guided identification. I omitted r4 outside the frame and unresolved s4. Readings are approximate, especially s3, l3, m1 and m2.

Starting with the stored 3D marks and J008 camera, I fitted each correction on ten marks and predicted the omitted mark, cycling through all eleven. Camera fits minimize squared pixel errors with fixed intrinsics. No texture offsets or P10 edge points entered these fits.

| Correction | Held-out median miss | Held-out RMS | P10 median absolute miss | P10 range omitting one mark |
|---|---:|---:|---:|---:|
| Existing | 6.49 | 7.25 | 6.50 | — |
| Coordinate median | 3.18 | 4.26 | 2.75 | 2.50–3.50 |
| Mean | 3.45 | 3.98 | 2.25 | 2.00–2.75 |
| Affine | 3.20 | 3.92 | 2.00 | 1.25–2.50 |
| Rotation | 3.20 | 3.93 | 2.00 | 1.75–2.50 |
| Rotation and translation | 3.58 | 3.89 | 2.00 | 1.75–2.75 |

All errors are pixels. For P10 I moved each prediction at [stations 24–32](LIP-TOP.md), then searched ±15 px along its original normal every 0.25 px for maximum dark-to-light difference across 4 px with Gaussian σ 1.3 px. Excluding the four uncertain readings leaves median misses of 2.25 and 2.50 px for rotation and full pose.

Rotation alone turns 0.253° and shifts station 28 by (−6.25, −1.84) px. Full pose turns 0.850° and shifts the camera centre 0.369 spacings at about 26 spacings range, moving station 28 by (−6.27, −1.85) px. This supports a local registration offset. The data distinguish camera changes poorly. The remaining edge miss is smaller than typical held-out landmark error. Shared projection errors and uncertain centres limit interpretation. Master camera unchanged.

Run `python scripts/mark-fit.py` with NumPy, OpenCV, SciPy and the July 23 reserve ZIP under `$MH17_RESEARCH/flickr/reserve`. The script checks the original SHA-256 and uncorrected edge readings. [Centres](evidence/mark-fit/centres.csv), [omission errors](evidence/mark-fit/holdout.csv), [poses](evidence/mark-fit/pose.csv) and [edge tests](evidence/mark-fit/arc.csv) retain individual results. Edge coordinates use the smaller J008 crop at (3425, 160). Pose vectors use radians and local spacings in the original camera frame.
