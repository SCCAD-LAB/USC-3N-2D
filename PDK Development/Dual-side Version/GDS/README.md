# Dual-side (BPR) standard-cell GDS

`3nm_GAA_BPR_120nm.gds` holds the 57 Dual-side (BPR, 5-track, 120 nm row)
standard cells. Each cell is one top structure. Structure names match the
MACRO names in `PnR-Cadence/Dual-side Version/LEF/3nm_GAA_BPR.lef`
(`MUX2x1` stays `MUX2x1`, the LEF FOREIGN name).

## Source

- Layouts: `../STD-CELLS/<cell>/layout/layout.oa`. They were streamed out
  with the original BPR technology library, which is not in this
  repository. The `../STD-CELLS/asap3lib` tech database cannot be used for
  stream-out (it gives empty structures). Use this GDS instead of
  streaming the OA views yourself.
- Layer map: `../STD-CELLS/sccad_3nm.layermap` (unchanged).
- Tool: Cadence XStream Out (`strmout -library <lib> -view layout
  -layerMap sccad_3nm.layermap -case preserve -ignoreCurrentTimestamp`).
- Units: 1 um user unit, 0.00025 um database unit.

## Notes

- `M1 color3` shapes (DFFHQNx1: 6, DHLx1: 4) are not in the layer map. They
  are not written. Each one is fully covered by `M1 drawing`, so the M1
  geometry does not change.
- Each cell has a `BOUNDARY` (100/0) shape at (0,0)-(W,H), where W and H
  are the LEF SIZE. Exceptions: XNOR3x1 has no BOUNDARY shape in the source
  layout, and DHLx1 (see below).
- Shapes extend past the cell edge (BOUNDARY) by these amounts, measured
  on all cells that have a BOUNDARY:

  | Layer | X (left/right) | Y (bottom/top) |
  |-------|----------------|----------------|
  | Gate, Dummy | 6 nm | 5 nm |
  | GCut | 9 nm | 13 nm (10 nm for INVx1/2/3) |
  | LIG, MBPR | 9 nm | 12.5 nm |

  The GCut rail is 26 nm (y -13..13 nm and 107..133 nm) in 54 of the 57
  cells. INVx1, INVx2 and INVx3 have a 20 nm rail (y -10..10 nm and
  110..130 nm). See the known issues below.

## Known mismatches with the LEF (not fixed here)

- DHLx1: the layout is 0.504 um wide. The LEF SIZE is 0.714 um. If a
  placer puts DHLx1 at the LEF width, the merged GDS has a 210 nm gap in
  the MBPR rails and gates. ICV DRC of NAND2x1 + DHLx1 (at 0.714 um) +
  NAND2x1 gives `MBPR.3` (2) and `GATE.2` (1). At the layout width
  (0.504 um) the same row is clean. Recommendation for this release: set
  DHLx1 `dont_use` for place and route.
- OAI21x1: the layout M1 pin and OBS shapes differ from the LEF rectangles
  by 3-6 nm. Pins A, B, C and the vertical part of Y are inset by 3-6 nm
  at their ends (for example pin A: layout y 0.045-0.098, LEF y
  0.042-0.102, 7 nm shorter in total). The
  horizontal part of Y and the M1 OBS are shifted by 3 nm, so 3 nm of
  layout M1 is outside the LEF shapes (Y horizontal: layout y 0.087-0.099,
  LEF y 0.090-0.102; OBS: layout y 0.021-0.033, LEF y 0.018-0.030). Along
  most of these edges the LEF shows free space, so a router wire at minimum
  spacing from the LEF shape is only 9 nm from the real metal (`M1.4`).

## Known layout issues (in the source layout, not fixed here)

- INVx1, INVx2 and INVx3: the GCut rail is 20 nm high, but in the other
  54 cells it is 26 nm. When one of these three cells abuts any other cell,
  the merged GCut rail has a step, and ICV DRC gives `GCUT.3` (GCUT may not
  bend). Example: NAND2x1 + INVx1 + NAND2x1 gives `GCUT.3` (2). Rows that
  use only INVx1/2/3, or only the other 54 cells, are clean. The GDS keeps
  the source geometry, so this issue is not fixed here.
