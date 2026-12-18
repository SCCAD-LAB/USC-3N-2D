# Measured table template (native BSIM-CMG v111)

These scripts make the RVT and LVT Liberty libraries of the FSPR and BPR
sets: the 57 original cells (`merge`) and the 18 cells added in v2.0
(section "Cells added in v2.0"). They replace the old table template with a template that
is derived from measurements of the cells themselves.

## The old template

The libraries up to v1.3.0 used one table template for all cells:

- `index_1` (input slew): 2.5, 5, 10, 20, 40, 80, 160 ps
- `index_2` (load): 0.36, 0.72, 1.44, 2.88, 5.76, 11.52, 23.04 fF
- `max_transition`: 160 ps

The original characterization setup labels these values as the "3nm node
set". They are the commented-out "7nm node set" (the ASAP7 template:
5 ps to 320 ps, 0.72 fF to 46.08 fF) divided by 2. The setup gives no reason
for the factor 2. v1.2.0 and v1.3.0 scaled `index_2` per cell (`rvt_load_index`),
but kept the slew index and the 160 ps limit.

## Flow

- Model: the published HSPICE cards (`MODEL/3nm_GAA_*_RVT.sp`, `*_LVT.sp`),
  converted to Spectre `bsimcmg` 111.21 by `../liberate_v111/hspice_to_spectre_native.py`
  (syntax only). No v110 card, no built-in Liberate simulator.
- Tools: Cadence Liberate 25.13 with Spectre 25.10 (`ski_enable 0`), one cell per
  run, through `../liberate_v111/recharacterize_cell.py`.
- Simulator settings: the same as `../liberate_v111/example_fspr_INVx1/run.tcl`
  (`method=gear2only reltol=1e-6 vabstol=1e-9 iabstol=1e-15`, `maxstep=2e-13`).
  Slew thresholds 10-90 %, delay thresholds 50 %. TT, 0.7 V, 25 C.

### Netlists (`netlists/`)

Both stacks use the per-cell StarRC DSPF set of the released RVT libraries
(the same files for FSPR and BPR, as in the released libraries). The set was
extracted from the earlier FSPR cell layouts. Only the comment lines with the
extraction file paths were removed, and `MUX2x1` is named `MUXI2x1`
(subcircuit and file name).

Known limits of this set:

