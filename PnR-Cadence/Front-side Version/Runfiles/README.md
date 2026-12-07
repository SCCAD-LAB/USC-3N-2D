# SCCAD 3 nm PDK — Sample PnR Scripts

Reference place-and-route scripts for the SCCAD-Lab 3 nm GAA FSPR PDK, ready to run on two open / openable academic test designs (ECG `point_scalar_mult`, OpenPiton `tile`) under either Cadence Innovus or Synopsys IC Compiler II.

The scripts are end-to-end (synthesis netlist → routed `.def`) and have been sanity-run before this release; see `VERIFICATION_REPORT.md` for the quality-of-results checks. They are intended as starting points: clone, point `PDK_ROOT` at your PDK install, drop in your netlist + SDC, and run.

---

## 1. Contents

| File | Tool | Design | Purpose |
|---|---|---|---|
| `ECG_innovus.tcl` | Cadence Innovus | `point_scalar_mult` (ECG) | Self-contained PnR script (normal2D) |
| `ECG_innovus.run.sh` | bash | — | Launcher: checks `PDK_ROOT`, creates `impl/ log/ RPT/`, runs `innovus -execute` that sources the script inside `catch`; exits 1 if the script stops on an error |
| `ECG_icc2.tcl` | Synopsys ICC2 | `point_scalar_mult` (ECG) | Self-contained PnR script (normal2D) |
| `ECG_icc2.run.sh` | bash | — | Launcher for ICC2 |
| `OpenPiton_innovus.tcl` | Cadence Innovus | `tile` (OpenPiton) | Self-contained PnR script (normal2D), 28-macro floorplan |
| `OpenPiton_innovus.run.sh` | bash | — | Launcher for OpenPiton + Innovus |
| `OpenPiton_innovus.pin.tcl` | — | `tile` | IO-pin placement in **Innovus syntax** (`moveGroupPins`). Rename to `tile.pin.tcl` before the run. |
| `OpenPiton_1GHz.sdc` | SDC | `tile` | Reference 1 GHz constraints used for the OpenPiton Innovus validation run. Rename to `tile.sdc` before the run. |
| `OpenPiton_icc2.tcl` | Synopsys ICC2 | `tile` (OpenPiton) | Self-contained PnR script (normal2D), 28-macro floorplan |
| `OpenPiton_icc2.run.sh` | bash | — | Launcher for OpenPiton + ICC2 |
| `OpenPiton_icc2.pin.tcl` | — | `tile` | IO-pin placement in **ICC2 syntax** (`set_individual_pin_constraints`). Rename to `tile.pin.tcl` before the run. |
| `OpenPiton_FloorPlan.def` | — | `tile` | Pre-placed locations for the 28 SRAM macros in the 333.102 µm × 401.640 µm floorplan. Rename to `impl/FloorPlan.def` before the run. |

The OpenPiton Innovus setup uses the script, launcher, pin file, floorplan DEF,
and reference SDC listed above.

---

## 2. Requirements

### Tools (versions tested in this release)

| Tool | Version | Notes |
|---|---|---|
| Cadence Innovus | 25.11-s102_1 | Older 23.x+ should work; not tested |
| Synopsys IC Compiler II | X-2025.06-SP2 | Older 2024.x+ should work; not tested |

### PDK

- **SCCAD 3 nm GAA FSPR PDK** (Front-Side Power Rail variant). FSPR_RVT is the configuration sanity-verified in this release. FSPR_LVT uses the same scripts with an LVT `PDK_ROOT` (see "LVT" below); it is not tested in this release.

Expected PDK layout under `$PDK_ROOT/`:

