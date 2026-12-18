# Dual-side (BPR) standard-cell GDS

`3nm_GAA_BPR_120nm_rvt.gds` and `3nm_GAA_BPR_120nm_lvt.gds` hold the 75 Dual-side (BPR, 5-track,
120 nm row) standard cells: the 57 original cells and 18 cells added in v2.0 (see
"Cells added in v2.0"). Each cell is one top structure. Structure names match the
MACRO names in `PnR-Cadence/Dual-side Version/LEF/3nm_GAA_BPR_{rvt,lvt}.lef` and carry the Vt
(`INVx1_BPR_RVT`, `INVx1_BPR_LVT`). The two files have the same layout (no Vt layer is drawn);
`../SCRIPTS/new_cells/add_to_repo_bpr.py` adds new cells to both files.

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
  are the LEF SIZE. The source layout of XNOR3x1 has no BOUNDARY shape.
  This GDS adds it at (0,0)-(0.63,0.12). No other XNOR3x1 shape changes.
- Shapes extend past the cell edge (BOUNDARY) by these amounts, measured
  on all cells that have a BOUNDARY:

  | Layer | X (left/right) | Y (bottom/top) |
  |-------|----------------|----------------|
  | Gate, Dummy | 6 nm | 5 nm |
  | GCut | 9 nm | 13 nm |
  | LIG, MBPR | 9 nm | 12.5 nm |

  The GCut rail is 26 nm (y -13..13 nm and 107..133 nm) in all 75 cells.
  It covers the 25 nm LIG rail strip (y -12.5..12.5 nm and
  107.5..132.5 nm), so no gate touches the LIG rail.

## LEF alignment

The two BPR cell LEF copies (`PnR-Cadence/...` and `PnR-Synopsys/...`) have
the same MACRO geometry. They match this GDS for all 75 cells (57 original and 18 added in v2.0):

- LEF SIZE equals the BOUNDARY.
- On M1, M2, V1, MBPR and VBPR, the union of the LEF pin and OBS
  rectangles equals the union of the GDS shapes.
- Each pin label is inside a LEF pin rectangle of the same name and layer.

These LEF shapes were changed to match the layout:

- DHLx1: SIZE 0.504 (was 0.714). The MBPR rails end at x = 0.513. The OBS
  M1 at x = 0.687 (outside the layout) is removed.
- OAI21x1: the M1 pins A, B, C, Y and the M1 OBS are the layout shapes
  (they were 3-6 nm longer or shifted by 3 nm).
- DFFHQNx1: one OBS M1 rectangle starts at y = 0.066 (was 0.059), the
  same as the layout.

Note: NAND2x1 has one extra `VDD` pin label on `well` (1/251). It has no
effect on the LEF.

## Rail GCut fix in INVx1, INVx2 and INVx3 (#103)

The source layouts of INVx1, INVx2 and INVx3 had a 20 nm GCut rail
(y -10..10 nm and 110..130 nm). The LIG rail strip is 25 nm. So 2.5 nm of
each gate stripe was not cut and touched the LIG rail. LVS then joined
the gates of abutted cells through the shared LIG rail, and DRC gave
`GCUT.3` where the rail met a 26 nm rail of another cell. The rail GCut
of these three cells is now 26 nm, the same as in the other 54 cells.
The GDS and the OpenAccess layout views changed. No other shape changed.
The LEF has no GCut and does not change.

# Tie and filler cells (add-on)

`3nm_GAA_BPR_120nm_tiefill.gds` holds six more Dual-side cells. They are in
separate files, so the main GDS, CDL and LEF above do not change.

| Cell | Width | Contents |
|------|-------|----------|
| TIEHIx1 | 0.084 um (2 CPP) | MM0 net0 net0 VSS (NMOS, diode), MM1 H net0 VDD (PMOS). Output `H` on M1. |
| TIELOx1 | 0.084 um (2 CPP) | MM1 net0 net0 VDD (PMOS, diode), MM0 L net0 VSS (NMOS). Output `L` on M1. |
| FILLx1/2/4/8 | 0.042/0.084/0.168/0.336 um | No devices. MBPR rails, well, Nselect/Pselect, dummy gates on each pitch, gate cut, BOUNDARY. |

