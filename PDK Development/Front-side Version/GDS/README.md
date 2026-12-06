# Front-side (FSPR) standard-cell GDS

`3nm_GAA_FSPR_144nm.gds`: 57 standard cells, 6-track, 144 nm cell height.

- sha256: `016fd13516b7b580610ef282860fb315251e688cfec776a353c655d32a938b7e`
- Top structures: 57. The names are the LEF `FOREIGN` names.
- Cell boundary (layer 100) equals the LEF `SIZE` for all 57 cells.

## LEF

The FSPR cell LEF (`PnR-{Cadence,Synopsys,OpenROAD}/Front-side Version/LEF/3nm_GAA_FSPR.lef`,
three identical copies) is updated with this GDS. The pin and OBS shapes
now come from this layout. `MACRO` names, `SIZE`, `FOREIGN`, `CLASS`,
`SITE`, `SYMMETRY`, pin names, `DIRECTION` and `USE` do not change.

- Every LEF PIN rectangle (M1, V1, M2; 484) is fully covered by GDS metal
  on the same layer.
- All GDS M1, V1 and M2 is inside a LEF PIN or OBS rectangle.
- With the previous LEF, 33 of 436 PIN rectangles in 13 cells were partly
  over empty GDS, and 26 cells had GDS M1 outside every PIN/OBS rectangle.
- DFFHx1 pin `CK` now includes its M2 strap and two V1 (the layout has
  them; the previous LEF did not show them).

The Synopsys NDM (`PnR-Synopsys/Front-side Version/NDM/3nm_GAA_FSPR.ndm`)
is built from this LEF. Rebuild the NDM after you update the LEF.

## LVS netlist

`../CDL/3nm_GAA_FSPR_144nm.cdl`: one `.SUBCKT` per cell. The port order is
the same as the LEF pin set. Devices are 3-terminal (drain gate source),
as the LVS deck extracts them. Device W and L are the values that ICV
extracts from this GDS: L = 12 nm; W = 40 nm (698 devices), 20 nm (41) or
19 nm (1, in DFFHx1).

The LVS deck does not compare device properties (`check_property = 0`).
The W/L values were checked separately: for each of the 740 devices, the
CDL W and L equal the layout W and L in the ICV cross-reference netlist.

The schematic views in `../STD-CELLS` are generated from this netlist.
Virtuoso CDL out of each schematic is equal to the cell in this netlist
(ports, devices, nets, W and L).

## Verification

- LVS: `../LVS/ICV_3nm.rs` with `../CDL/3nm_GAA_FSPR_144nm.cdl`: 57/57 PASS.
- DRC: `../DRC/sccad3nm_main.drc.rs` with the layer-number fix in #33: 57/57 clean.
- Innovus 25.1: tech LEF + cell LEF load with 0 errors (57 cells).

Example LVS run (ICV does not accept paths with spaces such as `Front-side Version`; copy the GDS, CDL and `LVS/ICV_3nm.rs` to a directory without spaces first):

```
icv -i 3nm_GAA_FSPR_144nm.gds -c INVx1 -f GDSII \
    -s 3nm_GAA_FSPR_144nm.cdl -sf SPICE -stc INVx1 ICV_3nm.rs
```

The OpenAccess layout views in `../STD-CELLS` are imported from this GDS (see `../STD-CELLS/README.md`).

## Tie and filler cells (add-on)

`3nm_GAA_FSPR_144nm_tiefill.gds` holds six more Front-side cells. They are
in separate files, so the 57-cell files above do not change.

- sha256: `b69337c02bd19f50be6730195fa851386974d76d1dd16d8d7edcb61ef3fbc159`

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
