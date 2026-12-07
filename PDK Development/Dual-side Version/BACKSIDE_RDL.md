# Backside RDL and pad (dual-side / BPR kit)

The dual-side (BPR) kit has a backside redistribution layer (RDL) and a pad
opening below `MB2`. Use them to connect the backside power grid to bumps.

All values on this page are **assumptions for a research kit**. They are not
data from a foundry. They are chosen from published backside power delivery
(BSPDN) work and from typical wafer-level RDL and micro-bump numbers (see
Sources).

## Stack (from the wafer backside surface up to MB2)

| Layer | Type | GDS layer/datatype | Thickness | Notes |
|---|---|---|---|---|
| `PASSRDL` | dielectric | – | 5.0 µm | Passivation, k = 3.2 (polyimide type). `BPAD` opens it. |
| `BRDL` in `PIRDL` | conductor (Cu) in dielectric | 125/0 | 2.0 µm | `BRDL` and `PIRDL` are at the same level. `BRDL` is the RDL and pad metal; `PIRDL` (k = 3.2) fills the space between `BRDL` lines. |
| `VRDL` | via MB2 -> BRDL | 124/0 | 0.40 µm | Via height = `ILDVB2` (0.08 µm, unchanged) + `ILDVRDL` (0.32 µm). |
| `ILDVRDL` | dielectric | – | 0.32 µm | k = 4.2 (oxide/nitride). |
| `BPAD` | drawn layer only | 126/0 | – | Pad opening in the passivation. Not a conductor. |

Pins: put text on `BRDL` with datatype 251 (125/251). Label datatype 20 is
also in the layer map.

## Electrical values

| Item | Value | Basis |
|---|---|---|
| `BRDL` resistivity | 0.020 Ω·µm (2.0 µΩ·cm), sheet R 0.010 Ω/sq | Plated Cu, bulk 1.7 µΩ·cm plus about 20 % for grain and barrier effects. ITF `RHO=0.020` (Ω·µm); ICT `resistivity 0.010` (the ICT keyword is sheet R in Ω/sq). |
| `BRDL` TCR | 3.9e-3 /°C | Cu. |
| `VRDL` resistance | 0.08 Ω per via (0.40 x 0.40 µm, 0.40 µm high) | Cu with barrier, effective resistivity about 0.03 Ω·µm. |

## Design rules (DRC deck `Include/sccad3nm.brdl.drc.rs`)

| Rule | Value |
|---|---|
| `VRDL.W.1` / `VRDL.W.2` | Via is a 0.40 x 0.40 µm square. |
| `VRDL.S.1` | Via spacing >= 0.40 µm. |
| `VRDL.EN.1` / `VRDL.EN.2` | Via fully inside `MB2`; `MB2` enclosure >= 0.04 µm (so `MB2` is >= 0.48 µm wide at a via). |
| `VRDL.EN.3` / `VRDL.EN.4` | Via fully inside `BRDL`; `BRDL` enclosure >= 0.50 µm. |
| `BRDL.W.1` / `BRDL.S.1` | Width >= 2.0 µm, spacing >= 2.0 µm (pitch 4.0 µm). |
| `BRDL.A.1` | Area >= 8.0 µm². |
| `BPAD.W.1` / `BPAD.S.1` | Pad opening width >= 15 µm, spacing >= 21 µm (36 µm pad pitch). |
| `BPAD.EN.1` / `BPAD.EN.2` | Pad opening fully inside `BRDL`; `BRDL` enclosure >= 2.0 µm. |

## Where the layers are defined

- Tech LEF (Cadence and Synopsys copies): `BRDL` (routing, vertical, pitch
  4.0 µm), `VRDL` (cut), via `MB2_BRDL` and via rule `VRDLGEN`. Both have the
  `BACKSIDE` property. `BPAD` is not in the LEF; draw it in GDS. The LEF has
  no `AREA` statement for `BRDL`, like the other routing layers in this tech
  LEF. The TF (`minArea = 8.0`) and the DRC deck (`BRDL.A.1`) have it.
- Synopsys TF (both copies): `VRDL` (124, `via0`), `BRDL` (125, `metal0`),
  `BPAD` (126) and contact code `MB2_BRDL`. The `metal0`/`via0` mask names keep
  all existing mask names unchanged.
- StarRC: `ITF/3nm_GAA_BPR.itf`, regenerated `3nm_GAA_BPR.nxtgrd` and
  `3nm_GAA_BPR.tluplus`.
- Quantus: `QRC/3nm_GAA_BPR.ict` has the new layers and `VRDL`. The
  `3nm_GAA_BPR.tch` file is **not** regenerated and does not have them. See
  "Quantus techfile" below.
- GDS layer map: `STD-CELLS/sccad_3nm.layermap`.
- DRC: `DRC/sccad3nm_main.drc.rs` (adds `MB2` 123 and the new layers).
- LVS: `LVS/ICV_3nm.rs` connects `BRDL`-`VRDL`-`MB2`, and `BRDL` text is a
  pin. The DRC and LVS decks do not yet connect `MB2` to `MB1`, `MBPR` or
  the front side.

## Quantus techfile

Techgen 24.1 and 25.1 (`Techgen -simulation`) both stop at the back-stack
step with `substrate layer 'SILICON' thickness 0`. In the `.ict`, `MB1` touches
the silicon (there is no dielectric between them), so the derived back-side
substrate has zero thickness. The same error occurs without the new layers.
Thus this is a problem of the existing stack, not of the RDL. The `.tch` stays
as it was, and the QRC layer map does not list `BRDL` or `VRDL`. Use StarRC
(nxtgrd or TLU+) for parasitics of the backside RDL.

## Sources

1. W. Hafez et al., "Intel PowerVia Technology: Backside Power Delivery for
   High Density and High-Performance Computing," Symp. VLSI Technology and
   Circuits, 2023. (Backside metal layers are few, thick and coarse; bumps move
   to the back side.)
2. A. Veloso et al., "Enabling logic with backside connectivity via n-TSVs and
   its potential as a scaling booster," Symp. VLSI Technology, 2021. (Backside
   metallization after wafer thinning and nTSV.)
3. "A Review of Polymer Dielectrics for Redistribution Layers in Interposers
   and Package Substrates," Polymers, vol. 15, 3895, 2023. (Polymer RDL with
   2/2 µm line/space; polyimide k about 3 to 3.6.)
4. Intel, "Foveros 2.5D" product brief, 2025. (36 µm micro-bump pitch.) This
   is a product brief, not a peer-reviewed paper. Use the pad pitch as an
   indicative value only.
