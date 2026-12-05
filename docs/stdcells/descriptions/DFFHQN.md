+++
title = "D flip-flop, rising edge, QN output"
category = "seq"
function = "QN ← !D on ↑CK"
priority = "P0"
planned_drives = ["x2", "x3"]
+++

Positive-edge-triggered D flip-flop with only an inverted output `QN`. It has no reset. The `.lib` models it as `ff (IQN, IQNN)` with `next_state : "!D"`, so `QN` is `!D` sampled at the rising edge of `CK`.
