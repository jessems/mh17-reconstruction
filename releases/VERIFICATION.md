# MH17 reconstruction · Verification record for v1.1.0

**25 December 2026** · [Interactive project](https://jessems.github.io/mh17-reconstruction/) · [Five-page overview](https://jessems.github.io/mh17-reconstruction/overview.pdf) · [Findings and corrections](../FINDINGS.md) · [Reproduction guide](../REPRODUCE.md)

## Opening the cockpit map

The [first screen](https://jessems.github.io/mh17-reconstruction/) shows all 62 placed features and draws lines from the 31 with measured angles to the same point used by the first row of chapter 15. The opening camera looks along the lines, so the point appears closer to the cockpit than it does from the side. Choose **Side view** to inspect that separation, then **Aircraft** to see the whole airframe. Return to **Cockpit** to inspect a mark.

The [browser check](../scripts/stage-test.mjs) verifies the preview without JavaScript, the initial fit with WebGL disabled at five screen sizes, the line switch, highlighting, camera changes, reset and opening a feature record. It checks the rendered pixels to catch an empty scene or controls covering the point or its label. The [preview](../project/preview.png) is a still captured from the working 3D view. [How to regenerate it](../EXTENDING.md)

## Comparing the fits

Open [Do the directions meet at one point?](https://jessems.github.io/mh17-reconstruction/#/story/origin) or choose chapter 15. The blue point and lines should move when you change rows. Each line is drawn from an opening to the selected fit. The intersection is imposed by the drawing. The change between rows is the observation of interest.

The main viewer uses WebGL when available. If it fails to start or the graphics context is lost, Canvas draws the same 3D scene using a software depth buffer. Both use the same positions, camera, lines and controls. The software version caps surface rendering at 1.2 million pixels and uses simpler lighting and photo sampling. Use the source images for pixel comparisons.

The browser checks tested all five rows at 390 × 844, 320 × 568, 568 × 320 and 1280 × 800. They verified drawn lines and markers, distinct images for each row, layout clear of the controls, rotation, zoom, reset, loss of WebGL during use and visible content in every 3D chapter. The direct chapter link was also checked in Chromium with WebGL disabled. Dragging and resetting restored the initial drawing. See [the regression test](../scripts/stage-test.mjs).

## Copies tested

[ZIP checksums](SHA256SUMS.txt) · [Each table comparison](table-checks.csv) · [Source file receipts](source-checks.csv)

| Extract first | Supplied files checked | Contents |
|---|---:|---|
| [Research kit](https://github.com/jessems/mh17-reconstruction/releases/download/v1.1.0/MH17-research-kit.zip) | 1,161 | Interactive story, notes, tables, selected photographs and Python calculations |
| [Full project](https://github.com/jessems/mh17-reconstruction/releases/download/v1.1.0/MH17-project.zip) | 2,337 | Also includes the editable viewers, supporting files and build programs |

Both archives passed the external checksum and ZIP integrity checks. After extraction, `python reproduction/verify_bundle.py` verified the files listed inside each ZIP. Counts exclude the lists themselves. The extracted kit passed offline browser checks both with WebGL available and with WebGL disabled. The checks covered 233 pages, 1,449 distinct links, the 3D view and local photo identification. These checks cover local files. External links can change.

All 32 JavaScript test suites passed in the extracted project, including the reading exercise on 48 crops. The full project was installed using `npm ci` with global Node package search disabled. Rebuilding the interactive project with `node scripts/hub.mjs` left all the supplied hashes intact. [Build instructions](../EXTENDING.md)

## Checking the measurements

This release changes the opening view. It retains the [v1.0.0 measurement results](https://github.com/jessems/mh17-reconstruction/blob/v1.0.0/releases/VERIFICATION.md). We checked the programs, inputs, readings and reference tables against the recorded runs and regenerated both source and table records. The browser renderer plays no part in the measurement programs. All 46 Python tests passed.

| Run in the CSV | What was used | Commands | Comparisons | Distinct tables | Byte differences |
|---|---|---:|---:|---:|---:|
| included | Supplied images and earlier readings, offline | 12 | 178 | 174 | 0 |
| raw | Original camera JPEGs, public downloads, supplied readings and selected project inputs | 15 | 194 | 182 | 0 |
| cached | Field and colour checks repeated from the download cache, offline | 2 | 12 | 12 | 0 |

The 12 offline commands also occur in the second run. Four tables from `triangles` recur in `rim`. The eight tables from `controls` and `panel` also occur in `widths`. The 283 output files common to the first two runs matched byte for byte, including non-CSV files. The comparisons use the same readings and models. They are a reproducibility check and do not provide additional witnesses to the event.

The original-file run used existing copies of public camera albums and new downloads of the registered press, field and laboratory files. The five ring photographs D302, D609, D616, H03 and H12 remained project copies. The [source record](source-checks.csv) includes the parent PDF for B and records repeated uses of the same bytes. The [per-table record](table-checks.csv) gives the number of rows checked, field differences, and both SHA-256 digests. Some photographs are crops of another exposure in the collection.

### Repeat the checks

Use Python 3.11 from the extracted folder in a fresh environment. Replace the two ZIP paths with the [corresponding albums](../FLICKR.md). Only the original-file step needs them. Public providers may restrict original-size downloads.

```sh
python reproduction/verify_bundle.py
python -m pip install -r reproduction/requirements-geometry.txt
python -B -S -m unittest discover -s reproduction/tests
python reproduction/check_all.py --work included
python reproduction/check_all.py --fetch --july albums/july23.zip --november albums/november.zip --work raw
python reproduction/check_all.py --cached raw/inputs --only field colour --work cached
```

Start with `summary.csv` in each directory. Inspect `tables.csv` and `inputs.csv` and the `run.json` beside each output. The test environment used Linux x86-64, Python 3.11.15, NumPy 2.4.6, SciPy 1.17.1, Pillow 13.0.0, PyMuPDF 2.3 and opencv-python-headless 5.1.0.95. Other numerical libraries may produce small differences. Inspect changed cells before choosing any tolerance.

### Regenerate the public records

From the same directory, use the [receipt generator](../scripts/release-checks.py) with the three folders just created. It verifies the programs, inputs, readings and outputs in each run record. It reads the original camera files again and compares the new tables with the reference tables, field by field. Choose a new output folder.

```sh
python -B -S scripts/release-checks.py --included included --raw raw --cached cached --originals albums/july23.zip albums/november.zip --out rerun/receipts
```

Compare the two CSVs in `rerun/receipts` with [table-checks.csv](table-checks.csv) and [source-checks.csv](source-checks.csv). The command stops on a failed comparison, a changed input or a missing original. Check the batch's own `summary.csv` and `tables.csv` first if a result differs. The original camera albums are unnecessary for the 12 offline calculations.

### What else was checked?

- [Withheld readings](../reproduction/later/README.md) were deliberately moved six pixels right and four pixels up in J016. All 612 predictions stayed fixed and the corresponding errors changed. This checks the separation between scoring and fitting. The photographs were familiar when the test was designed.
- [The P11 bounds](../SHARED-POINT.md) were checked by a second method using integer arithmetic. It checked 142,810 pairs of strips across 416 settings. Six settings had no qualifying pixels in the later view. Both methods share the camera matrices and selections.
- With a deliberately empty cache, `field` reported the missing PDF and the runner continued to `triangles`, matched five tables and returned the failure status 2.

```sh
python reproduction/later/verify.py evidence/later-check --images
python -S reproduction/later/check_visibility.py evidence/later-check --full
```

Agreement checks the calculation under its stated assumptions. It cannot identify what made the marks, establish when they formed or determine the sequence of the loss.
