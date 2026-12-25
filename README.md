# MH17 reconstruction

**An open-source, reproducible, independently verifiable investigation of MH17 cockpit damage.**

[Open the interactive investigation](https://jessems.github.io/mh17-reconstruction/) · [Read the five-page overview](https://jessems.github.io/mh17-reconstruction/overview.pdf) · [Get the research kit](https://github.com/jessems/mh17-reconstruction/releases/latest) · [Check the measurements](REPRODUCE.md)

[![Mapped cockpit features and blue lines to a fitted point on the reconstructed MH17 cockpit](project/preview.png)](https://jessems.github.io/mh17-reconstruction/)

**The blue lines meet by construction.** The model assumes a shared point for 31 of the 62 mapped features. [Compare five fits](https://jessems.github.io/mh17-reconstruction/#/story/origin) to see how the choice and weighting of openings move that point. The fit alone cannot establish a common origin.

On 17 July 2014, all 298 people aboard Malaysia Airlines flight MH17 were killed over eastern Ukraine. What can the publicly available photographs tell us about the damage to the aircraft?

We compare the same pieces of metal from different angles, measure features in the photographs and test possible 3D placements. Three marks beside the cockpit window were already visible in the field. Some edges appear displaced. The photographs alone cannot establish what initiated the loss, when the marks formed or who was responsible.

## Check a finding for yourself

| If you want to… | Start here |
|---|---|
| Make a fresh observation | [Measure 48 unlabelled crops](https://jessems.github.io/mh17-reconstruction/read-centres.html) before looking at our marks. Save your CSV, then [compare it locally](https://jessems.github.io/mh17-reconstruction/#/story/centres). |
| Trace a number back to a photograph | [Choose a test or source](https://jessems.github.io/mh17-reconstruction/#/reproduce), locate the original image and compare its SHA-256 with the registered file. |
| Recompute a result | [Run a first comparison](#repeat-a-test) or follow the [full reproduction guide](REPRODUCE.md). Compare your tables with the [published verification record](https://github.com/jessems/mh17-reconstruction/blob/main/releases/VERIFICATION.md). |
| Challenge an assumption | Inspect [open disagreements](https://jessems.github.io/mh17-reconstruction/#/questions), [corrections](FINDINGS.md) and [how to report a difference](CONTRIBUTING.md). |

**What independence means here.** We draw on public images, including photographs in official reports. Published accident trajectories, identifications and conclusions do not enter the current measurements. [Earlier work using those interpretations](ARCHIVE.md) remains available for scrutiny. The choice of photographs, landmarks and camera models can still bias the result. AI tools helped write code, match features and trace outlines. The [second readings](BLIND-MATCH.md) share the same photographs and could share the same errors. A matching rerun checks the calculation under its stated assumptions.

## Explore the reconstruction

The [opening view](https://jessems.github.io/mh17-reconstruction/) looks along the fitted lines, which compresses the apparent distance to the cockpit. Choose **Side view** to see the separation or **Aircraft** to locate the cockpit. Drag to rotate, turn off **Lines to fit** to inspect the photographed panels, or select a mark to see its record.

The [interactive site](https://jessems.github.io/mh17-reconstruction/) needs no installation. For offline use, extract either [release ZIP](https://github.com/jessems/mh17-reconstruction/releases/latest) and open `index.html` in a recent browser. Keep the folder together. The [illustrated overview](https://jessems.github.io/mh17-reconstruction/overview.html) works without JavaScript.

In [Do the directions meet at one point?](https://jessems.github.io/mh17-reconstruction/#/story/origin), select any of the five rows to change the fit. Drag the diagram to rotate, use + or − to zoom and choose **Reset view** to return to that row’s starting angle. The main viewer switches automatically to Canvas when WebGL is unavailable.

To make a fresh reading before seeing the overlays, open [read-centres.html](https://jessems.github.io/mh17-reconstruction/read-centres.html) on its own. Save the CSV, then [compare your readings locally](https://jessems.github.io/mh17-reconstruction/#/story/centres).

| Section | What it holds |
|---|---|
| **Story** | A guided path through the photographs, 3D models and current findings |
| **Openings** | 62 marks placed on the cockpit, with photographs, angles, shape scores and related studies |
| **Studies** | Full research notes with a summary, supporting tables and related viewers |
| **Discrepancies** | Logged disagreements and what would settle each one |
| **Reproduce** | Public sources, local file checks, inputs, commands and expected results |
| **Extend** | The next tests worth running and how to add them |

## What the photographs support

- **Before display.** Two photographs from July show the same three dark features beside the window. [Move their predicted outlines](https://jessems.github.io/mh17-reconstruction/#/story/field-check) or [repeat the calculation](FIELD-CHECK.md) from the public images.
- **A possible gap.** [Compare the same pixels in three photos](https://jessems.github.io/mh17-reconstruction/#/story/colour). Of 14 areas dark in two July views, the three familiar marks come closest to the colour of the background in B. [A change of threshold](COLOUR.md) can reverse the comparison at P10.
- **Another view of the same area.** In a [later July exposure](https://jessems.github.io/mh17-reconstruction/#/story/later) the hook stays dark while the two smaller marks show green. [Pair the slot with a different mark](https://jessems.github.io/mh17-reconstruction/#/story/shared) and the sightlines can still intersect. [The worked example](SHARED-POINT.md) shows why the geometry cannot identify a background point.
- **A possible fitting at P10.** [Extend two rows of round marks](https://jessems.github.io/mh17-reconstruction/#/story/spacing). Their predictions land inside the outline in three views. [Withhold a visible mark](SPACING.md) to check the error. The photographs leave open whether either row continued.
- **Possible displaced edge.** [Compare two photos of P10](https://jessems.github.io/mh17-reconstruction/#/story/rim-check) without a camera model, [try a flat sheet](https://jessems.github.io/mh17-reconstruction/#/story/perspective) and test the 3D prediction. [Changing where we put the centres](CENTRES.md) weakens the two-photo result. The earlier estimate of 4.5 mm [depends on scale and local surface estimates](DEFORMATION.md).
- **Different depths at T02.** [Rotate the local 3D fit](https://jessems.github.io/mh17-reconstruction/#/story/layer-check) and compare predictions against [another photographer’s image](LAYER-CHECK.md).
- **A blocked view.** [Look from behind the metal](https://jessems.github.io/mh17-reconstruction/#/story/rear). A post probably hides the middle of T02 in one photo. The [camera tests](REAR-CHECK.md) show why the other photo leaves this open.
- **A correction.** We withdraw a proposed limit on object size. We had divided one printed hole width by another. [Inspect the calibration](WIDTH-CHECK.md) and [change the threshold on the 153 readings](https://jessems.github.io/mh17-reconstruction/#/story/width-check).
- **Unresolved.** The photographs alone cannot establish the cause, timing in flight, direction of travel, common origin or order of the breaks.

[Read the reasoning and alternatives](FINDINGS.md). See the [study catalogue](https://jessems.github.io/mh17-reconstruction/#/studies) for the supporting notes, failed tests and unresolved questions.

## Repeat a test

Start with the relative position of an edge near P10. The [method](RIM-CHECK.md) uses three neighbouring marks to predict a fourth point in a second photograph. It needs no aircraft dimensions.

Use the extracted research kit or get the project with Git. In the latter case, run these commands first.

```sh
git clone https://github.com/jessems/mh17-reconstruction.git
cd mh17-reconstruction
```

From the project or kit folder, use Python 3.11 in a fresh environment. The following commands work on macOS and Linux. [Windows instructions](REPRODUCE.md)

```sh
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install -r reproduction/requirements-core.txt
python reproduction/check_all.py --only triangles --work rerun/first
```

Look for `matched` in `rerun/first/summary.csv`. Check the five table comparisons in `rerun/first/tables.csv` and the inputs in `rerun/first/inputs.csv`. For the full offline batch, keep the same environment and run the following.

```sh
python -m pip install -r reproduction/requirements-geometry.txt
python reproduction/check_all.py
```

The offline batch covers 12 calculations. With `--fetch`, the runner checks registered public downloads and adds three laboratory comparisons. These commands cover a subset of the studies. Some reuse inputs and reference tables. The [source register](reproduction/sources.json) and [311 original photograph records](reproduction/photos.csv) identify the source files. The original camera albums and large reports are separate downloads. The [guide](REPRODUCE.md) explains how to substitute original files and which tests still use supplied readings.

## Contribute

[Report a discrepancy or propose an independent test](CONTRIBUTING.md). See [EXTENDING.md](EXTENDING.md) for the study template, rebuild instructions and validation rules.

## Files

| Path | Purpose |
|---|---|
| `index.html` | The project page. Generated, so edit its sources instead |
| `project/` | The study registry, story, shared photo crops and fonts |
| `src/hub/` | The page's layout, 3D view and note renderer |
| `*.md` | One note per study |
| `*.html` | One viewer per study. `aircraft.html` and `photo-archive.html` are the two large earlier workspaces |
| `evidence/` | Photographs, readings and result tables |
| `reproduction/` | Python calculations, source records, selected crops, pinned dependencies and checks |
| `src/issues.json` | The discrepancy register |
| [GUIDE.md](GUIDE.md) | How to use each earlier viewer and reproduce the measurements |

## Downloads and reuse

The [research kit and full project](https://github.com/jessems/mh17-reconstruction/releases/latest) include an internal file manifest. The smaller kit contains the story, 3D model, notes, tables and replication inputs. The full project adds the standalone viewers, supporting files and build tools. Check the ZIP against `SHA256SUMS.txt`, then run `python reproduction/verify_bundle.py` from the extracted folder. [Packaging instructions](EXTENDING.md)

The original code is [MIT licensed](LICENSE). Original research notes and measurement tables are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) where the contributors hold the rights. Photographs, report extracts, fonts and other third-party material retain their own terms. See [credits and reuse](NOTICE.md).
