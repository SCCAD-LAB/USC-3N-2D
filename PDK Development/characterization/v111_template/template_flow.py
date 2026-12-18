#!/usr/bin/env python3
"""Measured table template flow: native BSIM-CMG v111, Liberate + Spectre, one cell per run.

Subcommands (see README.md):
  stage    write per-cell Liberate inputs (sweep or final run)
  run      run the staged cells with Liberate (bounded concurrency)
  analyze  derive max_transition, index_1 and per-cell index_2 from a sweep run
  merge    merge the per-cell libraries of a final run into one Liberty file

Requires Python 3.8 or later. Tool paths come from --liberate/--spectre or the
LIBERATE_BIN/SPECTRE_BIN environment variables.
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cells as C  # noqa: E402
import liberty as L  # noqa: E402

PDK = HERE.parent.parent
CONVERT = HERE.parent / "liberate_v111" / "hspice_to_spectre_native.py"
RECHAR = HERE.parent / "liberate_v111" / "recharacterize_cell.py"
NETLISTS = HERE / "netlists"
CARDS = {
    ("fspr", "rvt"): PDK / "Front-side Version" / "MODEL" / "3nm_GAA_FSPR_RVT.sp",
    ("fspr", "lvt"): PDK / "Front-side Version" / "MODEL" / "3nm_GAA_FSPR_LVT.sp",
    ("bpr", "rvt"): PDK / "Dual-side Version" / "MODEL" / "3nm_GAA_BPR_RVT.sp",
    ("bpr", "lvt"): PDK / "Dual-side Version" / "MODEL" / "3nm_GAA_BPR_LVT.sp",
}

# ---------------------------------------------------------------- sweep run
# Wide grid used only to measure the cells. Not written to any release library.
SWEEP_SLEW_PS = [1, 4, 16, 64, 128, 256]
SWEEP_LOAD_LOW_FF = 0.1
SWEEP_POINTS = 8
SWEEP_SKIP = "leakage power setup hold recovery removal mpw nochange non_seq_setup non_seq_hold"


def sweep_loads(cell):
    """8 geometric loads from 0.1 fF to 23.04 fF x max(1.5, 1.25 x drive)."""
    hi = 23.04 * max(1.5, 1.25 * C.drive(cell))
    r = (hi / SWEEP_LOAD_LOW_FF) ** (1.0 / (SWEEP_POINTS - 1))
    return [round(SWEEP_LOAD_LOW_FF * r ** i, 4) for i in range(SWEEP_POINTS)]


# -------------------------------------------------------------- run.tcl text
SIM = """set_operating_condition -voltage 0.7 -temp 25
set_units -timing 1ps -capacitance 1ff -leakage_power 1pw
set_var ski_enable 0
set_var extsim_cmd <SPECTRE>
set_var extsim_cmd_option {+aps +mt=1 +spice}
set_var extsim_option {method=gear2only reltol=1e-6 vabstol=1e-9 iabstol=1e-15}
set_var extsim_leakage_option {method=gear2only reltol=1e-6 vabstol=1e-9 iabstol=1e-15}
set_var extsim_tran_append {maxstep=2e-13}
set_var extsim_save_failed 1
set_var extsim_save_passed 0
set_var extsim_deck_dir <WORK>/DECK
set_var slew_lower_rise 0.1
set_var slew_upper_rise 0.9
set_var slew_lower_fall 0.1
set_var slew_upper_fall 0.9
set_var measure_slew_lower_rise 0.1
set_var measure_slew_upper_rise 0.9
set_var measure_slew_lower_fall 0.1
set_var measure_slew_upper_fall 0.9
"""


def ns(ps_values):
    return "{" + " ".join("%.6g" % (v / 1000.0) for v in ps_values) + "}"


def run_tcl(cell, nmos, pmos, slew_ps, load_ff, tag, max_transition_ps, constraint_ps, skip=None, extra="",
            leaf=""):
    dt = "delay_template_%dx%d_%s" % (len(slew_ps), len(load_ff), tag)
    pt = "power_template_%dx%d_%s" % (len(slew_ps), len(load_ff), tag)
    ct = "constraint_template_%dx%d" % (len(constraint_ps), len(constraint_ps))
    lines = [SIM]
    lines.append("set_var max_transition %.6ge-12\n" % max_transition_ps)
    lines.append("define_template -type delay -index_1 %s -index_2 %s %s\n" % (ns(slew_ps), ns(load_ff), dt))
    lines.append("define_template -type power -index_1 %s -index_2 %s %s\n" % (ns(slew_ps), ns(load_ff), pt))
    lines.append("define_template -type constraint -index_1 %s -index_2 %s %s\n"
                 % (ns(constraint_ps), ns(constraint_ps), ct))
    lines.append("set_vdd VDD 0.7\nset_gnd VSS 0\n")
    lines.append("define_cell %s -delay %s -power %s -constraint %s {%s}\n" % (C.DEFINE[cell], dt, pt, ct, cell))
    lines.append("set_var parse_leafcells_without_model 1\n")
    lines.append("set_var extsim_model_include {<WORK>/model_native.scs}\n")
    lines.append("define_leafcell -element -extsim_model -type nmos -pin_position {0 1 2 3} {%s}\n" % nmos)
    lines.append("define_leafcell -element -extsim_model -type pmos -pin_position {0 1 2 3} {%s}\n" % pmos)
    lines.append(leaf)
    lines.append("read_spice -format spice {<WORK>/cells.sp}\n")
    lines.append(extra)
    skip_opt = "-skip {%s} " % skip if skip else ""
    lines.append("char_library -extsim spectre -thread 4 %s-cells {%s}\n" % (skip_opt, cell))
    lines.append("write_library -overwrite <WORK>/candidate.lib\n")
    lines.append("puts V111_TEMPLATE_CELL_CHARACTERIZATION_COMPLETE\nexit\n")
    return "".join(lines)


# Extra Tcl for the removal-only DFFHx1 rerun (Liberate LIB-52 on RESET removal in the full run).
REMOVAL_ONLY_SKIP = "cin delay leakage mpw nochange non_seq_hold non_seq_setup power recovery setup hold"
REMOVAL_ONLY_EXTRA = "set_var constraint_search_bound_expand 4\n"


# ---------------------------------------------------------------- netlists
# Extracted MOS line: name, drain, gate, source, [bulk], model, parameters.
MOS_LINE = re.compile(r"^(M\S*)\s+(\S+)\s+(\S+)\s+(\S+)\s+(?:(\S+)\s+)?(nmos_rvt|pmos_rvt)\s+(.*)$", re.I)
W_REF_UM = 0.03  # drawn width of the standard nanosheet in all extracted netlists


def card_models(scs_text):
    """Return {type: (name, model line)} for the one n and one p bsimcmg model of a converted card."""
    found = {}
    for line in scs_text.splitlines():
        m = re.match(r"^model\s+(\S+)\s+bsimcmg\s+type=([np])\b", line)
        if m:
            if m.group(2) in found:
                raise SystemExit("more than one %s-type model in the card" % m.group(2))
            found[m.group(2)] = (m.group(1), line)
    if set(found) != {"n", "p"}:
        raise SystemExit("expected one n and one p bsimcmg model")
    return found


def alias_line(model_line, base, alias, w_um):
    """Copy of the card model with wgaa scaled by w / W_REF_UM. No other parameter changes."""
    wgaa = float(re.search(r"\bwgaa=(\S+)", model_line).group(1)) * w_um / W_REF_UM
    line = model_line.replace("model %s " % base, "model %s " % alias, 1)
    line, n = re.subn(r"\bwgaa=\S+", "wgaa=%.6g" % wgaa, line)
    if n != 1:
        raise SystemExit("wgaa not found once in the card model")
    return line


def bind_netlist(text, models):
    """Bind extracted MOS instances to the card models.

    - model nmos_rvt/pmos_rvt -> the card's n/p model name,
    - 3-terminal instances get the bulk on the rail (VSS for n, VDD for p),
    - an instance with drawn w != 0.03 um uses an alias of the card model with
      wgaa = card wgaa x w / 0.03 um (BSIM-CMG geomod=5 ignores instance w).
    Returns (netlist text, {alias: model line}).
    """
    out, aliases, n_mos = [], {}, 0
    for line in text.splitlines():
        if not line.startswith("M"):
            out.append(line)
            continue
        m = MOS_LINE.match(line)
        if not m:
            raise SystemExit("cannot parse MOS line: " + line)
        name, d, g, s, b, model, rest = m.groups()
        typ = "n" if model.lower().startswith("n") else "p"
        if b is None:
            b = "VSS" if typ == "n" else "VDD"
        base, base_line = models[typ]
        w = re.search(r"\bw=([0-9.]+)u\b", rest)
        if not w:
            raise SystemExit("no w= in MOS line: " + line)
        w_um = float(w.group(1))
        target = base
        if abs(w_um - W_REF_UM) > 1e-9:
            target = "%s_W%dNM" % (base, round(w_um * 1000))
            aliases[target] = alias_line(base_line, base, target, w_um)
        out.append(" ".join([name, d, g, s, b, target, rest]))
        n_mos += 1
    if n_mos == 0:
        raise SystemExit("no MOS instances")
    return "\n".join(out) + "\n", aliases


def stage(args):
    work = Path(args.work).absolute()
    card = Path(args.card) if args.card else CARDS[(args.flavor, args.vt)]
    (work / "inputs").mkdir(parents=True, exist_ok=True)
    model = work / "model_native.scs"
    subprocess.check_call([sys.executable, "-I", str(CONVERT), str(card), str(model)])
    base_text = model.read_text()
    models = card_models(base_text)
    nmos, pmos = models["n"][0], models["p"][0]
    cells = args.cells.split(",") if args.cells else C.CELLS
    tpl = json.loads(Path(args.template).read_text()) if args.template else None
    for cell in cells:
        d = work / "inputs" / (cell + ("_removal" if args.removal_only else ""))
        d.mkdir(parents=True, exist_ok=True)
        spf = (NETLISTS / (cell + ".spf")).read_text()
        if not re.search(r"^\.SUBCKT\s+%s\b" % cell, spf, re.M):
            raise SystemExit("subckt %s missing" % cell)
        netlist, aliases = bind_netlist(spf, models)
        (d / "cells.sp").write_text(netlist)
        scs = base_text
        if aliases:
            idx = scs.index("simulator lang=spice")
            scs = scs[:idx] + "".join(aliases[a] + "\n" for a in sorted(aliases)) + scs[idx:]
        (d / "model_native.scs").write_text(scs)
        extra_leaf = "".join(
            "define_leafcell -element -extsim_model -type %s -pin_position {0 1 2 3} {%s}\n"
            % ("nmos" if a.startswith(nmos + "_") else "pmos", a) for a in sorted(aliases))
        if args.stage == "sweep":
            text = run_tcl(cell, nmos, pmos, SWEEP_SLEW_PS, sweep_loads(cell), "sweep",
                           SWEEP_SLEW_PS[-1], SWEEP_SLEW_PS, skip=SWEEP_SKIP, leaf=extra_leaf)
        else:
            c = tpl["cells"][cell]
            skip, extra = (REMOVAL_ONLY_SKIP, REMOVAL_ONLY_EXTRA) if args.removal_only else (None, "")
            text = run_tcl(cell, nmos, pmos, tpl["index_1_ps"], c["index_2_ff"], c["tag"],
                           tpl["max_transition_ps"], tpl["index_1_ps"], skip=skip, extra=extra, leaf=extra_leaf)
        (d / "run.tcl").write_text(text)
    print("staged %d cells in %s (models %s/%s)" % (len(cells), work / "inputs", nmos, pmos))


# --------------------------------------------------------------------- run
def check_lib(path, removal_only=False):
    if not path.is_file():
        return "no candidate.lib"
    text = path.read_text()
    if removal_only:
        return None if "removal_rising" in text and not re.search(r"\binf\b", text) else "removal missing/inf"
    if "cell_rise" not in text:
        return "no cell_rise"
    if 'function : "0"' in text:
        return 'function "0"'
    return None


def run(args):
    work = Path(args.work).absolute()
    names = sorted(p.name for p in (work / "inputs").iterdir() if p.is_dir())
    if args.cells:
        names = [n for n in names if n in args.cells.split(",")]
    # longest cells first
    order = {"DFFHx1": 0, "DFFHQNx1": 1, "DHLx1": 2, "AOI222x1": 3, "OAI222x1": 4, "XOR3x1": 5, "XNOR3x1": 6}
    names.sort(key=lambda n: (order.get(n, 99), n))
    env = dict(os.environ)
    log = work / "run.log"

    def one(name):
        out = work / "runs" / name
        if check_lib(out / "candidate.lib", name.endswith("_removal")) is None:
            return name, "kept"
        if out.exists():
            k = 1
            while (work / "runs" / ("%s.fail%d" % (name, k))).exists():
                k += 1
            out.rename(work / "runs" / ("%s.fail%d" % (name, k)))
        out.parent.mkdir(parents=True, exist_ok=True)
        cmd = [sys.executable, "-I", str(RECHAR), "--inputs", str(work / "inputs" / name), "--work", str(out),
               "--spectre", args.spectre, "--liberate", args.liberate, "--threads", str(args.threads), "--run"]
        t0 = time.time()
        with open(str(work / "runs" / (name + ".wrapper.log")), "w") as f:
            rc = subprocess.run(cmd, env=env, stdout=f, stderr=subprocess.STDOUT).returncode
        err = check_lib(out / "candidate.lib", name.endswith("_removal"))
        status = "OK" if rc == 0 and err is None else "FAIL rc=%d %s" % (rc, err)
        with open(str(log), "a") as f:
            f.write("%s %s %s %.0fs\n" % (time.strftime("%H:%M:%S"), name, status, time.time() - t0))
        return name, status

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(one, names))
    bad = [r for r in results if r[1] not in ("OK", "kept")]
    print("%d cells, %d failed %s" % (len(results), len(bad), bad))
    return 1 if bad else 0


# ----------------------------------------------------------------- analyze
def sig_floor(x, digits=2):
    e = math.floor(math.log10(x)) - digits + 1
    return math.floor(x / 10 ** e + 1e-9) * 10 ** e


def grid_ceil(x, steps_per_octave=4):
    """Smallest 2^(n/steps) fF that is >= x (rounded to 4 significant digits)."""
    n = math.ceil(math.log2(x) * steps_per_octave - 1e-9)
    return float("%.4g" % (2 ** (n / steps_per_octave)))


def geometric(lo, hi, points=7, digits=4):
    r = (hi / lo) ** (1.0 / (points - 1))
    return [float(("%." + str(digits) + "g") % (lo * r ** i)) for i in range(points)]


def read_cells(work, cells):
    out = {}
    for cell in cells:
        text = (Path(work) / "runs" / cell / "candidate.lib").read_text()
        out[cell] = L.cells(text)[cell]
    return out


def input_caps(cell_text):
    caps = {}
    for p, pt in L.pins(cell_text).items():
        if L.pin_attr(pt, "direction") == "input":
            caps[p] = float(L.pin_attr(pt, "capacitance"))
    return caps


def arcs(cell_text):
    """Map (out_pin, related_pin, timing_type, when) -> list of (kind, i1, i2, rows)."""
    out = {}
    for p, pt in L.pins(cell_text).items():
        if L.pin_attr(pt, "direction") != "output":
            continue
        for _, ts, te in L.top_groups(pt, "timing"):
            tm = pt[ts:te]
            key = (p, L.attr(tm, "related_pin"), L.attr(tm, "timing_type") or "combinational", L.attr(tm, "when"))
            for kind in ("rise_transition", "fall_transition"):
                for _, s, e in L.top_groups(tm, kind):
                    out.setdefault(key, []).append((kind,) + L.table(tm[s:e]))
    return out


def arc_envelope(tables, slew):
    """max(rise, fall) output transition over loads at input slew `slew`."""
    env, loads = None, None
    for _, i1, i2, rows in tables:
        r = L.row_at_slew(i1, rows, slew)
        if env is None:
            env, loads = r, i2
        else:
            if i2 != loads:
                raise ValueError("mixed index_2")
            env = [max(a, b) for a, b in zip(env, r)]
    return loads, env


def c_at_transition(cell_text, mt):
    """Per output pin: (min over arcs, max over arcs) of the load where max(rise, fall) = mt at slew mt."""
    res = {}
    for key, tables in arcs(cell_text).items():
        loads, env = arc_envelope(tables, mt)
        c = L.crossing(loads, env, mt)
        res.setdefault(key[0], []).append((c, key))
    return res


def fastest_transition(cell_text, slew, load):
    best = None
    for key, tables in arcs(cell_text).items():
        for kind, i1, i2, rows in tables:
            v = L.interp(i2, L.row_at_slew(i1, rows, slew), load)
            if best is None or v < best[0]:
                best = (v, key, kind)
    return best


def fo4(cell_text, cin):
    """Self-consistent FO4 point of an inverter: input slew = output slew, load = 4 x own input cap."""
    tables = arcs(cell_text)
    assert len(tables) == 1
    (key, tbl), = tables.items()
    s = 10.0
    for _ in range(50):
        tr = [L.interp(i2, L.row_at_slew(i1, rows, s), 4 * cin) for _, i1, i2, rows in tbl]
        s_new = sum(tr) / len(tr)
        if abs(s_new - s) < 1e-4:
            break
        s = s_new
    return s


def analyze(args):
    work = Path(args.work)
    names = [c for c in C.CELLS if not args.partial or (work / "runs" / c / "candidate.lib").is_file()]
    data = read_cells(work, names)
    caps = {c: input_caps(t) for c, t in data.items()}
    all_caps = [(v, c, p) for c, d in caps.items() for p, v in d.items()]
    cmin = min(all_caps)
    c_low = sig_floor(cmin[0], 2)
    # Fastest output transition at the lowest load and the smallest swept input slew. The output
    # transition grows with the input slew, so a slew index that starts at or below this value covers
    # every transition that the library can make at loads >= c_low.
    s = SWEEP_SLEW_PS[0]
    best = min((fastest_transition(t, s, c_low) + (c,) for c, t in data.items()), key=lambda b: b[0])
    fast = {"transition_ps": round(best[0], 3), "cell": best[3], "arc": list(best[1]), "kind": best[2],
            "input_slew_ps": s, "load_ff": c_low}
    inv = [c for c in names if c.startswith("INV")]
    fo4s = {c: round(fo4(data[c], caps[c]["A"]), 3) for c in inv}
    report = {"min_input_cap": {"ff": cmin[0], "cell": cmin[1], "pin": cmin[2]},
              "fastest_output_transition": fast, "fo4_slew_ps": fo4s}
    # Slowest output transition per cell at a fixed reference point (for the max_transition options).
    cands = [float(x) for x in args.candidates.split(",")] if args.candidates else []
    report["candidates"] = {}
    for mt in cands + [args.max_transition]:
        row = {}
        for c, t in data.items():
            cx = c_at_transition(t, mt)
            vals = [v for lst in cx.values() for v, _ in lst]
            if any(v is None for v in vals):
                raise SystemExit("%s: an arc does not reach %g ps inside the sweep range" % (c, mt))
            row[c] = {"c_table_ff": round(max(vals), 4), "c_pin_ff": round(min(vals), 4)}
        report["candidates"][str(mt)] = row
    mt = args.max_transition
    i1_low = sig_floor(fast["transition_ps"], 2)
    if i1_low > fast["transition_ps"]:
        raise SystemExit("index_1 low above fastest transition")
    index_1 = geometric(i1_low, mt, 7, 3)
    index_1[-1] = mt
    bump = set(args.bump.split(",")) if args.bump else set()
    tpl_cells = {}
    for c in names:
        c_mt = report["candidates"][str(mt)][c]["c_table_ff"]
        last = grid_ceil(c_mt)
        if c in bump:
            # The final table of this cell did not reach max_transition at its last load
            # (the sweep estimate of c_mt was slightly low): use the next 2^(1/4) fF step.
            last = float("%.4g" % (2 ** ((round(math.log2(last) * 4) + 1) / 4.0)))
        idx2 = geometric(c_low, last, 7, 4)
        idx2[0], idx2[-1] = c_low, last
        tag = ("%g" % last).replace(".", "p")
        tpl_cells[c] = {"c_mt_ff": c_mt, "index_2_ff": idx2, "tag": tag}
        if c in bump:
            tpl_cells[c]["bumped"] = True
    out = {"flavor": args.flavor, "vt": args.vt, "date": args.date, "cells_measured": len(names),
           "max_transition_ps": mt, "index_1_ps": index_1, "c_low_ff": c_low,
           "cells": tpl_cells, "measured": report}
    Path(args.out).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print("wrote %s: max_transition %g ps, index_1 %s, c_low %g fF, fastest %s, FO4(INVx1) %g ps"
          % (args.out, mt, index_1, c_low, fast, fo4s["INVx1"]))


# ------------------------------------------------------------------- merge
def set_max_cap(cell, body, mt, last_load, notes):
    out, last = [], 0
    for pin, s, e in list(L.top_groups(body, "pin")):
        chunk = body[s:e]
        if L.pin_attr(chunk, "direction") != "output":
            continue
        vals = []
        for _, ts, te in L.top_groups(chunk, "timing"):
            tm = chunk[ts:te]
            tables = []
            for kind in ("rise_transition", "fall_transition"):
                for _, a, b in L.top_groups(tm, kind):
                    tables.append((kind,) + L.table(tm[a:b]))
            if not tables:
                continue
            loads, env = arc_envelope(tables, mt)
            vals.append(L.crossing(loads, env, mt))
        reached = [v for v in vals if v is not None]
        if not reached:
            raise SystemExit("%s/%s: no timing arc reaches max_transition inside the table; "
                             "run analyze with --bump %s and characterize the cell again" % (cell, pin, cell))
        c_pin = min(reached)
        cap = float("%.4g" % min(0.9 * c_pin, last_load))
        new, n = re.subn(r"(\n\s*max_capacitance\s*:\s*)[0-9.eE+-]+;", lambda m: m.group(1) + "%g;" % cap,
                         chunk, count=1)
        if n != 1:
            raise ValueError("%s/%s: no max_capacitance" % (cell, pin))
        notes.append("%s/%s c_mt_pin=%.4g max_capacitance=%g%s" % (
            cell, pin, c_pin, cap, " (last index_2)" if cap == last_load else ""))
        out.append(body[last:s] + new)
        last = e
    out.append(body[last:])
    return "".join(out)


def removal_timings(text, pin):
    out = {}
    for name, s, e in L.top_groups(text, "pin"):
        if name != pin:
            continue
        ch = text[s:e]
        for _, ts, te in L.top_groups(ch, "timing"):
            tm = ch[ts:te]
            tt = L.attr(tm, "timing_type") or ""
            if tt.startswith("removal"):
                out[(L.attr(tm, "related_pin"), tt, L.attr(tm, "when"))] = (s + ts, s + te, tm)
    return out


def splice_removal(full, rem):
    """Replace inf RESET removal tables of the full DFFHx1 run by the removal-only rerun."""
    fset, rset = removal_timings(full, "SET"), removal_timings(rem, "SET")
    if fset.keys() != rset.keys() or not fset:
        raise ValueError("SET removal arcs differ between runs")
    for k in fset:
        for kind in ("rise_constraint", "fall_constraint"):
            ta = [L.table(fset[k][2][s:e]) for _, s, e in L.top_groups(fset[k][2], kind)]
            tb = [L.table(rset[k][2][s:e]) for _, s, e in L.top_groups(rset[k][2], kind)]
            if len(ta) != len(tb):
                raise ValueError("SET removal %s: %s tables differ in number" % (k, kind))
            for (_, _, a), (_, _, b) in zip(ta, tb):
                d = max(abs(x - y) for ra, rb in zip(a, b) for x, y in zip(ra, rb))
                if d > 1.0:
                    raise ValueError("SET removal cross-check failed: %g ps" % d)
    freset, rreset = removal_timings(full, "RESET"), removal_timings(rem, "RESET")
    out, last = [], 0
    for k in sorted(freset, key=lambda k: freset[k][0]):
        s, e, tm = freset[k]
        if not re.search(r"\binf\b", tm):
            continue
        new = rreset[k][2]
        if re.search(r"\binf\b", new):
            raise ValueError("removal-only run still inf for %s" % (k,))
        out.append(full[last:s] + new)
        last = e
    out.append(full[last:])
    return "".join(out)


def drop_inf_removal(text):
    """Remove RESET removal timing groups whose tables are all inf. Any other inf is an error."""
    cuts = []
    for name, s, e in L.top_groups(text, "pin"):
        ch = text[s:e]
        for _, ts, te in L.top_groups(ch, "timing"):
            tm = ch[ts:te]
            if not re.search(r"\binf\b", tm):
                continue
            if name != "RESET" or not (L.attr(tm, "timing_type") or "").startswith("removal"):
                raise SystemExit("inf outside RESET removal: pin %s" % name)
            vals = re.findall(r"-?[0-9.]+(?:e[-+]?\d+)?|inf", " ".join(re.findall(r"values\s*\((.*?)\);", tm, re.S)))
            if set(vals) != {"inf"}:
                raise SystemExit("partly inf RESET removal table")
            a = text.rfind("\n", 0, s + ts) + 1
            cuts.append((a, s + te + 1 if text[s + te] == "\n" else s + te))
    out, last = [], 0
    for a, b in sorted(cuts):
        out.append(text[last:a])
        last = b
    out.append(text[last:])
    return "".join(out), len(cuts)


HEADER_NOTE = """  /* Table template: index_1 (input slew) %s ps; max_transition %g ps (the last index_1 point).
     Per-cell index_2 (load): 7 geometric points from %g fF to the load where the output transition
     reaches max_transition at the max_transition input slew (rounded up to a 2^(n/4) fF step).
     Output pin max_capacitance = min(0.9 x load where max(rise, fall) output transition = max_transition
     at the max_transition input slew, last index_2 point). Native BSIM-CMG v111, Spectre, TT 0.7 V 25 C.
     See PDK Development/characterization/v111_template/README.md. */
