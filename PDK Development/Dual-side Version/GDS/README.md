# Dual-side (BPR) standard-cell GDS

`3nm_GAA_BPR_120nm.gds` holds the 57 Dual-side (BPR, 5-track, 120 nm row)
standard cells. Each cell is one top structure. Structure names match the
MACRO names in `PnR-Cadence/Dual-side Version/LEF/3nm_GAA_BPR.lef`
(`MUX2x1` stays `MUX2x1`, the LEF FOREIGN name).

## Source

- Layouts: `../STD-CELLS/<cell>/layout/layout.oa` (the library tech is
  inside the library; no separate tech library is needed).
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
- Gate, GCut, LIG and MBPR extend 9 nm past the cell edge in X and
  13 nm (12.5 nm for INVx1/2/3) past it in Y. This is the normal abutment
  overlap.

## Known mismatches with the LEF (not fixed here)

- DHLx1: the layout is 0.504 um wide. The LEF SIZE is 0.714 um.
- OAI21x1: the M1 pin shapes in the layout are 3 nm shorter than the LEF
  pin rectangles (for example A: layout y 0.045-0.098, LEF y 0.042-0.102).
