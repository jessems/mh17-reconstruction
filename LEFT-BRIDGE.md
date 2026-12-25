# Can one more photograph tie the left windows to the front of the displayed cockpit?

**No additional shared camera view passed this screen.** The strongest apparent link comes from a contact sheet. The timber jig supplies useful side views, but the relative positions of pieces on that jig cannot be carried into the hangar display without separate measurements.

## Audit

The [inventory](evidence/left-bridge/inventory.csv) records 619 files or image objects by SHA-256, including 523 distinct per-document image references in the four archived PDFs. Counts include illustrations, sliced images, derivatives and duplicates. I inspected contact sheets and screened the 618 directly decodable inputs against H03, H12 and H16. The remaining file, out1_9.jpg, was gzip-wrapped. Decompression recovered a roadside image of the side panel, included in the second pass. PDF identifiers refer to the embedded object number and one-based file page. No written conclusions or drawn lines enter the reconstruction.

* [First pass](evidence/left-bridge/matches.csv). At eight or more projective inliers against H03 and at least one front photograph, only mq qualifies. Its separate tiles reproduce the reference photographs. Fitting each tile independently gives the illusion of a bridge.
* i1_5 agrees with H16 over 96.62% of the reference frame after a similarity transform. The grayscale correlation is 0.99579. Count this as a duplicate for geometry. By comparison, H12 against H16 gives 0.77457.
* [Second pass](evidence/left-bridge/detail.csv). I checked the [annotated timber-jig view u20](https://www.metabunk.org/attachments/original-jpg.13617/) and embedded views nlr64, nlr75, nlr96 and tno9 at their archived resolutions. The support and the arrangement of the cockpit pieces are visibly different from the display. u20 includes arrows and a watermark. Its matches can include background features and support timber. No annotation was treated as a measured line.

The higher-resolution pass found 49 projective inliers from nlr64 to H03 and 31 from nlr96 to H03. Both return only four against each front image. The roadside image out1_9 shares 50 inliers with J012 and 15 with nlr96, yet only four with H03. That discrepancy illustrates a real limitation of the automatic search. The 69 inliers from u20 to tno9 identify another pair worth inspecting separately for overlap on the metal.

## Reproduction and limits

Run [scripts/left-bridge.py](scripts/left-bridge.py) with NumPy, OpenCV and PyMuPDF. Set MH17_RESEARCH to the archive root if moved. The script writes inspection sheets and extracted files under the archive's left-bridge directory. The optional --detail mode reuses those extracts. The broad pass uses at most 800 pixels on the long edge and targets 1,200 RootSIFT features. The second pass targets 10,500 features at file size, with the 1,800-pixel H16 working copy. Both use a 0.76 nearest-neighbour ratio, remove repeated rounded coordinates, and try a projective mapping at three pixels and a similarity at two pixels when at least six pairs survive. Correlation is measured only for similarities with at least eight accepted pairs.

Eight matches is a review threshold, not proof of a common viewpoint. Four pairs can define a homography by themselves. A single projective fit can miss curved, occluded or torn surfaces, especially where a PDF image is split across strips. The screen cannot rule out a sparse manual match. No new camera, hole pair, trajectory or origin was added.
