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

The OpenAccess views in `../STD-CELLS` are older 5-track (120 nm) layouts. Use this GDS with the LEF.
