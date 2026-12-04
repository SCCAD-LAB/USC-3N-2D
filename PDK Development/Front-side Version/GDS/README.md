# Front-side (FSPR) standard-cell GDS

`3nm_GAA_FSPR_144nm.gds`: 57 standard cells, 6-track, 144 nm cell height.
This is the layout that matches the FSPR LEF (`PnR-*/Front-side Version/LEF`).

- sha256: `016fd13516b7b580610ef282860fb315251e688cfec776a353c655d32a938b7e`
- Top structures: 57. The names are the LEF `FOREIGN` names.
- Cell boundary (layer 100) equals the LEF `SIZE` for all 57 cells.

## Verification

- LVS: `../LVS/ICV_3nm.rs` with `../CDL/3nm_GAA_FSPR_144nm.cdl`: 57/57 PASS.
- DRC: `../DRC/sccad3nm_main.drc.rs` with the layer-number fix in #33: 57/57 clean.

Example LVS run:

```
icv -i 3nm_GAA_FSPR_144nm.gds -c INVx1 -f GDSII \
    -s ../CDL/3nm_GAA_FSPR_144nm.cdl -sf SPICE -stc INVx1 ../LVS/ICV_3nm.rs
```

The OpenAccess views in `../STD-CELLS` are older 5-track (120 nm) layouts. Use this GDS with the LEF.
