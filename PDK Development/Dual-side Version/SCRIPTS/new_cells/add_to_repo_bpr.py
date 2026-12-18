#!/usr/bin/env python3
"""add_to_repo_bpr.py <repo> <new.gds> <new.cdl> <new.lef>: add the composed BPR cells to the repo views
(BPR GDS, CDL and both BPR LEF copies, RVT and LVT).
The new cells come from compose_bpr.py and mklef_bpr.py with their RVT names (<base>_BPR_RVT). They are
added to the RVT views and, with the names <base>_BPR_LVT, to the LVT views (the layout is the
same for both Vts).
Idempotent: existing MACRO / SUBCKT / structure entries with the same name are replaced."""
import os, re, subprocess, sys

repo, ngds, ncdl, nlef = sys.argv[1:5]
FS = os.path.join(repo, "PDK Development", "Dual-side Version")
TOOLS = ["Cadence", "Synopsys"]
GDS_APPEND = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "Front-side Version",
                          "SCRIPTS", "new_cells", "gds_append.py")
RVT, SUFFIX = "_BPR_RVT", {"rvt": "_BPR_RVT", "lvt": "_BPR_LVT"}


def vt_names(text, vt):
    """RVT cell names -> names of this Vt (only the cell names carry the suffix)."""
    return re.sub(r"%s\b" % RVT, SUFFIX[vt], text)


new_cdl, new_lef = open(ncdl).read(), open(nlef).read()
for vt in ("rvt", "lvt"):
    gds = os.path.join(FS, "GDS", "3nm_GAA_BPR_120nm_%s.gds" % vt)
    cdl_path = os.path.join(FS, "CDL", "3nm_GAA_BPR_120nm_%s.cdl" % vt)
    lefs = [os.path.join(repo, "PnR-%s" % t, "Dual-side Version", "LEF", "3nm_GAA_BPR_%s.lef" % vt) for t in TOOLS]

    subprocess.check_call([sys.executable, GDS_APPEND, gds, ngds, gds + ".tmp", RVT, SUFFIX[vt]])
    os.replace(gds + ".tmp", gds)

    # CDL: replace or append .SUBCKT blocks
    cdl = open(cdl_path).read()
    for m in re.finditer(r"^\.SUBCKT (\S+) .*?^\.ENDS[^\n]*\n", vt_names(new_cdl, vt), flags=re.M | re.S):
        name, blk = m.group(1), m.group(0)
        pat = re.compile(r"^\.SUBCKT %s .*?^\.ENDS[^\n]*\n" % re.escape(name), flags=re.M | re.S)
        if pat.search(cdl):
            cdl = pat.sub(lambda _: blk, cdl)
        else:
            cdl = cdl.rstrip("\n") + "\n\n" + blk
    open(cdl_path, "w").write(cdl)

    # LEF: insert MACROs in name order (plain string order, as in the file)
    newm = {m.group(1): m.group(0) for m in re.finditer(r"^MACRO (\S+)\n.*?^END \1\n", vt_names(new_lef, vt),
                                                       flags=re.M | re.S)}
    for path in lefs:
        txt = open(path).read()
        for name in sorted(newm):
            pat = re.compile(r"^MACRO %s\n.*?^END %s\n" % (re.escape(name), re.escape(name)), flags=re.M | re.S)
            if pat.search(txt):
                txt = pat.sub(lambda _: newm[name], txt)
                continue
            names = [(m.group(1), m.start()) for m in re.finditer(r"^MACRO (\S+)$", txt, flags=re.M)]
            after = [pos for n, pos in names if n > name]
            pos = after[0] if after else txt.rindex("END LIBRARY")
            txt = txt[:pos] + newm[name] + "\n" + txt[pos:]
        open(path, "w").write(txt)
    print("%s: GDS/CDL/LEF updated: %d cells" % (vt.upper(), len(newm)))
