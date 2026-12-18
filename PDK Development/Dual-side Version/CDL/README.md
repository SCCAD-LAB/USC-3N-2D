# Dual-side (BPR) cell netlist

`3nm_GAA_BPR_120nm_rvt.cdl` and `3nm_GAA_BPR_120nm_lvt.cdl` are the LVS source netlists of the 75
Dual-side (BPR) cells in `../GDS/3nm_GAA_BPR_120nm_{rvt,lvt}.gds` (57 original cells and 18 cells
added in v2.0).

- One `.SUBCKT` per cell. The port order is the LEF pin order. For the 57
  original cells this is alphabetical. For the 18 cells added in v2.0 it is
  the order of the FSPR CDL (for example `AND2x2 A B Y VDD VSS`).
- Devices are 3-terminal (drain gate source), as the LVS deck extracts them.
- Device W and L are the values that ICV extracts from the GDS with
  `../LVS/ICV_3nm.rs`: L = 12 nm; W = 30 nm (712 devices), 10 nm (27) or
  12 nm (1). The 10 nm and 12 nm devices are in `DFFHx1` and `DFFHQNx1`.
- Internal nets are named `net<N>` (the ICV node number). In the 18 cells
  added in v2.0, a subcircuit is the device lists of its parts; internal
  nets are `p<part>_net<N>`, and the nets between parts have short names
  (for example `n1`). These cells have 326 devices: W = 30 nm (318) or
  10 nm (8, in DFFHQNx2).
- The device power nets are `VDD` and `VSS`. The LVS deck joins them to
  the `VDD`/`VSS` labels on the MBPR rails through VBPR and LISD (or SDT).
  History: before #100, the deck did not connect VBPR to LISD. In 52 of the
  57 cells the rail labels did not reach the devices, and LVS passed only
  by circuit structure. Now every cell has `VDD` and `VSS` on device
  source/drain pins (75/75), and a rail label that reaches no device is an
  LVS error.

The schematic views in `../STD-CELLS` are generated from this netlist.

## Verification

- ICV LVS of the GDS with this netlist: 75/75 PASS. Each port name is on
  device pins in the extracted layout netlist: 75/75.
- Virtuoso CDL out of the schematic views (57 original cells; the 18 v2.0
  cells have no schematic view yet) is equal to this netlist (ports,
  devices, nets, W and L) for all 57 cells.

Example LVS run (ICV does not accept paths with spaces; copy the files
first):

```
icv -i 3nm_GAA_BPR_120nm_rvt.gds -c INVx1_BPR_RVT -f GDSII \
    -s 3nm_GAA_BPR_120nm_rvt.cdl -sf SPICE -stc INVx1_BPR_RVT ICV_3nm.rs
```
