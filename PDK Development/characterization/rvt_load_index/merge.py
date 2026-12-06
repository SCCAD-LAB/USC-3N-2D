#!/usr/bin/env python3
"""Merge 57 per-cell Liberty files into the FSPR or BPR (RVT or LVT) library, set max_capacitance,
compare to main.

Header (units, operating conditions, attributes) is copied from the main Liberty. The
lu_table_template section is rebuilt from the per-cell files. Cell order and cell area follow main.
Output pin max_capacitance = min(0.9 * C160_pin, last index_2). C160_pin is the minimum over the
pin's arcs (worst arc) of the load where max(rise_transition, fall_transition) = 160 ps at the
160 ps input slew. (C160_table, the maximum over all arcs of the cell, sets k; see scale_rule.py.)
New templates that no cell uses are dropped; the templates of the main Liberty are kept.
A timing group of a cell that Liberate could not characterize (values "inf") is replaced by the
same group of the main Liberty (BPR RVT DFFHx1 RESET removal arc: patched after the original run).
lvt: <main.lib> is the RVT Liberty of the same stack (header, cell order, area). The library name
gets "_lvt_" instead of "_rvt_". A timing group with "inf" values is omitted (no RVT values are copied).
The comparison is then LVT (new) against RVT (old).
Usage: merge.py <main.lib> <runs_dir> <out.lib> <compare.md> [rvt|lvt]   (default: rvt)
(per-cell files: <runs_dir>/<cell>/LIBRARY/<cell>.lib, written by make_cell_run.py runs)
"""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from libparse import library, cells as lib_cells
from scale_rule import table_c160

DERATE = 0.9
VALIDITY = ("  /* max_transition (160 ps) is the characterization validity limit of this library: the last\n"
            "     input-slew index point. Output pin max_capacitance = min(0.9 x load where max(rise, fall)\n"
            "     output transition = 160 ps at the 160 ps input slew, last load index point). */\n")


def cell_blocks(text):
    """Return dict cell -> text of '  cell (X) { ... }' block (two-space indent format)."""
    out = {}
    for m in re.finditer(r"^  cell \((\S+)\) \{\n.*?^  \}\n", text, re.M | re.S):
        out[m.group(1)] = m.group(0)
    return out


def template_blocks(text):
    out = {}
    for m in re.finditer(r"^  (lu_table_template|power_lut_template) \((\S+)\) \{\n.*?^  \}\n", text, re.M | re.S):
        out[m.group(2)] = m.group(0)
    return out


def timing_groups(blk):
    """List of the '      timing () { ... }' groups of a cell block, in order."""
    return re.findall(r"^      timing \(\) \{\n.*?^      \}\n", blk, re.M | re.S)


FAILED = re.compile(r'[" ]inf[,"]')


def drop_failed(new_blk, cell):
    """Omit each timing group with "inf" values (LVT: no values are copied from another library)."""
    out = new_blk
    for t in timing_groups(new_blk):
        if FAILED.search(t):
            attrs = re.findall(r"^        (related_pin|timing_type|when) : ([^;]*);", t, re.M)
            print(f"{cell}: omitted timing group with inf values: " + ", ".join(f"{a} {v}" for a, v in attrs))
            out = out.replace(t, "", 1)
    if FAILED.search(out):
        raise SystemExit(f"{cell}: inf values outside a timing group")
    return out


def copy_area(new_blk, main_blk, cell):
    """Set the cell area to the area of the main Liberty."""
    m = re.search(r"^    area : [^;]*;\n", main_blk, re.M)
    n = re.search(r"^    area : [^;]*;\n", new_blk, re.M)
    if not m or not n:
        raise SystemExit(f"{cell}: no area")
    return new_blk[:n.start()] + m.group(0) + new_blk[n.end():]


def keep_failed_from_main(new_blk, main_blk, cell):
    """Replace each new timing group with "inf" values by the main group at the same position."""
    new_t, main_t = timing_groups(new_blk), timing_groups(main_blk)
    if not any(FAILED.search(t) for t in new_t):
        return new_blk
    if len(new_t) != len(main_t):
        raise SystemExit(f"{cell}: timing group count differs from main")
    head = lambda t: re.sub(r"values \(.*?\);", "", t, flags=re.S)
    out, pos = [], 0
    for tn, tm in zip(new_t, main_t):
        i = new_blk.index(tn, pos)
        out.append(new_blk[pos:i])
        if FAILED.search(tn):
            if head(tn) != head(tm) or FAILED.search(tm):
                raise SystemExit(f"{cell}: failed group does not match main")
            out.append(tm)
        else:
            out.append(tn)
        pos = i + len(tn)
    out.append(new_blk[pos:])
    return "".join(out)


