#!/usr/bin/env python3
"""add_to_repo_bpr.py <repo> <new.gds> <new.cdl> <new.lef>: add the composed BPR cells to the repo views
(BPR GDS, CDL and both BPR LEF copies).
Idempotent: existing MACRO / SUBCKT / structure entries with the same name are replaced."""
import os, re, subprocess, sys

repo, ngds, ncdl, nlef = sys.argv[1:5]
FS = os.path.join(repo, "PDK Development", "Dual-side Version")
GDS = os.path.join(FS, "GDS", "3nm_GAA_BPR_120nm.gds")
CDL = os.path.join(FS, "CDL", "3nm_GAA_BPR_120nm.cdl")
LEFS = [os.path.join(repo, "PnR-%s" % t, "Dual-side Version", "LEF", "3nm_GAA_BPR.lef") for t in ("Cadence", "Synopsys")]
here = os.path.dirname(os.path.abspath(__file__))

subprocess.check_call([sys.executable, os.path.join(here, "..", "..", "..", "Front-side Version", "SCRIPTS", "new_cells",
                                    "gds_append.py"), GDS, ngds, GDS + ".tmp"])
os.replace(GDS + ".tmp", GDS)

# CDL: replace or append .SUBCKT blocks
cdl = open(CDL).read()
new = open(ncdl).read()
for m in re.finditer(r"^\.SUBCKT (\S+) .*?^\.ENDS[^\n]*\n", new, flags=re.M | re.S):
    name, blk = m.group(1), m.group(0)
    pat = re.compile(r"^\.SUBCKT %s .*?^\.ENDS[^\n]*\n" % re.escape(name), flags=re.M | re.S)
    if pat.search(cdl):
        cdl = pat.sub(lambda _: blk, cdl)
    else:
        cdl = cdl.rstrip("\n") + "\n\n" + blk
open(CDL, "w").write(cdl)

# LEF: insert MACROs in name order (plain string order, as in the file)
newm = {m.group(1): m.group(0) for m in re.finditer(r"^MACRO (\S+)\n.*?^END \1\n", open(nlef).read(), flags=re.M | re.S)}
for path in LEFS:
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
print("GDS/CDL/LEF updated:", len(newm), "cells")
