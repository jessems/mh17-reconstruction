# Extending the project

The project page is built from plain files. Most additions need no changes to its code.

| To add | Edit | Then run |
|---|---|---|
| A study | A new note and one line in `project/studies.json` | `node scripts/hub.mjs` |
| A step in the story | `project/story.json` | `node scripts/hub.mjs` |
| A finding or a next test | `project/story.json` | `node scripts/hub.mjs` |
| A discrepancy | `src/issues.json` | `node scripts/hub.mjs` |
| A repeatable test | A study, a chapter, a command in `reproduction/run.py` and an entry in `project/replications.json` | Run the calculation in a fresh folder, check it, then run `node scripts/hub.mjs` |
| A new opening on the model | `evidence/joint/model.json`, through `scripts/joint.py` | `python3 scripts/joint-view.py`, `python3 scripts/hub-assets.py`, then `node scripts/hub.mjs` |

The build takes a few seconds and needs only Node.js. It checks every id, file and table reference first. If something is missing it says what and leaves the page as it was.

## Add a study

```sh
node scripts/new-study.mjs paint-boundary aircraft "Where do the paint lines meet the ring?"
```

This creates `PAINT-BOUNDARY.md` and registers it as unresolved. Then:

1. Replace the bold sentence at the top of the note. The page shows it as the study's answer.
2. Set `outcome` in `project/studies.json` once the checks are done.
3. If the study has an interactive page, save it in the project folder and add `"viewer": "paint-boundary.html"`.
4. Log anything that disagrees in `src/issues.json`, with a check that could settle it.

The page finds opening names such as P10 in the note and links the study from those openings.

| Outcome | Use it when |
|---|---|
| `holds` | The result repeats under its own checks |
| `partial` | It is useful, but only under stated conditions |
| `open` | The photographs allow more than one answer |
| `fails` | The idea was tested and did not hold |
| `reference` | It supplies measurements that other studies use |
| `archived` | It is kept for audit and not used in the findings |

## Add a step to the story

A chapter is one object in `project/story.json`. Its `stage` says what the 3D view shows.

Keep the camera, projected measurements, markers and interaction in `src/hub/stage.js`. Both `webgl-stage.js` and `canvas-stage.js` receive the same scene. If WebGL is unavailable or lost, Canvas draws the surfaces and lines with a software depth buffer. Its surface image is limited to 1.2 million pixels. The measurement data and label resolution stay unchanged. The fallback uses nearest photo samples and simpler shading, so compare positions and source photographs when checking a detail. For a new view, exercise both renderers with the checks in `scripts/stage-test.mjs`.

```json
{
 "id": "paint-boundary",
 "title": "Where do the paint lines meet the ring?",
 "text": ["One or two short paragraphs. Links use [Markdown](GREY-SKIN.md)."],
 "studies": ["paint-boundary"],
 "stage": {"view": "cockpit", "yaw": -40, "pitch": 40, "shell": 0.2, "parts": true, "focus": "Nose-ring strip"}
}
```

| Stage setting | Values |
|---|---|
| `view` | `aircraft`, `cockpit`, `panel`, `site` (needs `select`), `fit`, `gouges`, `red`, `bend` |
| `yaw`, `pitch`, `zoom` | Camera angles in degrees. Yaw 0 looks from the front and 90 from the aircraft's left. Zoom applies to `site` |
| `shell` | 0 to 1. Low values make the intact aircraft an outline |
| `parts`, `focus` | Show the recovered pieces, and optionally grey out all but one |
| `marks` | `none`, `panel`, `measured`, `shape`, `all` |
| `axes`, `fan`, `rays`, `fits` | Long axes, possible paths for the selected opening, lines to the fit, the fitted point |
| `gouges` | In the `gouges` view, compare the seven roof readings with `first`, `refit` or `parallel`. Run `scripts/grey-skin.py` to rebuild the detail mesh and comparisons |
| `bend`, `sheet`, `prediction` | In the `bend` view, select `field`, `fitted` or `tilt` and `first`, `refit` or `parallel`. The tilt control uses only a close-up. The other poses can show the connected sheet with `sheet` set to true. Rebuild with `python scripts/red-strip.py` followed by `python scripts/nose-curve.py` |
| `red`, `redPhoto`, `redPose`, `redCut` | In the `red` view, set a model (`first`, `refit` or `parallel`), photograph (`N087` or `N088`) and orientation (`field` or `ring`). Set the colour cutoff to 25, 30, 35, 40 or 45 percent. The choices table reads `evidence/red-strip/trials.csv`. Rebuild with `python scripts/red-strip.py` |
| `clearance`, `gouge` | Set `first` or `refit` and a mark A, B, C, H, I, J or K. Run `scripts/roof-curvature.py` to update the surface and path measurements |
| `near` | The unconfirmed point fitted to the small marks, with lines to the two pieces that were tested against it |
| `caption` | One line of text shown over the 3D view |
| `trial`, `pose`, `model` | Which fit, which panel placement, `point` or `parallel` |

