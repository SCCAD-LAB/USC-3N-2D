# Frequently Asked Questions

## Is MUX2x1 a non-inverting mux?

No. `MUX2x1` is an **inverting** 2:1 mux:

`Y = (!A * !S) + (!B * S)`

For new netlists, use **`MUXI2x1`**. It is the same layout and the same Liberty
timing (`FOREIGN MUX2x1`). Old ECG and OpenPiton samples keep `MUX2x1`.
