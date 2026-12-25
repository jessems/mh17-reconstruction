# MH17 | Do the edges bend inward or outward?

**Both. Nine of the 17 panel openings have a raised edge section and three have a sunken one, so the edges do not give one direction of travel.** Raised means towards the painted outer face. Six openings gave no clear answer.

> **Later result:** a [corrected fit](PANEL-PLACE.md) puts the panel at 0.54 m per July unit, between the two sizes used here. Heights here use the smaller size, so raise them by about 10%.

[See the measured edges](retrace.html) · [Every edge section](evidence/rim-relief/sectors.csv) · [Tracing study](RETRACE.md)

The [P10 check](RIM-CHECK.md) uses a plane through round marks and reports fractions of their spacing. At [T02](LAYER-CHECK.md) two specific corners are compared across cameras. Neither uses the same reference surface, scale or sampled locations as the sections below.

## What was measured

Each rim was divided into eight sections. Two methods measured the height of each section above or below the surrounding sheet in J007, J012 and J015:

1. **Outlines.** Find the height at which the outlines from the three photographs coincide. We did this for the [earlier outlines and two new readings](RETRACE.md).
2. **Surface texture.** Match the marks on the sheet beside the edge between photographs, leaving the opening itself out. This does not follow a hand-drawn edge.

The reference is a plane fitted to the sheet 7 to 24 mm from the edge. A section counts only if at least two readings agree within 1.5 mm, both methods agree on up or down, and both exceed 0.75 mm.

| Opening | Raised sections | Sunken sections | Outline height |
|---|---:|---:|---|
| P10 | 1 | 0 | +4.5 mm |
| Below P10 | 1 | 0 | +1.8 mm |
| P11 | 3 | 0 | +1.3 to +1.5 mm |
| U07 | 1 | 0 | +0.8 mm |
| H1 | 2 | 0 | +1.5 to +2.1 mm |
| H2 | 1 | 0 | +2.0 mm |
| V2 | 3 | 0 | +1.8 to +2.0 mm |
| E05 | 1 | 0 | +3.0 mm |
| T02 | 2 | 1 | +2.9 to +5.3 mm, and −3.4 mm |
| V1 | 0 | 4 | −2.0 to −3.3 mm |
| E01 | 0 | 1 | −3.5 mm |

U03, P07, T01, R1, R2 and E06 have no section that passes. Heights use the frontal scale and would be about 25% larger at the other trial scale.

## Checks

- **The left-out photograph.** With the height set by two photographs, the median miss in the third is 2.0 pixels for the 21 counted sections. A flat rim misses by 4.7. The height helps in 18 of the 21. It fails at one section each of U07, P11 and T02.
- **Flat controls.** Flat outlines disturbed by the disagreement between readers came out within 0.75 mm in 95% of cases.
- **Agreement.** The two methods agree on up or down in 91% of the sections where both exceed 0.75 mm. They share the same cameras, so a camera error could affect both.
- **Dents.** The panel is bent everywhere. We painted 26 false openings on unbroken sheet nearby and measured them the same way. Real openings stand higher on average (0.9 mm against 0.3 mm, chance about 1%) and are more lopsided (1.4 mm against 0.5 mm, chance about 0.2%). Single sections of the false openings still reached several millimetres, so any one section could be an older dent.

## A lead, not a finding

Many of the raised sides face the same way, up and to the right in J007, or aft and up on the aircraft. The agreement is 0.43 on a scale from 0 to 1. Random directions reach that about 5% of the time. Neighbouring openings share the same bent sheet, which makes the evidence weaker than that figure suggests.

A slanted strike could raise one side of a hole and push down the other. So could buckling when the panel tore away or hit the ground. These measurements cannot separate the two.

## What this does not show

- A raised or sunken edge does not by itself show entry or exit.
- V1 is lower on every section that passed. The traced line could follow the back edge of the sheet, but the texture beside it also sits about 1 mm low.
- At U07 and P11 the sheet further out rises about as much as the edge. Those look like broad bulges and not bent lips.
- We cannot tell when any of the bending happened.

## What would settle it

In [four test shots](KNOWN-DAMAGE.md) the more displaced side was upstream twice and downstream twice, so the raised side does not give the direction along the surface at those low speeds. Faster test shots would show whether that still holds. A clear rear view of V1 or T02 would show whether the metal continues behind the sheet.

## Reproduction

```sh
python scripts/rim-relief.py images ARCHIVE
python scripts/rim-relief.py sheet
python scripts/rim-relief.py rim
python scripts/rim-relief.py summary
```