A chapter can also have a `figure`. Point it at a results table and the build reads the numbers, so the chart always matches the evidence.

| Figure type | Shows |
|---|---|
| `dots` | One or two series per row, read from a CSV |
| `choices` | A table whose rows change the 3D view |
| `clearance` | Signed height along the selected line and the matching 3D path |
| `photos` | The crops and outlines of one opening |

## Keep the results trustworthy

- Say which positions or photographs were withheld and which were already familiar. If a test fits everything, label it as a consistency check. Report the errors on unused observations whenever available.
- Run a control that should fail, such as an unmarked line. If the control passes, the test cannot support the finding.
- Keep retired ideas. Mark them `fails` or `archived` and leave the note in place.
- Do not use published conclusions about the cause as inputs.

## Add a reproducible measurement

In the full project keep raw source identities separate from measured positions and calculated results. List named public files in `reproduction/sources.json`, with a public page, credit, exact byte count and SHA-256. Flag repeated exposures. State what the test inherits, which choices followed inspection and what would disprove the result. [The replication guide](REPRODUCE.md) gives examples.

Extend `reproduction/record.py` to name the dependencies and `reproduction/compare.py` to locate published tables. For the complete set, register the command in `reproduction/check_all.py`. Specify which downloads and source photographs it can use, check the reference table list and update `reproduction/tests/test_check_all.py` with the totals for both batches. Explain any shared tables in [the replication guide](REPRODUCE.md). Use `scripts/release.py` to include the necessary inputs in the smaller kit. Keep the raw material outside any output folder. Run a separate check, and include at least one example of a change that should fail it.

## Rebuild the viewers

Use Node 22 and Python 3.11. `npm run build` and `npm run check` cover the main page. In the full project the following commands also build and check earlier viewers. Allow about 1 GB of memory and install ImageMagick with WebP support. The older scripts call `convert` and `identify` by those names. We checked ImageMagick 6.9.12-98. The command `npm ci` installs the pinned versions of esbuild, `@napi-rs/canvas` and Playwright Core. It does not install Chromium. The separate [viewer guide](GUIDE.md) lists earlier measurement scripts. A viewer build embeds saved results. It does not redo the photographic measurements.

```sh
npm ci
npm run build:all
npm run check:all
python -m unittest discover -s reproduction/tests
```

For the interactive checks and PDF export set the environment variable `CHROME` to a local Chromium executable. For instance, on a Linux system with Chromium at `/usr/bin/chromium`, run `export CHROME=/usr/bin/chromium` before the checks. Without it the command reports that it skipped the browser part. The JavaScript suites run one at a time.

## Refresh the opening view

The opening camera in `project/story.json` looks along the lines fitted to all 31 openings with measured angles. The camera changes their apparent length. The coordinates, measured angles and fitted point are shared with [the comparison chapter](index.html#/story/origin). **Side view** shows the separation from another angle.

If the cockpit, opening camera or markers change, set `CHROME` as above and run `npm run cover`. The [capture script](scripts/opening-preview.mjs) waits for the photographed surfaces, hides the controls and captures the real 3D view in `project/preview.png`. This still appears in the README and while the interactive page loads. The normal build embeds the saved image and needs no browser. The calculations never use the preview.

## Update the five-page overview

Edit `src/hub/overview.mjs` and its styles. Rebuild with `npm run build` or `npm run build:all`. This writes both the opening summary in the main viewer and `overview.html`. With `CHROME` set, use `npm run print` to replace `overview.pdf` from that HTML. The print check enforces five A4 pages, checks the margins and rejects local machine links and requests to the network. Read the printed pages after changing words, photographs or captions. PDF metadata can change on a fresh print.

## Prepare and check local copies

After rebuilding the page and printing the overview, run `python scripts/release.py`. Use `--only kit` for just the compact edition. Both ZIPs go into `releases/` with a separate file of checksums. Neither version includes your installed packages, input cache, original photo albums, working directories or Git history. Always check the terms of the third-party photographs and documents before sharing.

- `MH17-project.zip` contains the full workspace material needed to read and extend the project.
- `MH17-research-kit.zip` contains the interactive story, notes, tables, selected source material and files used by the replication guide. Links to omitted standalone viewers and other omitted files are removed. The source notes remain embedded.

Extract into an empty directory and run `python reproduction/verify_bundle.py` inside the extracted folder. From the full project, with `CHROME` set, run `node scripts/test-kit.mjs path/to/MH17-research-kit` to test every page in the extracted kit offline. Rerun the calculations in the kit to catch undeclared local files.
