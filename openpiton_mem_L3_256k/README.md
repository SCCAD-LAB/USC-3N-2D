OpenPiton SRAM Macro Timing Views
=================================

This directory contains shared OpenPiton SRAM hard-macro collateral used by
the sample OpenPiton physical-design flows.

- `2d_hard_lef/`: LEF physical views for the OpenPiton SRAM macros.
- `2d_hard_lib/`: Liberty timing/power views for the OpenPiton SRAM macros.
- `2d_hard_ndm/`: IC Compiler II NDM reference libraries, one per SRAM macro
  (`<macro>.ndm`). `OpenPiton_icc2.tcl` loads all `*.ndm` files in this
  directory.

The NDM files are stored with Git LFS. Run `git lfs pull` to get them.

Building the NDMs
-----------------

Each NDM is built from the LEF and the Liberty file of the macro, with the
FSPR tech file `PnR-Synopsys/Front-side Version/TF/3nm_GAA_FSPR.tf`. The scale
factor is 20000, the same as the FSPR standard-cell NDM.

To rebuild them, put `lc_shell` (Library Compiler) and `lm_shell` (IC Compiler
II Library Manager) on your `PATH`, then run:

```bash
cd openpiton_mem_L3_256k
bash build_ndm.sh
```

The script does these steps:

1. `build_db.tcl` (`lc_shell`): compile each `.lib` file to a `.db` file.
2. `build_ndm.tcl` (`lm_shell`): for each macro, create a workspace with the
   FSPR tech file, read the LEF and the `.db`, run `check_workspace`, and write
   `<macro>.ndm` in the work directory.
3. After all 10 NDMs are built, replace `2d_hard_ndm/` with the new NDMs.

The script first checks that `lc_shell` and `lm_shell` are on `PATH`. If a
check or a step fails, the script prints an `ERROR:` message, exits with
status 1, and does not change `2d_hard_ndm/`.

`build_ndm.tcl` sets `lib.physical_model.block_all false` and
`lib.physical_model.preserve_metal_blockage true`. The frame view then keeps
the LEF OBS as is, the same as Innovus. With the default settings, the frame
view blocks the open strip along the pin edge of each macro, and it drops the
M4 OBS that extends above the top edge of `HD_1024X128M8B2` and
`HD_1024X32M8B2`. This caused many route shorts at the macro pins in ICC2.

The script uses a temporary work directory `build_ndm_work/` and removes it at
the end. Set `KEEP_WORK=1` to keep the logs and the `.db` files. If the script
fails, it keeps the work directory, so that you can read the logs. The `.db`
files are not stored in the repository, because the flows do not use them.
