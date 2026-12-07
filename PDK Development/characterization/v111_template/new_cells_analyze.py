#!/usr/bin/env python3
"""new_cells_analyze.py --sweep <work> --library-template <json> --out <json> [--cells a,b]
Per-cell index_2 for the new cells, with the global values (max_transition,
index_1, c_low) of an existing library template JSON. Same rule as
template_flow.py analyze: last load = grid_ceil(C at max_transition), 7 geometric points."""
import argparse, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cells as C  # noqa: E402
import template_flow as T  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--sweep", required=True)
ap.add_argument("--library-template", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--cells", default=",".join(C.NEW_CELLS))
ap.add_argument("--headroom", type=float, default=1.0, help="last index_2 = grid_ceil(headroom x C at max_transition); 1 = the rule of README 4a")
a = ap.parse_args()
lib = json.loads(Path(a.library_template).read_text())
mt, c_low = lib["max_transition_ps"], lib["c_low_ff"]
cells = a.cells.split(",")
data = T.read_cells(Path(a.sweep), cells)
out = {k: v for k, v in lib.items() if k not in ("cells", "measured")}
out["cells"], out["measured_new"] = {}, {}
out["headroom"] = a.headroom
out["cells_measured"] = len(cells)
for c in cells:
    cx = T.c_at_transition(data[c], mt)
    vals = [v for lst in cx.values() for v, _ in lst]
    if any(v is None for v in vals):
        raise SystemExit("%s: an arc does not reach %g ps inside the sweep range" % (c, mt))
    c_mt = round(max(vals), 4)
    last = T.grid_ceil(a.headroom * c_mt)
    idx2 = T.geometric(c_low, last, 7, 4)
    idx2[0], idx2[-1] = c_low, last
    out["cells"][c] = {"c_mt_ff": c_mt, "index_2_ff": idx2, "tag": ("%g" % last).replace(".", "p")}
    out["measured_new"][c] = {"c_table_ff": c_mt, "c_pin_ff": round(min(vals), 4),
                              "input_cap_ff": T.input_caps(data[c])}
Path(a.out).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
for c in cells:
    print(c, out["cells"][c]["index_2_ff"][-1], out["measured_new"][c]["input_cap_ff"])
