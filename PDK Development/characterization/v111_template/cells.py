"""Cell list and Liberate pin roles for the 57-cell libraries (FSPR and BPR)."""
import re

CELLS = [
    "AND2x1", "AND3x1", "AND4x1", "AOI21x1", "AOI221x1", "AOI222x1", "AOI22x1", "AOI311x1", "AOI31x1",
    "BUFx1", "BUFx10", "BUFx2", "BUFx3", "BUFx4", "BUFx5", "BUFx6", "BUFx7", "BUFx8",
    "DFFHQNx1", "DFFHx1", "DHLx1",
    "INVx1", "INVx10", "INVx12", "INVx14", "INVx16", "INVx2", "INVx3", "INVx4", "INVx5", "INVx6", "INVx7", "INVx8",
    "MUXI2x1", "NAND2x1", "NAND2x2", "NAND3x1", "NAND3x2", "NAND4x1",
    "NOR2x1", "NOR2x2", "NOR3x1", "NOR3x2", "NOR4x1",
    "OAI21x1", "OAI221x1", "OAI222x1", "OAI22x1", "OAI311x1", "OAI31x1",
    "OR2x1", "OR3x1", "OR4x1", "XNOR2x1", "XNOR3x1", "XOR2x1", "XOR3x1",
]

_INPUTS = {
    6: ["AOI222x1", "OAI222x1"],
    5: ["AOI221x1", "AOI311x1", "OAI221x1", "OAI311x1"],
    4: ["AND4x1", "AOI22x1", "AOI31x1", "NAND4x1", "NOR4x1", "OAI22x1", "OAI31x1", "OR4x1"],
    3: ["AND3x1", "AOI21x1", "NAND3x1", "NAND3x2", "NOR3x1", "NOR3x2", "OAI21x1", "OR3x1",
        "XNOR3x1", "XOR3x1"],
    2: ["AND2x1", "NAND2x1", "NAND2x2", "NOR2x1", "NOR2x2", "OR2x1", "XNOR2x1", "XOR2x1"],
}

DEFINE = {}
for _n, _names in _INPUTS.items():
    for _c in _names:
        DEFINE[_c] = "-input {%s} -output {Y}" % " ".join("ABCDEF"[:_n])
for _c in CELLS:
    if _c.startswith(("BUF", "INV")):
        DEFINE[_c] = "-input {A} -output {Y}"
DEFINE["MUXI2x1"] = "-input {A B S} -output {Y}"
DEFINE["DFFHx1"] = "-input {D} -output {QN} -clock {CK} -async {RESET SET}"
DEFINE["DFFHQNx1"] = "-input {D} -output {QN} -clock {CK}"
DEFINE["DHLx1"] = "-input {D} -output {Q} -clock {CK}"
assert sorted(DEFINE) == sorted(CELLS)

SEQUENTIAL = {"DFFHx1", "DFFHQNx1", "DHLx1"}


def drive(cell):
    """Drive strength from the cell name suffix (x1, x2, ...)."""
    return int(re.search(r"x(\d+)$", cell).group(1))
