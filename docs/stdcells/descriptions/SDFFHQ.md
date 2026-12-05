+++
title = "Scan D flip-flop, rising edge"
category = "seq"
function = "Q ← (SE ? SI : D) on ↑CK"
priority = "P2"
planned_drives = ["x1"]
+++

Positive-edge scan flip-flop. A mux selects scan input `SI` when scan enable `SE` is high.
