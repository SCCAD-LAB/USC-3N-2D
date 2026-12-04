+++
title = "2:1 multiplexer (inverting)"
category = "mux"
function = "Y = !(A·!S + B·S)"
priority = "P1"
planned_drives = ["x2"]
+++

2:1 multiplexer with an **inverting** output: `Y = S ? !B : !A`.

:::{important}
Despite its name, the existing `MUX2x1` inverts. It is planned to be renamed to
[MUXI2](MUXI2.md), and a non-inverting `MUX2` (x1, x2) will be added under this name. When that happens,
update the `function` above to `Y = A·!S + B·S`.
:::
