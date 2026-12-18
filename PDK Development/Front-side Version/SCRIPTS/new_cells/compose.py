#!/usr/bin/env python3
"""Compose new FSPR cells from existing clean FSPR layouts.
usage: compose.py <fspr.gds> <fspr.cdl> <out.gds> <out.cdl> [cell ...]
<fspr.gds> / <fspr.cdl>: the RVT views (GDS/3nm_GAA_FSPR_144nm_rvt.gds, CDL/3nm_GAA_FSPR_144nm_rvt.cdl).
Cells are named <base>_<STACK>_<VT> (AND2x2_FSPR_RVT); the specs below use base names.
Parts are flattened copies of existing cells (optionally mirrored in x),
abutted on the 42 nm (168 unit) grid. Inter-part nets use M1 bridges or
V1 + M2 straps. Units: GDS database units of 0.25 nm."""
import re, sys
import klayout.db as k

M1, V1, M2, BND, PINTXT = (19, 0), (21, 0), (20, 0), (100, 0), (19, 251)
H = 576
GCUT = (10, 0)
RAIL_GCUT_Y = None  # BPR: ((-52, 52), (428, 532)) so the rail GCut covers the LIG rail strip
RAILTXT = PINTXT  # layer of the VDD / VSS labels (BPR: MBPR label layer)
STACK = "FSPR"  # cell names <base>_<STACK>_<VT> (BPR: compose_bpr.py)
VT = "RVT"  # the layout is the same for RVT and LVT; add_to_repo.py writes the LVT copies


def rel(name):
    """Base name -> released cell name (INVx1 -> INVx1_FSPR_RVT)."""
    return "%s_%s_%s" % (name, STACK, VT)


def strip_m2(xs, y):
    """V1 on each M1 strip (left x of a 48-wide strip) at y..y+48, one M2 over all."""
    sh = [("V1", x, y, x + 48, y + 48) for x in xs]
    sh.append(("M2", min(xs) - 16, y, max(xs) + 48 + 16, y + 48))
    return sh


def bridge(x1, x2, y=264):
    return [("M1", x1, y, x2, y + 48)]


def chain(cells, widths, out_x, in_x):
    """Abut cells left to right; bridge output strip (out_x) to the next input strip (in_x)."""
    parts, extra, ox = [], [], 0
    for i, c in enumerate(cells):
        parts.append((c, ox, False))
        if i + 1 < len(cells):
            extra += bridge(ox + out_x[i], ox + widths[i] + in_x[i + 1] + 48)
        ox += widths[i]
    return parts, extra, ox


W = {"INVx1": 336, "INVx2": 504, "INVx3": 672, "INVx4": 840, "INVx12": 2184, "INVx16": 2856,
     "NAND2x1": 504, "NOR2x1": 504, "NAND3x1": 672, "NOR3x1": 672, "NAND2x2": 840, "NOR2x2": 840,
     "AOI21x1": 672, "OAI21x1": 672, "DFFHQNx1": 2856, "DHLx1": 2016, "AND2x1": 840, "OR2x1": 840}

SPECS = {}


def two_stage(name, first, inv, first_out, inv_in, ports, labels):
    parts, extra, w = chain([first, inv], [W[first], W[inv]], [first_out, None], [None, inv_in])
    fports = {p: p for p in ports if p != "Y"}
    fports["Y"] = "n1"
    SPECS[name] = dict(parts=parts, extra=extra, width=w,
                       nets=[fports, {"A": "n1", "Y": "Y"}], ports=ports + ["VDD", "VSS"], labels=labels)


two_stage("AND2x2", "NAND2x1", "INVx2", 396, 60, ["A", "B", "Y"], {"A": (84, 288), "B": (252, 288), "Y": (504 + 420, 288)})
two_stage("AND2x4", "NAND2x1", "INVx4", 396, 60, ["A", "B", "Y"], {"A": (84, 288), "B": (252, 288), "Y": (504 + 756, 288)})
two_stage("OR2x2", "NOR2x1", "INVx2", 396, 60, ["A", "B", "Y"], {"A": (84, 288), "B": (252, 288), "Y": (504 + 420, 288)})
two_stage("OR2x4", "NOR2x1", "INVx4", 396, 60, ["A", "B", "Y"], {"A": (84, 288), "B": (252, 288), "Y": (504 + 756, 288)})
two_stage("AND3x2", "NAND3x1", "INVx2", 564, 60, ["A", "B", "C", "Y"],
          {"A": (84, 288), "B": (252, 288), "C": (420, 288), "Y": (672 + 420, 288)})
two_stage("OR3x2", "NOR3x1", "INVx2", 564, 60, ["A", "B", "C", "Y"],
          {"A": (84, 288), "B": (252, 288), "C": (420, 288), "Y": (672 + 420, 288)})
two_stage("BUFx12", "INVx3", "INVx12", 564, 60, ["A", "Y"], {"A": (84, 288), "Y": (672 + 2100, 288)})
two_stage("BUFx16", "INVx4", "INVx16", 732, 60, ["A", "Y"], {"A": (84, 288), "Y": (840 + 2772, 288)})


