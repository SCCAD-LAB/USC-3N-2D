# OpenROAD Run Files

This folder contains generic OpenROAD run scripts for the 3nm front-side examples.
The selected design is controlled by a Tcl config file under `design_configs/`.

## Main Run

Run from this folder:

```bash
OPENROAD_BIN=/path/to/openroad bash run_openroad.sh 3nm_run.tcl
```

The launcher automatically sets `PDK_ROOT` to the USC-3N-2D repository root
unless you export `PDK_ROOT` yourself.

By default this runs ECG:

```text
design_configs/ecg.tcl
```

The call chain is:

```text
run_openroad.sh
  -> 3nm_run.tcl
      -> design_configs/ecg.tcl by default
      -> or $DESIGN_CONFIG if set
      -> flow.tcl
```

To select another design config:

```bash
DESIGN_CONFIG=design_configs/openpiton.tcl \
OPENROAD_BIN=/path/to/openroad \
bash run_openroad.sh 3nm_run.tcl
```

Or directly:

```bash
export PDK_ROOT=/path/to/USC-3N-2D
openroad -no_init 3nm_run.tcl
```

## Fast Check

Before running full P&R, check that all inputs load:

```bash
export PDK_ROOT=/path/to/USC-3N-2D
openroad -no_init check_openroad_inputs.tcl
```

Check another design config:

```bash
DESIGN_CONFIG=design_configs/openpiton.tcl \
openroad -no_init check_openroad_inputs.tcl
```

Expected final line:

```text
OPENROAD_INPUT_CHECK_PASS
```

## File Roles

```text
3nm_run.tcl              Generic run driver
flow.tcl                 End-to-end OpenROAD flow
helpers.tcl              Shared helper procedures
flow_helpers.tcl         LEF/lib and flow helper procedures
design_configs/ecg.tcl   ECG design config
design_configs/openpiton.tcl OpenPiton tile design config
3nm/3nm.vars             3nm platform variables and paths
3nm/3nm.pdn.tcl          PDN setup
3nm/3nm.tracks           Routing tracks
run_openroad.sh          Portable launcher
check_openroad_inputs.tcl Fast input-load smoke test
```

## Dependency Structure

```text
3nm_run.tcl
  |-- helpers.tcl
  |-- flow_helpers.tcl
  |-- 3nm/3nm.vars
  |-- design_configs/<design>.tcl
  |     |-- $PDK_ROOT/PnR-OpenROAD/Front-side Version/TECH-LEF/3nm_GAA_FSPR.tech.lef
  |     |-- $PDK_ROOT/PnR-OpenROAD/Front-side Version/LEF/3nm_GAA_FSPR_rvt.lef
  |     |-- $PDK_ROOT/PnR-OpenROAD/Front-side Version/LIB/3nm_GAA_FSPR_rvt_nldm.lib
  |     |-- $PDK_ROOT/PnR-OpenROAD/Front-side Version/RC/setRC.tcl
  |     |-- 3nm/3nm.pdn.tcl
  |     `-- 3nm/3nm.tracks
  `-- flow.tcl
```

## Notes

The helper scripts provide the common OpenROAD flow procedures used by this run.
The `3nm/3nm.vars` file defines platform variables and paths for this GitHub folder layout.
The ECG config points to `Sample Designs/PnR Sample-OpenROAD/ecg`.
The OpenPiton config points to `Sample Designs/PnR Sample-OpenROAD/openpiton`.

## Loading the ECG sample DEF in ICC2

The routed ECG sample (`ecg_3nm_route-tcl.def` and `ecg_3nm_route-tcl.v`) uses the site `coreSite`.
The FSPR TF and NDM call the same site `core`. Both sites have the same size (0.042 x 0.144 um).
Without a site conversion, ICC2 reads the DEF but drops all 520 rows (`DEFR-065`).
The units already match (20000 DBU per micron), so no unit conversion is necessary.
Use `-convert_sites` on `read_def`.
Copy the files to a path without spaces first:

```tcl
create_lib -technology 3nm_GAA_FSPR.tf -ref_libs 3nm_GAA_FSPR_rvt.ndm ecg_lib
read_verilog -top point_scalar_mult ecg_3nm_route-tcl.v
link_block
read_def -convert_sites {{coreSite core}} ecg_3nm_route-tcl.def
```

The TF is in `PnR-Synopsys/Front-side Version/TF`. The NDM is in `PnR-Synopsys/Front-side Version/NDM`.
ICC2 then reads all 520 rows, and `check_legality` reports 0 violations.
One site name in all flows is a possible future change. It is outside this release.