```
$PDK_ROOT/
├── 2d_tech_lef/                  # Tech LEF (Innovus)
├── 2d_lef/                       # Standard-cell LEF (Innovus)
├── 2d_db/                        # Liberty .lib (Innovus) and .db
├── 2d_tch/                       # QRC techfile + layermap (Innovus)
├── 2d_ndm/                       # Standard-cell NDM (ICC2)
├── 2d_tf/                        # Technology file .tf (ICC2)
├── 2d_tluplus/                   # TLU+ parasitics (ICC2)
└── openpiton_mem_L3_256k/        # OpenPiton SRAM hard macros (only needed for OpenPiton)
    ├── 2d_hard_lef/              # SRAM LEF (Innovus)
    ├── 2d_hard_lib/              # SRAM Liberty (Innovus)
    └── 2d_hard_ndm/              # SRAM NDM (ICC2)
```

Innovus reads `2d_tech_lef`, `2d_lef`, `2d_db` and `2d_tch`. ICC2 reads `2d_ndm`, `2d_tf` and `2d_tluplus`. The scripts derive these paths from `PDK_ROOT`; see §4 if your PDK uses a different directory layout.

### Build `PDK_ROOT` from this repository

The repository does not keep the files in this layout. The script `scripts/setup_pdk_root.sh` (at the repository root) builds the layout. It copies the Front-side files from `PnR-Cadence/Front-side Version/`, `PnR-Synopsys/Front-side Version/` and `openpiton_mem_L3_256k/` into the directory that you give. It does not make symbolic links. You can run it from any directory.

```bash
cd /path/to/USC-3N-2D
# The .db Liberty file and the SRAM NDMs are stored with Git LFS:
git lfs pull --include="PnR-Synopsys/Front-side Version/LIB_DB/*.db,openpiton_mem_L3_256k/2d_hard_ndm/**"
scripts/setup_pdk_root.sh /path/to/sccad_fspr
export PDK_ROOT=/path/to/sccad_fspr
```

The script prints each file and directory that it creates. It stops with an error if a source file is still a Git LFS pointer, or if a destination subdirectory exists and is not empty. If the repository has no `openpiton_mem_L3_256k/2d_hard_ndm/`, the script skips it and prints a note. ICC2 OpenPiton runs then need `HARDNDM` (see §4).

**LVT.** The default is RVT. To use LVT, build a separate `PDK_ROOT` with the `lvt` argument:

```bash
git lfs pull --include="PnR-Synopsys/Front-side Version/LIB_DB/*.db,openpiton_mem_L3_256k/2d_hard_ndm/**"
scripts/setup_pdk_root.sh /path/to/sccad_fspr_lvt lvt
export PDK_ROOT=/path/to/sccad_fspr_lvt
```

This copies the LVT Liberty (`*_lvt_nldm.lib`, `*_lvt_nldm.db`) to `2d_db` and the LVT NDM (`PnR-Synopsys/Front-side Version/NDM_LVT/`) to `2d_ndm`. The tie and filler add-on files (`*_tiefill.*`) and all other files are the same as for RVT. Do not put RVT and LVT files in one `PDK_ROOT`: the scripts load every Liberty file in `2d_db` and every NDM in `2d_ndm`, and the RVT and LVT libraries have the same cell names. For ICC2 only, you can also keep an RVT `PDK_ROOT` and set `NDM_DIR` to a directory that contains only the LVT NDM, for example `export NDM_DIR="/path/to/USC-3N-2D/PnR-Synopsys/Front-side Version/NDM_LVT"` (ICC2 accepts paths with spaces). The NDM contains the LVT timing.

**Paths with spaces.** Innovus cannot read a LEF or Liberty file whose path contains a space. This is also true through a symbolic link, because Innovus reads the real path. In this case the Innovus scripts stop with an `[ERROR]` message. Thus, for Innovus, use a `PDK_ROOT` path without spaces. Do not point `PDK_ROOT`, or symbolic links in it, into the repository: the repository directories contain spaces (`Front-side Version`). The ICC2 scripts accept PDK paths with spaces.

### Sample design inputs

The scripts read fixed input file names from the run directory. The repository includes sample inputs for both designs. Copy them to the run directory with the names below. §3, Step 2 gives the commands.