def mirr(ox, w, a):
    """left x of a 48-wide strip at local x a, in a part mirrored at offset ox, width w."""
    return ox + w - a - 48


# NAND2x4 / NOR2x4: x2 cell + mirrored x2 cell; B by M1 bridge, A and Y by M2.
w = 840
SPECS["NAND2x4"] = dict(parts=[("NAND2x2", 0, False), ("NAND2x2", w, True)], width=2 * w,
                        extra=bridge(732, mirr(w, w, 732) + 48)
                        + strip_m2([60, mirr(w, w, 60)], 218) + strip_m2([228, mirr(w, w, 228)], 421),  # Y high: leaves a V1 window for B
                        nets=[{}, {}], ports=["A", "B", "VDD", "VSS", "Y"],
                        labels={"A": (84, 300), "B": (840, 288), "Y": (420, 461)})
SPECS["NOR2x4"] = dict(parts=[("NOR2x2", 0, False), ("NOR2x2", w, True)], width=2 * w,
                       extra=bridge(732, mirr(w, w, 732) + 48, 200)
                       + strip_m2([60, mirr(w, w, 60)], 310) + strip_m2([228, mirr(w, w, 228)], 107),
                       nets=[{}, {}], ports=["A", "B", "VDD", "VSS", "Y"],
                       labels={"A": (84, 200), "B": (840, 224), "Y": (420, 115)})
# AOI21x2 / OAI21x2: x1 cell + mirrored x1 cell; Y by M1 bridge, A/B/C by M2.
w = 672
SPECS["AOI21x2"] = dict(parts=[("AOI21x1", 0, False), ("AOI21x1", w, True)], width=2 * w,
                        extra=bridge(564, mirr(w, w, 564) + 48)
                        + [("M1", 228, 374, 276, 378), ("M1", mirr(w, w, 228), 374, mirr(w, w, 228) + 48, 378)]
                        + strip_m2([60, mirr(w, w, 60)], 107) + strip_m2([396, mirr(w, w, 396)], 218)
                        + strip_m2([228, mirr(w, w, 228)], 314),
                        nets=[{}, {}], ports=["A", "B", "C", "VDD", "VSS", "Y"],
                        labels={"A": (84, 250), "B": (252, 250), "C": (420, 288), "Y": (588, 288)})
SPECS["OAI21x2"] = dict(parts=[("OAI21x1", 0, False), ("OAI21x1", w, True)], width=2 * w,
                        extra=bridge(564, mirr(w, w, 564) + 48)
                        + strip_m2([396, mirr(w, w, 396)], 218) + strip_m2([228, mirr(w, w, 228)], 314)
                        + strip_m2([60, mirr(w, w, 60)], 410),
                        nets=[{}, {}], ports=["A", "B", "C", "VDD", "VSS", "Y"],
                        labels={"A": (84, 288), "B": (252, 288), "C": (420, 288), "Y": (588, 288)})

# DFFHQNx2: DFFHQNx1 + INVx1 + INVx2 (two extra inversions keep QN polarity).
parts, extra, wt = chain(["DFFHQNx1", "INVx1", "INVx2"], [2856, 336, 504], [2748, 228, None], [None, 60, 60])
SPECS["DFFHQNx2"] = dict(parts=parts, extra=extra, width=wt,
                         nets=[{"CK": "CK", "D": "D", "QN": "q1"}, {"A": "q1", "Y": "q2"}, {"A": "q2", "Y": "QN"}],
                         ports=["CK", "D", "QN", "VDD", "VSS"],
                         labels={"CK": (196, 288), "D": (588, 288), "QN": (2856 + 336 + 420, 288)})

# Delay (hold) buffers HBxN: chains of 4*N INVx1 stages; N is the delay step, not the drive strength.
for name, n in (("HBx1", 4), ("HBx2", 8), ("HBx3", 12), ("HBx4", 16)):
    parts, extra, wt = chain(["INVx1"] * n, [336] * n, [228] * n, [60] * n)
    nets = [{"A": "A" if i == 0 else "d%d" % i, "Y": "Y" if i == n - 1 else "d%d" % (i + 1)} for i in range(n)]
    SPECS[name] = dict(parts=parts, extra=extra, width=wt, nets=nets, ports=["A", "VDD", "VSS", "Y"],
                       labels={"A": (84, 288), "Y": (336 * (n - 1) + 252, 288)})

