+++
title = "2:1 multiplexer"
category = "mux"
function = "Y = A·!S + B·S"
priority = "P1"
planned_drives = ["x1", "x2"]
+++

2:1 multiplexer with a **non-inverting** output: `Y = S ? B : A`.

:::{important}
The inverting 2:1 multiplexer is [MUXI2](MUXI2.md) (`MUXI2x1`). Before v2.0 it was named `MUX2x1`.
A non-inverting `MUX2` (x1, x2) is planned under this name.
:::
