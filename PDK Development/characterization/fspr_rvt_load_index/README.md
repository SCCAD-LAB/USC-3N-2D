# FSPR RVT per-cell load index and max_capacitance (v1.2.0)

These scripts set the per-cell load index (`index_2`) and the output pin
`max_capacitance` of the FSPR RVT Liberty library
(`3nm_GAA_FSPR_rvt_nldm.lib`).

## Validity limit

`max_transition` is 160 ps. It is the last input-slew index point (`index_1`).
It is the characterization validity limit of the library. Do not use the
tables above 160 ps.

## Load index rule

1. Base load index: `0.36 0.72 1.44 2.88 5.76 11.52 23.04` fF.
2. For each output timing arc, use the slowest input-slew row (160 ps).
   Take the point-wise maximum of `rise_transition` and `fall_transition`.
   `C160` is the load where this maximum is 160 ps.
   - Inside the table: linear interpolation.
   - Beyond the table: linear extrapolation from the last load point. Use the
     larger result of two slopes: the last two points of the 160 ps row, and
     the last two points of the 2.5 ps row.
3. Cell `C160` = maximum over all output arcs. Every arc must reach 160 ps
   inside the table.
4. Cell index = `k` x base index. `k` is the smallest value in
   `1, 1.5, 2, 3, 4, 6, 8, 12, 16, 24, 32` with `23.04 x k >= 1.3 x C160`.
   `k` is never less than 1. Weak cells keep the base index.
5. After characterization, each arc is checked again on the new table. It must
   reach 160 ps inside the table, with the last load point at least 1.2 x
   `C160`. All 57 cells passed with the first `k`.

The `k` values came from the v1.1.0 Liberty (`scale_rule.py`):

| k | index_2 (fF) | Cells |
| --- | --- | --- |
| 1 | 0.36, 0.72, 1.44, 2.88, 5.76, 11.52, 23.04 | AOI21x1, AOI22x1, AOI31x1, AOI221x1, AOI222x1, AOI311x1, INVx1, MUX2x1, NAND2x1, NAND3x1, NAND3x2, NAND4x1, NOR2x1, NOR3x1, NOR3x2, NOR4x1, OAI21x1, OAI22x1, OAI31x1, OAI221x1, OAI222x1, OAI311x1, XNOR2x1, XNOR3x1, XOR2x1, XOR3x1 |
| 1.5 | 0.54, 1.08, 2.16, 4.32, 8.64, 17.28, 34.56 | AND2x1, AND3x1, AND4x1, BUFx1, DFFHx1, DFFHQNx1, DHLx1, NAND2x2, NOR2x2, OR2x1, OR3x1, OR4x1 |
| 2 | 0.72, 1.44, 2.88, 5.76, 11.52, 23.04, 46.08 | INVx2 |
| 3 | 1.08, 2.16, 4.32, 8.64, 17.28, 34.56, 69.12 | BUFx2, INVx3 |
| 4 | 1.44, 2.88, 5.76, 11.52, 23.04, 46.08, 92.16 | BUFx3, INVx4 |
| 6 | 2.16, 4.32, 8.64, 17.28, 34.56, 69.12, 138.24 | BUFx4, BUFx5, INVx5, INVx6, INVx7 |
| 8 | 2.88, 5.76, 11.52, 23.04, 46.08, 92.16, 184.32 | BUFx6, BUFx7, BUFx8, INVx8, INVx10 |
| 12 | 4.32, 8.64, 17.28, 34.56, 69.12, 138.24, 276.48 | BUFx10, INVx12, INVx14, INVx16 |

Templates are named `delay_template_7x7_x<k>` and `power_template_7x7_x<k>`
(`x1p5` for k = 1.5). The `x1` templates are the v1.1.0 templates.

## max_capacitance rule

Output pin `max_capacitance` = min(0.9 x `C160`, last `index_2` point).
Here `C160` is the minimum over the arcs of the pin (worst arc), from the new
tables, with linear interpolation.

## Characterization

Only `index_2` changed. The simulator settings, netlists, model card, slew
index and thresholds are the same as in the v1.1.0 characterization (Liberate,
built-in SKI simulator, one cell per run). A replay of the v1.1.0 settings
with the v1.1.0 index gave cell groups identical to the v1.1.0 Liberty for
`INVx1` and `DFFHQNx1`. Cells with k = 1 are identical to v1.1.0 except
`max_capacitance`. Input pin capacitance of rescaled cells changes by at most
0.9 % (`BUFx10`), because Liberate measures it during the delay simulations.

## Files

| File | Role |
| --- | --- |
| `scale_rule.py` | `C160` and `k` per cell from an existing Liberty |
| `make_cell_run.py` | Write the one-cell Liberate script with the scaled index |
| `merge.py` | Merge the per-cell Liberty files, set `max_capacitance`, write an old/new comparison |
| `libparse.py` | Small Liberty reader used by the scripts |

`make_cell_run.py` expects the v1.1.0 characterization inputs (`NETLIST/<cell>.spf`
and `MODEL/3nm_GAA_FSPR_RVT_v1_v110_with_rvt.sp`) in its source directory.
These inputs are not in this repository.