# ICGx1: OR2x1 (EN + SE) -> DHLx1 (CK = CKB: the latch is open while CK is low) -> AND2x1 (GCLK = CK & EL);
# INVx1 (CK -> CKB) at the right end. D by M2 (top band), CK by M2 (top band), CKB by M2 (bottom band).
o_dhl, o_and, o_inv = 840, 840 + 2016, 840 + 2016 + 840
SPECS["ICGx1"] = dict(
    parts=[("OR2x1", 0, False), ("DHLx1", o_dhl, False), ("AND2x1", o_and, False), ("INVx1", o_inv, False)],
    width=o_inv + 336,
    extra=bridge(o_dhl + 1908, o_and + 108)
    + [("M1", 732, 485, 780, 494), ("M1", o_dhl + 564, 485, o_dhl + 612, 494)] + strip_m2([732, o_dhl + 564], 430)
    + [("M1", o_and + 396, 485, o_and + 444, 494), ("M1", o_inv + 60, 485, o_inv + 108, 494)]
    + strip_m2([o_and + 396, o_inv + 60], 430)
    + [("M1", o_inv + 228, 75, o_inv + 276, 91), ("M1", o_dhl + 172, 75, o_dhl + 220, 91)]
    + strip_m2([o_dhl + 172, o_inv + 228], 91),
    nets=[{"A": "EN", "B": "SE", "Y": "ENL"}, {"CK": "CKB", "D": "ENL", "Q": "EL"},
          {"A": "EL", "B": "CK", "Y": "GCLK"}, {"A": "CK", "Y": "CKB"}],
    ports=["CK", "EN", "GCLK", "SE", "VDD", "VSS"],
    labels={"EN": (84, 288), "SE": (420, 288), "GCLK": (o_and + 756, 288), "CK": (o_inv + 84, 288)})

LAY = {"M1": M1, "V1": V1, "M2": M2}


def read_cdl(path):
    txt = open(path).read()
    subs = {}
    for m in re.finditer(r"^\.SUBCKT (\S+) (.*?)\n(.*?)^\.ENDS", txt, flags=re.M | re.S):
        subs[m.group(1)] = (m.group(2).split(), [l for l in m.group(3).splitlines() if l.strip()])
    return subs


def build_cdl(name, sp, subs):
    lines, n = [], 0
    for i, ((cell, _, _), nm) in enumerate(zip(sp["parts"], sp["nets"])):
        ports, devs = subs[rel(cell)]
        for d in devs:
            t = d.split()
            if not t[0].upper().startswith("M"):
                continue
            def mp(x):
                if x in ("VDD", "VSS"):
                    return x
                if x in ports:
                    return nm.get(x, x)
                return "p%d_%s" % (i, x)
            lines.append("M%d %s %s %s %s" % (n, mp(t[1]), mp(t[2]), mp(t[3]), " ".join(t[4:])))
            n += 1
    return ".SUBCKT %s %s\n%s\n.ENDS %s\n" % (rel(name), " ".join(sp["ports"]), "\n".join(lines), rel(name))


def build_gds(src, out, name, sp):
    top = out.create_cell(rel(name))
    regs = {}
    for cell, ox, mir in sp["parts"]:
        c = src.cell(rel(cell))
        w = c.dbbox().width()  # not used; widths come from the spec
        t = k.Trans(k.Trans.M90, ox + W[cell], 0) if mir else k.Trans(ox, 0)
        for li in src.layer_indexes():
            inf = src.get_info(li)
            if (inf.layer, inf.datatype) == BND or inf.datatype != 0:
                continue
            r = k.Region(c.begin_shapes_rec(li)).transformed(t)
            key = (inf.layer, inf.datatype)
            regs.setdefault(key, k.Region()).insert(r)
    for (ln, x1, y1, x2, y2) in sp["extra"]:
        regs.setdefault(LAY[ln], k.Region()).insert(k.Box(x1, y1, x2, y2))
    for key, r in sorted(regs.items()):
        li = out.layer(key[0], key[1])
        r = r.merged()
        if key == GCUT:
            # rail GCut strips of different parts can differ in height: use one rectangle per rail
            fixed = k.Region()
            for p in r.each():
                b = p.bbox()
                if b.bottom < 0 < b.top or b.bottom < H < b.top:
                    if RAIL_GCUT_Y:
                        y1, y2 = RAIL_GCUT_Y[0] if b.bottom < 0 else RAIL_GCUT_Y[1]
                        b = k.Box(b.left, min(b.bottom, y1), b.right, max(b.top, y2))
                    fixed.insert(b)
                else:
                    fixed.insert(p)
            r = fixed.merged()
        top.shapes(li).insert(r)
    top.shapes(out.layer(*BND)).insert(k.Box(0, 0, sp["width"], H))
    lt = out.layer(*PINTXT)
    for p, (x, y) in sp["labels"].items():
        top.shapes(lt).insert(k.Text(p, k.Trans(x, y)))
    lr = out.layer(*RAILTXT)
    top.shapes(lr).insert(k.Text("VSS", k.Trans(sp["width"] // 2, 0)))
    top.shapes(lr).insert(k.Text("VDD", k.Trans(sp["width"] // 2, H)))
    return top


if __name__ == "__main__":
    src = k.Layout(); src.read(sys.argv[1])
    subs = read_cdl(sys.argv[2])
    names = sys.argv[5:] or list(SPECS)
    out = k.Layout(); out.dbu = src.dbu
    cdl = []
    for n in names:
        build_gds(src, out, n, SPECS[n])
        cdl.append(build_cdl(n, SPECS[n], subs))
        print(n, "width", SPECS[n]["width"], "=", SPECS[n]["width"] / 4000.0, "um")
    out.write(sys.argv[3])
    open(sys.argv[4], "w").write("\n".join(cdl))
