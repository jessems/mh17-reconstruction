# Credits and reuse

The [MIT licence](LICENSE) covers the project's original software and its technical documentation. Original research notes and measurement tables are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) to the extent the contributors hold rights in them. Credit “MH17 Reconstruction contributors”, link to the [repository](https://github.com/jessems/mh17-reconstruction), identify the version and describe any changes.

**Third-party material keeps its own terms.** This includes photographs embedded in the HTML, crops, textures, report extracts, fonts and the underlying photographs in annotated figures. A file being public, indexed or present in an archive does not establish permission to reuse it. Check the source record before redistributing. Please [flag a missing credit or a rights concern](https://github.com/jessems/mh17-reconstruction/issues) using a file path and source link.

## Photographs and reports

- **Jeroen Akkermans** published the [20 July](https://www.flickr.com/photos/jeroenakkermans/albums/72157645790319631/), [23 July](https://www.flickr.com/photos/jeroenakkermans/albums/72157645471359080/) and [November](https://www.flickr.com/photos/jeroenakkermans/sets/72157651033980990) albums on Flickr. The [photo inventory](reproduction/photos.csv) gives each original's public link, ID and SHA-256 digest. Our working images include crops, rotations, resizing, re-encoding, overlays and perspective corrections. See [the five close-ups and their credits](LAYER-CHECK.md). Photographs identified as [CC BY-NC-SA 2.0](https://creativecommons.org/licenses/by-nc-sa/2.0/) and their adapted images retain those terms.
- **Bülent Kılıç / AFP via TIME** photographed the field scene used as [C and C-web](https://time.com/3032691/investigators-examine-shrapnel-like-holes-in-mh17-debris/). These files are two encodings of the same exposure. The software licence grants no rights to this photograph or other press material.
- **Dutch Safety Board** images include the photograph labelled B on [PDF page 79](https://www.mot.gov.my/en/Documents/MH17.pdf#page=79). See the [source register](reproduction/sources.json) for report pages, image credits, press sources, file versions and checksums. The [photograph table](evidence/census/sources.csv) and [study notes](GUIDE.md) identify further sources.
- **Masakatsu Ukon** and **Aero Icarus** photographed the intact aircraft in N13, Z03, Z98 and Z97. The resized, cropped and re-encoded photographs retain [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/). X12 by **Wiki.cullin** is CC0. [Individual credits and original files](WHOLE.md)
- The laboratory comparisons use figures and observations from [NASA/TM-2015-218484](https://ntrs.nasa.gov/citations/20160000816) and J. G. Avery's AGARDograph 238. The [technical source records](reproduction/sources.json) identify the documents. The project describes how it read and compared the panels in [AXIS-CHECK.md](AXIS-CHECK.md) and [WIDTH-CHECK.md](WIDTH-CHECK.md).

## Terrain

Terrain produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. The licensor and entities responsible for the programme and data assume no liability. [Copernicus licence and reuse conditions](https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf)

See [the terrain study](SITES.md) for the underlying tile, transformations and imagery sources.

## Fonts and libraries

- Lato by Łukasz Dziedzic is distributed under the [SIL Open Font License 1.1](project/fonts/OFL-Lato.txt).
- Latin Modern Sans Demi Condensed by Bogusław Jackowski and Janusz M. Nowacki, copyright 2003–2021 on behalf of TeX Users Groups, is distributed under the [GUST Font License](project/fonts/GUST-FONT-LICENSE.txt). The website uses WOFF2 files.
- Installed Python and Node dependencies retain their respective licences. See the [Python requirements](reproduction/requirements-geometry.txt) and [Node lockfile](package-lock.json).
