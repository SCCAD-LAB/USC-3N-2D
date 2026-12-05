+++
title = "Tri-state buffer"
category = "tristate"
function = "Y = A if EN = 1, else high-Z"
priority = "P2"
planned_drives = ["x1"]
+++

Tri-state buffer. It drives `Y = A` while `EN` is high and leaves `Y` at high impedance otherwise. (mvp.md lists it as P0 in §2.2 and P2 in §3.3.)