- The TIE cells use the INVx1 rules: same rails, well, select, gate pitch,
  LISD/SDT/VBPR source ties, LIG/V0 gate contact and 12 nm M1.
- The GCut rail of all six cells is 26 nm (y -13..13 nm and 107..133 nm),
  the same as the 57 cells. So these cells abut all 57 cells cleanly.
- LVS source netlist: `3nm_GAA_BPR_tiefill.cdl` (device W = 30 nm, L = 12 nm,
  same as the other cell netlists).
- Generator: `../SCRIPTS/gen_bpr_tiefill_gds.py` (gdstk). It writes the
  same bytes each time.
- LEF: `PnR-Cadence/Dual-side Version/LEF/3nm_GAA_BPR_tiefill.lef`
  (FILL cells are `CLASS CORE SPACER`).
- Liberty: `PnR-Cadence/Dual-side Version/LIB/3nm_GAA_BPR_rvt_tiefill.lib`.

Note: FILLx1 is 42 nm wide. Alone, its Nselect/Pselect is narrower than the
84 nm minimum (Nsel.2/Psel.2). When it abuts other cells, the select merges
with its neighbors and Nsel.2/Psel.2 pass (every other cell is >= 84 nm
wide). Do not put FILLx1 alone at a row end with no neighbor.

## Cells added in v2.0

18 cells are appended to the GDS. The bytes of the 57 original structures
do not change. They are the same cells as the FSPR cells added in v2.0
(`../../Front-side Version/GDS/README.md`): AND2x2, AND2x4, AND3x2, OR2x2,
OR2x4, OR3x2, NAND2x4, NOR2x4, AOI21x2, OAI21x2, BUFx12, BUFx16, DFFHQNx2,
HBx1, HBx2, HBx3, HBx4, ICGx1. Each cell is made from flattened copies of
original BPR cells of this GDS, abutted on the 42 nm gate pitch (some
mirrored in x). The nets between the copies use an M1 bridge or an M2
strap with V1. No device is drawn again. The widths are the same as the
FSPR versions.

- The rail GCut of each new cell is one 26 nm rectangle per rail, as in
  the original cells.
- NAND2x4, NOR2x4, AOI21x2, OAI21x2 and ICGx1 extend some M1 strips
  toward the row edge, so that each M2 strap has a V1 site and pin B of
  NAND2x4 / NOR2x4 has a free V1 site between the straps. Smallest M1
  distance to the row edge (measured on the GDS): OAI21x2 7 nm (top),
  NAND2x4 10 nm (top), NOR2x4 and AOI21x2 10 nm (bottom), ICGx1 14 nm.
  The original cells keep their M1 at least 18 nm from the row edge.
  The smallest M1 tip-to-tip across a row edge is therefore 14 nm
  (OAI21x2 next to a flipped OAI21x2), above the 12 nm of M1.4. DRC of
  each new cell abutted vertically (both row edges) with itself and with
  OAI21x2: no M1 error.
- LEF (both copies): a PIN has all M1, M2 and V1 shapes of its net; the
  other M1, M2, V1 shapes and all VBPR shapes are OBS; VDD and VSS are the
  MBPR rails. The union of the LEF rectangles equals the GDS shapes on
  M1, M2, V1, MBPR and VBPR.

Checks (main DRC and LVS decks, with the VBPR-LISD connection of #104):

- DRC: 75/75 clean. LVS with `../CDL/3nm_GAA_BPR_120nm.cdl`: 75/75 PASS (before the Vt suffix was added; the rename changes only names).
- Port names, including VDD/VSS (the deck matches ports by topology, so a
  separate script compares the gate and source/drain connections of each
  named port): 75/75. CDL W and L equal the extracted W and L.
- Abutment: each new cell next to itself, its mirror and NAND2x1, in two
  rows (the second flipped): no DRC error between the cells.
- ICC2 `route_auto` of a test design with every pin of the 18 cells
  connected to a top-level port: 0 DRC, 0 open nets.