def interp(idx1, idx2, vals, x, y):
    def bracket(a, v):
        for i in range(len(a) - 1):
            if v <= a[i + 1]:
                return i
        return len(a) - 2
    i, j = bracket(idx1, x), bracket(idx2, y)
    tx = (x - idx1[i]) / (idx1[i + 1] - idx1[i]); ty = (y - idx2[j]) / (idx2[j + 1] - idx2[j])
    v00, v01, v10, v11 = vals[i][j], vals[i][j + 1], vals[i + 1][j], vals[i + 1][j + 1]
    return (1 - tx) * (1 - ty) * v00 + (1 - tx) * ty * v01 + tx * (1 - ty) * v10 + tx * ty * v11


def mid_delays(cell, slew=20.0, load=5.76):
    """max cell_rise / cell_fall over arcs at (slew, load)."""
    best = {}
    for pin in cell.find("pin"):
        for t in pin.find("timing"):
            for kind in ("cell_rise", "cell_fall"):
                for g in t.find(kind):
                    v = interp(g.attrs["index_1"], g.attrs["index_2"], g.attrs["values"], slew, load)
                    best[kind] = max(best.get(kind, 0.0), v)
    return best


def grid_diff(old, new):
    """Max relative change of delay/transition values at load points present in both tables."""
    worst = 0.0
    kinds = ("cell_rise", "cell_fall", "rise_transition", "fall_transition")
    def tabs(cell):
        d = {}
        for pin in cell.find("pin"):
            for t in pin.find("timing"):
                key = (pin.name, t.attrs.get("related_pin"), t.attrs.get("timing_type"), t.attrs.get("when"))
                for k in kinds:
                    for g in t.find(k):
                        d[key + (k,)] = g
        return d
    to, tn = tabs(old), tabs(new)
    for key in to.keys() & tn.keys():
        go, gn = to[key], tn[key]
        for jo, lo in enumerate(go.attrs["index_2"]):
            for jn, ln in enumerate(gn.attrs["index_2"]):
                if abs(lo - ln) < 1e-9:
                    for ro, rn in zip(go.attrs["values"], gn.attrs["values"]):
                        worst = max(worst, abs(rn[jn] - ro[jo]) / max(abs(ro[jo]), 1e-9))
    return worst


def pin_caps(cell):
    r = {}
    for pin in cell.find("pin"):
        for k in ("capacitance", "rise_capacitance", "fall_capacitance"):
            if k in pin.attrs:
                r[f"{pin.name}.{k}"] = float(pin.attrs[k])
    return r


