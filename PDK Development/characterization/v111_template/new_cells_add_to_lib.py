#!/usr/bin/env python3
"""new_cells_add_to_lib.py --lib <library.lib> --work <final work> --template <json> --lef <cell LEF> --out <lib>
Add the characterized new cells to an existing (merged) Liberty library.

Per cell, as in template_flow.py merge: max_capacitance (set_max_cap), area
from the LEF SIZE, ICG function attributes (icg_attrs.py) for ICGx1. The new
lu_table_template / power_lut_template groups are added to the header when the
library does not have them. The global grid (max_transition, index_1) must be
the same as the library's."""
import argparse, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cells as C  # noqa: E402
import liberty as L  # noqa: E402
import template_flow as T  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--lib", required=True)
ap.add_argument("--work", required=True)
ap.add_argument("--template", required=True, help="template_new_<flavor>_<vt>.json")
ap.add_argument("--lef", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--cells", default=",".join(C.NEW_CELLS))
a = ap.parse_args()

lib = Path(a.lib).read_text()
tpl = json.loads(Path(a.template).read_text())
mt = tpl["max_transition_ps"]
areas = {}
for m in re.finditer(r"^MACRO\s+(\S+)(.*?)^END\s+\1\b", Path(a.lef).read_text(), re.M | re.S):
    s = re.search(r"SIZE\s+([0-9.]+)\s+BY\s+([0-9.]+)", m.group(2))
    if s:
        areas[L.base_name(m.group(1))] = round(float(s.group(1)) * float(s.group(2)), 9)
m = re.search(r"default_max_transition\s*:\s*([0-9.]+)\s*;", lib)
if not m or abs(float(m.group(1)) - mt) > 1e-9:
    raise SystemExit("library default_max_transition %s != template %g" % (m and m.group(1), mt))

have = {n for kind in ("lu_table_template", "power_lut_template") for n, _, _ in L.groups(lib, kind)}
existing = {L.base_name(c) for c in L.cells(lib)}
new_templates, bodies, notes = {}, [], []
for cell in a.cells.split(","):
    if cell in existing:
        raise SystemExit("%s already in the library" % cell)
    path = Path(a.work) / "runs" / cell / "candidate.lib"
    if cell == "ICGx1":
        tmpd = Path(tempfile.mkdtemp())
        tmp = tmpd / "icg.lib"
        subprocess.check_call([sys.executable, "-I", str(HERE / "icg_attrs.py"), str(path), str(tmp), cell])
        text = tmp.read_text()
        shutil.rmtree(str(tmpd))
    else:
        text = path.read_text()
    if re.search(r"\b(inf|nan)\b", text, re.I):
        raise SystemExit("%s: inf/nan in tables" % cell)
    head = text[:re.search(r"^[ \t]*cell\s*\(", text, re.M).start()]
    for kind in ("lu_table_template", "power_lut_template"):
        for name, s, e in L.groups(head, kind):
            blk = head[s:e]
            if name in have:
                old = next(lib[s2:e2] for n2, s2, e2 in L.groups(lib, kind) if n2 == name)
                if re.sub(r"\s+", "", old) != re.sub(r"\s+", "", blk):
                    raise SystemExit("template %s differs from the library" % name)
            else:
                new_templates.setdefault(name, blk)
    body = L.cells(text)[cell]
    body = T.set_max_cap(cell, body, mt, tpl["cells"][cell]["index_2_ff"][-1], notes)
    body, n = re.subn(r"(\n\s*area\s*:\s*)[0-9.eE+-]+;", lambda m: m.group(1) + "%g;" % areas[cell], body, count=1)
    if n != 1:
        raise SystemExit("%s: no area" % cell)
    # released cell name <base>_<STACK>_<VT> and threshold_voltage_group (the runs use base names)
    body = L.release_cells(body, tpl["flavor"], tpl["vt"])
    bodies.append((cell, body))

# slew coverage check, as template_flow.py merge, on the new cells
lo, hi_cap = 1e9, 0.0
for cell, body in bodies:
    for pin, pt in L.pins(body).items():
        if L.pin_attr(pt, "direction") != "output":
            continue
        cap = float(L.pin_attr(pt, "max_capacitance"))
        for _, _, kind, i1, i2, rows in L.transition_tables(pt):
            lo = min(lo, min(min(r) for r in rows))
            hi_cap = max(hi_cap, max(L.interp(i2, r, min(cap, i2[-1])) for r in rows))
if lo < tpl["index_1_ps"][0] or hi_cap > mt:
    raise SystemExit("slew coverage check failed: smallest %.3f ps (index_1 low %g), at max_capacitance %.2f ps"
                     % (lo, tpl["index_1_ps"][0], hi_cap))
notes.append("new cells: smallest output transition %.3f ps >= %g ps; at max_capacitance %.2f ps <= %g ps"
             % (lo, tpl["index_1_ps"][0], hi_cap, mt))

bodies.sort()  # new cells in name order, after the original cells (independent of --cells order)

# keep only the new templates that the new cell groups use (as template_flow.py merge)
used = "\n".join(b for _, b in bodies)
new_templates = {k: v for k, v in new_templates.items() if re.search(r"\(\s*%s\s*\)" % re.escape(k), used)}

# insert new templates after the last existing template group, cells before the final "}"
last_t = max(e for kind in ("lu_table_template", "power_lut_template") for _, _, e in L.groups(lib, kind))
lib = lib[:last_t] + "".join("\n" + new_templates[k] for k in sorted(new_templates)) + lib[last_t:]
end = lib.rstrip().rfind("}")
lib = lib[:end].rstrip("\n") + "\n" + "\n".join(b for _, b in bodies) + "\n}\n"
if 'function : "0"' in lib:
    raise SystemExit('function "0" in the library')
m = re.search(r'(^|[\s"(])/(?:[A-Za-z0-9_.-]+/)+', lib, re.M)
if m:
    raise SystemExit("absolute path in the library: %r" % m.group(0))
if lib.count("{") != lib.count("}"):
    raise SystemExit("unbalanced braces")
Path(a.out).write_text(lib)
print("added %d cells, %d templates; notes: %s" % (len(bodies), len(new_templates), "; ".join(notes)))
