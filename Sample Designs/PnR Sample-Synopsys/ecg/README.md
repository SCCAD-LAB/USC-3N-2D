# ECG sample (Synopsys flow)

| File | Content |
|------|---------|
| `ecg.netlist.v` | Synthesized netlist of `point_scalar_mult` (flow input). |
| `ecg.sdc` | Timing constraints (flow input). Clock `clk`, period 166.66 ps. |
| `ecg_final_design.def` | Placed and routed design (DEF 5.8). |
| `ecg_final_design.v` | Post-route gate-level netlist. It matches `ecg_final_design.def`. |

## How the files were made

- The flow is `PnR-Synopsys/Front-side Version/Runfiles/ECG_icc2.tcl`. The FSPR cell NDM and `.db` are from commit 5a80727 (the #51 Liberty, before #56 set the Liberty cell `area`; in those files `area` is 0). The TF and TLU+ are the same as in v1.2.0.
- The flow inputs are `ecg.netlist.v` and `ecg.sdc` from this folder.
- The tool is IC Compiler II X-2025.06-SP3.
- `ecg_final_design.def` comes from `write_def` on the final routed block.
- `ecg_final_design.v` comes from `write_verilog` on the same block. It has no power or ground ports.
- The FSPR technology file has a layer `Pad` above `M9`. The tech LEF does not have this layer. We removed the `TRACKS` lines for `Pad` and the `Pad` layer of the automatic non-default rule from the DEF. No wire or via uses `Pad`.
- The design has no power grid. `VDD` and `VSS` are only top-level pins. Power and ground connectivity checks thus report these two nets as open.
- The `ROW` statements use the site `core` of the FSPR TF and NDM. The FSPR LEF site is `coreSite`. Innovus thus ignores the rows with warning IMPDF-84. This does not change the placement or the routing.

## QoR

| Metric | Value |
|--------|-------|
| Standard cells | 74,746 |
| Cell area | 2,524.55 um^2 |
| Die size | 56.994 um x 56.880 um |
| Utilization | 77.9 % |
| WNS / TNS (setup, clk 166.66 ps) | -118.2 ps / -110.1 ns |
| Route DRC (`check_routes`) | 0 |
| Open signal nets (`check_routes`) | 0 |
