# How to check or challenge a finding

Start with one claim. A well documented disagreement is as useful as a successful rerun.

1. Identify the study, file, table row or opening. Include the Git commit or release you used.
2. Link to the public source and identify the exposure, report page or figure. Check its SHA-256 against the [source register](reproduction/sources.json) or [photo inventory](reproduction/photos.csv). Record any crop, rotation, resampling or change of coordinates.
3. Write down what you expect and what observation would change your mind. State which measurements you used for fitting and which you reserved for checking.
4. Follow the [reproduction guide](REPRODUCE.md) or use your own method. Keep your readings separate. Include the command, program versions, inputs, units, expected result and observed result. Explain how much the difference matters.
5. [Open an issue](https://github.com/jessems/mh17-reconstruction/issues/new) or submit a pull request with a small example. Share public links and coordinates when permission to distribute an image is unclear. Keep personal details and graphic imagery out of submissions.

## A check you can make without installing software

Open the [unlabelled reading exercise](https://jessems.github.io/mh17-reconstruction/read-centres.html) before looking at our marks. Save the CSV. Then [compare the readings locally](https://jessems.github.io/mh17-reconstruction/#/story/centres). Describe any prior exposure to the photographs, which features were ambiguous, and whether your readings change the conclusion. The exercise runs in your browser and does not upload your CSV.

## Changing the project

For a new study, follow the [study template](EXTENDING.md). Separate observations, assumptions and inferences. Mark results that depend on the same photographs or fitted camera positions. Disclose AI assistance and keep earlier results available when correcting a claim.

For the website, edit the sources in `project/` and `src/hub/`. Rebuild the generated pages and run the checks from the project root. Use Node.js 22 and Python 3.11.

```sh
npm ci
npm run build
npm run check:all
python3.11 -B -S -m unittest discover -s reproduction/tests
```

Set `CHROME` to a Chromium executable for browser checks. If the overview changed, regenerate the PDF with `npm run print`. For a calculation change, supply its rerun record and the differences from the previous reference tables. Do not commit local caches, original photo archives or credentials.
