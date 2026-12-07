#!/usr/bin/env python3
"""make_netlists.py <released netlist dir> <out dir> [cell ...]
Characterization netlist of each new cell: the released DSPF subcircuits of its
parts (unchanged) and a top subcircuit that instantiates them with the nets of
compose.py. The short M1 bridges / M2 straps between the parts are ideal wires."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose as F  # noqa: E402

src, out = sys.argv[1], sys.argv[2]
names = sys.argv[3:] or list(F.SPECS)
os.makedirs(out, exist_ok=True)


def ports_of(text, cell):
    m = re.search(r"^\.SUBCKT\s+%s\b(.*?)$((?:\n\+.*$)*)" % re.escape(cell), text, re.M | re.I)
    return (m.group(1) + " " + m.group(2).replace("\n+", " ")).split()


for n in names:
    sp = F.SPECS[n]
    parts, seen, lines = [], set(), []
    for i, ((cell, _, _), nm) in enumerate(zip(sp["parts"], sp["nets"])):
        text = open(os.path.join(src, cell + ".spf")).read()
        if cell not in seen:
            seen.add(cell)
            parts.append("*\n* ---- part %s (released netlist, unchanged)\n" % cell + text.rstrip() + "\n")
        pins = [p if p in ("VDD", "VSS") else nm.get(p, p) for p in ports_of(text, cell)]
        lines.append("X%d %s %s" % (i, " ".join(pins), cell))
    top = "\n* ---- %s: parts joined as in the layout\n.SUBCKT %s %s\n%s\n.ENDS %s\n" % (
        n, n, " ".join(sp["ports"]), "\n".join(lines), n)
    open(os.path.join(out, n + ".spf"), "w").write("".join(parts) + top)
    print(n, "parts", len(sp["parts"]))
