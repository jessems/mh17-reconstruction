# MH17 | Archived comparisons

**Excluded from the current findings.** This is a record of the earlier work, including conclusions that depended on published interpretations. I withdraw the earlier distance and direction as independent results. The [current analysis](PHOTOGRAPHS.md) uses only the two specified photographs. The old modes in the [viewer](photo-archive.html#lines) are for audit.

[Open the archived recorder comparison](photo-archive.html#cvr) · [Recorder analysis](RECORDER.md) · [Discrepancy log](INCONSISTENCIES.md) · [Individual trajectories](TRAJECTORIES.md) · [Download the 3D model](MH17.glb) · [Inspect the photo landmarks](landmarks.csv)

**Previous report-based interpretation.** The evidence supports a fragmentation detonation outside, above and to the left of the cockpit. Fragments struck the forward structure from outside. A pressure wave loaded the fuselage. The pressure hull was breached, and the damaged aircraft broke up in flight. The [Dutch Safety Board (DSB), §§3.7 and 3.10](https://onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=136) identified a 9N314M fragmentation warhead using the combined physical and recorded evidence. The photographs alone cannot identify that model or locate an exact point.

## How to inspect the evidence

Open `photo-archive.html` locally in a modern browser. The file contains the source images, geometry, calculations and controls. Drag to orbit, scroll or pinch to zoom, and shift-drag or use two fingers to pan. With the canvas focused, arrow keys rotate, + and − zoom and Home resets the view. The archived **Recorder** view shows the reported groups for peak 2. Select a microphone or **Plots** to inspect the Board’s four waveform images. **Test sources** compares hypothetical direct paths with the reported order. Move the observer and vary the channel bias to see where that comparison breaks down. The microphone positions are illustrative. [The audit](RECORDER.md) explains why neither printed time scale was used as a measurement of inter-channel delay.

**Discrepancies** opens the running [log](INCONSISTENCIES.md) with topic and status filters. Enter newly encountered discrepancies in [src/issues.json](src/issues.json). Keep stable IDs and source references, describe the effect on the reconstruction and record how the question could be tested. Preserve explained entries. The build updates the Markdown log and the interactive version together.

Select **Trajectories** in the upper-left menu to follow six illustrated directions. Use **T1–T6** to highlight one, **View scan** to see its two projections and **Inspect fit** to see the residual gaps. **Pairings** gives the current assignments and their errors. The arrows beside the pairing menu step through 720 alternatives. **Trace back** draws up to 8.5 m of each line from its reference point. Enlarge a photograph and hide the overlay to inspect the source.

The closest approach in the first pairing is about **1.0 m ahead, 4.6 m left and 5.3 m above the nose tip**. The six lines miss this fitted point by 18 cm RMS. They narrow toward a region and remain separated. The [analysis and sensitivity checks](TRAJECTORIES.md) distinguish the effect of matching traces from uncertainty in the camera geometry.

Switch the upper-left menu to **Damage map** for the previous estimate comparison. Select an orange circle to locate it approximately on the reference surface.

All evidence is registered to one interactive scene. Select **Left skin → Inside** to inspect local deformation. Select an individual orange mark on the shell to highlight its photograph. **Photos** opens the inspector, including sites hidden on the opposite side. **Locate in 3D** moves the camera to a selected area. The **Full section** preset frames the entire model. The orientation menu also has top, front and close-up views.

In **Damage map**, **Trace back** extends lines from marked areas toward the selected model estimate. The slider sets the fraction of each geometrical segment drawn. Playback has no physical timescale and does not model a projectile in motion. Select any cyan estimate or use the model menu to compare published positions. Changing the fit or toggling layers preserves the camera. Use **Mirror left / right** or **Mirror above / below** for geometric controls. Hollow marks indicate obstructed paths.

Toggle **Fractures** and use **Full section** to compare both sides with the diagram. Toggle **Pressure zone** and choose **Under nose** to see the station limits of the right panel. These layers can be inspected together.

## Evidence and limits

| Observation | Physical implication | What remains uncertain |
|---|---|---|
| The identified inside face has protruding, torn metal lips. A lower-right exterior surface shows an outward lip. [NLR Figs. 8–10](https://onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=16) | Local plastic flow supports inward travel at the first site and outward travel at the second. | These are different sites. The exit cannot be paired with a specific entry. Ricochet between layers can also make an outward tear. |
| A layer from left window 2 is heavily perforated. The two recovered right side panes lack comparable penetrations. [NLR Figs. 11–17](https://onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=18) | Incoming impacts were concentrated near the captain’s side. The investigators estimated about 250 hits/m² on that window. | Missing parts cannot be classified. An absence of direct strikes does not imply an absence of pressure loading. |
| Fibreglass rods through successive layers, scans and local grazing directions gave the investigators a group of back-traces toward the upper left. [NLR §§2.10–2.11](https://onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=26) | Separate axes restrict the incident directions. Engine inlet and wingtip marks supplied additional directional evidence. | The visible strings were tied together for illustration. Their intersection is unsuitable as a measured detonation point. [DSB p. 124](https://onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=124) |
| The second recorded sound peak arrived first at the area and pilot 1 microphones, then pilot 2, then the observer. [DSB p. 112](https://onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=112) | The reported ordering is consistent with the direction inferred from physical damage. | Timing differences are small enough for channel latency to matter. The [order test](RECORDER.md) leaves multiple possible locations. |
| Skin was depressed between structural supports on a right-side panel. The cockpit floor carried blast damage. [DSB pp. 124–125](https://onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=124) | Pressure over an area can bend unsupported spans while stiffer frames retain their shape. A pressure wave can wrap around the fuselage. | Break-up and ground contact also deform panels. The pictures cannot give a unique pressure history. |
| Examiners reported foreign steel, a distinctive waisted fragment, pitting and explosive traces. [DSB §§3.6–3.7](https://onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=135) | An external fragmentation burst accounts for the punctures and accompanying pressure load. Structural tearing by itself would not deposit this material. | Identifying a specific warhead additionally requires material comparisons and modelling. |
| Fracture directions and debris distribution show separation of forward structure early in the break-up. [DSB §§3.11–3.12](https://onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=150) | Perforations remove load-bearing material and concentrate stress. Blast adds transient loading. Once the structure opens, airflow can drive further tearing. | The relative contribution of each load, initial crack and exact order of individual failures are unresolved. An exact descent would be speculative. |

An internal pressure source alone would tend to displace the skin outward. It does not explain the cluster of inward entries, exterior graze marks and foreign fragments. An ordinary structural failure alone likewise leaves those observations unexplained. The physical inference depends on their combination, not on the appearance of one opening.

## Reconstruction method

### Archived calculation from two views

**Roughly 1 m ahead, 4.5 m left and 5.3 m above the nose tip.** This is an apparent common origin of the illustrated impact directions. The distance to the tip is about 7 m. That distance is distinct from clearance to the nearest part of the fuselage. The **Damage map** mode starts with **Two-view** selected. Open **Details → Scan** and enlarge the illustration to see the reprojection.

I used [NLR Figure 24](https://onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=27), the two views of directions reconstructed from the wreckage. The [embedded image](evidence/023.jpg) is 1474 × 692 pixels. This reuses the investigators’ processed geometry. The calculation does not use any of the four published origins, the endpoint of the strings in Figure 25, a particular warhead or the 36 inspection marks as inputs. Those 36 marks only support a separate visibility check.

1. I detected long straight traces using a Hough vote in each panel, then fitted a line through nearby pixels. Six lines were resolved per view. These are projections of shared evidence, not twelve independent fragments. Their [coefficients and reprojected centres](src/estimate.json) are included.
2. I treated the side rendering as orthographic with the nose tip near pixel (890, 442). Nose-to-door spacing scaled from DSB Figure 67 gives 72.8 pixels/m. Door height gives 72.4 pixels/m as an alternative check. I inferred transverse depths at landmark positions from approximate circular sections using the upper and lower contours in the side view. The centre windscreen joint is on the centreline.
3. For the oblique rendering I fitted a pinhole camera to 16 control points, including windscreen and door corners. I used square pixels, a centred principal point and no lens distortion. The root mean square error per image coordinate was 3.8 pixels. The original camera matrices are unavailable in this illustration.
4. Each image line ℓ, with camera matrix P, defines a plane through the equation ℓᵀ P [X,Y,Z,1]ᵀ = 0. Normalising the first three plane coefficients to unit length gives distances in metres. An equal-weight least-squares solution to all planes gives the point above without requiring a pairing of the traces across views. The RMS distance to the planes is 0.13 m. This residual describes internal agreement, not uncertainty in the detonation location.
5. The fit treats projected directions as straight and concurrent. Deflections, offsets within a finite source, displacement of structure and unknown rendering choices can bias the result. It estimates neither source motion nor a corrected physical centre of detonation. I would give more weight to an analysis using the original 3D data and fragment physics.

| Sensitivity test | Ahead (m) | Left (m) | Above (m) |
|---|---:|---:|---:|
| Main calculation | 0.94 | 4.54 | 5.29 |
| Omit one line from each image, all 36 combinations | 0.74–1.15 | 4.24–4.77 | 5.00–5.52 |
| Vary section width by ±10% and optical centre by ±100 px in each axis | 0.58–1.33 | 3.93–5.17 | 4.75–5.87 |
| Omit emblem and cabin window from camera fit | 0.94 | 4.55 | 5.29 |
| Use only cockpit controls for calibration | 1.92 | 7.18 | 6.75 |

The last calibration missed the held-out door and cabin landmarks by 76 pixels RMS per coordinate. I retained the wider set of controls because it constrains the camera over a longer baseline. These are sensitivity trials, not confidence intervals. I would trust the upper-left direction more than the distances. In particular, the fore-aft offset should be treated as uncertain. The results differ from the [published fits in Table 20](https://onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=142). The discrepancy does not establish that the primary investigators were wrong.

Reproduce with `python3 scripts/estimate.py` from the project root using NumPy, SciPy and Pillow. [The script](scripts/estimate.py) checks the source image hash, writes the viewer data and prints sensitivity diagnostics. Rebuild the viewer as described below. The plotted digits preserve the numerical projection, not precision of the physical event.

### A direction is not a distance

For an outer penetration A and a verified, corresponding strike B deeper in the structure, an undeflected object has a backward ray **A + t(A − B)** for positive t. One pair cannot determine t. A grazing scratch supplies only a direction in the local tangent plane. Even if lines intersect in a photograph, their 3D counterparts may be skew. The published figures do not provide a complete set of calibrated cameras, paired coordinates and original panel poses. I did not fit rays to unmatched holes or infer depth from a single image.

A reproducible image-plane check uses the two rulers in [NLR Fig. 26](https://onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=28). From top-left pixel coordinates, I used (316,267) → (738,228) and (387,511) → (825,408). Their atan2 angles are −5.28° and −13.23°. The projected gap narrows toward image right. The difference is about 8°. Perturbing each endpoint coordinate by ±4 pixels yields 5.55° to 10.35° across these trials. This is a digitising sensitivity check. Perspective, roof curvature and ruler placement preclude treating it as a physical cone angle.

### Reference surface

The viewer uses metres relative to the illustrated nose tip, with X aft, Y to aircraft right, and Z up. The coupled profile and fracture views use selected PDF paths from [DSB Fig. 67](https://onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=151). The vertical reference on the inverted right view is reflected to match the left. [TNO §3.1](https://onderzoeksraad.nl/wp-content/uploads/2023/11/edde09c73ca4appendix_y_tno_report_en.pdf#page=5) gives station differences in inches. The drawing separation from STA 236.5 to STA 655 represents 10.6299 m. This scales a published illustration. Station labels do not imply survey precision.

At each longitudinal coordinate, I evaluated the upper and lower cubic curves, used their midpoint as the centre height, and half their separation as a circular section radius. This choice supplies otherwise missing depth. A side drawing does not uniquely determine cross-sections. The windscreen curvature, colour bands, edges and fittings are schematic. The rear cut limits the displayed region. The fracture layer shows selected diagram boundaries, including edges of recovered pieces. It does not classify every edge as a crack or connect missing portions.

### What I digitised

The landmarks CSV records 18 hand-selected visual features from each of [NLR Fig. 12](evidence/010.jpg) and [NLR Fig. 11](evidence/008.jpg). These are inspection landmarks rather than a count of confirmed individual strikes. Some dark spots may be fastener holes or tears. Pixel coordinates use the original embedded JPEGs. The model columns are reproducible approximations, rounded to millimetres for interchange only.

* For the detached pane I normalised the position against estimated top, bottom and sloping side margins and mapped it between the four projected window corners.
* For the skin panel I aligned the sill joint near pixel (397,238) with the gap between windows 2 and 3. Two approximate sill slopes and visual scale factors place the other points below the sill. The registration constants are in [src/model.js](src/model.js). The deformation and camera pose prevent a unique metric registration.
* Test points sit on the analytic shell. Visible dots are enlarged and offset for readability. No synthetic field of additional hits is drawn.

### Can the photographs distinguish the published fits?

All rows below use the [DSB Table 20](https://onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=142) nose-tip coordinate convention. The fourth row used information from an earlier TNO calculation. The fits share evidence and are not independent samples. I did not average them or construct a statistical confidence region.

| Model | X, Y, Z in metres | Direct paths out of 36 | Y reflected | Z reflected |
|---|---|---:|---:|---:|
| TNO | 0, −2, 3.7 | 36 | 9 | 7 |
| NLR | −0.25, −3, 3.7 | 36 | 0 | 19 |
| Kyiv Research Institute for Forensic Expertise | 0, −4, 4 | 36 | 0 | 23 |
| Almaz-Antey | −0.40, −3.5, 3.7 | 36 | 0 | 23 |

A direct first strike on an intact surface requires an unobstructed segment. For each trial point S and surface landmark P, the code samples P + t(S − P) at t = 1/512 through 511/512. A sample inside the shell blocks that path. Reflection across the aircraft centre plane changes the sign of Y. Reflection below the nose datum changes the sign of Z. These are deliberate controls, not alternative historical claims.

Doubling the divisions left every classification unchanged. Scaling the transverse width and attached marks by 0.9 and 1.1 left the published rows at 36. Some control counts changed appreciably. For example, TNO’s Y-reflected count ranged from 5 to 13. The width perturbations are trial values, not measured tolerances.

**Interpretation.** The upper-left fits pass a necessary geometric condition. This cannot choose one fit, rule out all other locations or prove a particular object struck a particular point. The selected sample is concentrated on the left. Occlusion is only one constraint. This test assumes an intact static convex-like shell and straight local paths, and excludes deflection, secondary fragments and spray direction. It does not predict impact density, speed or energy.

## Files and verification

* [photo-archive.html](photo-archive.html) is the full offline edition. [inline.html](inline.html) uses smaller image previews.
* [MH17.glb](MH17.glb) contains the forward shell through roughly 22 m, glazing, reference seams, landmarks, station limits and fracture traces in separate named meshes. Coordinates are in metres with glTF axes (X, Z, −Y). The viewer adds colours, selectable estimates, labels and analytical lines. No probabilities are embedded.
* [src/profile.json](src/profile.json) contains the extracted diagram data. [scripts/extract.py](scripts/extract.py) regenerates it from the original English DSB PDF with PyMuPDF 2.2. The script checks the PDF hash before selecting paths.
* To regenerate the recorder tables, run `python3 scripts/recorder.py` with NumPy and Pillow. The eight JPEGs in [evidence/cvr](evidence/cvr) come from DSB Figure 9 on p. 46 and the corresponding plots on p. 50 of [Appendix H](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/77c9b856be08report_mh17_crash_appendices.pdf#page=50).
* To regenerate the trajectory data and CSV files, run `python3 scripts/estimate.py` and `python3 scripts/trajectories.py` with NumPy, SciPy and Pillow. The Node checks compare the interactive results to Python for all 720 assignments.
* With Node 22, run `node scripts/build.mjs` then `node scripts/check.mjs`. These need no network or additional Node packages. The check writes the CSV, verifies the station scale and shell placement, repeats visibility tests at higher resolution, varies the width, perturbs ruler endpoints and checks the GLB container. To rebuild the compact edition, run `node scripts/inline.mjs` with ImageMagick available.

### Primary image records

The numbered files are original embedded JPEGs from the [NLR report, Appendix X](https://onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf), extracted with `pdfimages -j -f 14 -l 32 nlr.pdf img`. Numbers 005, 007, 008, 010, 015, 022, 023, 025, 026, 029, 031 and 035 correspond to figures 8, 10, 11, 12, 17, 23, 24, 25, 26, 28, 29 and 32. Figures 11, 25 and 32 credit the DSB. The [DSB final report](https://onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf) supplied the embedded image for Fig. 51 and a raster extract of Fig. 67. The figures retain their original credits. Annotations in the viewer are separate from the image data.

| Source PDF | SHA-256 |
|---|---|
| DSB final report | `79605157d23898089e134eccf7bd4a3bafe85456a0a1110cf8bba04c0b312066` |
| DSB appendices A–N | `f4382f7cd0b31e4e51f51130f9f45af8be5dcec6d9370d55d873792a5d177a17` |
| NLR Appendix X | `af8abb06d5e2742b00ab51b0a42b197218b0395264af6107e4b7a3c838561fd8` |
| TNO Appendix Y | `479f1563c98ae7100e470fd7e4d842dcc505bd759264389f830b11eec1353d5f` |