| Design | File name that the script reads | Source for Innovus | Source for ICC2 |
|---|---|---|---|
| ECG | `point_scalar_mult.netlist.v` | `Sample Designs/PnR Sample-Cadence/ecg/ecg.netlist.v` | `Sample Designs/PnR Sample-Synopsys/ecg/ecg.netlist.v` |
| ECG | `point_scalar_mult.sdc` | `Sample Designs/PnR Sample-Cadence/ecg/ecg.sdc` | `Sample Designs/PnR Sample-Synopsys/ecg/ecg.sdc` |
| OpenPiton | `tile.netlist.v` | `Sample Designs/PnR Sample-Cadence/openpiton/tile.netlist.v` | `Sample Designs/PnR Sample-Synopsys/openpiton/tile.netlist.v` |
| OpenPiton | `tile.sdc` | `PnR-Cadence/Front-side Version/Runfiles/OpenPiton_1GHz.sdc` | `Sample Designs/PnR Sample-Synopsys/openpiton/tile.sdc` |
| OpenPiton | `tile.pin.tcl` | `PnR-Cadence/Front-side Version/Runfiles/OpenPiton_innovus.pin.tcl` | `PnR-Synopsys/Front-side Version/Runfiles/OpenPiton_icc2.pin.tcl` |
| OpenPiton | `impl/FloorPlan.def` | `PnR-Cadence/Front-side Version/Runfiles/OpenPiton_FloorPlan.def` | `PnR-Synopsys/Front-side Version/Runfiles/OpenPiton_FloorPlan.def` |

To run your own netlist, give it and its SDC the same file names.

---

## 3. Usage

### Step 1 — set environment

```bash
# PDK_ROOT made by scripts/setup_pdk_root.sh (see §2). No spaces in the path for Innovus.
export PDK_ROOT=/path/to/sccad_fspr
# Optionally source your Cadence / Synopsys setup so innovus / icc2_shell are on PATH:
# source /tools/software/cadence/setup.sh
# source /tools/software/synopsys/setup.sh
```

### Step 2 — assemble a run directory

Use one run directory for each tool and design. The commands below copy the
script, the launcher and the sample inputs from a clone of this repository.
They also give the inputs the file names that the scripts read.

```bash
REPO=/path/to/USC-3N-2D
CAD="$REPO/PnR-Cadence/Front-side Version/Runfiles"
SNP="$REPO/PnR-Synopsys/Front-side Version/Runfiles"
SAMPLES="$REPO/Sample Designs"
mkdir my_run && cd my_run
```

ECG with Innovus:

```bash
cp "$CAD/ECG_innovus.tcl" "$CAD/ECG_innovus.run.sh" .
cp "$SAMPLES/PnR Sample-Cadence/ecg/ecg.netlist.v" ./point_scalar_mult.netlist.v
cp "$SAMPLES/PnR Sample-Cadence/ecg/ecg.sdc"       ./point_scalar_mult.sdc
```

ECG with ICC2:

```bash
cp "$SNP/ECG_icc2.tcl" "$SNP/ECG_icc2.run.sh" .
cp "$SAMPLES/PnR Sample-Synopsys/ecg/ecg.netlist.v" ./point_scalar_mult.netlist.v
cp "$SAMPLES/PnR Sample-Synopsys/ecg/ecg.sdc"       ./point_scalar_mult.sdc
```

OpenPiton with Innovus (1 GHz reference setup):

```bash
cp "$CAD/OpenPiton_innovus.tcl" "$CAD/OpenPiton_innovus.run.sh" .
cp "$SAMPLES/PnR Sample-Cadence/openpiton/tile.netlist.v" .
cp "$CAD/OpenPiton_1GHz.sdc"        ./tile.sdc
cp "$CAD/OpenPiton_innovus.pin.tcl" ./tile.pin.tcl
mkdir -p impl
cp "$CAD/OpenPiton_FloorPlan.def"   ./impl/FloorPlan.def
```

OpenPiton with ICC2:

