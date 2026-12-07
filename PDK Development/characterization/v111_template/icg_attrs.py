#!/usr/bin/env python3
"""icg_attrs.py <in.lib> <out.lib> [cell]: add the clock-gating function to a Liberate ICG cell.

Liberate measures the ICG tables but writes no function for GCLK. This adds the
Liberty attributes of a latch-based, positive-edge clock gate with the test
enable before the latch (latch_posedge_precontrol):
  GCLK = CK * IQ, IQ = latch(EN + SE) while CK is low.
Pins: CK clock, EN enable, SE test enable, GCLK gated clock."""
import re, sys

src, dst = sys.argv[1], sys.argv[2]
cell = sys.argv[3] if len(sys.argv) > 3 else "ICGx1"
text = open(src).read()
m = re.search(r"\n(\s*)cell \(%s\) \{\n" % re.escape(cell), text)
if not m:
    raise SystemExit("cell %s not found" % cell)
ind = m.group(1)
i = m.end()
STATE = ('{0}  clock_gating_integrated_cell : "latch_posedge_precontrol";\n'
         '{0}  statetable ("CK EN SE", "IQ") {{\n'
         '{0}    table : "L L L : - : L, \\\n'
         '{0}             L L H : - : H, \\\n'
         '{0}             L H L : - : H, \\\n'
         '{0}             L H H : - : H, \\\n'
         '{0}             H - - : - : N";\n'
         '{0}  }}\n'
         '{0}  pin (IQ) {{\n'
         '{0}    direction : internal;\n'
         '{0}    internal_node : "IQ";\n'
         '{0}  }}\n').format(ind)
if "clock_gating_integrated_cell" in text[i:i + 2000]:
    raise SystemExit("already has clock_gating_integrated_cell")
text = text[:i] + STATE + text[i:]


def pin_add(text, pin, lines):
    m = re.search(r"\n(\s*)pin \(%s\) \{\n" % pin, text[i:])
    if not m:
        raise SystemExit("pin %s not found" % pin)
    j = i + m.end()
    return text[:j] + "".join("%s  %s\n" % (m.group(1), l) for l in lines) + text[j:]


text = pin_add(text, "GCLK", ["clock_gate_out_pin : true;", 'state_function : "CK * IQ";'])
text = pin_add(text, "CK", ["clock_gate_clock_pin : true;"])
text = pin_add(text, "EN", ["clock_gate_enable_pin : true;"])
text = pin_add(text, "SE", ["clock_gate_test_pin : true;"])
open(dst, "w").write(text)
print("added ICG attributes to", cell)
