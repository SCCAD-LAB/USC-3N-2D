#!/usr/bin/env python3
"""gds_append.py <base.gds> <new.gds> <out.gds>: append the structures of new.gds to base.gds.
Existing bytes of base.gds are kept; structures with the same name in base are replaced.
Both files must have the same UNITS record."""
import struct, sys


def records(b):
    i = 0
    while i < len(b):
        n = struct.unpack(">H", b[i:i + 2])[0]
        if n == 0:
            break
        yield i, b[i + 2], b[i:i + n]
        i += n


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
h1, s1, u1 = split(base)
h2, s2, u2 = split(new)
assert u1 == u2, "UNITS differ"
newnames = {n for n, _ in s2}
out = h1 + b"".join(s for n, s in s1 if n not in newnames) + b"".join(s for _, s in s2) + b"\x00\x04\x04\x00"
open(sys.argv[3], "wb").write(out)
print("base", len(s1), "replaced", len([n for n, _ in s1 if n in newnames]), "added", len(s2), "total", len(s1) - len([n for n, _ in s1 if n in newnames]) + len(s2))
