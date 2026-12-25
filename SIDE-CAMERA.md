# MH17 | Does the side photograph agree with the corrected panel?

**Yes, when all three photographs are solved together. The panel moves by about 2 cm at most and keeps its size of 0.54 metres per July unit. The earlier 46-pixel mismatch came mostly from the way we tested it.** The side photograph cannot place the panel without the front pair.

> **Later check.** The [red-strip comparison](RED-STRIP.md) places the old “red to blue at rim” readings at different points along the paint boundary. This study retains its original controls. The effect on its estimates remains open.

[Placements compared](evidence/side-camera/placements.csv) · [Free-panel trials](evidence/side-camera/free-panel.csv) · [Side photograph alone](evidence/side-camera/side-only.csv) · [Matches used](evidence/left-controls/controls.csv)

## Why the earlier test was unfair

It located parts of the cockpit from the two front photographs, then predicted them in the side photograph H03. The front photographs were taken from directions only about 3° apart, so they fix distance poorly. One pixel of error in H12 becomes about 17 pixels in H03. A 46-pixel miss is therefore under 3 pixels of front error.

Here each part is allowed one position that must suit all three photographs at once.

## Matches that were dropped

Five of the 21 earlier matches do not show the same point. We dropped them for what the photographs show, after a first solution had pointed to four of them.

| Match | Reason |
|---|---|
| Three yellow fasteners | The front photograph shows the inner face and the side photograph the outer face |
| Aft upstand tip | It lies at the edge of the side photograph, where the part may be cut off |
| Blue spur, bottom of bend | One mark is in the blue area, the other at the line between blue and grey |

## The result

With 16 parts and the panel's 13 marks:

| Panel placement | Panel marks, typical miss | Other parts, typical miss | Fit cost, lower is better |
|---|---:|---:|---:|
| **Corrected** | **0.7 px** | **2.2 px** | **133** |
| Earlier frontal trial | 2.4 px | 2.9 px | 211 |
| Earlier larger trial | 2.9 px | 4.0 px | 351 |
| Earlier side trial | 6.5 px | 11.6 px | 920 |

When the panel may also move, turn and change size, it shifts by at most 2.4 cm. Leaving out any one part gives 0.541 to 0.543 for the size and shifts of up to 3.1 cm. Keeping all 21 matches gives the same size and a shift of 3.2 cm.

## What this does not show

- **The side photograph alone is not enough.** Without the panel's marks in the front pair, the panel slides by 39 cm and the size comes out at 0.56. It confirms the placement but does not fix it independently.
- The upper joint behind the window still misses by 12 pixels in the side photograph. That match may also be wrong.
- The front cameras are held fixed. An error in them would affect all three photographs.
- The 16 matches were made earlier by eye, by one reader.

## Reproduction

```sh
python scripts/side-camera.py
```
