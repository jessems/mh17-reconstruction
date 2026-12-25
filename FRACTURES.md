# MH17 | Which cockpit break came first?

[Inspect the photos and rotate the panel](aircraft.html#fractures) · [Standalone comparison](fractures.html) · [Cockpit reconstruction](COCKPIT.md) · [Discrepancies PHOTO-62 to PHOTO-65](INCONSISTENCIES.md)

**I could locate a narrow diagonal between two damaged edges. I could not establish which edge broke first.** Two other promising junctions, one at a circular feature and one in the roof, also leave the order open. These photographs already show the damaged state. They do not show the damage starting.

A useful sequence marker would be a feature on a known surface that is visibly cut, displaced or covered by another break. For example, matching two torn halves of an earlier surface mark could show that the mark existed before separation. At a simple junction the same outline could also arise as a tear branches, an edge bends, or two surfaces overlap in projection. Even a secure local order would need separate evidence to date the breaks relative to ground contact.

This is an exploratory test of three selected locations. It uses the photographs in the collection, including unmarked regions of two photographs extracted from a report. No published damage classifications, proposed sequences, trajectory lines, source positions or weapon models enter the tests. The July camera solution and prior selection of the photographed pieces are shared with the [aircraft work](AIRCRAFT.md).

## 1. The narrow diagonal on the roadside panel

| [J007](evidence/aircraft/J007.jpg) | [J012](evidence/aircraft/J012.jpg) |
|---|---|
| ![Diagonal below the loose strip, closer view](evidence/fractures/J007.png) | ![The same edges with different background detail](evidence/fractures/J012.png) |

Look just below the loose dark strip, between the two large dark areas. The diagonal rises from lower left to upper right in J007. A small dark widening near its middle is separate in appearance from a recess just below it. The question is whether a bright interruption along this route can identify a surviving piece of sheet or a place where one break ends.

### Can we locate the same edges?

I marked the lower corner A, the widening H, a bend K and the upper corner B in the native July images. These names describe image features. A mark in darkness may locate an apparent edge rather than an identifiable piece of material. The camera fit estimates an unscaled point that minimizes the sum of squared image misses. The table gives the largest distance between a projection and a selected point, in original pixels.

| Feature | Four cameras together | Fit three, predict the fourth | Transfer J007 to J012 using nearby marks only |
|---|---:|---:|---:|
| A, lower corner | 1.25 | 1.82 | 1.90 |
| H, dark widening | 1.58 | 3.07 | 0.73 |
| K, bend | 1.54 | 2.85 | 2.31 |
| B, upper corner | 1.88 | 3.00 | 2.50 |

The four cameras are J007, J012, [J015](evidence/fractures/J015.png) and [J014](evidence/fractures/J014.png). I used the existing [camera matrices](evidence/aircraft/cameras.json) and radial correction. For the 1,024-pixel working system I added half a pixel to each native image index and divided by 4.5. Reported distances are back in the originals. All views were available when selecting the marks. Omissions check sensitivity and do not remove selection bias.

The last column uses no camera information. I fitted an affine map from four features outside the diagonal, the left edge, light fleck, small dot and rim notch. This approximates a small area as having a common image transform. Leaving out any one of the four predicts that omitted point within 0.8 pixels. Other picks are worse. A round spot above the opening misses by 8.17 pixels on transfer and 12.60 pixels in the four-camera fit. A proposed upper rim match misses J008 by 46.93 pixels. These readings are retained and excluded from the four alignment marks.

[Original picks](src/fractures.json) · [Four-view fits and failures](evidence/fractures/points.csv) · [Every omitted view](evidence/fractures/projection.csv) · [Local alignment](evidence/fractures/alignment.csv)

### Is the interruption at one fixed position?

I chose one dark pixel inside each large area. Starting at black, I increased the allowed brightness until a connected path between the two pixels became possible inside a narrow search band. A pixel that can complete the path when added **alone** to the previous level marks the limiting position. It can be a shadow edge, background, glare or material. It has no inherent physical identity. The test asks whether it stays in place as the camera moves.

The main setting follows the hand-selected bends within four pixels and permits diagonal steps. J007 first connects at brightness 103 of 255. The limiting pixel is (2671, 1828), near the upper end. J012 connects at 115. Either (3280, 1571) or (3281, 1571) works, near the lower end. I retained both fits and show the pair with the smaller maximum camera miss.

| Search on both images | Largest miss fitting one 3D point | Miss in J012 using nearby marks |
|---|---:|---:|
| Main setting | 11.57 px | 42.09 px |
| Straight, within two pixels, diagonal steps | 3.06 px | 15.10 px |
| Straight, within two pixels, horizontal and vertical steps only | 0.46 px | 1.06 px |

For the main pair the 3D fit misses J007 by 7.96 and J012 by 11.57 pixels. The local map puts the J007 feature at (3310.79, 1542.31) in J012. Dropping one alignment mark at a time leaves a 41.98–42.26 pixel discrepancy. The local map and the 3D test measure different errors. Both use the same photographs.

Across two routes, four radii and two stepping rules, 14 of 16 settings give a larger camera miss over ten pixels. These are correlated variations on two photographs. They are not 16 independent trials or a probability. The closest fit comes from forcing the search into a narrow straight strip. Both limiting pixels move to the middle. The images then connect only at brightness 123 and 125, close to the local surface medians of 135 and 129.5. That match could locate a surface detail. It does not establish a material bridge. The main result also cannot exclude one.

[All common-point fits](evidence/fractures/common.csv) · [All 128 path tests](evidence/fractures/paths.csv)

### Does a dark path reach both ends in other views?

I used 8-bit grayscale from the decoded originals. I sampled 51 positions over the middle half of the straight segment on each of two parallel lines, offset by one eighth of the segment length. The reference is the median of the combined samples, rounded to the nearest pixel for sampling. The illustrative cutoff is halfway from the brighter endpoint to that reference. It is a display choice. The minimum brightness that joins the ends is computed independently of this cutoff.

| Native detail | First connected level, main setting | Midpoint cutoff | Settings connected at midpoint, out of 16 |
|---|---:|---:|---:|
| [J007](evidence/fractures/J007.png) | 103 | 83 | 0 |
| [J012](evidence/fractures/J012.png) | 115 | 81.25 | 0 |
| [J015](evidence/fractures/J015.png) | 58 | 68.75 | 12 |
| [J014](evidence/fractures/J014.png) | 81 | 87.50 | 16 |
| [J008](evidence/fractures/J008.png) | 137 | 77.75 | 0 |
| [J010](evidence/fractures/J010.png) | 135 | 134.25 | 0 |
| [J013](evidence/fractures/J013.png) | 176 | 116 | 0 |
| [J060](evidence/fractures/J060.png) | 176 | 107 | 0 |

The apparent connection is sensitive to viewing angle, resolution and the test itself. In J010 changing the cutoff by one grey level changes the main result. Widening the search may admit a detour through unrelated darkness. The radii are pixel distances, so the physical area searched varies with each view. Manual routes outside the four-view fit are visual hypotheses. None of these tests measures an open channel through the sheet.

In the more oblique J008 an isolated dark sliver is visible. I took the connected region containing (3806, 569) and varied the grayscale limit from 50 to 90. At 60 the four-camera predictions for H and the possible recess miss the nearest dark pixel by 3.30 and 4.96 pixels. Using J007 and J012 alone reduces those misses to 0.58 and 1.02 pixels. The positions do not separate the two candidates reliably. The [sliver measurements](evidence/fractures/sliver.csv) include distances to the centre as well as to the nearest pixel.

## 2. The round feature above the upper slot

| [J009, closest view](evidence/fractures/J009.png) | [J015, wider angle](evidence/fractures/J015-cap.png) |
|---|---|
| ![Two traces near the right rim of a circular feature](evidence/fractures/J009.png) | ![Upper slot below the round feature](evidence/fractures/J015-cap.png) |

A narrowing break rises from the slot. A shorter light trace appears above a circular face. In J009 I fitted a circle by algebraic least squares to 13 hand-selected rim points. Its radius is 41.64 pixels and the root mean square radial residual is 2.13 pixels. The selected upper and lower ends are 4.06 and 1.18 pixels outside that outline. Their directions from the centre differ by 88.9°. Omitting one rim point at a time gives 88.2–89.9°. This varies the rim picks only. The selected ends are less certain.

The two traces approach the same side of the rim. I cannot follow a continuous line across the face. The apparent top contact is particularly uncertain. [J007](evidence/fractures/J007-cap.png) and J015 give context but insufficient detail to establish contact, a concealed continuation or timing. The circular outline is an image measurement. No fastener type, depth or removal sequence is assumed. [Circle fits](evidence/fractures/rim.csv)

## 3. The bend in the roof

| [D295](evidence/fractures/D295.png) | [D611](evidence/fractures/D611.png) | [L08 during lifting](evidence/fractures/L08.png) |
|---|---|---|
| ![Roof junction on detached piece](evidence/fractures/D295.png) | ![Second close view of junction](evidence/fractures/D611.png) | ![Junction area during lifting](evidence/fractures/L08.png) |

At first glance a short arm ends at a wider break. I traced three visible arms from the corner outward and fitted a straight direction to the first three, four and five samples of each by orthogonal least squares. For each pair I subtracted the angle between outward directions from 180°. A straight continuation would give zero. The closest pair is the wider split on the left and right. The departures are 37.9–44.6° in D295 and 47.5–53.9° in D611. [All directions compared](evidence/fractures/roof.csv)

The wide split turns at the junction. A thin line meeting a bend may be an earlier branch, a later break or a surface crease. The two close views show no securely matched edge displaced by the other arm. The [lifting photograph](evidence/cockpit-state/L08.jpg) shows a different silhouette around the lower margin. I used it for context only. Different poses, shadows and occlusion prevent a change in aperture from being assigned to handling. No 3D angles were inferred from these roof views.

## Follow-up on the rear face

The [edge depth study](EDGE-DEPTH.md) tests the two available rear photographs and locates two recessed corners of the larger opening. The depth of the diagonal bend itself remains ambiguous. [Explore the results](aircraft.html#depth)

## What evidence would help most?

The most useful next view would show **the reverse of the same diagonal**, with both corner profiles and at least three nearby non-collinear reference marks visible. A matching scratch or torn lip that resumes on the other side with a measurable offset could constrain relative movement. The order would still depend on what demonstrably crosses or truncates what. An unpaired dark spot or a new photo of the same shadow would add little.

## Reproduce the measurements

The [source register](evidence/fractures/sources.csv) gives credits, links, original and crop SHA-256 digests, and the crop rectangles. J numbers refer to Jeroen Akkermans’ 23 July 2014 photographs. The analysis uses nine distinct July originals for 11 crops, including a second region in each of J007 and J015, and three other photographs. The full JPEGs remain in the reserve ZIP. The stored PNGs preserve the decoded pixels. Crop bounds are left, top, right and bottom, excluding right and bottom. Coordinates are zero-based pixel centres. The circular feature picks are relative to the J009 crop. Other picks use source coordinates.

From the project root with Pillow, NumPy, SciPy, OpenCV and the existing Node dependencies installed, run the following.

```sh
python scripts/fractures.py
node scripts/build.mjs
node scripts/inline.mjs
node scripts/check-fractures.mjs
```

Add `--archive /path/to/July23.zip` to the first line to check original JPEG digests and compare all July crops pixel for pixel. The [analysis](scripts/fractures.py) uses the camera functions from [behind.py](scripts/behind.py). The [viewer](src/fractures.html) uses WebP previews and separate full-resolution grayscale samples for the threshold overlay. Its 3D view uses 5,727 existing panel points within 0.48 local units of K. The 3D points are for orientation and do not fill missing material. The selections, tolerances and choice of the main comparison were made after inspecting the images.
