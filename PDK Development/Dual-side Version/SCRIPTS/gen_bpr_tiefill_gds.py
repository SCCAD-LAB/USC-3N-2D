#!/usr/bin/env python3
"""Generate BPR (Dual-side, 5T, 120 nm) TIEHIx1/TIELOx1/FILLx{1,2,4,8} GDS.

Geometry follows INVx1 in 3nm_GAA_BPR_120nm.gds (nm units below).
Usage: gen_gds.py <out.gds>
Cell names: <base>_BPR_RVT (TIEHIx1_BPR_RVT); the tie and filler cells are RVT only.
"""
import sys
import gdstk

H = 120
PP = 42  # poly pitch
L = dict(well=1, fin=2, Gate=7, Dummy=8, GCut=10, Active=11, Nsel=12, Psel=13,
         VBPR=14, MBPR=15, LIG=16, LISD=17, V0=18, M1=19, SDT=88, BND=100)
PIN = 251


def r(c, layer, x0, y0, x1, y1):
    c.add(gdstk.rectangle((x0 / 1000, y0 / 1000), (x1 / 1000, y1 / 1000), layer=L[layer], datatype=0))


def lab(c, layer, text, x, y):
    c.add(gdstk.Label(text, (x / 1000, y / 1000), layer=L[layer], texttype=PIN))


def common(c, w, dummies_mid_cut=True):
    """Rails, wells, selects, boundary, dummy/edge gates (same as INVx1)."""
    r(c, "well", 0, 60, w, 120)
    r(c, "Nsel", 0, 0, w, 60)
    r(c, "Psel", 0, 60, w, 120)
    r(c, "BND", 0, 0, w, H)
    # BPR power rails and the LIG rail copy (as in every BPR cell)
    for lay in ("MBPR", "LIG"):
        r(c, lay, -9, -12.5, w + 9, 12.5)
        r(c, lay, -9, 107.5, w + 9, 132.5)
    # gate cut over the rails: 26 nm (y -13..13 and 107..133), as in all
    # 57 BPR cells. It must cover the 25 nm LIG rail.
    r(c, "GCut", -9, -13, w + 9, 13)
    r(c, "GCut", -9, 107, w + 9, 133)
    lab(c, "MBPR", "VSS", w / 2, 0)
    lab(c, "MBPR", "VDD", w / 2, 120)


def dummy_gate(c, x):
    r(c, "Gate", x - 6, -5, x + 6, 125)
    r(c, "Dummy", x - 6, -5, x + 6, 125)
    r(c, "GCut", x - 8, 54, x + 8, 66)


def fill(lib, n):
    w = n * PP
    c = lib.new_cell(f"FILLx{n}_BPR_RVT")
    common(c, w)
    for k in range(n + 1):
        dummy_gate(c, k * PP)
    return c


def tie(lib, name, hi):
    """84 nm (2 CPP) cell. One real gate at x=42 shared by N and P.

    TIEHI: MN0 net0 net0 VSS (NMOS drain = bottom-left, diode via M1/LIG),
           MP0 H net0 VDD (PMOS source top-left, drain top-right = H).
    TIELO: MP0 net0 net0 VDD (PMOS drain = top-left, diode via M1/LIG),
           MN0 L net0 VSS (NMOS source bottom-left, drain bottom-right = L).
    """
    w = 84
    c = lib.new_cell(name + "_BPR_RVT")
    common(c, w)
    dummy_gate(c, 0)
    dummy_gate(c, 84)
    r(c, "Gate", 36, -5, 48, 125)
    r(c, "fin", 0, 20, w, 40)
    r(c, "fin", 0, 80, w, 100)
    r(c, "Active", 0, 15, w, 45)
    r(c, "Active", 0, 75, w, 105)
    for x0 in (11, 53):
        r(c, "LISD", x0, 15, x0 + 20, 45)
        r(c, "LISD", x0, 75, x0 + 20, 105)
    # gate contact (LIG) to left M1 track, like INVx1 input A
    r(c, "LIG", 15, 54, 48, 66)
    r(c, "V0", 15, 54, 27, 66)
    if hi:
        # left: NMOS drain (net0, bottom) / PMOS source (VDD, top)
        r(c, "SDT", 11, 20, 31, 40)
        r(c, "SDT", 11, 75, 31, 120)
        r(c, "VBPR", 11, 114, 31, 126)
        # right: NMOS source (VSS, bottom) / PMOS drain (H, top)
        r(c, "SDT", 53, 0, 73, 45)
        r(c, "VBPR", 53, -6, 73, 6)
        r(c, "SDT", 53, 75, 73, 105)
        r(c, "V0", 15, 24, 27, 36)      # net0 drain -> M1
        r(c, "V0", 57, 84, 69, 96)      # H drain -> M1
        r(c, "M1", 15, 18, 27, 72)      # net0 (internal)
        r(c, "M1", 57, 48, 69, 102)     # H
        lab(c, "M1", "H", 63, 75)
    else:
        # left: PMOS drain (net0, top) / NMOS source (VSS, bottom)
        r(c, "SDT", 11, 75, 31, 105)
        r(c, "SDT", 11, 0, 31, 45)
        r(c, "VBPR", 11, -6, 31, 6)
        # right: PMOS source (VDD, top) / NMOS drain (L, bottom)
        r(c, "SDT", 53, 75, 73, 120)
        r(c, "VBPR", 53, 114, 73, 126)
        r(c, "SDT", 53, 20, 73, 40)
        r(c, "V0", 15, 84, 27, 96)      # net0 drain -> M1
        r(c, "V0", 57, 24, 69, 36)      # L drain -> M1
        r(c, "M1", 15, 48, 27, 102)     # net0 (internal)
        r(c, "M1", 57, 18, 69, 72)      # L
        lab(c, "M1", "L", 63, 45)
    return c


def main():
    lib = gdstk.Library("3nm_GAA_BPR_tiefill", unit=1e-6, precision=2.5e-10)
    tie(lib, "TIEHIx1", True)
    tie(lib, "TIELOx1", False)
    for n in (1, 2, 4, 8):
        fill(lib, n)
    lib.write_gds(sys.argv[1], timestamp=__import__("datetime").datetime(2026, 1, 1))


if __name__ == "__main__":
    main()
