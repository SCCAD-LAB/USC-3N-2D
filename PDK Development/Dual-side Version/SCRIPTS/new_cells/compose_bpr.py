#!/usr/bin/env python3
"""Compose the new BPR (120 nm row) cells from existing clean BPR layouts.
usage: compose_bpr.py <bpr.gds> <bpr.cdl> <out.gds> <out.cdl> [cell ...]
<bpr.gds> / <bpr.cdl>: the RVT views (3nm_GAA_BPR_120nm_rvt.*); cells are named <base>_BPR_RVT.
Same method as compose.py (FSPR). The rails are on MBPR (no M1 rails); M1
strips span y 72..408; gate contacts are at y 216..264."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "Front-side Version", "SCRIPTS", "new_cells"))
import compose as F  # noqa: E402
import klayout.db as k  # noqa: E402

F.H = 480
F.RAILTXT = (15, 251)
F.RAIL_GCUT_Y = ((-52, 52), (428, 532))  # as 54 of the 57 BPR cells
F.STACK = "BPR"  # cell names <base>_BPR_RVT
W = F.W
strip_m2, mirr = F.strip_m2, F.mirr
Y0 = 216  # bridge band (gate-contact row)
S = {}


def bridge(x1, x2, y=Y0):
    return [("M1", x1, y, x2, y + 48)]


def chain(cells, out_x, in_x):
    parts, extra, ox = [], [], 0
    for i, c in enumerate(cells):
        parts.append((c, ox, False))
        if i + 1 < len(cells):
            extra += bridge(ox + out_x[i], ox + W[c] + in_x[i + 1] + 48)
        ox += W[c]
    return parts, extra, ox


def two_stage(name, first, inv, first_out, ports, labels):
    parts, extra, w = chain([first, inv], [first_out, None], [None, 60])
    fports = {p: p for p in ports if p != "Y"}
    fports["Y"] = "n1"
    S[name] = dict(parts=parts, extra=extra, width=w, nets=[fports, {"A": "n1", "Y": "Y"}],
                   ports=ports + ["VDD", "VSS"], labels=labels)


L = 240
two_stage("AND2x2", "NAND2x1", "INVx2", 396, ["A", "B", "Y"], {"A": (84, L), "B": (252, L), "Y": (504 + 420, L)})
two_stage("AND2x4", "NAND2x1", "INVx4", 396, ["A", "B", "Y"], {"A": (84, L), "B": (252, L), "Y": (504 + 756, L)})
two_stage("OR2x2", "NOR2x1", "INVx2", 396, ["A", "B", "Y"], {"A": (84, L), "B": (252, L), "Y": (504 + 420, L)})
two_stage("OR2x4", "NOR2x1", "INVx4", 396, ["A", "B", "Y"], {"A": (84, L), "B": (252, L), "Y": (504 + 756, L)})
two_stage("AND3x2", "NAND3x1", "INVx2", 564, ["A", "B", "C", "Y"],
          {"A": (84, L), "B": (252, L), "C": (420, L), "Y": (672 + 420, L)})
two_stage("OR3x2", "NOR3x1", "INVx2", 564, ["A", "B", "C", "Y"],
          {"A": (84, L), "B": (252, L), "C": (420, L), "Y": (672 + 420, L)})
two_stage("BUFx12", "INVx3", "INVx12", 564, ["A", "Y"], {"A": (84, L), "Y": (672 + 2100, L)})
two_stage("BUFx16", "INVx4", "INVx16", 732, ["A", "Y"], {"A": (84, L), "Y": (840 + 2772, L)})

w = 840
S["NAND2x4"] = dict(parts=[("NAND2x2", 0, False), ("NAND2x2", w, True)], width=2 * w,
                    extra=bridge(732, mirr(w, w, 732) + 48)
                    + [("M1", 228, 408, 276, 440), ("M1", mirr(w, w, 228), 408, mirr(w, w, 228) + 48, 440)]
                    + strip_m2([60, mirr(w, w, 60)], 184) + strip_m2([228, mirr(w, w, 228)], 376),  # V1 window for B
                    nets=[{}, {}], ports=["A", "B", "VDD", "VSS", "Y"],
                    labels={"A": (84, 300), "B": (840, 240), "Y": (252, 320)})
S["NOR2x4"] = dict(parts=[("NOR2x2", 0, False), ("NOR2x2", w, True)], width=2 * w,
                   extra=bridge(732, mirr(w, w, 732) + 48, 120)
                   + [("M1", 228, 40, 276, 72), ("M1", mirr(w, w, 228), 40, mirr(w, w, 228) + 48, 72)]
                   + strip_m2([60, mirr(w, w, 60)], 248) + strip_m2([228, mirr(w, w, 228)], 56),  # V1 window for B
                   nets=[{}, {}], ports=["A", "B", "VDD", "VSS", "Y"],
                   labels={"A": (84, 160), "B": (840, 144), "Y": (252, 180)})
w = 672
S["AOI21x2"] = dict(parts=[("AOI21x1", 0, False), ("AOI21x1", w, True)], width=2 * w,
                    extra=bridge(564, mirr(w, w, 564) + 48)
                    + [("M1", 60, 40, 108, 72), ("M1", mirr(w, w, 60), 40, mirr(w, w, 60) + 48, 72)]
                    + strip_m2([60, mirr(w, w, 60)], 56) + strip_m2([228, mirr(w, w, 228)], 152)
                    + strip_m2([396, mirr(w, w, 396)], 248),
                    nets=[{}, {}], ports=["A", "B", "C", "VDD", "VSS", "Y"],
                    labels={"A": (84, 240), "B": (252, 240), "C": (420, 240), "Y": (588, 240)})
S["OAI21x2"] = dict(parts=[("OAI21x1", 0, False), ("OAI21x1", w, True)], width=2 * w,
                    extra=bridge(564, mirr(w, w, 564) + 48)
                    + [("M1", 60, 392, 108, 452), ("M1", mirr(w, w, 60), 392, mirr(w, w, 60) + 48, 452)]
                    + strip_m2([396, mirr(w, w, 396)], 196) + strip_m2([228, mirr(w, w, 228)], 292)
                    + strip_m2([60, mirr(w, w, 60)], 388),
                    nets=[{}, {}], ports=["A", "B", "C", "VDD", "VSS", "Y"],
                    labels={"A": (84, 240), "B": (252, 240), "C": (420, 240), "Y": (588, 240)})

parts, extra, wt = chain(["DFFHQNx1", "INVx1", "INVx2"], [2748, 228, None], [None, 60, 60])
S["DFFHQNx2"] = dict(parts=parts, extra=extra, width=wt,
                     nets=[{"CK": "CK", "D": "D", "QN": "q1"}, {"A": "q1", "Y": "q2"}, {"A": "q2", "Y": "QN"}],
                     ports=["CK", "D", "QN", "VDD", "VSS"],
                     labels={"CK": (196, L), "D": (588, L), "QN": (2856 + 336 + 420, L)})

for name, n in (("HBx1", 4), ("HBx2", 8), ("HBx3", 12), ("HBx4", 16)):
    parts, extra, wt = chain(["INVx1"] * n, [228] * n, [60] * n)
    nets = [{"A": "A" if i == 0 else "d%d" % i, "Y": "Y" if i == n - 1 else "d%d" % (i + 1)} for i in range(n)]
    S[name] = dict(parts=parts, extra=extra, width=wt, nets=nets, ports=["A", "VDD", "VSS", "Y"],
                   labels={"A": (84, L), "Y": (336 * (n - 1) + 252, L)})

o_dhl, o_and, o_inv = 840, 840 + 2016, 840 + 2016 + 840
S["ICGx1"] = dict(
    parts=[("OR2x1", 0, False), ("DHLx1", o_dhl, False), ("AND2x1", o_and, False), ("INVx1", o_inv, False)],
    width=o_inv + 336,
    extra=bridge(o_dhl + 1908, o_and + 108)
    + [("M1", 732, 408, 780, 424), ("M1", o_dhl + 564, 408, o_dhl + 612, 424)] + strip_m2([732, o_dhl + 564], 360)
    + [("M1", o_and + 396, 408, o_and + 444, 424), ("M1", o_inv + 60, 408, o_inv + 108, 424)]
    + strip_m2([o_and + 396, o_inv + 60], 360)
    + [("M1", o_inv + 228, 56, o_inv + 276, 72), ("M1", o_dhl + 172, 56, o_dhl + 220, 72)]
    + strip_m2([o_dhl + 172, o_inv + 228], 72),
    nets=[{"A": "EN", "B": "SE", "Y": "ENL"}, {"CK": "CKB", "D": "ENL", "Q": "EL"},
          {"A": "EL", "B": "CK", "Y": "GCLK"}, {"A": "CK", "Y": "CKB"}],
    ports=["CK", "EN", "GCLK", "SE", "VDD", "VSS"],
    labels={"EN": (84, L), "SE": (420, L), "GCLK": (o_and + 756, L), "CK": (o_inv + 84, L)})

if __name__ == "__main__":
    src = k.Layout(); src.read(sys.argv[1])
    subs = F.read_cdl(sys.argv[2])
    names = sys.argv[5:] or list(S)
    out = k.Layout(); out.dbu = src.dbu
    cdl = []
    for n in names:
        F.build_gds(src, out, n, S[n])
        cdl.append(F.build_cdl(n, S[n], subs))
        print(n, "width", S[n]["width"] / 4000.0, "um")
    out.write(sys.argv[3])
    open(sys.argv[4], "w").write("\n".join(cdl))