```bash
cp "$SNP/OpenPiton_icc2.tcl" "$SNP/OpenPiton_icc2.run.sh" .
cp "$SAMPLES/PnR Sample-Synopsys/openpiton/tile.netlist.v" .
cp "$SAMPLES/PnR Sample-Synopsys/openpiton/tile.sdc"       .
cp "$SNP/OpenPiton_icc2.pin.tcl"    ./tile.pin.tcl
mkdir -p impl
cp "$SNP/OpenPiton_FloorPlan.def"   ./impl/FloorPlan.def
```

The OpenPiton Innovus setup uses a fixed 333.102 µm × 401.640 µm die,
0.70 standard-cell density, and the front-side `M1`–`M8` routing stack. The
floorplan DEF and Innovus pin file are a matched pair; update both if the die
geometry changes.

### Step 3 — run

```bash
bash ECG_innovus.run.sh
# or
bash ECG_icc2.run.sh
bash OpenPiton_innovus.run.sh
bash OpenPiton_icc2.run.sh
```

### Step 4 — expected outputs

| Output | Tool | Description |
|---|---|---|
| `impl/normal2D*.enc[.dat]` | Innovus | Per-stage encrypted database checkpoints (place / preCTS / postCTS / route) |
| `impl_normal2D/normal2D/design_label.{place,postCTS,route}/` | ICC2 | Per-stage NDM checkpoints |
| `RPT/PR.*` | Innovus | Post-route timing, power, DRV reports |
| `<design>.{pin.layer, pin.loc, pin.tcl, scaled.cts}` | both | Final pin placement and CTS snapshot |
| `<design>.def`, `out.flat`, `<design>.spef.gz` | both | Routed DEF, flat instance dump, post-route parasitics |
| `innovus.normal2D.log` / `icc2.normal2D.log` | both | Tool log (mirrored on stdout via `tee` for Innovus) |
| `normal2D.analysis.summary.rpt.gz` (Innovus) / `normal2D.logging` (ICC2) | both | Headline summary file |

Typical wall-clock on a 128-core host: ECG_innovus ≈ 2 h, ECG_icc2 ≈ 40 min, OpenPiton_innovus ≈ 2.5 h, OpenPiton_icc2 ≈ 2.5 h.

---

## 4. Configuration

### Required environment variable

| Name | Required | Description |
|---|---|---|
| `PDK_ROOT` | yes | Root directory of the SCCAD-Lab PDK (e.g. `/path/to/sccad_fspr`). All other PDK paths derive from this. |

### Internally-derived variables (set by the script)

All four scripts set the tool-specific path variables from `PDK_ROOT`. A script sets a variable only when it is not already set in the environment. You do **not** need to set these unless your PDK uses a non-default directory layout.

| Variable | Tool | Default value |
|---|---|---|
| `TECHLEF_DIR` | Innovus | `$PDK_ROOT/2d_tech_lef` |
| `MACROLEF_DIR` | Innovus | `$PDK_ROOT/2d_lef` |
| `MACROLIB_DIR` | Innovus | `$PDK_ROOT/2d_db` |
| `TCH_DIR` | Innovus | `$PDK_ROOT/2d_tch` |
| `CAPTBL_DIR` | Innovus | optional; only needed if your PDK ships captbl files |
| `HARDMACROLEF_DIR` | Innovus | `$PDK_ROOT/openpiton_mem_L3_256k/2d_hard_lef` (OpenPiton only) |
| `HARDMACROLIB_DIR` | Innovus | `$PDK_ROOT/openpiton_mem_L3_256k/2d_hard_lib` (OpenPiton only) |
| `NDM_DIR` | ICC2 | `$PDK_ROOT/2d_ndm` |
| `TF_DIR` | ICC2 | `$PDK_ROOT/2d_tf` |
| `TLU_DIR` | ICC2 | `$PDK_ROOT/2d_tluplus` |
| `MACRODB_DIR` | ICC2 | `$PDK_ROOT/2d_db` |
| `HARDNDM` | ICC2 | `$PDK_ROOT/openpiton_mem_L3_256k/2d_hard_ndm` (OpenPiton only) |
| `build_name` | both | `point_scalar_mult` (ECG) / `tile` (OpenPiton). Controls input filenames. |

