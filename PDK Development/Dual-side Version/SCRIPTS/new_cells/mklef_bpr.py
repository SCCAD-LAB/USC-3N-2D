#!/usr/bin/env python3
"""mklef.py <new.gds> <new.cdl> <out.lef>: LEF MACROs for the composed cells.
PIN = every M1 shape of the labelled net (M1-V1-M2 connectivity); OBS = other
M1 shapes plus all M2 and V1. Units: GDS 0.25 nm -> LEF um."""
import re, sys
import klayout.db as k
HGT = 480  # BPR row 120 nm

ly = k.Layout(); ly.read(sys.argv[1])
cdl = open(sys.argv[2]).read()
ports = {m.group(1): m.group(2).split() for m in re.finditer(r"^\.SUBCKT (\S+) (.*)$", cdl, flags=re.M)}
M1, V1, M2, BND = (ly.find_layer(19, 0), ly.find_layer(21, 0), ly.find_layer(20, 0), ly.find_layer(100, 0))
TXT = ly.find_layer(19, 251)
OUTPUTS = {"Y", "QN", "Q", "GCLK"}
CLOCKS = {}  # clock pins use USE SIGNAL, as DFFHQNx1 and DFFHx1


def u(v):
    s = "%.5f" % (v / 4000.0)
    s = s.rstrip("0").rstrip(".")
    return s if s not in ("-0", "") else "0"


def rects(region):
    out = []
    for p in region.decompose_trapezoids_to_region(k.Polygon.TD_htrapezoids).each():
        b = p.bbox()
        out.append((b.left, b.bottom, b.right, b.top))
    return sorted(out, key=lambda r: (r[1], r[0]))


def nets(cell):
    """union-find over M1 and M2 polygons connected by V1."""
    polys = [("M1", p) for p in k.Region(cell.shapes(M1)).merged().each()]
    if M2 is not None:
        polys += [("M2", p) for p in k.Region(cell.shapes(M2)).merged().each()]
    par = list(range(len(polys)))

    def f(i):
        while par[i] != i:
            par[i] = par[par[i]]; i = par[i]
        return i
    vias = list(k.Region(cell.shapes(V1)).each()) if V1 is not None else []
    for v in vias:
        hit = [i for i, (_, p) in enumerate(polys) if k.Region(p).interacting(k.Region(v)).count()]
        for i in hit[1:]:
            par[f(i)] = f(hit[0])
    return polys, f


def macro(name):
    c = ly.cell(name)
    w = k.Region(c.shapes(BND)).bbox().width()
    polys, f = nets(c)
    labels = {}
    for s in c.shapes(TXT).each():
        if s.is_text():
            pt = k.Point(s.text.x, s.text.y)
            for i, (lay, p) in enumerate(polys):
                if lay == "M1" and p.inside(pt) or (lay == "M1" and p.bbox().contains(pt) and k.Region(p).interacting(k.Region(k.Box(pt.x - 1, pt.y - 1, pt.x + 1, pt.y + 1))).count()):
                    labels.setdefault(s.text_string, f(i)); break
    pinpolys, pinm2, pinv1 = {}, {}, {}
    used = set()
    vias = k.Region(c.shapes(V1)) if V1 is not None else k.Region()
    usedv = k.Region()
    for pin, root in labels.items():
        reg, r2 = k.Region(), k.Region()
        for i, (lay, p) in enumerate(polys):
            if f(i) == root:
                (reg if lay == "M1" else r2).insert(p); used.add(i)
        pinpolys[pin], pinm2[pin] = reg, r2
        pinv1[pin] = vias.interacting(r2) if r2.count() else k.Region()
        usedv += pinv1[pin]
    L = ["MACRO %s" % name, "  CLASS CORE ;", "  ORIGIN 0 0 ;", "  FOREIGN %s 0 0 ;" % name,
         "  SIZE %s BY %s ;" % (u(w), u(HGT)), "  SYMMETRY X Y ;", "  SITE coreSite ;"]
    for pin in ports[name]:
        if pin in ("VDD", "VSS"):
            y1, y2 = (430, 530) if pin == "VDD" else (-50, 50)
            L += ["  PIN %s" % pin, "    DIRECTION INOUT ;", "    USE %s ;" % ("POWER" if pin == "VDD" else "GROUND"),
                  "    SHAPE ABUTMENT ;", "    PORT", "      LAYER MBPR ;",
                  "        RECT %s %s %s %s ;" % (u(-36), u(y1), u(w + 36), u(y2)), "    END", "  END %s" % pin]
            continue
        use = "CLOCK" if pin in CLOCKS.get(name, ()) else "SIGNAL"
        L += ["  PIN %s" % pin, "    DIRECTION %s ;" % ("OUTPUT" if pin in OUTPUTS else "INPUT"), "    USE %s ;" % use,
              "    PORT", "      LAYER M1 ;"]
        L += ["        RECT %s %s %s %s ;" % tuple(map(u, r)) for r in rects(pinpolys[pin])]
        for lname, reg in (("M2", pinm2[pin]), ("V1", pinv1[pin])):
            if reg.count():
                L.append("      LAYER %s ;" % lname)
                L += ["        RECT %s %s %s %s ;" % tuple(map(u, r)) for r in rects(reg.merged())]
        L += ["    END", "  END %s" % pin]
    obs1 = k.Region()
    for i, (lay, p) in enumerate(polys):
        if lay == "M1" and i not in used:
            b = p.bbox()
            if b.bottom <= -24 or b.top >= 600:  # rails
                if b.top <= 24 or b.bottom >= 552:
                    continue
            obs1.insert(p)
    obs2 = k.Region()
    for i, (lay, p) in enumerate(polys):
        if lay == "M2" and i not in used:
            obs2.insert(p)
    obsv = vias - usedv
    if True:
        L.append("  OBS")
        for lname, reg in (("M1", obs1), ("M2", obs2), ("V1", obsv), ("VBPR", k.Region(c.shapes(ly.find_layer(14, 0))))):
            if reg.count():
                L.append("    LAYER %s ;" % lname)
                L += ["      RECT %s %s %s %s ;" % tuple(map(u, r)) for r in rects(reg.merged())]
        L.append("  END")
    L.append("END %s" % name)
    missing = [p for p in ports[name] if p not in ("VDD", "VSS") and p not in labels]
    if missing:
        raise SystemExit("label not on M1 for %s %s" % (name, missing))
    return "\n".join(L) + "\n"


out = [macro(n) for n in ports]
open(sys.argv[3], "w").write("\n".join(out))
print("macros:", len(out))
