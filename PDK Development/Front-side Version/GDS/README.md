# Front-side (FSPR) standard-cell GDS

`3nm_GAA_FSPR_144nm_rvt.gds` and `3nm_GAA_FSPR_144nm_lvt.gds`: 75 standard cells, 6-track, 144 nm
cell height (57 original cells and 18 cells added in v2.0, see below). The two files have the
same layout; the structure names carry the Vt (`INVx1_FSPR_RVT`, `INVx1_FSPR_LVT`). No Vt layer is
drawn. `../SCRIPTS/new_cells/add_to_repo.py` adds new cells to both files.

- sha256: RVT `8b7abb6140cac106c5d0e257765fdaf88f4474162c22f45ae4ab23324de6687f`,
  LVT `11e3a74c03c892b8f12114924f7d518ac72d1cdeb8940103f72142a4d99e7b3a`
- Top structures: 75. The names are the LEF `FOREIGN` names.
- Cell boundary (layer 100) equals the LEF `SIZE` for all 75 cells.

## Cells added in v2.0

18 cells are added at the end of the GDS. The bytes of the 57 original
structures do not change. Each new cell is made from flattened copies of
original cells of this GDS. The copies abut on the 42 nm gate pitch. Some
copies are mirrored in x. The nets between the copies use an M1 bridge or
an M2 strap with V1. No device is drawn again.

| Cell | Width (um) | Made from |
| --- | --- | --- |
| AND2x2 | 0.252 | NAND2x1 + INVx2 |
| AND2x4 | 0.336 | NAND2x1 + INVx4 |
| AND3x2 | 0.294 | NAND3x1 + INVx2 |
| OR2x2 | 0.252 | NOR2x1 + INVx2 |
| OR2x4 | 0.336 | NOR2x1 + INVx4 |
| OR3x2 | 0.294 | NOR3x1 + INVx2 |
| NAND2x4 | 0.420 | NAND2x2 + NAND2x2 (mirrored), in parallel |
| NOR2x4 | 0.420 | NOR2x2 + NOR2x2 (mirrored), in parallel |
| AOI21x2 | 0.336 | AOI21x1 + AOI21x1 (mirrored), in parallel |
| OAI21x2 | 0.336 | OAI21x1 + OAI21x1 (mirrored), in parallel |
| BUFx12 | 0.714 | INVx3 + INVx12 |
| BUFx16 | 0.924 | INVx4 + INVx16 |
| DFFHQNx2 | 0.924 | DFFHQNx1 + INVx1 + INVx2 (QN is buffered; the function does not change) |
| HBx1 | 0.336 | 4 x INVx1 in series |
| HBx2 | 0.672 | 8 x INVx1 in series |
| HBx3 | 1.008 | 12 x INVx1 in series |
| HBx4 | 1.344 | 16 x INVx1 in series |
| ICGx1 | 1.008 | OR2x1 (EN + SE) + DHLx1 + AND2x1 + INVx1 (CK to the latch clock) |

HBxN is a delay (hold) buffer. N is the delay step, not the drive
strength. Its input and output stages are INVx1. Delay (RVT library, 20 ps input slew, 1.44 fF load): HBx1 about 24 ps,
and about 16 ps more per step (about 4 ps per inverter stage); HBx4
about 72 ps.

ICGx1 is a latch-based clock gate: `GCLK = CK · latch(EN + SE)`. The
latch is DHLx1 with the inverted clock on its `CK` pin, so the latch is
transparent while `CK` is low.

The 18 new cells are in the FSPR RVT and LVT Liberty (`.lib`, `.db`) and
NDM files (characterized with the native v111 models and the measured
table template; see `../../characterization/v111_template/README.md`,
section "Cells added in v2.0").

The CDL subcircuits of the new cells are the device lists of the parts,
with the nets joined as in the layout. Their device W and L are the same
as in the parts.

Checks of the 18 new cells:

- DRC (`../DRC/sccad3nm_main.drc.rs`): 18/18 clean, also with all 57
  original cells: 75/75 clean.
