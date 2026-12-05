+++
title = "D latch, transparent low"
category = "seq"
function = "Q = D while CK = 0, holds while CK = 1"
priority = "P1"
planned_drives = ["x1", "x2"]
+++

Level-sensitive D latch that is transparent while `CK` is low (the complement of [DHL](DHL.md)).
