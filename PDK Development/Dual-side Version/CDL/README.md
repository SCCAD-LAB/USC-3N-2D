# Dual-side (BPR) cell netlist

`3nm_GAA_BPR_120nm.cdl` is the LVS source netlist of the 57 Dual-side (BPR)
cells in `../GDS/3nm_GAA_BPR_120nm.gds`.

- One `.SUBCKT` per cell. The ports are the LEF pins in alphabetical order.
- Devices are 3-terminal (drain gate source), as the LVS deck extracts them.
- Device W and L are the values that ICV extracts from the GDS with
  `../LVS/ICV_3nm.rs`: L = 12 nm; W = 30 nm (712 devices), 10 nm (27) or
  12 nm (1). The 10 nm and 12 nm devices are in `DFFHx1` and `DFFHQNx1`.
- Internal nets are named `net<N>` (the ICV node number).
- The device power nets are `VDD` and `VSS`. The LVS deck joins them to
  the `VDD`/`VSS` labels on the MBPR rails through VBPR and LISD (or SDT).
  History: before #100, the deck did not connect VBPR to LISD. In 52 of the
  57 cells the rail labels did not reach the devices, and LVS passed only
  by circuit structure. Now every cell has `VDD` and `VSS` on device
  source/drain pins (57/57), and a rail label that reaches no device is an
  LVS error.

The schematic views in `../STD-CELLS` are generated from this netlist.

## Verification

- ICV LVS of the GDS with this netlist: 57/57 PASS. Each port name is on
  device pins in the extracted layout netlist: 57/57.
- Virtuoso CDL out of the schematic views is equal to this netlist (ports,
  devices, nets, W and L) for all 57 cells.

Example LVS run (ICV does not accept paths with spaces; copy the files
first):

```
icv -i 3nm_GAA_BPR_120nm.gds -c INVx1 -f GDSII \
    -s 3nm_GAA_BPR_120nm.cdl -sf SPICE -stc INVx1 ICV_3nm.rs
```
