# OpenROAD samples

| Folder | Files |
|--------|-------|
| `ecg` | `ecg.netlist.v`, `ecg.sdc` (flow inputs), `ecg_3nm_route-tcl.{db,def,v}` (routed design) |
| `openpiton` | `tile.netlist.v`, `tile.sdc` (flow inputs), `openpiton_3nm_vOp_route-tcl.{db,def}` (routed design) |

## Known issue

v2.0 renames the inverting mux `MUX2x1` to `MUXI2x1`. The netlists, DEFs and
`.v` files in these folders use `MUXI2x1`. The two OpenROAD `.db` files
(`ecg_3nm_route-tcl.db`, `openpiton_3nm_vOp_route-tcl.db`) still use `MUX2x1`.
They are binary and will be regenerated. To use the v2.0 libraries, load the
DEF or the netlist, not the `.db`.
