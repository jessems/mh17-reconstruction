# MH17 | Photographs outside the accident reports

[Follow-up with the working photographs](PATHS.md) · [Inspect the new comparisons](photo-archive.html#paths)

[Compare the photographs](photo-archive.html#outside) · [Pixel matches](outside-matches.csv) · [Open questions](INCONSISTENCIES.md)

**The most useful find is a close-up of the same frame section as R1, R2 and R3.** A separate oblique photograph shows a gap at a torn edge. Neither supplies a verified second contact on a measured path. The new images provide checks on the location and appearance of the damage. They have no role in the archived source estimates.

## What is available

| ID | Copy inspected | What it adds |
|---|---|---|
| H | [Window frame, 4608 × 2592](evidence/outside/frame-15904.jpg) | The irregular tear, round rim and notch appear together. The close-up resolves the narrow strip of material by the notch. Select **Context** for the original orientation. |
| J | [Donetsk 110, 1561 × 1037 crop](evidence/outside/donetsk-110-copy.jpg) | A view of the bent sill, hanging strip, paint boundary and openings on the panel by the concrete post. |
| K | [Donetsk 115, 1158 × 1053 crop](evidence/outside/donetsk-115-copy.jpg) | An oblique view of torn metal, an exposed greenish surface, a small red detail and woven material. The later J008 comparison supports a regional match with J. Local alignment is imprecise. |
| S | [Sky News still, 768 × 432](evidence/outside/sky-3569611.jpg) | A wider view of the red-painted area around the large break, with vegetation visible through it. |

## ABC04

[Front-right view of the mounted cockpit, 1417 × 945](evidence/aircraft/ABC04.jpg) · [Working copy](evidence/aircraft/medium/ABC04.webp) · [Aircraft inventory](evidence/aircraft/images.csv)

[ABC News](https://www.abc.net.au/news/2015-10-14/mh17-the-images-that-illustrate-the-downed-planes-fate/6852698) credits the Dutch Safety Board for image 6852914. The [uncropped JPEG on ABC’s server](https://live-production.wcms.abc-cdn.net.au/fb045eeaa4215562f87b323cc0244118) contains 148 more rows below the article’s 1417 × 797 crop. The archived copy under `outside/source-abc/abc-original.jpg` and the project JPEG are byte-identical. The photographer’s camera file and capture date remain unverified.

[NOS, 13 October 2015](https://nos.nl/artikel/2062824-onderzoeksraad-presenteert-wrak-mh17) credits Edo Tams / BLNDR for the fourth image. Its [1408 × 792 version](https://images.cdn.nos.nl/1/D/S/W/B/S/nJAoJP2gpRssqEZChKFHfnG6pJi2EQJBwpfv2Fz/4x2x1408x792-1408x792.webp) matches the ABC frame. The full-size grayscale pixel correlation is 0.99684 against the equal-size rectangle starting at (4, 49) from the ABC image’s top left. Both publications count as one photograph. A [separate camera fit](OBLIQUE.md) now places ABC04 in the mounted cockpit model. No trajectory measurements use it.

## Follow-up with the supplied Flickr archives

The [verified collection](FLICKR.md) contains all 311 photos from the three named albums. I used the 1,024-pixel working copies to cross-check the source of H and the crops J and K. The earlier image measurements retain their original coordinates.

**H.** The [posted JPEG](https://www.metabunk.org/attachments/5ab18dfce74cc9af972b6ccc2af30188-jpg.15904/) appears in [a discussion post](https://www.metabunk.org/threads/almaz-anteys-live-buk-explosion-tests.6903/page-3#post-168165). It is an unmarked view. The uploader's interpretation, neighboring images of tests and marked illustrations are excluded. I subsequently matched it to [Jeroen Akkermans, Flickr 16865084411](https://www.flickr.com/photos/jeroenakkermans/16865084411) in the November cockpit ZIP. The date recorded in the image and on Flickr is 10 November 2014. The repost and the ZIP member have different file hashes. A comparison to [F](evidence/layers/nlr-020-70.jpg) and [G](evidence/layers/frame-g.png) establishes which part of the frame appears in H.

**J and K.** Jeroen Akkermans lists [donetsk 110](https://www.flickr.com/photos/jeroenakkermans/14542021030) and [donetsk 115](https://www.flickr.com/photos/jeroenakkermans/14542045368) in his [23 July 2014 album](https://www.flickr.com/photos/jeroenakkermans/albums/72157645471359080/). Both photo pages identify [CC BY-NC-SA 2.0](https://creativecommons.org/licenses/by-nc-sa/2.0/). The image server initially blocked direct retrieval. The [copy of J](https://www.metabunk.org/sk/14542021030_ed13e2a92c_o_2014-07-31_14-26-18_2014-07-31_14-26-21.jpg) and [copy of K](https://www.metabunk.org/sk/14542045368_3f48ab4449_o_2014-07-31_14-26-46_2014-07-31_14-26-48.jpg) were [reposted together](https://www.metabunk.org/threads/mh17-evidence-a-missile-was-used-shrapnel-etc.3997/#post-117388). Their filenames contain those Flickr photo IDs. The stored copies have different dimensions and aspect ratios from the listed 4608 × 2592 photographs. After receiving the Flickr archives, I matched both crops to the 1,024-pixel working copies from their respective files. The locations, scales and correlations are documented in the [source check](FLICKR.md). The viewer adds reversible rings and crops for comparison. The local JPEGs preserve the copies as downloaded.

**S.** [Sky News published the video](https://news.sky.com/story/flight-mh17-downed-by-high-energy-objects-10390422) on 9 September 2014. The [still](https://e3.365dm.com/16/07/768x432/cegrab-20140909-111909-139-1_3569611.jpg) supplies a view whose camera operator and recording date I could not establish. Its publication date is not a capture date.

The earlier [AFP photograph C](evidence/layers/field.jpg) by [Bülent Kılıç](https://time.com/3032691/investigators-examine-shrapnel-like-holes-in-mh17-debris/) is already in the study. I did not count it again. The [20 July site album](https://www.flickr.com/photos/jeroenakkermans/albums/72157645790319631/) and [November cockpit album](https://www.flickr.com/photos/jeroenakkermans/sets/72157651033980990) are now available for analysis. The image identity checks do not constitute a review of every visible feature.

## Checks on image identity

I used [image features](scripts/outside.py) to compare the new images with the [previous photographs](LAYERS.md). No published damage classifications, arrows, paths, angles or source positions enter these fits.

| Source | Reference | Matches retained / candidates |
|---|---|---|
| H | F and G | 32 / 57 and 16 / 51 |
| J | A and C | 67 / 90 and 25 / 99 |
| S | A and C | 67 / 101 and 63 / 100 |
| K | A, C and J | 4 / 14, 5 / 22 and 4 / 18 |

The script limits working width to 1570 pixels and converts locations back to the inspected copies' pixel coordinates. It extracts SIFT features, applies square-root normalisation and retains nearest matches with a distance ratio below 0.78. It keeps at most one candidate per four-pixel grid cell in the source. It fits a projective mapping with MAGSAC and retains inliers within four reference pixels. These are algorithm choices. Features can belong to texture, fasteners or the surrounding scene. Counts are neither counts of strikes nor independent statistical trials.

**Check on H.** I repeated each frame fit after excluding all feature centres within 260 original H pixels of each of the three marks below. The remaining fits retained 28 features for F and 13 for G. I then compared projected locations with the [previously recorded outlines](src/layer-readings.json). All six predictions fall inside their respective outlines. The positions were selected by inspection. This is a check on correspondence, with no blind selection or inference of depth.

| Mark | H input in pixels | F prediction | G prediction |
|---|---|---|---|
| R1, irregular tear | 1705, 2033 | 1596.1, 559.8 | 911.2, 198.3 |
| R2, round rim | 1543, 2232 | 1638.3, 548.9 | 934.0, 190.2 |
| R3, notch | 1139, 2010 | 1674.5, 615.0 | 958.9, 222.7 |

**Limit on K.** Four general point pairs can fully determine a projective mapping. Four matches between K and J give no redundant check. I left the visible red details as a possible correspondence and kept [P14 open](INCONSISTENCIES.md#photo-08--the-first-p14-selection-in-the-field-photograph-misses-by-about-30-pixels). A visible gap after recovery cannot supply the original layer spacing or establish that the same object crossed both surfaces.

To reproduce the image matching from the project root, run `python3 scripts/outside.py` with NumPy and OpenCV. I used OpenCV 5.1.0 from opencv-python-headless. Feature counts may vary with library versions. The script checks file hashes and writes the initial fit candidates and residuals to [outside-matches.csv](outside-matches.csv). The compact display uses lower-resolution previews. All checks start from the stored JPEGs and the original G crop.
