#!/usr/bin/env python3
"""Per-cell load-table scale factor k from an existing Liberty.

index_2(cell) = k * (0.36 0.72 1.44 2.88 5.76 11.52 23.04) fF.
C160(arc) = load where max(rise_transition, fall_transition) = 160 ps in the slowest
input-slew row (160 ps). Inside the table: linear interpolation. Beyond the table:
linear extrapolation from the last load point, with the larger C160 of two slopes
(last-two-point slope of the slowest row; same of the fastest row).
C160_table(cell) = max over all output-pin arcs (every arc must reach 160 ps inside).
k = smallest value in SERIES with 23.04 * k >= HEADROOM * C160_table. k >= 1 (no shrink).
Usage: scale_rule.py <lib> <out.json>
"""
import json, sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from libparse import library, cells

BASE = [0.36, 0.72, 1.44, 2.88, 5.76, 11.52, 23.04]
SERIES = [1, 1.5, 2, 3, 4, 6, 8, 12, 16, 24, 32]
HEADROOM = 1.3
LIMIT = 160.0

def arc_c160(loads, slow, fast):
    for k in range(1, len(loads)):
        if slow[k] >= LIMIT:
            x0, x1, y0, y1 = loads[k-1], loads[k], slow[k-1], slow[k]
            return x0 + (LIMIT - y0) * (x1 - x0) / (y1 - y0), "inside"
    dx = loads[-1] - loads[-2]
    cands = [loads[-1] + (LIMIT - slow[-1]) * dx / (r[-1] - r[-2]) for r in (slow, fast) if r[-1] > r[-2]]
    return max(cands), "extrap"

def table_c160(cell):
    res = []
    for pin in cell.find("pin"):
        if pin.attrs.get("direction") != "output":
            continue
        for t in pin.find("timing"):
            rows = [g for kind in ("rise_transition", "fall_transition") for g in t.find(kind)]
            if not rows:
                continue
            loads = rows[0].attrs["index_2"]
            slow = [max(v) for v in zip(*[g.attrs["values"][-1] for g in rows])]
            fast = [max(v) for v in zip(*[g.attrs["values"][0] for g in rows])]
            res.append((pin.name, t.attrs.get("related_pin"), t.attrs.get("timing_type", "combinational")) + arc_c160(loads, slow, fast))
    return res

def pick_k(c):
    for k in SERIES:
        if BASE[-1] * k >= HEADROOM * c:
            return k
    raise ValueError(c)

def next_k(k):
    return SERIES[SERIES.index(k) + 1]

def index2(k):
    return [round(v * k, 6) for v in BASE]

if __name__ == "__main__":
    L = cells(library(open(sys.argv[1]).read()))
    out = {}
    for name, cell in L.items():
        arcs = table_c160(cell)
        cmax = max(a[3] for a in arcs)
        k = pick_k(cmax)
        out[name] = dict(c160_table=round(cmax, 3), extrap=any(a[4] == "extrap" for a in arcs), k=k, index_2=index2(k))
        print(f"{name:10s} C160max={cmax:8.2f} {'extrap' if out[name]['extrap'] else 'inside':6s} k={k:<4} last={index2(k)[-1]:.2f}")
    json.dump(out, open(sys.argv[2], "w"), indent=1)