def main():
    main_lib, runs, out, cmp_md = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
    vt = sys.argv[5] if len(sys.argv) > 5 else "rvt"
    if vt not in ("rvt", "lvt"):
        raise SystemExit("vt must be rvt or lvt")
    mtext = main_lib.read_text()
    mblocks = cell_blocks(mtext)
    order = list(mblocks)
    first_tpl = re.search(r"^  (lu_table_template|power_lut_template) \(", mtext, re.M).start()
    after_tpl = re.search(r"^  input_voltage \(", mtext, re.M).start()
    first_cell = re.search(r"^  cell \(", mtext, re.M).start()
    header_a, header_b = mtext[:first_tpl], mtext[after_tpl:first_cell]
    main_tpl = template_blocks(mtext[first_tpl:after_tpl])

    templates, newblocks = {}, {}
    for c in order:
        t = (runs / c / "LIBRARY" / f"{c}.lib").read_text()
        for name, blk in template_blocks(t).items():
            if name in templates and templates[name] != blk:
                raise SystemExit(f"template {name} differs between cells")
            templates[name] = blk
        newblocks[c] = cell_blocks(t)[c]
    for name, blk in main_tpl.items():
        if name in templates and templates[name] != blk:
            raise SystemExit(f"template {name} differs from main")

    def tkey(name):
        m = re.search(r"_x([0-9p]+)$", name)
        k = float(m.group(1).replace("p", ".")) if m else 0.0
        return (re.sub(r"_x[0-9p]+$", "", name), k)
    # main templates first (same order), then new ones grouped by family and k
    body = "".join(newblocks[c] for c in order)
    used = {n for n in templates if re.search(r"\(%s\)" % re.escape(n), body)}
    tnames = [n for n in main_tpl if n in templates] + sorted([n for n in templates if n not in main_tpl and n in used], key=tkey)

    rows = []
    old_cells = lib_cells(library(mtext))
    final_blocks = []
    for c in order:
        if vt == "lvt":
            blk = drop_failed(newblocks[c], c)
        else:
            blk = keep_failed_from_main(newblocks[c], mblocks[c], c)
        blk = newblocks[c] = copy_area(blk, mblocks[c], c)
        new_cell = lib_cells(library("library (x) {\n" + blk + "}\n"))[c]
        arcs = table_c160(new_cell)
        last = None
        for pin in new_cell.find("pin"):
            for t in pin.find("timing"):
                for g in t.find("rise_transition"):
                    last = g.attrs["index_2"][-1]
        # per output pin
        newcap = {}
        for pin in new_cell.find("pin"):
            if pin.attrs.get("direction") != "output":
                continue
            c160_pin = min(a[3] for a in arcs if a[0] == pin.name)
            assert all(a[4] == "inside" for a in arcs if a[0] == pin.name), c
            newcap[pin.name] = (round(min(DERATE * c160_pin, last), 3), c160_pin)
        out_lines, cur_pin = [], None
        for line in blk.splitlines(keepends=True):
            pm = re.match(r"^    pin \((\S+)\) \{", line)
            if pm:
                cur_pin = pm.group(1)
            mm = re.match(r"^(\s*max_capacitance : )([0-9.eE+-]+);", line)
            if mm and cur_pin in newcap:
                v = newcap[cur_pin][0]
                line = f"{mm.group(1)}{v:g};\n"
            out_lines.append(line)
        blk2 = "".join(out_lines)
        if re.search(r"^\s*area : 0;", mblocks[c], re.M) and not re.search(r"^\s*area : 0;", blk2, re.M):
            raise SystemExit(f"area changed in {c}")
        final_blocks.append(blk2)
        old_cell = old_cells[c]
        oc, nc = pin_caps(old_cell), pin_caps(new_cell)
        capdiff = max(abs(nc[k] - oc[k]) / max(abs(oc[k]), 1e-9) for k in oc) if oc else 0.0
        assert set(oc) == set(nc), c
        od, nd = mid_delays(old_cell), mid_delays(new_cell)
        gdiff = grid_diff(old_cell, new_cell)
        oldmax = {p.name: float(p.attrs.get("max_capacitance", "nan")) for p in old_cell.find("pin") if p.attrs.get("direction") == "output"}
        for p, (v, c160_pin) in newcap.items():
            rows.append(dict(cell=c, pin=p, last=last, c160=c160_pin, old=oldmax[p], new=v,
                             od=od, nd=nd, capdiff=capdiff, gdiff=gdiff))

    tpl_text = "".join(templates[n] for n in tnames)
    hdr_a = header_a
    if "characterization validity limit" not in hdr_a:
        hdr_a = re.sub(r"(^  default_max_transition : [^\n]*\n)", lambda m: m.group(1) + VALIDITY, hdr_a, count=1, flags=re.M)
    if vt == "lvt":
        hdr_a, n = re.subn(r"\A(library \(\S*)_rvt_", r"\1_lvt_", hdr_a)
        if n != 1:
            raise SystemExit("library name has no _rvt_")
    tail = mtext[mtext.rfind("\n}") :]
    out.write_text(hdr_a + tpl_text + header_b + "".join(final_blocks) + tail.lstrip("\n"))

    lines = ["| Cell/pin | last index_2 (fF) | C160_pin (fF) | max_cap old | max_cap new | cell_rise old/new (ps) | cell_fall old/new (ps) | max pin-cap diff |",
             "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['cell']}/{r['pin']} | {r['last']:g} | {r['c160']:.2f} | {r['old']:g} | {r['new']:g} | "
                     f"{r['od'].get('cell_rise', 0):.2f} / {r['nd'].get('cell_rise', 0):.2f} | {r['od'].get('cell_fall', 0):.2f} / {r['nd'].get('cell_fall', 0):.2f} | {100*r['capdiff']:.3f}% |")
    worst_d = max(max(abs(r['nd'][k] - r['od'][k]) / r['od'][k] for k in r['od']) for r in rows)
    worst_c = max(r['capdiff'] for r in rows)
    worst_g = max(r['gdiff'] for r in rows)
    lines.append("")
    lines.append(f"Delay point: input slew 20 ps, load 5.76 fF (bilinear, max over arcs). Worst delay change {100*worst_d:.2f}%. Worst pin-cap change {100*worst_c:.4f}%. Worst delay/transition change at common grid points (same slew and load) {100*worst_g:.2f}%.")
    cmp_md.write_text("\n".join(lines) + "\n")
    print(f"cells={len(order)} templates={len(tnames)} worst_delay_mid={100*worst_d:.3f}% worst_grid={100*worst_g:.3f}% worst_pincap={100*worst_c:.4f}%")


if __name__ == "__main__":
    main()