- DFFHx1: in the layout and CDL, two NMOS and two PMOS gates connect to `CK`;
  in this netlist, one of each connects to the buffered clock (#88).
- BPR: the parasitics are those of the FSPR layouts, not of the BPR layouts.

The per-cell DSPFs extracted from the 144 nm GDS (the inputs of the PR #12
characterization) were checked and not used: every source/drain terminal has
two 30 kOhm resistors in parallel, so the drive is about 4.5x weaker than with
this set (FO4 output slew 88 ps instead of 16 ps). The PR #12 INVx1 result shows
the same weak drive.

`template_flow.py stage` binds the netlists to the card:

- `nmos_rvt`/`pmos_rvt` become the n and p model names of the card
  (the published RVT and LVT cards both use `NMOS_LVT`/`PMOS_LVT`).
- A 3-terminal device gets its bulk on the rail (VSS for n, VDD for p).
- The card uses `geomod=5`. In this mode Spectre does not use the instance
  `w`; the nanosheet width is the card parameter `wgaa`
  (FSPR 30 nm, BPR 20 nm). The standard nanosheet is drawn 0.03 um wide in all
  netlists. A device with another drawn width uses a copy of the card model
  with `wgaa` = card `wgaa` x w / 0.03 um. No other parameter changes. This
  applies to DFFHx1 (22 devices), DFFHQNx1 (14) and DHLx1 (6), drawn
  0.014 or 0.015 um, and to the new cells DFFHQNx2 and ICGx1, whose netlists
  are built from the netlists of these cells.

## Method

All numbers below come from `template_flow.py analyze` on a sweep run.
The analysis writes them, with the measured basis, to `template_<flavor>_<vt>.json`.

### 1. Sweep (measurement)

Each cell is characterized once on a wide grid (delay and pin capacitance only):

- input slew: 1, 4, 16, 64, 128, 256 ps
- load: 8 geometric points from 0.1 fF to 23.04 fF x max(1.5, 1.25 x drive)

Transitions between grid points are interpolated linearly (in slew and in load).

### 2. max_transition

`max_transition` is the characterization limit of the library and the
default design-rule limit in the PnR tools. It is one value for all libraries:
the `--max-transition` option of `analyze` (one variable). The measured basis
(RVT; the LVT values are within 10 %):

| Quantity | FSPR RVT | BPR RVT |
| --- | --- | --- |
| FO4 output slew of INVx1 (drives 4 x its input cap, input slew = output slew, mean of rise and fall) | 16.1 ps | 15.4 ps |
| Output transition at the FO4 point (4 INVx1 inputs, FO4 input slew), median of the x1 cells | 34.0 ps | 32.6 ps |
| Same, slowest cell | 58.8 ps (NOR4x1) | 56.8 ps (NOR4x1) |

Options that were compared:

| Option | Value | Basis | Effect (RVT) |
| --- | --- | --- | --- |
| A | 80 ps | 5 x FO4 slew; 8 % of a 1 GHz clock period; 1.4 x the slowest cell at FO4 | NOR4x1 max_capacitance 1.5 fF (BPR) to 2.1 fF (FSPR), about 5 INVx1 inputs |
| **B (used)** | **120 ps** | **about 8 x FO4 slew (7.5x FSPR, 7.8x BPR); 12 % of a 1 GHz clock period; 2 x the slowest cell at FO4** | **NOR4x1 2.4 fF (BPR) / 3.3 fF (FSPR), about 7 INVx1 inputs; INVx1 8.3 / 11.4 fF, about 25 INVx1 inputs** |
| C | 200 ps | 13 x FO4 slew; 20 % of a 1 GHz clock period | INVx1 13.9 / 19.0 fF; allows very slow nets |

- A common guideline for the data-net slew limit is 10 % to 20 % of the clock
  period. The OpenPiton sample uses a 1 GHz clock.
- B keeps the tables in the range where the cells are used, and the weakest
  gate can still drive a fanout of 4 plus wire. A makes the weak gates hard to
  use. C allows slow nets (larger short-circuit power and delay error).

To use another value, run `analyze` with another `--max-transition` and then
the final stage again. The sweep covers values up to 256 ps.

### 3. index_1 (input slew)

- Low end: the fastest output transition that any cell of the library makes,
  measured at the lowest load of the library (`index_2` low end, below) with the
  smallest swept input slew (1 ps), rounded down to 2 significant digits. The
  output transition grows with the input slew, so no cell drives a transition
  below this value into an input of the library.
- High end: `max_transition`.
- 7 points, geometric spacing, rounded to 3 significant digits.

No table is extrapolated in slew. `merge` checks this on the final tables and
stops with an error otherwise: the smallest output transition of every table is
at or above the `index_1` low end, and every output transition at a load up to
`max_capacitance` is at or below `max_transition`.

An earlier run took the low end from the point where input slew = output slew,
interpolated on the sweep grid. That value was 3 % to 6 % too high (for
example 1.4 ps instead of 1.333 ps for BPR RVT), and 2 to 5 of about 750 tables
per library fell below the index. The rule above replaced it.

### 4. index_2 (load), per cell

- Low end: the smallest input pin capacitance of the library in the sweep run,
  rounded down to 2 significant digits (one input pin is the smallest load a
  cell can drive). In the sweep, the DFFHx1/DFFHQNx1 `D` pins are the smallest.
  In the final libraries, Liberate reports a larger `D` capacitance (with the
  constraint arcs), and the smallest input pin capacitance is 0.43 fF (FSPR) and
  0.30 fF (BPR), so the low end is 0.7x the smallest input pin.
- High end: `C_mt` of the cell, rounded up to the next 2^(n/4) fF step
  (at most +19 %). `C_mt` is the load where max(rise, fall) output transition
  reaches `max_transition` at the `max_transition` input slew, from the sweep.
  It is the maximum over all timing arcs of the cell.
- Check on the final tables: the final `C_mt` of an output pin is 0.14 % lower
  to 1.15 % higher than the sweep value (all 228 output pins of the RVT and LVT
  libraries). If no timing arc of an output pin reaches `max_transition` inside
  the final table (only possible when `C_mt` is just below a 2^(n/4) step),
  `merge` stops. `analyze --bump <cells>` then moves the high end of these
  cells one step up, and only these cells are characterized again. This
  happened for FSPR RVT INVx10 and INVx14 and for FSPR LVT INVx6
  (`"bumped": true` in the template file).
- 7 points, geometric spacing, rounded to 4 significant digits.
- Cells with the same high end share one template
  (`delay_template_7x7_<high end in fF, "." -> "p">`).

The load range thus scales with the drive of the cell, as in the ASAP7
template (x1 0.72-46.08 fF, x2 1.44-92.16 fF), but each high end is measured.

### 4a. The rule for the index_2 high end (one rule, also for new cells)

1. Sweep the cell (`stage --stage sweep`, `run`).
2. `analyze` (function `analyze()` in `template_flow.py`): high end =
   `grid_ceil(C_mt)`, the smallest 2^(n/4) fF step at or above the sweep
   `C_mt`. No extra headroom factor.
3. Characterize the cell (`stage --stage final`, `run`) and `merge`.
4. `merge` (function `set_max_cap()`) stops with "no timing arc reaches
   max_transition inside the table; run analyze with --bump CELL" if an output
   pin stays below `max_transition` at its last load. Then run
   `analyze --bump CELL[,CELL...]` (high end = the next 2^(n/4) step,
   `"bumped": true` in the template file), stage and run only these cells
   again, and merge again.

`merge` also stops if any table needs slew extrapolation. A library that
passes `merge` thus satisfies both coverage rules.

### 5. max_capacitance

Output pin `max_capacitance` = min(0.9 x `C_mt,pin`, last `index_2` point),
from the final tables. `C_mt,pin` is the load where max(rise, fall) output
transition reaches `max_transition` at the `max_transition` input slew, for the
worst (minimum) timing arc of the pin that reaches it inside the table (arcs
that stay below `max_transition` have a larger load). This is the rule of v1.2.0 (#51) with the
new `max_transition`. The factor 0.9 keeps a margin to `max_transition`.

### 6. Constraint and power templates

- Setup, hold, recovery and removal: `constraint_template_7x7` with `index_1`
  on both axes. Both the data pin and the clock pin see slews from the same
  library range.
- Minimum pulse width: one-dimensional, `index_1`.
- Power: the delay template of the cell.

### 7. Library conventions

The same as main for each stack: cell base names (`MUXI2x1`; the
released libraries add `_<STACK>_<VT>`, see "Run it"), pins and functions
(checked against the reference Liberty), header style, units, thresholds and the
operating condition `PVT_0P7V_25C` (TT, 0.7 V, 25 C). Cell `area` = LEF SIZE
width x height.

## Results

The measured data of each library is in `template_<flavor>_<vt>.json` (`measured`).

| Library | FO4 slew INVx1 | Fastest transition | Smallest input cap | index_1 (ps) | index_2 low end | index_2 high ends |
| --- | --- | --- | --- | --- | --- | --- |
| FSPR RVT | 16.1 ps | 1.48 ps (INVx7) | 0.319 fF (DFFHx1/D) | 1.4, 2.94, 6.17, 13, 27.2, 57.1, 120 | 0.31 fF | 4.757 fF (NAND4x1) to 152.2 fF (INVx14) |
| BPR RVT | 15.4 ps | 1.33 ps (INVx7) | 0.226 fF (DFFHx1/D) | 1.3, 2.76, 5.88, 12.5, 26.6, 56.4, 120 | 0.22 fF | 3.364 fF (NOR4x1) to 128 fF (INVx16) |
| FSPR LVT | 14.9 ps | 1.33 ps (INVx7) | 0.332 fF (DFFHx1/D) | 1.3, 2.76, 5.88, 12.5, 26.6, 56.4, 120 | 0.33 fF | 4.757 fF (NOR4x1) to 152.2 fF (INVx14) |
| BPR LVT | 14.3 ps | 1.19 ps (INVx7) | 0.234 fF (DFFHx1/D) | 1.1, 2.4, 5.26, 11.5, 25.1, 54.9, 120 | 0.23 fF | 3.364 fF (NOR4x1) to 128 fF (INVx16) |

Load (fF) where the output transition reaches the given `max_transition` at that input slew:

| Library | max_transition | INVx1 | weakest pin | INVx16 |
| --- | --- | --- | --- | --- |
| FSPR RVT | 80 ps | 8.37 | 2.34 (NOR4x1) | 88.6 |
| FSPR RVT | 120 ps | 12.69 | 3.70 (NOR4x1) | 134.9 |
| FSPR RVT | 160 ps | 16.92 | 5.08 (NOR4x1) | 178.7 |
| FSPR RVT | 200 ps | 21.07 | 6.45 (NOR4x1) | 223.2 |
| BPR RVT | 80 ps | 6.15 | 1.70 (NOR4x1) | 70.8 |
| BPR RVT | 120 ps | 9.22 | 2.70 (NOR4x1) | 107.8 |
| BPR RVT | 160 ps | 12.33 | 3.69 (NOR4x1) | 144.2 |
| BPR RVT | 200 ps | 15.48 | 4.69 (NOR4x1) | 179.0 |
| FSPR LVT | 80 ps | 9.26 | 2.55 (NOR4x1) | 92.4 |
| FSPR LVT | 120 ps | 14.06 | 4.04 (NOR4x1) | 140.2 |
| FSPR LVT | 160 ps | 18.65 | 5.53 (NOR4x1) | 186.1 |
| FSPR LVT | 200 ps | 23.31 | 7.01 (NOR4x1) | 232.9 |
| BPR LVT | 80 ps | 6.75 | 1.85 (NOR4x1) | 74.2 |
| BPR LVT | 120 ps | 10.13 | 2.92 (NOR4x1) | 112.8 |
| BPR LVT | 160 ps | 13.58 | 4.00 (NOR4x1) | 150.6 |
| BPR LVT | 200 ps | 16.94 | 5.08 (NOR4x1) | 187.4 |

### Libraries

Compared with the v1.3.0 libraries (v110-converted card, old template). Delay: mean of all
`cell_rise`/`cell_fall` tables of a cell at 13 ps input slew and at the smallest load that is at least
1.4 fF and inside the load index of both libraries (1.4 fF for most cells; up to 4.32 fF for the
strongest cells, whose v1.3.0 index starts there). No extrapolation.

| Library | Input pin cap new/old (median) | INVx1 `A` cap new (old) | Delay new/old (median, range) | Leakage new/old (median) | `max_transition` |
| --- | --- | --- | --- | --- | --- |
| FSPR RVT | 1.13 | 0.462 fF (0.410 fF) | 1.04 (0.97-1.16) | 1.00 | 120 ps (160 ps) |
| BPR RVT | 0.36 | 0.323 fF (0.884 fF) | 0.67 (0.45-0.83) | 1.00 | 120 ps (160 ps) |

LVT compared with RVT (same stack, same netlists, same method; delay at 13 ps
and a load inside both load indexes): input pin cap 1.02x, delay 0.81x (FSPR
0.79-0.83, BPR 0.79-0.83), leakage 17x. INVx1 `A`:
FSPR LVT 0.473 fF, BPR LVT 0.330 fF (the earlier native v111 BPR LVT run, from
BPR-layout DSPFs, gave 0.330 fF). The checks below pass for the LVT libraries
too (smallest transition FSPR 1.33 ps, BPR 1.19 ps; largest at
`max_capacitance` 112.1 ps and 112.2 ps).

- BPR input pin capacitance: the v110-converted card gave about 2.8x the native
  v111 value (#19). With the native card, BPR is below FSPR (BPR `wgaa` 20 nm,
  FSPR 30 nm).
- Checks on the final libraries: every output transition in the tables is at or
  above the `index_1` low end (smallest: FSPR 1.48 ps, BPR 1.33 ps); at
  `max_capacitance` every output transition is at or below 120 ps (largest:
  FSPR 111.7 ps, BPR 111.6 ps). Library Compiler: 0 errors, 98 warnings, the
  same warning types as the v1.3.0 libraries.
- DFFHx1: the two RESET `removal_rising` groups are not in the libraries (all
  `inf`, Liberate LIB-52; see below). The v1.3.0 libraries had them from the
  earlier characterization setup.

## Run it

```bash
export LIBERATE_BIN=/path/to/liberate SPECTRE_BIN=/path/to/spectre   # Spectre 25.10 or later
F="PDK Development/characterization/v111_template/template_flow.py"
# 1. sweep
python3 "$F" stage --stage sweep --flavor bpr --vt rvt --work /path/sweep_bpr
python3 "$F" run --work /path/sweep_bpr --jobs 6 --threads 2
# 2. template (max_transition is the one variable)
python3 "$F" analyze --work /path/sweep_bpr --flavor bpr --vt rvt \
    --max-transition 120 --candidates 80,160,200 --date 2026-12-06 --out template_bpr_rvt.json
# 3. final characterization
python3 "$F" stage --stage final --flavor bpr --vt rvt --work /path/final_bpr --template template_bpr_rvt.json
python3 "$F" run --work /path/final_bpr --jobs 6 --threads 2
# 4. merge (areas from the LEF, interfaces checked against a reference Liberty)
python3 "$F" merge --work /path/final_bpr --template template_bpr_rvt.json \
    --reference "PnR-Cadence/Dual-side Version/LIB/3nm_GAA_BPR_rvt_nldm.lib" \
    --lef "PnR-Cadence/Dual-side Version/LEF/3nm_GAA_BPR_rvt.lef" \
    --name 3nm_GAA_BPR_rvt_nldm --out 3nm_GAA_BPR_rvt_nldm.lib --drop-inf-removal
```

Cell names: the characterization runs use the base names (`INVx1`; Liberate netlists, `cells.py`).
`merge` and `new_cells_add_to_lib.py` write the released names `<base>_<STACK>_<VT>`
(`INVx1_BPR_RVT`, stack and Vt from the template file) and add `threshold_voltage_group`
(`RVT` / `LVT`) to each cell (`liberty.release_cells`). They read the reference Liberty and the LEF
by base name. After a new library, copy it to the `PnR-*` trees and run
`scripts/build_std_db_ndm.sh` for the `.db` and NDM files.

`--vt lvt` selects the published LVT card. The same steps make the LVT libraries.

`merge` is deterministic: the same per-cell results give the same Liberty file
byte for byte (the header date comes from the template file).

DFFHx1: Liberate cannot find the RESET removal constraint (LIB-52: the search
range is exhausted, all values are `inf`). This is the same as in the earlier
native v111 LVT run. `merge --drop-inf-removal` removes these RESET removal
groups (only groups whose values are all `inf`; any other `inf` stops the merge).
All other DFFHx1 arcs, including the SET removal and both recovery arcs, are in
the library. Alternatively, run `stage --stage final --removal-only --cells DFFHx1`
and `run --cells DFFHx1_removal`; `merge` then takes the RESET removal tables from that run, after a
check that the SET removal tables (rise and fall constraint) of both runs agree
within 1 ps.

## Cells added in v2.0

18 cells are added to the FSPR and BPR RVT and LVT libraries: AND2x2,
AND2x4, AND3x2, OR2x2, OR2x4, OR3x2, NAND2x4, NOR2x4, AOI21x2, OAI21x2,
BUFx12, BUFx16, DFFHQNx2, HBx1, HBx2, HBx3, HBx4, ICGx1. They are in
`cells.py` as `NEW_CELLS` (Liberate pin roles in `DEFINE`). `CELLS` stays
the 57 cells that `merge` builds; the new cells are added to the merged
library in a second step.

Netlists: each new cell is made from copies of existing cells (see
`../../Front-side Version/GDS/README.md`). Its characterization netlist
`netlists/<CELL>.spf` has the netlists of its parts (the files in
`netlists/`, unchanged) and a top subcircuit that connects them as in the
layout (`../../Front-side Version/SCRIPTS/new_cells/make_netlists.py`). The
short M1 bridges and M2 straps between the parts are ideal wires.

Flow (the same models, simulator settings and rules as the 57 cells):

1. `stage --stage sweep` and `run` for the new cells (FSPR and BPR, RVT and
   LVT; `drive()` gives HBxN drive 1).
2. `new_cells_analyze.py`: index_2 per cell with the rule of
   section 4a, with `max_transition`, `index_1` and the lowest load of the
   library template (`template_<flavor>_<vt>.json`). These global values
   do not change. Result: `template_new_<flavor>_<vt>.json`.
3. `stage --stage final --cells <NEW_CELLS> --template
   template_new_<flavor>_<vt>.json`, `run`. No new cell needed `--bump`:
   every output pin reaches `max_transition` inside its table.
4. `merge` (57 cells, as above), then `new_cells_add_to_lib.py --lib
   <merged lib> --work <final run> --template template_new_<flavor>_<vt>.json
   --lef <cell LEF> --out <lib>`: adds the cells to the merged library,
   in name order after the 57 cells.
   `max_capacitance` (`set_max_cap()`), cell area (LEF SIZE) and the slew
   coverage check are the same as in `merge`. New table templates are
   added next to the existing ones. The 57 original cell groups do not
   change.

ICGx1: Liberate measures the tables and the setup/hold arcs of `EN` and
`SE` against the rising edge of `CK`, but writes no function for `GCLK`.
`icg_attrs.py` adds `clock_gating_integrated_cell :
"latch_posedge_precontrol"`, a `statetable ("CK EN SE", "IQ")` with the
internal pin `IQ`, `state_function : "CK * IQ"` on `GCLK` and the
`clock_gate_*_pin` attributes. Library Compiler derives the ICG type
`latch_posedge_precontrol`.

Reproduction: with the committed scripts and template files, `stage`
writes the same `run.tcl`, netlist and model files as the runs of the
committed libraries (72/72), `merge` gives the 57-cell libraries of
#108/#109 byte for byte, and `new_cells_add_to_lib.py` then gives the
committed `.lib` files byte for byte (all 10 copies). The released cell
names were added after this check; the naming step gives the committed
files from the libraries with base names (checked for all four libraries,
and `new_cells_add_to_lib.py` end to end on the 17 new cells other than
ICGx1; the Liberate runs were not repeated).

Checks: `new_cells_add_to_lib.py` passes for all four libraries (smallest
output transition of the new cells >= `index_1` low; transition at
`max_capacitance` <= 120 ps). Library Compiler: 0 errors; the warnings of
the new cells are the same kinds as those of the 57 cells.
