# Liberate v111 characterization scripts

Scripts to re-characterize **one** standard cell with Cadence Liberate and
Spectre 25.10, using a **native Spectre** BSIM-CMG v111 card.

This directory does **not** replace the released Liberty files. It does not
include GDS, a 57-cell campaign, or a new library.

## Files

| File | Role |
| --- | --- |
| `recharacterize_cell.py` | Relocate host paths in `run.tcl` and optionally launch Liberate for one cell |
| `hspice_to_spectre_native.py` | Syntax-only HSPICE `.MODEL` → Spectre `bsimcmg` adapter. No fitting |
| `example_fspr_INVx1/` | FSPR INVx1 inputs actually used in [PR #12](https://github.com/SCCAD-LAB/USC-3N-2D/pull/12) |

Example SHA256 (first 16 hex digits):

- `example_fspr_INVx1/cells.sp` — `06bf4d20b8b7bb08`
- `example_fspr_INVx1/model_native.scs` — `89aa7d86b6c33aef`

## Requirements

- Cadence Liberate
- Spectre **25.10** (or later that accepts native `bsimcmg` version `111.21`)
- A Spectre license that can run `bsimcmg`

Spectre 23.1 rejected HSPICE `LEVEL=72` v111 cards. Do not convert the cards
back to a v110 deck for this flow.

## Prepare one cell (no Liberate launch)

Do **not** run `example_fspr_INVx1/run.tcl` directly. That file still has the
archived host paths from the original run. The Python driver rewrites only
those path lines into `--work`.

```bash
python3 recharacterize_cell.py \
  --inputs example_fspr_INVx1 \
  --work /tmp/liberate_invx1_prep \
  --spectre /path/to/spectre
```

`--work` must be a new directory. The driver writes:

- `run.tcl` — relocated copy
- `ORIGINAL_USED_RUN.tcl` — unmodified input
- `cells.sp`, `model_native.scs`
- `REPRODUCTION.json`

Add `--run` to launch Liberate after the prepare step.

## Convert a published HSPICE card

Published model cards in this repo are HSPICE `LEVEL=72`. Convert them before
Liberate:

```bash
python3 hspice_to_spectre_native.py \
  "../../Front-side Version/MODEL/3nm_GAA_FSPR_RVT.sp" \
  /tmp/model_native.scs
```

The converter drops `LEVEL` and model-level `nf`, and maps `version=111.2.1`
to Spectre `111.21`. Device parameters are not changed.

## BPR / other cells

`example_fspr_INVx1/cells.sp` is an FSPR INVx1 DSPF. Do not reuse it for BPR
or for another cell. Extract a matching DSPF from that cell's layout, then
point Liberate at the converted v111 card for that flavor (FSPR or BPR).

## Not in this PR

- Full 57-cell Liberty
- GDS or OA layouts
- Per-cell `max_capacitance` table changes
- A claim that BPR pin capacitance is fixed
