# RVT per-cell load index and max_capacitance

These scripts set the per-cell load index (`index_2`) and the output pin
`max_capacitance` of the FSPR RVT Liberty library
(`3nm_GAA_FSPR_rvt_nldm.lib`, v1.2.0, #48) and the BPR RVT Liberty library
(`3nm_GAA_BPR_rvt_nldm.lib`, v1.3.0, #39). Both libraries use the same rule
and the same scripts. The FSPR numbers are in the sections below. The BPR
numbers are in the section "BPR RVT (v1.3.0)". The FSPR and BPR LVT libraries
(v1.3.0) use the same rule and scripts. See the section "LVT (v1.3.0)".

This folder was `fspr_rvt_load_index` in v1.2.0. Links to v1.2.0 use that name.

## Validity limit

`max_transition` is 160 ps. It is the last input-slew index point (`index_1`).
It is the characterization validity limit of the library. Do not use the
tables above 160 ps.

## Terms

- `C160` of one timing arc: the load where max(`rise_transition`,
  `fall_transition`) is 160 ps in the 160 ps input-slew row. Linear
  interpolation between load points.
- `C160_table` of a cell: the **maximum** of `C160` over all output arcs of
  the cell. It sets `k`.
- `C160_pin` of an output pin: the **minimum** of `C160` over the arcs of that
  pin (worst arc). It sets `max_capacitance`.

## Load index rule

The cell index is `k` x base index, base = `0.36 0.72 1.44 2.88 5.76 11.52 23.04` fF.
`k` is a step of `1, 1.5, 2, 3, 4, 6, 8, 12, 16, 24, 32`.

A step `k` passes when, on the tables characterized with that `k`:
- every output arc reaches 160 ps inside the table, and
- the last load point `23.04 x k >= 1.3 x C160_table`.

Final `k` = the smallest step that passes on its own tables. `k` is never
less than 1, so weak cells keep the base index.

Procedure (what was run):
1. Start estimate `k0` from the v1.1.0 Liberty (`scale_rule.py`). Outside the
   v1.1.0 table, `C160` is extrapolated linearly from the last load point,
   with the larger result of two slopes (160 ps row and 2.5 ps row).
2. Characterize at `k0`. While the step does not pass, go one step up and
   characterize again.
3. While `k > 1` and the next lower step passes on its own run, take the
   lower step.

The procedure took 89 one-cell runs. Three cells moved from `k0`: INVx7 (6 to 8),
INVx10 (8 to 12) and BUFx6 (8 to 6). For every cell with `k > 1`, the next
lower step was characterized and failed. Final headroom (last point /
`C160_table`) is 1.33 to 4.09.

| k | index_2 (fF) | Cells |
| --- | --- | --- |
| 1 | 0.36, 0.72, 1.44, 2.88, 5.76, 11.52, 23.04 | AOI21x1, AOI22x1, AOI31x1, AOI221x1, AOI222x1, AOI311x1, INVx1, MUX2x1, NAND2x1, NAND3x1, NAND3x2, NAND4x1, NOR2x1, NOR3x1, NOR3x2, NOR4x1, OAI21x1, OAI22x1, OAI31x1, OAI221x1, OAI222x1, OAI311x1, XNOR2x1, XNOR3x1, XOR2x1, XOR3x1 |
| 1.5 | 0.54, 1.08, 2.16, 4.32, 8.64, 17.28, 34.56 | AND2x1, AND3x1, AND4x1, BUFx1, DFFHx1, DFFHQNx1, DHLx1, NAND2x2, NOR2x2, OR2x1, OR3x1, OR4x1 |
| 2 | 0.72, 1.44, 2.88, 5.76, 11.52, 23.04, 46.08 | INVx2 |
| 3 | 1.08, 2.16, 4.32, 8.64, 17.28, 34.56, 69.12 | BUFx2, INVx3 |
| 4 | 1.44, 2.88, 5.76, 11.52, 23.04, 46.08, 92.16 | BUFx3, INVx4 |
| 6 | 2.16, 4.32, 8.64, 17.28, 34.56, 69.12, 138.24 | BUFx4, BUFx5, BUFx6, INVx5, INVx6 |
| 8 | 2.88, 5.76, 11.52, 23.04, 46.08, 92.16, 184.32 | BUFx7, BUFx8, INVx7, INVx8 |
| 12 | 4.32, 8.64, 17.28, 34.56, 69.12, 138.24, 276.48 | BUFx10, INVx10, INVx12, INVx14, INVx16 |

Templates are named `delay_template_7x7_x<k>`, `power_template_7x7_x<k>` and
`passive_power_template_7x1_x<k>` (`x1p5` for k = 1.5). Only templates that a
cell uses are written. The `x1` templates are the v1.1.0 templates.

## max_capacitance rule

Output pin `max_capacitance` = min(0.9 x `C160_pin`, last `index_2` point),
from the final tables.

## Characterization

Only the delay/power load index changed. The simulator settings, netlists,
model card, slew index and thresholds are the same as in the v1.1.0
characterization (Liberate, built-in SKI simulator, one cell per run).

- Constraint and `min_pulse_width` simulations use a fixed output load of
  0.36 fF (`set_var constraint_output_load 0.36e-15`). This is the load that
  v1.1.0 used (Liberate default `min` = first `index_2` point). Without this
  setting, the constraints change with `k`. All constraint and
  `min_pulse_width` groups of DFFHx1, DFFHQNx1 and DHLx1 are identical to
  v1.1.0.
- A replay of the v1.1.0 settings with the v1.1.0 index gave cell groups
  identical to the v1.1.0 Liberty for `INVx1` and `DFFHQNx1`.
- Cells with k = 1 are identical to v1.1.0 except `max_capacitance`.
- Rescaled cells: delay and transition change by up to 1.06 % at the same
  slew and load point (re-simulation on the new load points). At 20 ps /
  5.76 fF (re-simulation and table interpolation), delay changes by up to
  1.3 % and transition by up to 1.4 % (`INVx12` fall_transition). Input pin
  capacitance (`capacitance`, `rise_capacitance`, `fall_capacitance`) changes
  by at most 0.9 % (`BUFx10`), and the lower bound of `capacitance_range` by
  up to 1.2 % (`INVx16`), because Liberate measures it during the delay
  simulations.

## BPR RVT (v1.3.0)

The rule, the procedure and the `max_capacitance` rule are the same as for
FSPR. The BPR replay uses the BPR v1.1.0 characterization settings:
`make_cell_run.py <src> <run> <cell> <k> bpr`. The BPR flow differs from the
FSPR flow only in the model card and the SKI options (`sim_method=gear`,
`sim_gmin=1e-15`, `sim_step=1e-15`).

- A replay of the v1.1.0 settings with the v1.1.0 index gave cell groups
  identical to the v1.1.0 Liberty for `INVx1` and `DFFHQNx1`.
- The procedure took 76 one-cell runs. Two cells moved from `k0`: INVx10
  (6 to 8) and INVx16 (8 to 12). For every cell with `k > 1`, the next lower
  step was characterized and failed. Final headroom (last point /
  `C160_table`) is 1.31 to 6.18.
- Constraint and `min_pulse_width` groups of DFFHx1, DFFHQNx1 and DHLx1 are
  identical to v1.1.0 (fixed `constraint_output_load` of 0.36 fF).
- DFFHx1 `removal_rising` from CK to RESET, `when "(!D * !SET)"` (2 timing
  groups): Liberate cannot characterize this arc with the BPR card and
  writes `inf`. In v1.1.0, these values were replaced after the Liberate run
  by the FSPR values x 1.3. `merge.py` keeps the v1.1.0 group for each timing
  group with `inf` values. The re-run DFFHx1 is identical to the v1.1.0
  Liberate output before that patch.
- Cells with k = 1 (38 cells) are identical to v1.1.0 except
  `max_capacitance`.
- Rescaled cells (19 INV/BUF cells): delay and transition change by up to
  0.43 % at the same slew and load point. At 20 ps / 5.76 fF, delay changes
  by up to 0.85 %. Input pin capacitance (`capacitance`, `rise_capacitance`,
  `fall_capacitance`) changes by at most 0.88 % (`BUFx10`). The lower bound
  of `capacitance_range` changes by up to 8 % (`INVx16`). Liberate takes this
  bound as the minimum over the delay simulations, so it depends on the load
  points.
- Cell `area` is not changed (0, see #15).

| k | index_2 (fF) | Cells |
| --- | --- | --- |
| 1 | 0.36, 0.72, 1.44, 2.88, 5.76, 11.52, 23.04 | AND2x1, AND3x1, AND4x1, AOI21x1, AOI22x1, AOI31x1, AOI221x1, AOI222x1, AOI311x1, BUFx1, DFFHx1, DFFHQNx1, DHLx1, INVx1, MUX2x1, NAND2x1, NAND2x2, NAND3x1, NAND3x2, NAND4x1, NOR2x1, NOR2x2, NOR3x1, NOR3x2, NOR4x1, OAI21x1, OAI22x1, OAI31x1, OAI221x1, OAI222x1, OAI311x1, OR2x1, OR3x1, OR4x1, XNOR2x1, XNOR3x1, XOR2x1, XOR3x1 |
| 1.5 | 0.54, 1.08, 2.16, 4.32, 8.64, 17.28, 34.56 | BUFx2, INVx2 |
| 3 | 1.08, 2.16, 4.32, 8.64, 17.28, 34.56, 69.12 | BUFx3, BUFx4, INVx3, INVx4 |
| 4 | 1.44, 2.88, 5.76, 11.52, 23.04, 46.08, 92.16 | BUFx5, INVx5, INVx6 |
| 6 | 2.16, 4.32, 8.64, 17.28, 34.56, 69.12, 138.24 | BUFx6, BUFx7, BUFx8, INVx7, INVx8 |
| 8 | 2.88, 5.76, 11.52, 23.04, 46.08, 92.16, 184.32 | BUFx10, INVx10, INVx12, INVx14 |
| 12 | 4.32, 8.64, 17.28, 34.56, 69.12, 138.24, 276.48 | INVx16 |

## LVT (v1.3.0)

`3nm_GAA_FSPR_lvt_nldm.lib` and `3nm_GAA_BPR_lvt_nldm.lib` use the same flow as
the RVT libraries of the same stack. The LVT flow differs from the RVT flow only
in the model card: the v110/geomod=2 converted LVT card. The netlists, SKI
options, slew index, thresholds and `constraint_output_load` (0.36 fF) are the
same. The LVT and RVT cards differ only in device parameters (`phig`, gate
overlap and fringe capacitances, `qmtcencv`). Use
`make_cell_run.py <src> <run> <cell> <k> fspr|bpr lvt` and
`merge.py <rvt.lib> <runs> <out.lib> <compare.md> lvt`.

- A replay with the original load index gave cell groups identical to the
  original LVT Liberate output for `INVx1`, `DFFHQNx1` and `DFFHx1` (FSPR and
  BPR; BPR `DFFHx1` with the `inf` values, see below).
- `merge.py ... lvt` takes the header, cell order and cell `area` from the RVT
  Liberty of the same stack. The library name is `*_lvt_nldm`. FSPR `area` is
  the LEF `SIZE` (as FSPR RVT). BPR `area` is 0 (as BPR RVT, #15).
- FSPR: 94 one-cell runs (2 runs crashed and ran again). One cell moved from
  `k0`: INVx3 (3 to 4). Final headroom 1.33 to 3.88.
- BPR: 79 one-cell runs. Four cells moved from `k0`: INVx6 (4 to 6), INVx10
  (6 to 8), INVx16 (8 to 12) and BUFx10 (12 to 8). Final headroom 1.32 to 5.91.
- For every cell with `k > 1`, the next lower step was characterized and
  failed.
- Cells with k = 1 are identical to the original LVT output except
  `max_capacitance` (and FSPR `area`). Constraint and `min_pulse_width` groups
  of DFFHx1, DFFHQNx1 and DHLx1 are identical to the original LVT output.
- BPR `DFFHx1` `removal_rising` from CK to RESET (2 timing groups, one with
  `when "(!D * !SET)"`): Liberate cannot characterize this arc with the BPR LVT
  card and writes `inf` (same as BPR RVT). `merge.py ... lvt` omits these two
  groups. No values are copied from another library. FSPR LVT `DFFHx1` has
  this arc.

| k | FSPR LVT cells | BPR LVT cells |
| --- | --- | --- |
| 1 | AOI21x1, AOI22x1, AOI31x1, AOI221x1, AOI222x1, AOI311x1, MUX2x1, NAND2x1, NAND3x1, NAND4x1, NOR2x1, NOR3x1, NOR3x2, NOR4x1, OAI22x1, OAI221x1, OAI222x1, OAI311x1, XNOR2x1, XNOR3x1, XOR2x1, XOR3x1 | AND2x1, AND3x1, AND4x1, AOI21x1, AOI22x1, AOI31x1, AOI221x1, AOI222x1, AOI311x1, BUFx1, DFFHQNx1, DHLx1, INVx1, MUX2x1, NAND2x1, NAND3x1, NAND3x2, NAND4x1, NOR2x1, NOR2x2, NOR3x1, NOR3x2, NOR4x1, OAI21x1, OAI22x1, OAI31x1, OAI221x1, OAI222x1, OAI311x1, OR2x1, OR3x1, OR4x1, XNOR2x1, XNOR3x1, XOR2x1, XOR3x1 |
| 1.5 | AND2x1, AND3x1, AND4x1, BUFx1, DFFHQNx1, DHLx1, INVx1, NAND3x2, NOR2x2, OAI21x1, OAI31x1, OR2x1, OR3x1, OR4x1 | DFFHx1, INVx2, NAND2x2 |
| 2 | DFFHx1, NAND2x2 | BUFx2 |
| 3 | BUFx2, INVx2 | BUFx3, INVx3, INVx4 |
| 4 | BUFx3, INVx3, INVx4 | BUFx4, INVx5 |
| 6 | BUFx4, BUFx5, INVx5, INVx6 | BUFx5, BUFx6, BUFx7, INVx6, INVx7, INVx8 |
| 8 | BUFx6, BUFx7, INVx7, INVx8 | BUFx8, BUFx10, INVx10, INVx12, INVx14 |
| 12 | BUFx8, BUFx10, INVx10, INVx12, INVx14, INVx16 | INVx16 |

The LVT `k` is often larger than the RVT `k`, because LVT cells are stronger.

## Files

| File | Role |
| --- | --- |
| `scale_rule.py` | `C160_table`, start estimate `k0` and the pass check |
| `make_cell_run.py` | Write the one-cell Liberate script with the scaled index (`fspr` or `bpr` flow, `rvt` or `lvt`) |
| `merge.py` | Merge the per-cell Liberty files, set `max_capacitance`, write an old/new comparison (`rvt` or `lvt`) |
| `libparse.py` | Small Liberty reader used by the scripts |

`make_cell_run.py` expects the v1.1.0 characterization inputs of the library
(`NETLIST/<cell>.spf` and `MODEL/3nm_GAA_FSPR_RVT_v1_v110_with_rvt.sp` or
`MODEL/3nm_GAA_BPR_RVT_v1_v110_with_rvt.sp`; LVT:
`MODEL/3nm_GAA_FSPR_tuned_v3_v110_with_rvt.sp` or
`MODEL/3nm_GAA_BPR_LVT_v1_v110_with_rvt.sp`) in its source directory.
These inputs are not in this repository.
