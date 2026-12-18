#!/usr/bin/env python3
"""gds_append.py <base.gds> <new.gds> <out.gds> [<old suffix> <new suffix>]: append the structures of
new.gds to base.gds. Existing bytes of base.gds are kept; structures with the same name in base are
replaced. Both files must have the same UNITS record.
With the suffix pair (e.g. _FSPR_RVT _FSPR_LVT), the structure names of new.gds (and references to
them) ending in <old suffix> get <new suffix>: the LVT views have the same layout as the RVT views."""
import struct, sys


def records(b):
    i = 0
    while i < len(b):
        n = struct.unpack(">H", b[i:i + 2])[0]
        if n == 0:
            break
        yield i, b[i + 2], b[i:i + n]
        i += n


def resuffix(b, old, new):
    """Rename STRNAME (0x06) and SNAME (0x12) records ending in old to end in new."""
    out = bytearray()
    for off, rt, rec in records(b):
        if rt in (0x06, 0x12):
            name = rec[4:].rstrip(b"\0").decode()
            if name.endswith(old):
                s = (name[:-len(old)] + new).encode()
                s += b"\0" * (len(s) % 2)
                rec = struct.pack(">H", len(s) + 4) + rec[2:4] + s
        out += rec
    return bytes(out)


def split(b):
    head, structs, units = bytearray(), [], None
    cur, name = None, None
    for off, rt, rec in records(b):
        if rt == 0x03:
            units = rec
        if rt == 0x05:
            cur = bytearray(rec); name = None
        elif cur is not None:
            cur += rec
            if rt == 0x06 and name is None:
                name = rec[4:].rstrip(b"\0").decode()
            if rt == 0x07:
                structs.append((name, bytes(cur))); cur = None
        elif rt != 0x04:
            head += rec
    return bytes(head), structs, units


base, new = open(sys.argv[1], "rb").read(), open(sys.argv[2], "rb").read()
if len(sys.argv) == 6:
    new = resuffix(new, sys.argv[4], sys.argv[5])
h1, s1, u1 = split(base)
h2, s2, u2 = split(new)
assert u1 == u2, "UNITS differ"
newnames = {n for n, _ in s2}
out = h1 + b"".join(s for n, s in s1 if n not in newnames) + b"".join(s for _, s in s2) + b"\x00\x04\x04\x00"
open(sys.argv[3], "wb").write(out)
print("base", len(s1), "replaced", len([n for n, _ in s1 if n in newnames]), "added", len(s2), "total", len(s1) - len([n for n, _ in s1 if n in newnames]) + len(s2))
