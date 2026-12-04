# Frequently Asked Questions

## Is MUXI2x1 a non-inverting mux?

No. `MUXI2x1` is an inverting 2:1 mux:

`Y = (!A * !S) + (!B * S)`

The old name `MUX2x1` is removed. Sample ECG and OpenPiton netlists now
instantiate `MUXI2x1`. The layout GDS name is still `MUX2x1` (`FOREIGN MUX2x1`).