"""


def merge(args):
    work = Path(args.work)
    tpl = json.loads(Path(args.template).read_text())
    # the released reference Liberty and LEF use the full names (<base>_<STACK>_<VT>)
    ref = {L.base_name(k): v for k, v in L.cells(Path(args.reference).read_text()).items()}
    areas = lef_areas(Path(args.lef).read_text())
    mt = tpl["max_transition_ps"]
    header, templates, bodies, notes = None, {}, {}, []
    for cell in C.CELLS:
        text = (work / "runs" / cell / "candidate.lib").read_text()
        if re.search(r"\binf\b", text):
            rem = work / "runs" / (cell + "_removal") / "candidate.lib"
            if cell == "DFFHx1" and rem.is_file():
                text = splice_removal(text, rem.read_text())
                notes.append("DFFHx1 RESET removal tables from the removal-only run")
            elif cell == "DFFHx1" and args.drop_inf_removal:
                text, dropped = drop_inf_removal(text)
                notes.append("DFFHx1: dropped %d RESET removal group(s) with only inf values (LIB-52)" % dropped)
            else:
                raise SystemExit("%s: inf in tables and no removal-only run" % cell)
        first = re.search(r"^[ \t]*cell\s*\(", text, re.M).start()
        head = text[:first]
        starts = []
        for kind in ("lu_table_template", "power_lut_template"):
            for name, s, e in L.groups(head, kind):
                starts.append(s)
                blk = head[s:e]
                if name in templates and templates[name] != blk:
                    raise SystemExit("template %s differs in %s" % (name, cell))
                templates.setdefault(name, blk)
        if header is None:
            header = head[:min(starts)]
        body = L.cells(text)[cell]
        c = tpl["cells"][cell]
        body = set_max_cap(cell, body, mt, c["index_2_ff"][-1], notes)
        area = "%g" % areas[cell]
        body, n = re.subn(r"(\n\s*area\s*:\s*)[0-9.eE+-]+;", lambda m: m.group(1) + area + ";", body, count=1)
        if n != 1:
            raise SystemExit("%s: no area" % cell)
        check_interface(cell, body, ref[cell])
        bodies[cell] = body
    header = re.sub(r"^library\s*\([^)]*\)", "library (%s)" % args.name, header, count=1)
    header = re.sub(r"^\s*/\* Models written by Liberate.*\*/\n", "", header, flags=re.M)
    header = re.sub(r'date : "[^"]*";', 'date : "$Date: %s $";' % tpl["date"], header, count=1)
    header, n = re.subn(r"(default_max_transition\s*:\s*)[0-9.]+;\n",
                        lambda m: m.group(1) + "%g;\n" % mt + HEADER_NOTE % (
                            ", ".join("%g" % v for v in tpl["index_1_ps"]), mt, tpl["c_low_ff"]), header)
    if n != 1:
        raise SystemExit("no default_max_transition in header")
    kind_order = ("constraint_template", "mpw_constraint_template", "passive_power_template", "delay_template",
                  "power_template")

    def tkey(name):
        k = next(i for i, p in enumerate(kind_order) if name.startswith(p))
        m = re.search(r"_([0-9p]+)$", name)
        return (k, float(m.group(1).replace("p", ".")) if m else 0.0, name)

    # The reference Liberty may also contain the cells added later (cells.NEW_CELLS);
    # merge builds only C.CELLS, so it needs them to be a subset of the reference.
    missing = sorted(set(C.CELLS) - set(ref))
    if missing:
        raise SystemExit("reference Liberty lacks cells: %s" % ", ".join(missing))
    order = sorted(C.CELLS)  # name order, as in the reference
    used = "\n".join(bodies.values())
    templates = {k: v for k, v in templates.items() if re.search(r"\(\s*%s\s*\)" % re.escape(k), used)}
    text = header + "".join(templates[k] + "\n" for k in sorted(templates, key=tkey)) + \
        "\n".join(bodies[c] for c in order) + "\n}\n"
    if 'function : "0"' in text:
        raise SystemExit('function "0" in merged lib')
    m = re.search(r'(^|[\s"(])/(?:[A-Za-z0-9_.-]+/)+', text, re.M)
    if m:
        raise SystemExit("absolute path in merged lib: %r" % m.group(0))
    if re.search(r"\b(inf|nan)\b", text, re.I) or text.count("{") != text.count("}"):
        raise SystemExit("inf/nan or unbalanced braces in merged lib")
    lib = L.cells(text)
    lo, hi_cap = 1e9, 0.0
    for cell, ct in lib.items():
        for pin, pt in L.pins(ct).items():
            if L.pin_attr(pt, "direction") != "output":
                continue
            cap = float(L.pin_attr(pt, "max_capacitance"))
            for _, _, kind, i1, i2, rows in L.transition_tables(pt):
                lo = min(lo, min(min(r) for r in rows))
                hi_cap = max(hi_cap, max(L.interp(i2, r, min(cap, i2[-1])) for r in rows))
    if lo < tpl["index_1_ps"][0] or hi_cap > mt:
        raise SystemExit("slew coverage check failed: smallest transition %.3f ps (index_1 low %g), "
                         "largest transition at max_capacitance %.2f ps (max_transition %g)"
                         % (lo, tpl["index_1_ps"][0], hi_cap, mt))
    notes.append("check: smallest output transition %.3f ps >= index_1 low %g ps; largest output transition at "
                 "max_capacitance %.2f ps <= max_transition %g ps" % (lo, tpl["index_1_ps"][0], hi_cap, mt))
    # released cell names <base>_<STACK>_<VT> and threshold_voltage_group (the runs use base names)
    text = L.release_cells(text, tpl["flavor"], tpl["vt"])
    Path(args.out).write_text(text)
    if args.notes:
        Path(args.notes).write_text("\n".join(notes) + "\n")
    print("wrote %s (%d cells, %d templates)" % (args.out, len(bodies), len(templates)))


def lef_areas(text):
    """Cell area (um^2) = LEF SIZE width x height."""
    areas = {}
    for m in re.finditer(r"^MACRO\s+(\S+)(.*?)^END\s+\1\b", text, re.M | re.S):
        s = re.search(r"SIZE\s+([0-9.]+)\s+BY\s+([0-9.]+)", m.group(2))
        if s:
            areas[L.base_name(m.group(1))] = round(float(s.group(1)) * float(s.group(2)), 9)
    missing = [c for c in C.CELLS if c not in areas]
    if missing:
        raise SystemExit("LEF SIZE missing for " + ",".join(missing))
    return areas


def check_interface(cell, body, ref):
    """Pins, directions and functions must match the reference library."""
    def sig(t):
        d = {}
        for p, pt in L.pins(t).items():
            d[p] = (L.pin_attr(pt, "direction"), L.pin_attr(pt, "function"))
        return d
    a, b = sig(body), sig(ref)
    if a != b:
        raise SystemExit("%s: pins/functions differ from reference: %s vs %s" % (cell, a, b))


# -------------------------------------------------------------------- main
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("stage")
    s.add_argument("--stage", choices=["sweep", "final"], required=True)
    s.add_argument("--flavor", choices=["fspr", "bpr"], required=True)
    s.add_argument("--vt", choices=["rvt", "lvt"], required=True)
    s.add_argument("--work", required=True)
    s.add_argument("--card", help="HSPICE LEVEL=72 card (default: the published card of flavor/vt)")
    s.add_argument("--template", help="template JSON from analyze (final stage)")
    s.add_argument("--cells")
    s.add_argument("--removal-only", action="store_true", help="DFFHx1 RESET removal rerun")
    r = sub.add_parser("run")
    r.add_argument("--work", required=True)
    r.add_argument("--jobs", type=int, default=6)
    r.add_argument("--threads", type=int, default=4)
    r.add_argument("--cells")
    r.add_argument("--liberate", default=os.environ.get("LIBERATE_BIN", "liberate"))
    r.add_argument("--spectre", default=os.environ.get("SPECTRE_BIN", "spectre"))
    a = sub.add_parser("analyze")
    a.add_argument("--work", required=True, help="sweep work directory")
    a.add_argument("--flavor", choices=["fspr", "bpr"], required=True)
    a.add_argument("--vt", choices=["rvt", "lvt"], required=True)
    a.add_argument("--max-transition", type=float, required=True, help="ps")
    a.add_argument("--candidates", help="comma list of other max_transition values (ps) to report")
    a.add_argument("--date", required=True, help="date string written to the Liberty header")
    a.add_argument("--out", required=True)
    a.add_argument("--partial", action="store_true", help="use only the finished cells (early start)")
    a.add_argument("--bump", help="comma list of cells whose index_2 high end moves up one 2^(1/4) step")
    m = sub.add_parser("merge")
    m.add_argument("--work", required=True, help="final work directory")
    m.add_argument("--template", required=True)
    m.add_argument("--reference", required=True, help="Liberty file with the cell interfaces (pins, functions)")
    m.add_argument("--lef", required=True, help="cell LEF; area = SIZE width x height")
    m.add_argument("--name", required=True, help="library name")
    m.add_argument("--out", required=True)
    m.add_argument("--notes")
    m.add_argument("--drop-inf-removal", action="store_true",
                   help="DFFHx1: drop RESET removal groups with only inf values (Liberate LIB-52)")
    args = p.parse_args()
    if args.cmd == "stage" and args.stage == "final" and not args.template:
        p.error("--template is required for the final stage")
    return {"stage": stage, "run": run, "analyze": analyze, "merge": merge}[args.cmd](args) or 0


if __name__ == "__main__":
    sys.exit(main())
