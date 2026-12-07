+++
title = "Hold / delay buffer"
category = "delay"
function = "Y = A"
priority = "P1"
planned_drives = ["x1", "x2", "x3", "x4"]
+++

Delay buffer for fixing hold violations. Here the suffix is the delay step (1–4 increasing delay steps), not the drive strength.

`HBxN` is a chain of 4·N `INVx1` stages, so every `HBxN` has the input load and the output drive of `INVx1`. Delay at 20 ps input slew and 1.44 fF load (RVT, TT 0.7 V 25 C): about 24 ps for `HBx1`, and about 16 ps more for each further step (`HBx4` about 72 ps). The timing tables in the `.lib` are the reference.
