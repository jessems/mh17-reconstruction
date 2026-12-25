# MH17 | Research kit

An open-source, reproducible, independently verifiable investigation of MH17 cockpit damage. [Source on GitHub](https://github.com/jessems/mh17-reconstruction) · [Release checks](https://github.com/jessems/mh17-reconstruction/blob/main/releases/VERIFICATION.md) · [How to challenge a result](CONTRIBUTING.md)

[Five-page overview](overview.pdf) · [Browser version](overview.html) · [Main findings and corrections](FINDINGS.md)

The [opening view](index.html#/story/question) shows 62 mapped cockpit features. The blue lines connect 31 marks with measured angles to a point the model assumes they share. Choose **Side view** to see the depth, hide **Lines to fit** to inspect the panels or select any mark to open its record.

Open [index.html](index.html) in a recent browser. No server or accounts are needed. Read [the findings](FINDINGS.md), then choose **Reproduce** to look up an image and see how a measurement was made. Start with [P10 in two photographs](index.html#/story/rim-check). The question is whether the nearby metal predicts the position of an edge when the observer moves.

For a fresh measurement, give a reader [read-centres.html](read-centres.html) on its own. Save the CSV before using [the comparison viewer](index.html#/story/centres). [CENTRES.md](CENTRES.md) explains how to use those coordinates in new fits. Try [the two rows near P10](SPACING.md) to check whether the centre choices matter.

[Could the camera see the back?](index.html#/story/rear) lets you test the line of sight at 17 sites. Run `python reproduction/rear/verify.py evidence/rear-check` with just Python to check the recorded geometry. [The full method](REAR-CHECK.md) also describes how to refit from the photographs.

[Compare the later July photograph](index.html#/story/later) and [try a different pairing at P11](index.html#/story/shared). Even mismatched openings can give intersecting lines of sight. [Work through one pair of pixels](SHARED-POINT.md) or check all the sightlines with `python -S reproduction/later/check_visibility.py evidence/later-check --full`.

[Compare the five fits](index.html#/story/origin) by selecting rows and dragging to rotate. The main viewer can also draw the model with Canvas if WebGL is unavailable. **Reset view** keeps the selected fit.

## What you can check

This copy includes the interactive story, 3D cockpit, research notes and inputs for the tests in [REPRODUCE.md](REPRODUCE.md). The full project also includes the standalone viewers, additional intermediate files, model exports and build scripts. An unavailable file is shown as plain text in this edition. References to older commands and to adding studies assume the full project.

Unpack the ZIP first. From this directory, check the files with Python 3.11. The first command uses the standard library alone. The next two commands install the minimal dependencies and run the first calculation. Use a fresh Python environment.

```sh
python reproduction/verify_bundle.py
python -m pip install -r reproduction/requirements-core.txt
python reproduction/run.py triangles --check
python reproduction/record.py --project rerun/triangles/run.json
```

Compare `rerun/triangles/two-images.csv` with [the archived measurements](evidence/rim-check/two-images.csv). [The worked calculation](RIM-CHECK.md) explains a single point. The supplied marks can be changed independently. The cameras, outlines and reference tables used by other tests are listed in [the replication guide](REPRODUCE.md).

For the 12 offline calculations install the full set of geometry packages and run the batch from this folder.

```sh
python -m pip install -r reproduction/requirements-geometry.txt
python reproduction/check_all.py
```

Read `rerun/audit/summary.csv` first. The [reproduction guide](REPRODUCE.md) covers original camera files, additional public downloads and how to interpret a difference. The commands run sequentially. Some reuse the same reference tables and photographs.

The kit includes working images and selected native crops. It omits the original camera archives and the large public reports. Some tests require those reports, which the Python tools can fetch and verify when requested. Read the source descriptions for the limits of what can be inferred. A matching checksum identifies a file. It cannot validate a claim about the scene.

The [verification record](https://github.com/jessems/mh17-reconstruction/blob/main/releases/VERIFICATION.md) lists all three batches. Once you have run them, [rebuild the table and source checks](scripts/release-checks.py) to compare your results with the release.

## Credits

See the [code licence](LICENSE) and [credits and reuse terms](NOTICE.md). The licence for the software does not cover photographs and other third-party material.

The field crops by [Jeroen Akkermans](https://www.flickr.com/photos/jeroenakkermans/) are selections from his photographs. See the [album list](reproduction/photos.csv) and [CC BY-NC-SA 2.0](https://creativecommons.org/licenses/by-nc-sa/2.0/) for the photographs used in the two-edge studies. We cropped and annotated views for comparison. The independent press photograph is by [Bülent Kılıç / AFP via TIME](https://time.com/3032691/investigators-examine-shrapnel-like-holes-in-mh17-debris/). Other material includes images reproduced in the Dutch Safety Board report and published experimental records. See the [source register](reproduction/sources.json), [photo register](evidence/census/sources.csv) and individual study credits. Rights remain with the original contributors. Check the terms for each item before redistribution.
