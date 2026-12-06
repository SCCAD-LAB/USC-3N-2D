+++
title = "2:1 multiplexer, inverting"
category = "mux"
function = "Y = !(A·!S + B·S)"
priority = "P1"
planned_drives = ["x2"]
+++

2:1 multiplexer with an **inverting** output: `Y = S ? !B : !A`.

`MUXI2x1` was named `MUX2x1` before v2.0. The non-inverting 2:1 multiplexer is [MUX2](MUX2.md) (planned).
