# MH17 | Flickr working copies

[Follow-up with the working photographs](PATHS.md) · [Inspect the new comparisons](photo-archive.html#paths)

**The 311 photographs have a public index and individually testable checksums.** The supplied ZIPs are one way to obtain the input files. A different ZIP order, file name or download folder does not change the identity of an original JPEG.

[Photo inventory and public pages](reproduction/photos.csv) · [Original archive checksums](reproduction/archives.csv) · [Image comparisons](OUTSIDE.md)

Jeroen Akkermans published these photographs on Flickr. The project used copies supplied as three ZIPs. All members passed the original integrity check. The Flickr IDs and original SHA-256 hashes are unique. The public page for each image is recorded, but a page may be available while an original download requires permission, is rate limited or has changed. A thumbnail or a re-encoded copy cannot replace a registered original in an exact reproduction.

| Album by Jeroen Akkermans | Photos | Project IDs |
|---|---:|---|
| [20 July 2014](https://www.flickr.com/photos/jeroenakkermans/albums/72157645790319631/) | 125 | A001–A125 |
| [23 July 2014](https://www.flickr.com/photos/jeroenakkermans/albums/72157645471359080/) | 87 | J001–J087 |
| [November 2014 cockpit](https://www.flickr.com/photos/jeroenakkermans/sets/72157651033980990) | 99 | N001–N099 |

## Identify the originals

Use Python 3.11. The first command lists the pages and hashes without reading any photos. The second checks JPEG files or ZIP members in a local folder. It can also read single files or multiple paths. Leave out the IDs to check all 311.

```
python reproduction/photos.py --list --ids J007,J012,J015
python reproduction/photos.py --ids J007,J012,J015 --verify-only /path/to/photos
```

To prepare inputs for the older studies, choose a new output directory. This example expects all three albums. Use Pillow from [the field requirements](reproduction/field/requirements.txt). The optional final comparison also needs OpenCV and NumPy.

```
export MH17_RESEARCH="$PWD/research"
python reproduction/photos.py --reduced --out "$MH17_RESEARCH/flickr" /path/to/photos
python scripts/check-flickr.py "$MH17_RESEARCH/flickr/reduced/1024"
```

The [preparation script](reproduction/photos.py) reads one photograph at a time. It writes working ZIPs under `reserve` with the registered member names, a new `archives.csv` with the actual ZIP hashes, a `photos.csv` for the verified subset and, with `--reduced`, the downsized files. A working ZIP has different container bytes from the uploaded ZIP. Check individual photo hashes across repackaging. Original files and ZIPs stay untouched. Some later scripts require additional material such as a saved camera solution or an image taken outside these three albums.

## Working images

The [conversion script](reproduction/photos.py) reads the original JPEGs from the ZIPs. It applies the EXIF orientation, scales proportionally to a 1,024-pixel long edge with Lanczos filtering and saves quality 95 JPEGs with 4:4:4 colour sampling. I reopened each derivative and verified its dimensions and digest. The original working ZIP included both inventories. Its historical SHA-256 digest was `e0693ae42d4d6572341ad780269775b80e6e46c86caee4d58ad82968940ae20f`.

Start with the files under `reduced/1024`. When a feature would benefit from higher resolution, read its corresponding original from the reserve ZIP, verify its digest and preserve the relevant crop. The [first original-file comparison](NATIVE.md) covers 110, 111, 112 and 114. The inventory records the source member, size, orientation, camera time, image ID, working path and hashes. Camera times are recorded as written. No time zone is assumed. Thirty-two pictures carry a rotation, so simply multiplying pixel coordinates by a scale factor can misplace a feature. Reduction and JPEG compression can also change the apparent edges of small openings.

## Cross-checking the earlier reposts

**H.** A search over the working photos at four quarter-turn orientations identified [Flickr 16865084411](https://www.flickr.com/photos/jeroenakkermans/16865084411). The mean absolute grey-level difference at 256 × 144 was 0.414 on a 0–255 scale. The next closest candidate scored 45.793. At 1024 × 576, the [oriented working copy](https://www.flickr.com/photos/jeroenakkermans/16865084411/) correlates with the repost at 0.9981. The source files have different hashes. Both the camera date and Flickr record give 10 November 2014. The title ends in 113904 while the recorded camera time is 11:39:03. I have retained both values.

**J and K.** I fitted each previous crop to its own working photograph using uniform scale, rotation and translation. I then compared grey levels with a small Gaussian blur to reduce sampling differences. For [Donetsk 110](https://www.flickr.com/photos/jeroenakkermans/14542021030/), 355 of 365 candidate feature matches survived and the correlation was 0.9987. For [Donetsk 115](https://www.flickr.com/photos/jeroenakkermans/14542045368/), 700 of 722 survived and the correlation was 0.9993. The crop origins are now documented. Which points correspond across the two oblique views remains open. These tests produce no physical direction or source position.

Run [the comparison script](scripts/check-flickr.py) with Python, NumPy and OpenCV, optionally passing a path to the unpacked `reduced/1024` directory. It uses only the working images and the previously acquired reposts.
