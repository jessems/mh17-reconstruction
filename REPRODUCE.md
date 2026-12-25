# MH17 | How to reproduce the measurements

**Start with one claim you could overturn.** For example, if the upper edge at P10 followed the nearby surface closely, three nearby round marks should predict it about as well as they predict a fourth mark. [Try this with two photographs](index.html#/story/rim-check) or [find a source file](index.html#/reproduce/J012). No aircraft dimensions are needed for that comparison.

If you want to try the measurement before seeing the answers, use [the separate reading exercise](read-centres.html). It displays 48 unlabelled crops, saves a CSV and makes no network requests. [Compare your own results](CENTRES.md) after saving.

## What is independent here?

We use the photographs themselves, recorded observations in unrelated laboratory tests and geometry. No published accident trajectory, source position, identification of an object or conclusion about responsibility enters these tests. Images extracted from investigation reports still depend on what was photographed, how it was framed and what was made public. Reusing an image never gives us another witness.

The photographs were already familiar when the tests were designed. A withheld edge or point means the calculation did not use it to choose the prediction. Some landmarks in that same image still set its camera position. A second program can expose an arithmetic error. It cannot undo a mistaken identification shared by both programs. Our saved readings are open to challenge.

## Start from the project folder or the small research kit

Use Python 3.11. A browser alone is enough to use the interactive project. If you have one of the ZIPs, extract it first. From its top folder, run `python reproduction/verify_bundle.py` to check its contents. The program requires only Python. For a separate check of the ZIP, compare its SHA-256 with the file outside the archive. That check can detect a damaged transfer. Someone able to change both files could also change the hashes.

Once the packages are installed, twelve commands run offline from the supplied images and readings. These are `triangles`, `perspective`, `centres`, `spacing`, `field`, `colour`, `rim`, `layers`, `rear`, `later`, `panel` and `ring`. In a shell on macOS or Linux, use a fresh environment.

```sh
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install -r reproduction/requirements-geometry.txt
python reproduction/run.py triangles --check
```

In Windows PowerShell, use `py -3.11 -m venv .venv` and `.\.venv\Scripts\Activate.ps1` for the first two lines, then use the same Python commands. If you want only the two-photo calculation, the [three-package list](reproduction/requirements-core.txt) suffices. The [standard list](reproduction/requirements.txt) adds PDF decoding. The [geometry list](reproduction/requirements-geometry.txt) also adds OpenCV for the nose ring and the later July view.

Look in `rerun/triangles/two-images.csv`. The J012 to J015 row should give 16.374881 pixels for the median edge miss and 7.480898 pixels for the largest control miss. Check the [fifth point by hand](RIM-CHECK.md). Try reversing the order of the photos. Different perspectives and pixel scales mean the answers need not be equal.

## Check the set in one command

The [batch program](reproduction/check_all.py) runs each calculation separately, compares every expected CSV field in order and verifies the recorded files. Use the geometry environment above.

```sh
python reproduction/check_all.py
```

The default location is `rerun/audit`, then `rerun/audit-2` and so on. Open `summary.csv` there. A row marked `matched` means the calculation and its checks finished and all the compared fields agreed. A row marked `changed` points to discrepancies in `tables.csv`. For `failed` see the file named under `log`. The program keeps going after a failed calculation and returns 2 if any failed, 1 for differences alone or 0 for agreement. The standard set uses the supplied readings, images and earlier fits indicated below.

| Set | Commands | Comparisons | Distinct reference tables |
|---|---:|---:|---:|
| Supplied inputs, offline | 12 | 178 | 174 |
| Including the laboratory files | 15 | 194 | 182 |

Four results from `triangles` are repeated in `rim`. The eight tables from `controls` and `panel` recur in `widths`. Photographs, landmark readings and fitted cameras also recur in different tables. These counts measure coverage of the calculation checks. They give no measure of evidence for a conclusion.

```sh
python reproduction/check_all.py --only triangles later --work short
python reproduction/check_all.py --fetch --work downloaded
python reproduction/check_all.py --cached downloaded/inputs --work offline-copy
```

The second line retrieves the registered field and laboratory sources and includes the three laboratory commands. The third uses the verified cache without going online. Both keep the supplied July crops by default. The five ring photographs D302, D609, D616, H03 and H12 come from the project in every mode. To include the original camera JPEGs, use the following with the [23 July and November albums](FLICKR.md). Replace both example paths with your files. The November step also needs X16, which the first line retrieves.

```sh
python reproduction/check_all.py --fetch --july albums/july.zip --november albums/november.zip --work originals
python reproduction/check_all.py --cached originals/inputs --july albums/july.zip --november albums/november.zip --work replay
```

Each batch writes `inputs.csv` with the identifiers and hashes actually used for completed tests. Each study has a `run.json` with program hashes and package versions. Add `--only` followed by command names to choose a subset. The batch includes the older trace comparisons for `layers` and `axis`. It requires a fresh destination. For new readings or a different photo encoding, use the individual commands below.

## Which steps use previous results?

| Question | Inputs before calculation | What you can check |
|---|---|---|
| [P10 in two pictures](RIM-CHECK.md) | Three original-pixel crops, the positions of round marks and search windows | Calculate every triangle and its misses. No camera model |
| [Changing the 39 readings](CENTRES.md) | Three native crops and a reproducible key for 48 tiles, including nine repeat windows | Read each crop by ellipse and by crop middle. Repeat the triangle, perspective and 3D fits |
| [An existing position at P10](SPACING.md) | Three close-ups and C, control centres and reading windows. Three tracings for comparisons | Extend two rows and check the predictions against visible marks. Try 16 step combinations. Compare the dark area with a nearby reading window |
| [Could a flat sheet work?](PERSPECTIVE.md) | Same three crops, positions and windows as above | Find the smallest allowed error in a flat perspective fit. Verify the examples and impossibility bounds with integers |
| [Already visible in July](FIELD-CHECK.md) | Three public files, matching landmark positions and pixel rules | Extract a photograph from the public PDF, find coloured regions and compare 3,068 placements |
| [Colour of the background](COLOUR.md) | The same three files and landmark choices. A wider search box and three labels | Select areas using the July photos. Check the colours in B, local bands, 32,200 positions and 240 settings |
| [Height at P10](RIM-CHECK.md) | Five crops, a second photographer's image, centres and sampling intervals | Refit three cameras, extract edges automatically and check their predictions |
| [Depth at T02](LAYER-CHECK.md) | Five crops, a second photographer's image and manually chosen points | Refit cameras and points. Check depth order with a pixel rule, other lenses and omitted views |
| [Could we see the back?](REAR-CHECK.md) | Seven photographs, post crops, landmark and centre readings | Refit the cameras. Project 17 sites and four details. Match post texture separately to test which surface is closer |
| [A later July exposure](LATER.md) | Ten native crops, earlier camera inputs, 17 landmarks in the later view, five screws and hand readings | Predict the three positions, compare colours in nine usable views and search a fixed box for green groups |
| [One point visible twice?](SHARED-POINT.md) | The same `later` run, the J015 outline, J016 groups and the fitted cameras | Check which depths permit a single point. Substitute a different mark and change the error allowance. Verify the stored models with integer arithmetic |
| [Directions in controlled tests](AXIS-CHECK.md) | One public laboratory PDF | Read the table and both sides of all 34 panels. Compare optional traces afterwards |
| [Widths on MH17](WIDTH-CHECK.md) | Saved camera solutions, panel surface samples, scale choices and 153 outlines | Repeat the geometry, test different reference planes and remove readers or photos |
| [Width calibration](WIDTH-CHECK.md) | Two public PDFs, earlier anonymous outlines and their transforms | Recover ruler positions, an erroneous denominator and the effect of rendering a scan |
| [Nose ring](RING-SHIFT.md) | Saved photographs, feature matches, marks, earlier camera and panel fits | Rebuild five linked studies in a fresh folder and check their predictions |

The labels in [the full study catalogue](index.html#/studies) distinguish working results, open questions and [superseded work](ARCHIVE.md). The commands here cover the studies above. They do not re-create all historical tasks, acquire every original or repeat the judgements behind a manual or AI reading. The [viewer guide](GUIDE.md) gives earlier commands and dependencies.

## Use the registered public files

```sh
python reproduction/run.py perspective --check
python reproduction/centres.py --verify
python reproduction/run.py centres --check
python reproduction/run.py spacing --fetch --check
python reproduction/run.py field --fetch --check
python reproduction/run.py colour --fetch --check
python reproduction/run.py rim --fetch --check
python reproduction/run.py layers --fetch --traces --check
python reproduction/rear/verify.py evidence/rear-check
python reproduction/run.py rear --check
python reproduction/run.py later --check
python -S reproduction/later/verify.py evidence/later-check
python -S reproduction/later/check_visibility.py evidence/later-check --full
python reproduction/run.py axis --fetch --traces --check
python reproduction/run.py widths --fetch --check
python reproduction/run.py ring --check
```

Each `run.py` command writes to a study folder under `rerun/`. Add `--work my-test` to isolate new choices and the download cache. The two width subcommands `controls` and `panel` run either part alone. Use a new directory for experiments so you can tell runs apart.

- The default stays offline. It uses exact project copies where present, then the input cache. PDF and JPEG files appear in `rerun/inputs/` when acquired. A PDF image can be extracted locally if its parent PDF is present.
- `--fetch` authorises HTTPS for the named registered sources, checks the cache first and bypasses convenience copies of those sources. It keeps using the supplied measurement files and native Flickr crops. It never downloads entire albums. Use `--cache-only` instead to disallow both network requests and project copies of the registered source files. For a fresh download, choose a new work directory.
- `--check` runs the cross-checks. Some checks compare with archived estimates or counts. When trying different readings, inspect the new tables first. A changed result can be the point of the experiment.
- `--traces` adds earlier outline comparisons to the T02 or laboratory direction test. Omitting it leaves those old choices out of both fits. The executed [program](reproduction/run.py) sets single-threaded numerical libraries to keep memory and processing requirements modest.

### Compare a run with the published tables

Every completed calculation writes a `run.json` beside its outputs. It lists package versions, the options used and SHA-256 hashes for sources, readings, programs and results. Only files named in that record belong to that run. An older optional output can still be present if you reuse a directory.

```sh
python reproduction/record.py --project rerun/triangles/run.json
python reproduction/compare.py rerun/triangles/run.json
```

The first command verifies the saved outputs, code, supplied readings, named project inputs and source references. With custom readings give the same `--readings` path. To verify the actual files of a download run, add `--cache rerun/inputs`. For an original-camera run, add `--originals path/to/photos` at the end. A run record on its own cannot vouch for files outside it.

The second command compares CSV fields, including the order of rows, with the tables in `evidence/`. Expect zero differences for the supplied two-photo test. The program returns 1 for changed results and 2 for an invalid comparison. Different numerical libraries may change final decimal places. Inspect the differences before trying a tolerance such as `--atol 0.000001`. This absolute tolerance applies to numeric fields in different units. Text fields still have to match. To compare two runs directly, use `--against other-run/triangles/run.json`.

For a missing or additional row the comparison counts all its fields as different and reports the row counts. Once a row is inserted or removed, positional comparisons can flag unrelated entries farther down. Check the identifiers and locations before interpreting a numerical difference. A malformed row or an incompatible header still stops the comparison.

### What the IDs mean

[The register](reproduction/sources.json) gives source URLs, SHA-256 checksums, lengths and the PDF object numbers. [The album register](reproduction/photos.csv) maps 311 IDs to individual public pages, original hashes and reduced working copies. [The three ZIP records](reproduction/archives.csv) document the archive packaging used here. ZIP containers can differ even when every photo is identical.

- **B** is the embedded image on [PDF page 79](https://www.mot.gov.my/en/Documents/MH17.pdf#page=79), object 381. The extraction reads the JPEG stream. Screenshots, nearby text and drawn reconstructions never enter the pixel test.
- **C** is [Bülent Kılıç's AFP photograph published by TIME](https://time.com/3032691/investigators-examine-shrapnel-like-holes-in-mh17-debris/). **J** is a reposted crop of [J012 by Jeroen Akkermans](https://www.flickr.com/photos/jeroenakkermans/14542021030/). They are different photographs. J and J012 count once. K repeats J006 and H repeats N068. Compare the [matches](FLICKR.md).
- **NASA** is the [controlled panel series](https://ntrs.nasa.gov/citations/20160000816). **AGARD** is [John G. Avery’s scanned manual](https://archive.org/details/DTIC_ADA109290). Neither records an MH17 impact. They test our methods.
- **H12** has been served in more than one encoding at the same URL. **H110** returned different bytes in our access test. The original working files remain in the project. A changed download, failed request or missing source is a reproducibility limit. Do not silently substitute a thumbnail, a screenshot or a newly compressed copy.

To check a supplied file without sharing it, use the file chooser in [Reproduce](index.html#/reproduce). The browser compares the length and, if a length matches, the SHA-256 hash with recorded copies. A match establishes byte identity only. It cannot establish authenticity, date or location. The page does not send your file anywhere.

### When one URL serves different photographs or encodings

On separate requests, the image service for C returned two JPEGs measuring 2000 by 1345 pixels. One was 2,252,995 bytes and the other 2,190,551 bytes. The latter response explicitly reported JPEG processing in its image-delivery headers. The [asset URL](https://gcp-na-assets.contentstack.com/v3/assets/bltea6093859af6183b/bltc423c74d90d6d144/69869d34cd804d5789ccc1b7/malaysia-airlines-ukraine-crash8.jpg) returned the larger registered file. Retrieval always requires the chosen hash. Use the supplied copies if a public host now returns different bytes.

Both encodings of this single exposure are included. To repeat the comparison from the smaller file, use a separate folder. Keep the same manual readings and cutoffs.

```sh
python reproduction/run.py field --press C-web --work alternate --check
python reproduction/run.py rim --press C-web --work alternate --check
python reproduction/run.py layers --press C-web --work alternate --check
python reproduction/compare.py alternate/field/run.json alternate/layers/run.json alternate/rim/run.json
```

[Three tables out of 30 change](evidence/press-copies/summary.csv). All six overlap counts in the main July comparison stay the same. Some shifted placements change by one pixel. The P10 error in C changes by less than 0.004 pixel across all three prediction columns. The automatic T02 readings stay fixed at the tested cutoffs. Positions picked by hand were held fixed, so this test says nothing about whether readers would have picked the same landmarks.

The [separate colour test](COLOUR.md) is sensitive to the same change of encoding. The count selected in the main comparison drops from 1,173 to 1,171. P10 loses one pixel and area 20 loses one. Six of eight [tables differ](evidence/press-copies/colour.csv). The three highest ranks and the counts over 80 settings stay the same. As above, the comparison returns 1 because differences are present.

```sh
python reproduction/run.py colour --press C-web --work alternate --check
python reproduction/compare.py alternate/colour/run.json
```

## Repeat from original camera files

If you have original downloads from the [three public albums](FLICKR.md), use their JPEG files or ZIPs in any order. You can rename them. Some public pages limit access to original-size downloads. The checked crops let a reader repeat the numerical work even then, although verifying the original full frame still needs its bytes.

```sh
python reproduction/photos.py --list --ids J007,J008,J009,J010,J011,J012,J013,J014,J015,J016,J058,J060,J075
python reproduction/photos.py --verify-only --ids J007,J012,J015 path/to/photos
python reproduction/run.py triangles --originals path/to/photos --check
python reproduction/run.py spacing --originals path/to/photos --fetch --check
python reproduction/run.py rim --originals path/to/photos --fetch --check
python reproduction/run.py layers --originals path/to/photos --fetch --traces --check
python reproduction/run.py rear --originals path/to/photos --check
python reproduction/run.py later --originals path/to/photos --check
```

The triangle and row tests need the three indicated originals. The row test also uses C. The rim adds J008 and J014. The depth study adds J009 and J014 to the original three. The rear view study adds J010, J014, J058 and J075 to those same three. Its separate geometry check in `reproduction/rear/verify.py` needs only Python 3.11 and the recorded tables. The runner checks camera metadata, the original JPEG hash and the RGB bytes of each crop. The manually chosen points remain inputs. To check every album member and regenerate its reduced JPEG in memory use `python reproduction/photos.py --verify-only --reduced path/to/photos`. For earlier scripts, [build the matching directory layout](FLICKR.md) and use `MH17_RESEARCH` if it lives outside the project.

For `later` the [crop register](reproduction/later/design.json) lists the ten required July exposures, including a blurred frame kept for context. The optional [discovery search](reproduction/later/README.md) uses all 311 registered frames. It is separate from the batch because it asks how we found the photograph. To repeat it run `python reproduction/later/search.py --originals path/to/albums --out search-again --check`. A missed match in this screen cannot exclude another view.

For the five nose-ring studies the optional field refresh needs N087, N088 and X16. Obtain the full X16 file first. The second command uses the exact project copies of the other press photographs. The image record of each exposure is in the [source catalogue](index.html#/reproduce/N087).

```sh
python reproduction/sources.py X16 --fetch
python reproduction/run.py ring --originals path/to/november --check
```

## Try to overturn the result

Keep the supplied files intact. Copy the files for the study of interest into a new folder. For the July pattern use [anchors.csv](reproduction/field/anchors.csv) and [design.json](reproduction/field/design.json). For the colour comparison also copy [colour.json](reproduction/field/colour.json). For P10 use [marks.csv](reproduction/rim/marks.csv) and [design.json](reproduction/rim/design.json). Include [windows.csv](reproduction/rim/windows.csv) for the row test. The [reading exercise](CENTRES.md) prepares all three files from a complete CSV. For T02 use [points.csv](reproduction/layers/points.csv) and [design.json](reproduction/layers/design.json).

For J016 use [readings.csv](reproduction/later/readings.csv) and [design.json](reproduction/later/design.json). Move the three J016 mark readings without moving any screws or landmarks. The camera predictions should stay put and the errors against those readings should change. See [the details](reproduction/later/README.md).

For example, place your P10 readings in `my-marks/`. Pick the centres before looking at the prediction, keep the same names, and preserve a copy of the modified table.

```sh
python reproduction/run.py triangles --readings my-marks --work my-test
python reproduction/run.py spacing --readings my-marks --work my-test --check
```

Record the files, their hashes, how the sample was selected, camera and plane assumptions, every change in thresholds, trials that failed and what observation would reverse the conclusion. [The discrepancy log](INCONSISTENCIES.md) includes disagreements which remain open. In particular, test whether an unrelated control passes the same rule as the proposed evidence.

## Check the project itself

Use [the project instructions](README.md) to regenerate the interactive page and [the extension guide](EXTENDING.md) to add a study. The full project contains the other viewers, source code and research notes. The small research kit is for the calculations described above. Source credits remain with the individual photographs and documents. Public access does not imply permission to republish the material.
