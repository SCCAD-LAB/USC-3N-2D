+++
title = "Integrated clock gate"
category = "clock"
function = "GCLK = CK · latch(EN + SE)"
priority = "P1"
planned_drives = ["x1", "x2", "x4"]
+++

Latch-based integrated clock-gating cell. `EN + SE` is latched while `CK` is low and ANDed with `CK`, which gives a glitch-free gated clock `GCLK`. `SE` (scan / test enable) forces the clock on. DC `insert_clock_gating` and CTS need it.