To override one of the path variables, export it **before** you start the launcher. The script uses the value that you set. `build_name` is fixed in each script and is not read from the environment. The OpenPiton defaults for `HARDMACROLEF_DIR`, `HARDMACROLIB_DIR` and `HARDNDM` are used only when that directory exists. At start-up, each script prints one `[INFO]` line per path variable with its value and its source (`from env` or `from PDK_ROOT`), or says that it is not set, so that a stale shell variable is visible.

### Example: override SRAM library path for OpenPiton

```bash
export PDK_ROOT=/path/to/sccad_fspr
export HARDMACROLEF_DIR=/path/to/my_sram_lef
export HARDMACROLIB_DIR=/path/to/my_sram_lib
bash OpenPiton_innovus.run.sh
```

---

## 5. Tested Configurations

The sanity runs in this release used the **FSPR_RVT** PDK variant on a 128-core Linux x86_64 host. Tool versions: Innovus 25.11-s102_1, IC Compiler II X-2025.06-SP2.

| Variant | Innovus | ICC2 |
|---|---|---|
| FSPR_RVT | **bit-exact match** to original pre-consolidation runs (WNS, TNS, density, instance count, power all identical) | structural metrics within ≤ 2.4 % (wirelength, cells, utilization, power); final WNS / TNS drifted within ICC2's intrinsic placement non-determinism — see VERIFICATION_REPORT §5 |
| FSPR_LVT | should work; not tested in this release | should work; not tested in this release |
| BPR_LVT / BPR_RVT | not supported in this release (BS-CDN code paths stripped) | not supported in this release |

Detailed per-script QoR is in `VERIFICATION_REPORT.md`.

---

## 6. Known Limitations

1. **FSPR-only.** The scripts hardcode the FSPR layer stack (`M1..M8`) and contain no backside-route range. BPR-variant support requires re-introducing the BS-CDN code paths that were intentionally stripped during consolidation.
2. **`finalTiming` STAGE not included.** Only the `normal2D` flow is in this release. To produce post-route signoff timing reports from the saved database, re-open `impl/normal2D.enc` (Innovus) or `impl_normal2D/.../design_label.route` (ICC2) and run `report_timing` / `report_power` manually.
3. **OpenPiton has a few minor pre-existing DRCs.** Both the consolidated and original pre-consolidation runs report 4 × `max_cap` and 5 × `max_tran` violations (worst −0.005 ps). These are intrinsic to the tile floorplan + SRAM placement and are not introduced by this script set. A final `optDesign -postRoute -drv` pass would clean them; the release scripts do not run it.
4. **OpenPiton pin files are tool-specific.** Use `OpenPiton_innovus.pin.tcl` with Innovus only, `OpenPiton_icc2.pin.tcl` with ICC2 only. The ICC2 script wraps the `source` call in `catch`, so a syntax mismatch will not abort the run — it will fall back to `place_pins -self`, which gives a reasonable but different IO placement.
5. **ICC2 is not bit-deterministic.** Re-running `ECG_icc2.tcl` will not produce identical WNS / TNS numbers each time; structural QoR (wirelength, cells, power) will be stable within ≤ 2 %. See `VERIFICATION_REPORT.md` §5.5.
6. **Innovus cannot read PDK files from a path with spaces.** This is a tool limitation, also through symbolic links. The Innovus scripts stop with an `[ERROR]` message. Use `scripts/setup_pdk_root.sh` to copy the files to a path without spaces (§2). ICC2 accepts PDK paths with spaces.

---

## 8. Acknowledgements

See top-level `ACKNOWLEDGEMENTS.md` (provided separately with the full release bundle) for SCCAD-Lab contributors and academic acknowledgements.

---

## 9. Contact / Reporting issues

Please file issues or questions through the SCCAD-Lab release contact (forthcoming on the public release page). Verification artifacts and per-run logs from the sanity tests are preserved on the lab cluster and may be requested for reproducibility cross-checks.
