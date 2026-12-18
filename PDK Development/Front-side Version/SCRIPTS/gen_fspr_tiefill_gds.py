#!/usr/bin/env python3
"""Generate FSPR (Front-side, 6T, 144 nm) TIEHIx1/TIELOx1/FILLx{1,2,4,8} GDS.

Geometry follows INVx1 in 3nm_GAA_FSPR_144nm.gds (nm units below).
Usage: gen_fspr_tiefill_gds.py <out.gds>
Cell names: <base>_FSPR_RVT (TIEHIx1_FSPR_RVT); the tie and filler cells are RVT only.
"""
import argparse
import datetime

import gdstk

H = 144
PP = 42  # poly pitch
L = dict(well=1, fin=2, Gate=7, GCut=10, Active=11, Nsel=12, Psel=13,
         LIG=16, LISD=17, V0=18, M1=19, SDT=88, BND=100)
PIN = 251


def r(c, layer, x0, y0, x1, y1):
    c.add(gdstk.rectangle((x0 / 1000, y0 / 1000), (x1 / 1000, y1 / 1000),
                          layer=L[layer], datatype=0))


def lab(c, layer, text, x, y):
    c.add(gdstk.Label(text, (x / 1000, y / 1000), layer=L[layer], texttype=PIN))


def common(c, w):
    """Rails, well, selects, boundary, edge gates (same as INVx1)."""
    r(c, "well", 0, 72, w, H)
    r(c, "Nsel", 0, 0, w, 72)
    r(c, "Psel", 0, 72, w, H)
    r(c, "BND", 0, 0, w, H)
    # front-side M1 power rails and the LIG rail copy (as in every FSPR cell)
    for lay in ("M1", "LIG"):
        r(c, lay, -9, -6, w + 9, 6)
        r(c, lay, -9, 138, w + 9, 150)
    # gate cut over the rails: 20 nm (y -10..10 and 134..154), as in INVx1
    r(c, "GCut", -9, -10, w + 9, 10)
    r(c, "GCut", -9, 134, w + 9, 154)
    lab(c, "M1", "VSS", w / 2, 0)
    lab(c, "M1", "VDD", w / 2, H)


def dummy_gate(c, x):
    """Gate on a cell pitch with a mid-row gate cut (INVx1 edge gate)."""
    r(c, "Gate", x - 6, -6, x + 6, 150)
    r(c, "GCut", x - 8, 66, x + 8, 78)


def fill(lib, n):
    w = n * PP
    c = lib.new_cell(f"FILLx{n}_FSPR_RVT")
    common(c, w)
    for k in range(n + 1):
        dummy_gate(c, k * PP)
    return c


def tie(lib, name, hi):
    """84 nm (2 CPP) cell. One real gate at x=42 shared by N and P.

    Left column (x 11..31) and right column (x 53..73) are the
    source/drain regions, as in INVx1. M1 tracks: left x 15..27,
    right x 57..69. The gate contact (LIG + V0) is on the left track.

    TIEHI: MM0 net0 net0 VSS (NMOS drain = bottom-left, diode via M1/LIG),
           MM1 H net0 VDD (PMOS source top-left, drain top-right = H).
    TIELO: MM1 net0 net0 VDD (PMOS drain = top-left, diode via M1/LIG),
           MM0 L net0 VSS (NMOS source bottom-left, drain bottom-right = L).
    """
    w = 84
    c = lib.new_cell(name + "_FSPR_RVT")
    common(c, w)
    dummy_gate(c, 0)
    dummy_gate(c, 84)
    r(c, "Gate", 36, -6, 48, 150)
    r(c, "fin", 0, 21, w, 51)
    r(c, "fin", 0, 93, w, 123)
    r(c, "Active", 11, 16, 73, 56)
    r(c, "Active", 11, 88, 73, 128)
    # gate contact (LIG) to the left M1 track, as INVx1 input A
    r(c, "LIG", 15, 66, 48, 78)
    r(c, "V0", 15, 66, 27, 78)

    def nsrc(x0):   # NMOS source tied to the VSS rail (LISD + V0)
        r(c, "LISD", x0, 0, x0 + 20, 56)
        r(c, "SDT", x0, 21, x0 + 20, 51)
        r(c, "V0", x0 + 4, -6, x0 + 16, 6)

    def psrc(x0):   # PMOS source tied to the VDD rail
        r(c, "LISD", x0, 88, x0 + 20, 144)
        r(c, "SDT", x0, 88, x0 + 20, 123)
        r(c, "V0", x0 + 4, 138, x0 + 16, 150)

    def ndrn(x0):   # NMOS drain to M1
        r(c, "LISD", x0, 16, x0 + 20, 56)
        r(c, "SDT", x0, 16, x0 + 20, 56)
        r(c, "V0", x0 + 4, 30, x0 + 16, 42)

    def pdrn(x0):   # PMOS drain to M1
        r(c, "LISD", x0, 88, x0 + 20, 128)
        r(c, "SDT", x0, 88, x0 + 20, 128)
        r(c, "V0", x0 + 4, 102, x0 + 16, 114)

    if hi:
        ndrn(11)                         # net0
        psrc(11)                         # VDD
        nsrc(53)                         # VSS
        pdrn(53)                         # H
        r(c, "M1", 15, 22.75, 27, 85.25)  # net0 (internal)
        r(c, "M1", 57, 22.75, 69, 121.25)  # H
        lab(c, "M1", "H", 63, 72)
    else:
        pdrn(11)                         # net0
        nsrc(11)                         # VSS
        psrc(53)                         # VDD
        ndrn(53)                         # L
        r(c, "M1", 15, 58.75, 27, 121.25)  # net0 (internal)
        r(c, "M1", 57, 22.75, 69, 121.25)  # L
        lab(c, "M1", "L", 63, 72)
    return c


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", help="output GDS file")
    args = ap.parse_args()
    lib = gdstk.Library("3nm_GAA_FSPR_tiefill", unit=1e-6, precision=2.5e-10)
    tie(lib, "TIEHIx1", True)
    tie(lib, "TIELOx1", False)
    for n in (1, 2, 4, 8):
        fill(lib, n)
    lib.write_gds(args.out, timestamp=datetime.datetime(2026, 1, 1))


if __name__ == "__main__":
    main()
