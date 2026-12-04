+++
title = "3-input XNOR"
category = "xor"
function = "Y = !(A ⊕ B ⊕ C)"
priority = "P2"
planned_drives = []
function_mismatch = "In both the FSPR and BPR `.lib`, `XNOR3x1` has the same `function` as `XOR3x1` (A ⊕ B ⊕ C). Either the Liberty function or the cell is wrong; check against the layout / netlist. Remove `function_mismatch` from `descriptions/XNOR3.md` once the `.lib` is fixed."
+++

3-input exclusive NOR.
