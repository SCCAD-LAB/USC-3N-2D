# Front-side (FSPR) OpenAccess cell library

This directory is an OpenAccess library with the 57 FSPR standard cells.
Each cell has `layout`, `schematic` and `abstract` views.

## Layout views

- The `layout` views are 6-track cells with a 144 nm cell height. They are
  the same cells as `../GDS/3nm_GAA_FSPR_144nm_rvt.gds` and the FSPR LEF, with the base names
  (`INVx1`; the GDS and LEF names carry the suffix `_FSPR_RVT` / `_FSPR_LVT`).
- They were imported from the GDS (before the suffix was added) with Cadence XStream In:
  `strmin -library <lib> -strmFile 3nm_GAA_FSPR_144nm.gds -layerMap sccad_3nm.layermap -case preserve`.
- The `BOUNDARY` shape of each cell is at (0,0)-(W,H). W and H are the LEF
  `SIZE`.
- Stream-out gives the same shapes and labels as the GDS (XOR: 0
  differences in all 57 cells):
  `strmout -library <lib> -view layout -strmFile out.gds -layerMap sccad_3nm.layermap -case preserve`.

## Technology

- `tech.db` is the technology database of this library. It is compiled
  from `sccad_3nm_cells.tf`.
- Layer names and layer numbers are the names and GDS layer numbers in
  `sccad_3nm.layermap`.
- Units: 1 um user unit, 4000 database units per um (0.25 nm). This is the
  same as the GDS.
- The display packets are in `sccad_3nm_colors.drf`. Load this file in
  Virtuoso to see the layers.
- The technology has layers only. It has no design rules, vias or sites.
  Use `../DRC` and `../LVS` for physical verification.

## Abstract views

The `abstract` views are not updated. They are older 5-track (120 nm)
views. Use the FSPR LEF for place and route.

## Example cds.lib

Use paths without spaces, or quote them:

```
DEFINE FSPR_CELLS "<repo>/PDK Development/Front-side Version/STD-CELLS"
DEFINE asap3lib   "<repo>/PDK Development/Front-side Version/STD-CELLS/asap3lib"
DEFINE basic      $CDSHOME/tools/dfII/etc/cdslib/basic
```

`asap3lib` holds the `nmos_rvt` and `pmos_rvt` symbols that the
schematics use.
