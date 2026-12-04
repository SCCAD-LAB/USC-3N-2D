+++
title = "D flip-flop, rising edge, async set/reset, QN output"
category = "seq"
function = "QN ← !D on ↑CK; async SET / RESET (active high)"
priority = "P0"
planned_drives = ["x2"]
+++

Positive-edge-triggered D flip-flop with asynchronous **active-high** `SET` and `RESET`, and only an inverted output `QN`.

In the `.lib`, the internal state is `IQN` (the inverted value), with `clear : "RESET"` and `preset : "SET"`.
So, as seen at the pin:

- `RESET = 1` forces `QN = 0`.
- `SET = 1` forces `QN = 1`.
- With both asserted, `QN = 1` (`clear_preset_var1 : H`).

PULP RTL uses active-low resets (`rst_ni`). Mapping to this cell needs an inverter on the reset net and a tied-off `SET`. A DFF with an active-low reset is planned as [DFFRN](DFFRN.md).