- LVS (`../LVS/ICV_3nm.rs` with `../CDL/3nm_GAA_FSPR_144nm.cdl`): 75/75 PASS.
- The LVS deck matches devices and nets by topology and top-cell ports
  by name. With `texted_zero_connection_ports = KEEP_ALL` (#100), a
  labelled port that reaches no device (for example a VDD/VSS rail
  label) stays in the compare and fails LVS. A separate script compared
  each port name: the labelled layout net and the CDL port have the same
  gate and source/drain connections (18/18). With the #100 deck, every
  CDL port of the 75 cells, including VDD and VSS, is on device pins in
  the extracted layout netlist (75/75). The CDL W and L equal the
  extracted W and L for all devices of the 75 cells.
- Abutment: each new cell placed next to itself, its mirror and INVx1,
  in two rows (the second row flipped): no DRC error between the cells.
- Innovus 25.1: tech LEF + cell LEF load (75 cells).

## LEF

The FSPR cell LEF (`PnR-{Cadence,Synopsys,OpenROAD}/Front-side Version/LEF/3nm_GAA_FSPR_{rvt,lvt}.lef`,
three identical copies of each) is updated with this GDS. The pin and OBS shapes
come from this layout. For the 57 original cells, `MACRO` names, `SIZE`,
`FOREIGN`, `CLASS`, `SITE`, `SYMMETRY`, pin names, `DIRECTION` and `USE`
do not change. For the 18 cells added in v2.0, a PIN has all M1, M2 and V1
shapes of its net (as DFFHx1 `CK`). The other shapes are OBS.

- Every LEF PIN rectangle (M1, V1, M2; 704 in the 75 cells: M1 662,
  V1 28, M2 14; 484 in the 57 original cells) is fully covered by GDS
  metal on the same layer.
- All GDS M1, V1 and M2 is inside a LEF PIN or OBS rectangle.
- With the previous LEF, 33 of 436 PIN rectangles in 13 cells were partly
  over empty GDS, and 26 cells had GDS M1 outside every PIN/OBS rectangle.
- DFFHx1 pin `CK` now includes its M2 strap and two V1 (the layout has
  them; the previous LEF did not show them).
- Pin access of the 18 new cells: a test design with every pin of the 18
  cells (and NAND2x2, BUFx10, INVx16, DFFHx1) connected to a top-level
  port is routed without DRC errors and without open nets in Innovus 25.1
  (`routeDesign`, via-only access to cell pins) and in ICC2 (`route_auto`,
  `check_routes`).
- Clock pins: the new cells use `USE SIGNAL` (DFFHQNx2 `CK`, ICGx1 `CK`
  and `GCLK`), as DFFHQNx1 and DFFHx1. DHLx1 `CK` has `USE CLOCK` (older
  LEF; not changed here).

The Synopsys NDMs (`PnR-Synopsys/Front-side Version/NDM/3nm_GAA_FSPR_rvt.ndm`,
`NDM_LVT/3nm_GAA_FSPR_lvt.ndm`) are built from this LEF. Rebuild them after you update the LEF
(`scripts/build_std_db_ndm.sh`).

## LVS netlist

`../CDL/3nm_GAA_FSPR_144nm_{rvt,lvt}.cdl`: one `.SUBCKT` per cell. The port order is
the same as the LEF pin set. Devices are 3-terminal (drain gate source),
as the LVS deck extracts them. Device W and L are the values that ICV
extracts from this GDS: L = 12 nm; W = 40 nm (1004 devices), 20 nm (61) or
19 nm (1, in DFFHx1). The 57 original cells have 740 devices (698, 41, 1).

The LVS deck does not compare device properties (`check_property = 0`).
The W/L values were checked separately: for each of the 1066 devices, the
CDL W and L equal the layout W and L in the ICV cross-reference netlist.

The schematic views in `../STD-CELLS` are generated from this netlist
(57 original cells; the 18 cells added in v2.0 have no schematic view yet).
Virtuoso CDL out of each schematic is equal to the cell in this netlist
(ports, devices, nets, W and L).

## Verification

- LVS: `../LVS/ICV_3nm.rs` with `../CDL/3nm_GAA_FSPR_144nm.cdl`: 75/75 PASS (checked before the Vt suffix was added; the rename changes only names).
- DRC: `../DRC/sccad3nm_main.drc.rs` with the layer-number fix in #33: 75/75 clean.
- Innovus 25.1: tech LEF + cell LEF load with 0 errors (75 cells).

Example LVS run (ICV does not accept paths with spaces such as `Front-side Version`; copy the GDS, CDL and `LVS/ICV_3nm.rs` to a directory without spaces first):

```
icv -i 3nm_GAA_FSPR_144nm_rvt.gds -c INVx1_FSPR_RVT -f GDSII \
    -s 3nm_GAA_FSPR_144nm_rvt.cdl -sf SPICE -stc INVx1_FSPR_RVT ICV_3nm.rs
```

The OpenAccess layout views in `../STD-CELLS` are imported from this GDS (see `../STD-CELLS/README.md`).
The 18 cells added in v2.0 do not have OpenAccess views yet.

## Tie and filler cells (add-on)

`3nm_GAA_FSPR_144nm_tiefill.gds` holds six more Front-side cells. They are
in separate files, so the main GDS, CDL and LEF above do not change.

- sha256: `6bc3e2940b39f074527e4b22a5d9674e905497fcdef0c21b150d3015634cdea6`
- Structure names carry the suffix `_FSPR_RVT` (`TIEHIx1_FSPR_RVT`, ...).

| Cell | Width | Contents |
|------|-------|----------|
| TIEHIx1 | 0.084 um (2 CPP) | MMM0 net0 net0 VSS (NMOS, diode), MMM1 H net0 VDD (PMOS). Output `H` on M1. |
| TIELOx1 | 0.084 um (2 CPP) | MMM1 net0 net0 VDD (PMOS, diode), MMM0 L net0 VSS (NMOS). Output `L` on M1. |
| FILLx1/2/4/8 | 0.042/0.084/0.168/0.336 um | No devices. M1 and LIG rails, well, Nselect/Pselect, a gate on each pitch with a mid-row gate cut, rail gate cut, BOUNDARY. |

- The TIE cells use the INVx1 rules: same rails, well, select, gate pitch,
  Active, LISD/SDT source ties with V0 to the M1 rail, LIG/V0 gate contact
  and 12 nm M1 on the same two tracks.
- The rail gate cut is 20 nm (y -10..10 nm and 134..154 nm), the same as
  the 57 cells.
- LVS source netlist: `../CDL/3nm_GAA_FSPR_tiefill.cdl` (device W = 40 nm,
  L = 12 nm, the values that ICV extracts).
- Generator: `../SCRIPTS/gen_fspr_tiefill_gds.py` (gdstk). It writes the
  same bytes each time.
- LEF: `PnR-{Cadence,Synopsys,OpenROAD}/Front-side Version/LEF/3nm_GAA_FSPR_tiefill.lef`
  (three identical copies; FILL cells are `CLASS CORE SPACER`). Each SIZE
  equals the BOUNDARY. The LEF M1 shapes equal the GDS M1 shapes.
- Liberty: `3nm_GAA_FSPR_rvt_tiefill.lib` in `PnR-Cadence/.../LIB`,
  `PnR-OpenROAD/.../LIB` and `PnR-Synopsys/.../LIB_DB` (with the `.db`).
- NDM: `PnR-Synopsys/Front-side Version/NDM/3nm_GAA_FSPR_tiefill.ndm`. The
  ICC2 scripts read every `*.ndm` in `NDM_DIR`, and the Innovus scripts read
  every LEF and Liberty file in their directories, so `scripts/setup_pdk_root.sh`
  and the flows pick up the add-on files with no change.

Verification (ICV, the decks in this directory tree, no deck changes):

- LVS (`../LVS/ICV_3nm.rs`): 6/6 PASS. Negative check: with the TIEHIx1 or
  TIELOx1 diode gate moved to the output in the CDL, LVS FAILs.
- DRC (`../DRC/sccad3nm_main.drc.rs`): TIEHIx1, TIELOx1, FILLx2, FILLx4 and
  FILLx8 are clean. FILLx1 alone gives only `Nsel.2` and `Psel.2` (select
  minimum width 84 nm; the cell is 42 nm wide).
- Abutment DRC: 124 rows (R0 and MX, stacked): each new cell between two
  copies of INVx1, INVx4, NAND2x1, DFFHx1, BUFx2, NOR2x1, AOI21x1, XNOR3x1,
  DHLx1 and MUXI2x1; one row with all 57 cells and a new cell between each
  pair; one row of new cells only (with FILLx1 next to FILLx1). Clean.

Note: do not put FILLx1 alone at a row end with no neighbor. When it abuts
other cells, the select merges with its neighbors and Nsel.2/Psel.2 pass.
