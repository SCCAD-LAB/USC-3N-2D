# Dual-side (BPR) standard-cell GDS

`3nm_GAA_BPR_120nm.gds` holds the 57 Dual-side (BPR, 5-track, 120 nm row)
standard cells. Each cell is one top structure. Structure names match the
MACRO names in `PnR-Cadence/Dual-side Version/LEF/3nm_GAA_BPR.lef`
(`MUX2x1` stays `MUX2x1`, the LEF FOREIGN name).

## Source

- Layouts: `../STD-CELLS/<cell>/layout/layout.oa` (the library tech is
  inside the library; no separate tech library is needed).
- Layer map: `../STD-CELLS/sccad_3nm.layermap` (unchanged).
- Tool: Cadence XStream Out (`strmout -library <lib> -view layout
  -layerMap sccad_3nm.layermap -case preserve -ignoreCurrentTimestamp`).
- Units: 1 um user unit, 0.00025 um database unit.

## Notes

- `M1 color3` shapes (DFFHQNx1: 6, DHLx1: 4) are not in the layer map. They
  are not written. Each one is fully covered by `M1 drawing`, so the M1
  geometry does not change.
- Each cell has a `BOUNDARY` (100/0) shape at (0,0)-(W,H), where W and H
  are the LEF SIZE. Exceptions: XNOR3x1 has no BOUNDARY shape in the source
  layout, and DHLx1 (see below).
- Gate, GCut, LIG and MBPR extend 9 nm past the cell edge in X and
  13 nm (12.5 nm for INVx1/2/3) past it in Y. This is the normal abutment
  overlap.

## Known mismatches with the LEF (not fixed here)

- DHLx1: the layout is 0.504 um wide. The LEF SIZE is 0.714 um.
- OAI21x1: the M1 pin shapes in the layout are 3 nm shorter than the LEF
  pin rectangles (for example A: layout y 0.045-0.098, LEF y 0.042-0.102).

# Tie and filler cells (add-on)

`3nm_GAA_BPR_120nm_tiefill.gds` holds six more Dual-side cells. They are in
separate files, so the 57-cell files above do not change.

| Cell | Width | Contents |
|------|-------|----------|
| TIEHIx1 | 0.084 um (2 CPP) | MN0 net0 net0 VSS (diode), MP0 H net0 VDD. Output `H` on M1. |
| TIELOx1 | 0.084 um (2 CPP) | MP0 net0 net0 VDD (diode), MN0 L net0 VSS. Output `L` on M1. |
| FILLx1/2/4/8 | 0.042/0.084/0.168/0.336 um | No devices. MBPR rails, well, Nselect/Pselect, dummy gates on each pitch, gate cut, BOUNDARY. |

- The TIE cells use the INVx1 rules: same rails, well, select, gate pitch,
  LISD/SDT/VBPR source ties, LIG/V0 gate contact and 12 nm M1.
- LVS source netlist: `3nm_GAA_BPR_tiefill.cdl` (device W = 30 nm, L = 12 nm,
  same as the other cell netlists).
- Generator: `../SCRIPTS/gen_bpr_tiefill_gds.py` (gdstk). It writes the
  same bytes each time.
- LEF: `PnR-Cadence/Dual-side Version/LEF/3nm_GAA_BPR_tiefill.lef`
  (FILL cells are `CLASS CORE SPACER`).
- Liberty: `PnR-Cadence/Dual-side Version/LIB/3nm_GAA_BPR_rvt_tiefill.lib`.

Note: FILLx1 is 42 nm wide. Alone, its Nselect/Pselect is narrower than the
84 nm minimum (Nsel.2/Psel.2). When it abuts other cells, the select merges
with its neighbors and the rule passes (every other cell is >= 84 nm wide).
