# MH17 | What can the cockpit voice recorder establish?

**Archived comparison.** This analysis uses published interpretations and is excluded from the [photograph findings](PHOTOGRAPHS.md). Its estimates cannot serve as independent measurements of the incident.

[3D viewer](photo-archive.html#cvr) · [Discrepancy log](INCONSISTENCIES.md) · [Reproduction script](scripts/recorder.py)

**The strongest directional result I can reproduce from the published arrival order is a source on the captain’s left side, conditional on symmetric pilot positions, direct propagation and sufficiently small relative channel delays.** I cannot determine a range, altitude or unique exterior source from that order. Both the six-axis fit and NLR’s estimate pass the example test.

I analysed the four printed waveforms and the Board’s reported order. I did not have synchronised audio samples, surveyed microphone coordinates, a calibrated transfer function or numerical arrival times for each channel. The Board’s own analysis of the recording inferred an exterior event above the left cockpit with propagation toward the rear. Its interpretation has more inputs than this reproduction. [DSB §§3.4.1 and 3.5.2](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=111)

## 1. What the Board reports

The Board examined the final 20 ms at about 13:20:03 UTC. Of four digital channels, the area channel had poor sound quality. A second download using different equipment produced the same data. The Board considered the missing microphone cap a likely explanation for the quality issue and reported that it did not affect the calculation. Relative delays in the signal paths remain a concern. [Appendix H, pp. 49–51](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/77c9b856be08report_mh17_crash_appendices.pdf#page=49) · [DSB pp. 111–112](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=111)

* **Peak 1** lasted 2.1 ms. It appeared only on CAM. The spectrum suggested a possible electrical transient. A single channel cannot supply an arrival-time difference.
* **Peak 2** lasted 2.3 ms. CAM (area) and P1 (captain) formed the first group, P2 (first officer) came next, and OBS (observer) last. The report also gives 2.3 ms between the two peaks. Neither 2.3 ms value is a measured microphone-to-microphone delay.
* **The distinction that matters** is that the published text provides no numeric tolerance on the first group. I tested CAM before P2, P1 before P2, and P2 before OBS. I left the CAM versus P1 order and gap free.

## 2. Independent check of the plotted signals

The [main report, p. 46](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=46) calls each image 4 ms wide. [Appendix H, p. 50](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/77c9b856be08report_mh17_crash_appendices.pdf#page=50) gives 40 ms for what appear to be the same plots. The three major tick labels appear to read 1811.800, 1811.820 and 1811.840 seconds. These are plot coordinates, with no assumed UTC conversion. The outer labels imply 40 ms over roughly 195 pixels. Additional plot area lies outside those ticks. This supports a local scale near 0.205 ms per column if the labels are read correctly. I left the full viewport duration unresolved and used pixel coordinates for the audit.

The table links to the original embedded JPEGs. Pixel coordinates run right and down from the upper left. Markers are image features. Signals can start before crossing a threshold and the panels have different baselines and display gain.

| Plot | Outer ticks, px | First large excursion, px | Relative to tick midpoint, px | Relative to white cursor, px |
|---|---:|---:|---:|---:|
| [CAM](evidence/cvr/dsbCAM.jpg) | 64, 259 | 143 | −18.5 | 43 |
| [P1](evidence/cvr/dsbP1.jpg) | 63, 259 | 143 | −18.0 | 43 |
| [P2](evidence/cvr/dsbP2.jpg) | 66, 261 | 147 | −16.5 | 45 |
| [OBS](evidence/cvr/dsbOBS.jpg) | 64, 259 | 147 | −14.5 | 47 |

**Registration.** I extracted the four images from each PDF without rescaling. To account for different cropping I used the darkest columns averaged over rows 144–148 within x = 55–72 and 252–269. Their midpoint avoids the central tick where some traces overlap it. The alternate alignment uses the column with the most bright pixels (mean RGB above 184) in rows 44–137 and columns 94–105. The two printings share the underlying data.

**Marker rule.** Within [midpoint − 25, midpoint + 5) columns, I searched rows 42–144 for the first column containing a pixel with all RGB components below 100 at least 40 rows away from row 93. This window isolates the second region in the published view. The fixed rule avoids treating the Board’s yellow annotation arrows as measured onsets.

**Sensitivity.** I repeated this for the main image and appendix copy with two alignments, RGB limits 70/100/130, centre rows 90/93/96 and excursions of 30/35/40/45/50 pixels. The reported ordering appears in 118 settings, 50 other complete settings give a different order or a tie across groups, and 12 lack at least one marker. These 180 choices are sensitivity tests of the same plots. Their fractions have no probability interpretation. [All marker readings](recorder-markers.csv)

**Cross-check.** I approximated each pilot trace by the midpoint of its uppermost and lowermost dark pixels in each occupied column. I compared P1 to P2 over integer shifts of −6 to +6 columns, dropping missing pairs. Positive lag means a matching P2 feature appears later. For the main figure at RGB cutoff 100, the printed traces correlate strongly before the second event (cursor offsets [−90, 35), peak Pearson r ≈ 0.90 at +1). Around the event ([40, 69)), they correlate weakly (r ≈ 0.42 at −2). In the appendix the latter result is −3. Overprinting, saturation, other audio and projection into pixels all complicate peak picking. The event result changes sign relative to the marker result and cannot calibrate a delay. [All correlation checks](recorder-correlation.csv)

The marker rule suggests roughly 0.3–0.4 ms between pilots if the tick scale is correct. A simple 340 m/s model below predicts about 2.1–2.2 ms for those same channels. This mismatch is tracked as CVR-06. Matching an order does not validate a travel time. No digitised lag was used to fit the physical source.

## 3. First-principles test using only the reported order

Take X aft, Y right, Z up, in metres relative to the midpoint of the two trial pilot microphones. Define P1 = (0, −a, 0), P2 = (0, a, 0), CAM = (0, 0, h), OBS = (b, 0, 0), with a, b, h positive. This is a symmetric test geometry. [Figure 43](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=112) explicitly lacks a scale. I did not digitise its source symbol or infer dimensions from the drawing.

For a point source S = (X,Y,Z), a direct path of length dᵢ to microphone i gives an arrival time tᵢ = t₀ + dᵢ/v + δᵢ. Under a common positive speed v and equal channel delays δᵢ, the emission time and speed cancel from the ordering. Subtracting squared distances gives three tests.

| Required observation | Equivalent inequality |
|---|---|
| P1 before P2 | −4aY > 0, so Y < 0 |
| CAM before P2 | 2hZ − 2aY + a² − h² > 0 |
| P2 before OBS | b² − 2bX − a² + 2aY > 0 |

The first test depends only on which side the source occupies. The others combine an unknown direction with the array geometry. If h = a, the second constraint only requires Z > Y. Since Y is negative, some points below pilot height can pass. If CAM and P1 were exactly simultaneous, the added equality for h = a would instead give Z = −Y. That is a substantially stronger assumption. Relative channel delay, transmission through the structure, and reflections could change any of the inferred inequalities.

## 4. Tests against the damage estimates

For comparison with the aircraft viewer I placed the trial pilot midpoint 3 m aft and 1.2 m up from the illustrated nose tip. I used a = h = 0.6 m and b = 1.0 m. These are round test dimensions, without a claim that they are the real locations. The speed of 340 m/s is an illustrative conversion. A shock front and transmission through a moving aircraft need not follow this law.

**Hypothetical delays in milliseconds from the earliest calculated arrival.** The bold order result uses only the three inequalities. The example with an interior source is a mathematical test of identifiability and cannot account for the physical damage.

| Source | CAM | P1 | P2 | OBS | Order |
|---|---:|---:|---:|---:|---|
| [Six-axis fit](TRAJECTORIES.md) | 0.11 | 0.00 | 2.20 | 2.78 | **Pass** |
| [NLR](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=142) | 0.18 | 0.00 | 2.07 | 3.00 | **Pass** |
| Six-axis point reflected to the right | 0.11 | 2.20 | 0.00 | 2.78 | **Fail** |
| Six-axis point reflected below pilot height | 2.10 | 0.00 | 2.20 | 2.78 | **Pass** |
| Interior example (+0.15, −0.10, +0.10 from midpoint) | 0.00 | 0.00 | 0.56 | 0.97 | **Pass** |

**What can reverse the result?** For an independent unknown offset bounded by ±ε per channel, a pair can change by 2ε. Let m be the smallest nominal margin among the three required inequalities in time units. Every perturbation preserves the order only when m > 2ε. With the default trial geometry, the six-axis source can lose the order at about ±0.29 ms per channel and NLR at ±0.46 ms. These are model thresholds, with no assumption about the actual recorder latency. For the interactive “depends on bias” result I also check whether an ordering is attainable at all, including the implied comparisons of both early channels with OBS.

With the other default coordinates unchanged, the observer must be more than about 0.68 m aft for the six-axis point and 0.56 m for NLR. Moving the trial observer can change the outcome. Across 567 layouts per source I varied b from 0.5 to 1.5 m, a from 0.5 to 0.7 m, h from 0.4 to 0.8 m, pilot X from 2.5 to 3.5 m and pilot Z from 1.0 to 1.4 m. The right reflection always failed. Each other example passed some layouts and failed others. All grid coordinates, path lengths, margins and first-group gaps are in [the geometry results](recorder-geometry.csv). The grid is not a distribution of likely aircraft layouts.

**Conclusion.** Under symmetric direct paths and adequate channel synchronisation, the reported pilot sequence supports the left side. A new acoustic location would require numerical delays, microphone coordinates, channel calibration and a suitable propagation model. The audio order alone leaves the 2.35 m difference between NLR and the six-axis estimate unresolved.

## Reproduction

Run from the project root with Python, NumPy and Pillow. The optional extraction step also uses PyMuPDF. The script checks both original PDF hashes when extracting. The included images suffice to repeat the audit offline.

```sh
# Optional re-extraction from a folder containing dsb.pdf and app.pdf
python3 scripts/recorder.py /path/to/pdfs
# Or use the eight embedded images already extracted
python3 scripts/recorder.py
node scripts/build.mjs
node scripts/check.mjs
node scripts/inline.mjs
```

See [the original plots and copies](evidence/cvr), [display inputs](src/recorder.json), [the browser test model](src/recorder.js) and the [discrepancy log](INCONSISTENCIES.md). The compact viewer preserves the four main waveform JPEGs at original resolution. The zoomed panels stretch the horizontal scale for inspection.
