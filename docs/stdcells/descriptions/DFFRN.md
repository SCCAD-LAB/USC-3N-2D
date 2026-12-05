+++
title = "D flip-flop, rising edge, async active-low reset, Q output"
category = "seq"
function = "Q ← D on ↑CK; async RN (active low) → Q = 0"
priority = "P1"
planned_drives = ["x1", "x2"]
+++

Positive-edge D flip-flop with an asynchronous **active-low** reset `RN` and a true `Q` output. It matches PULP's `rst_ni` convention directly, without an inverter on the reset net.
