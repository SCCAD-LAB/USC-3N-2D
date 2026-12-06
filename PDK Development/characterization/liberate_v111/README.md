# Liberate v111 characterization scripts

Scripts to re-characterize **one** standard cell with Cadence Liberate and
Spectre 25.10, using a **native Spectre** BSIM-CMG v111 card.

This directory does **not** replace the released Liberty files, and the
released Liberty files were not produced by this example. It does not include
GDS, a 57-cell flow, or a new library.

## Files

| File | Role |
| --- | --- |
| `recharacterize_cell.py` | Point `run.tcl` at a new work directory and optionally run Liberate for one cell |
| `hspice_to_spectre_native.py` | Syntax-only HSPICE `LEVEL=72` `.MODEL` to Spectre `bsimcmg` adapter. No fitting |
| `example_fspr_INVx1/` | FSPR INVx1 example: `run.tcl`, `cells.sp` (DSPF), `model_native.scs` |
| `fspr_tiefill/` | Inputs of the FSPR TIEHIx1/TIELOx1 tie-cell Liberty (see its `README.md`) |

The example uses the FSPR **RVT** card (`PDK Development/Front-side Version/MODEL/3nm_GAA_FSPR_RVT.sp`)
and a DSPF extracted from the 144 nm FSPR layout (`PDK Development/Front-side Version/GDS`).

Example SHA256 (first 16 hex digits):

- `example_fspr_INVx1/cells.sp`: `47af6d302dc8b05f`
- `example_fspr_INVx1/model_native.scs`: `89aa7d86b6c33aef`
- `example_fspr_INVx1/run.tcl`: `088e9bd198505e1b`

## Requirements

- Python 3.8 or later
- Cadence Liberate
- Spectre **25.10** (or a later version that accepts native `bsimcmg` version `111.21`)

Spectre 23.1 rejected the HSPICE `LEVEL=72` v111 cards. Do not convert the
cards back to a v110 deck for this flow.

## Prepare one cell (no Liberate run)

`example_fspr_INVx1/run.tcl` has the placeholders `<SPECTRE>` and `<WORK>`.
Do not run it directly. The driver rewrites these five lines into `--work`:
`extsim_cmd`, `extsim_deck_dir`, `extsim_model_include`, `read_spice` and
`write_library`. With `--threads N`, it also sets `char_library -thread N`.
It stops with an error if `run.tcl` has another absolute or `~` path, or uses
`source`, `exec`, `open` or `cd`. This is a simple text check, not a Tcl sandbox:
review any `run.tcl` you did not write. Relative `--spectre`/`--liberate` paths are
made absolute.

```bash
python3 recharacterize_cell.py \
  --inputs example_fspr_INVx1 \
  --work /path/to/new_work_dir \
  --spectre /path/to/spectre
```

`--work` must be a new directory. The driver writes:

- `run.tcl`: the rewritten copy
- `ORIGINAL_run.tcl`: the unmodified input
- `cells.sp`, `model_native.scs`
- `REPRODUCTION.json`: input hashes and the command

Add `--run` (and `--liberate /path/to/liberate`) to run Liberate after the
prepare step. The script returns the Liberate exit code, or 1 if Liberate
returns 0 without writing `candidate.lib`.

The simulator options in `run.tcl` (`extsim_option`, `extsim_tran_append`)
are the ones requested by this example. Check the Spectre logs in the work
directory for the options that were actually used.

## Convert a published HSPICE card

```bash
python3 hspice_to_spectre_native.py \
  "../../Front-side Version/MODEL/3nm_GAA_FSPR_RVT.sp" \
  /path/to/model_native.scs
```

The converter removes comments, drops `LEVEL` and the model-level `nf`, and
maps `version=111.2.1` to Spectre `111.21`. Values with an HSPICE scale
suffix are written as plain numbers (HSPICE `340M` is 0.34; Spectre would read
`M` as mega). Other values are copied unchanged. It stops with an error on a
card that is not `LEVEL=72`, a duplicate parameter, an unknown suffix, a line
that is not a `.` statement or `+` continuation, or text it cannot parse.

The RVT and LVT cards use the same model names (`NMOS_LVT`/`PMOS_LVT`).
Include only one card at a time.

## BPR or other cells

`example_fspr_INVx1/cells.sp` is an FSPR INVx1 DSPF. Do not reuse it for BPR
or for another cell. Extract a DSPF from that cell's layout, then convert the
v111 card for that flavor (FSPR or BPR).

## Not in this directory

- A full 57-cell Liberty
- GDS or OA layouts
- Per-cell `max_capacitance` changes
