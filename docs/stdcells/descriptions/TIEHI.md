+++
title = "Tie-high"
category = "physical"
function = "H = 1"
priority = "P0"
planned_drives = ["x1"]
+++

Drives a constant logic 1 through a transistor, so gate inputs are never tied directly to VDD. Synthesis and PnR need it for tie-off insertion.
