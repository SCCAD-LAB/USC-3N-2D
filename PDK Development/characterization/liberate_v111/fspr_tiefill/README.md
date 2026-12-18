# FSPR TIEHIx1 / TIELOx1 Liberate inputs

Inputs for the tie-cell leakage in
`PnR-*/Front-side Version/LIB*/3nm_GAA_FSPR_rvt_tiefill.lib`.

| File | Content |
| --- | --- |
| `run.tcl` | Liberate script for both cells (`<SPECTRE>`/`<WORK>` placeholders, as in `example_fspr_INVx1`) |
| `cells.sp` | StarRC DSPF of both cells (FSPR nxtgrd, `XREF: NO`), from the ICV LVS run on `3nm_GAA_FSPR_144nm_tiefill.gds`. Devices are 4-terminal (bulk VSS/VDD) with the card model names |
| `model_native.scs` | `hspice_to_spectre_native.py` output for `Front-side Version/MODEL/3nm_GAA_FSPR_RVT.sp` |

Rerun (from `liberate_v111/`):

```bash
python3 hspice_to_spectre_native.py \
  "../../Front-side Version/MODEL/3nm_GAA_FSPR_RVT.sp" fspr_tiefill/model_native.scs
python3 recharacterize_cell.py --inputs fspr_tiefill --work /path/to/new_work_dir \
  --spectre /path/to/spectre --liberate /path/to/liberate --run
```

Result with Liberate 25.13 and Spectre 25.10: `function` "1" (TIEHIx1) and "0"
(TIELOx1); `cell_leakage_power` 5.52509e-06 pW and 4.25007e-07 pW.
For the released Liberty, `driver_type` and the `when` leakage groups that
Liberate writes were removed (as for the BPR tie cells), and the FILL cells
were added by hand (area only, leakage 0). The released cells are named
`<base>_FSPR_RVT` (`TIEHIx1_FSPR_RVT`) with `threshold_voltage_group : "RVT"`,
also by hand: Liberate writes the base names of `cells.sp`.
