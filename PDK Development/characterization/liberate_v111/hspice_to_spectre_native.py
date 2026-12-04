#!/usr/bin/env python3
"""Syntax-only HSPICE LEVEL=72 (BSIM-CMG) .MODEL -> Spectre bsimcmg adapter.

No parameter fitting. The converter:
- removes '*' comment lines and '$' inline comments,
- joins '+' continuation lines,
- requires every .MODEL to be NMOS/PMOS with LEVEL=72,
- drops LEVEL and the model-level nf, maps version 111.2.1 -> 111.21,
- converts HSPICE scale suffixes (e.g. 340M = 0.34) to plain numbers,
- fails on a duplicate parameter, an unknown suffix, a stray line,
  or a .MODEL it cannot parse.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

DROP_KEYS = {"nf", "level"}
VERSION_MAP = {"111.2.1": "111.21"}
NUMBER = re.compile(r"[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?")
# HSPICE scale suffixes (case-insensitive). 'm' is milli in HSPICE but mega in Spectre.
SUFFIX = {"t": 1e12, "g": 1e9, "meg": 1e6, "x": 1e6, "k": 1e3, "mil": 25.4e-6,
          "m": 1e-3, "u": 1e-6, "n": 1e-9, "p": 1e-12, "f": 1e-15, "a": 1e-18}


def spectre_value(key: str, val: str) -> str:
    """Return a value Spectre reads the same way HSPICE does."""
    if key == "version":
        return VERSION_MAP.get(val, val)
    m = NUMBER.match(val)
    if not m:
        raise ConvertError("Non-numeric value %s=%s" % (key, val))
    rest = val[m.end():]
    if not rest:
        return val
    for suffix in sorted(SUFFIX, key=len, reverse=True):
        if rest.lower().startswith(suffix):
            return "%.12g" % (float(m.group(0)) * SUFFIX[suffix])
    raise ConvertError("Unknown unit suffix in %s=%s" % (key, val))
PARAM = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([^\s()=]+)")


class ConvertError(Exception):
    pass


def logical_lines(text: str) -> list[str]:
    """Strip comments and join '+' continuation lines."""
    out: list[str] = []
    for raw in text.splitlines():
        line = raw.split("$", 1)[0].rstrip()
        stripped = line.lstrip()
        if not stripped or stripped.startswith("*"):
            continue
        if stripped.startswith("+"):
            if not out:
                raise ConvertError("Continuation line without a preceding statement: " + raw)
            out[-1] += " " + stripped[1:]
        elif out and out[-1].count("(") > out[-1].count(")"):
            out[-1] += " " + stripped  # inside an open '(' (e.g. a closing ')' line)
        elif stripped.startswith("."):
            out.append(stripped)
        else:
            raise ConvertError("Line is not a '.' statement, '+' continuation or comment: " + raw.strip()[:60])
    return out


def parse_hspice_models(text: str) -> list[tuple[str, str, list[tuple[str, str]]]]:
    models = []
    for stmt in logical_lines(text):
        if not stmt.lower().startswith(".model"):
            continue
        m = re.match(r"\.model\s+(\S+)\s+(nmos|pmos)\b\s*(.*)$", stmt, re.I | re.S)
        if not m:
            raise ConvertError("Unsupported .MODEL statement: " + stmt[:80])
        name, typ, body = m.group(1), m.group(2).upper(), m.group(3).strip()
        if body.startswith("("):
            if not body.endswith(")"):
                raise ConvertError("Unbalanced parentheses in .MODEL " + name)
            body = body[1:-1]
        leftover = PARAM.sub("", body).strip()
        if leftover:
            raise ConvertError("Unparsed text in .MODEL %s: %r" % (name, leftover[:60]))
        ordered: list[tuple[str, str]] = []
        seen: set[str] = set()
        for key, val in PARAM.findall(body):
            key = key.lower()
            if key in seen:
                raise ConvertError("Duplicate parameter %s in .MODEL %s" % (key, name))
            seen.add(key)
            ordered.append((key, val))
        level = dict(ordered).get("level")
        if level is None or float(level) != 72:
            raise ConvertError(".MODEL %s is not LEVEL=72 (got %s)" % (name, level))
        models.append((name, typ, ordered))
    if not models:
        raise ConvertError("No .MODEL statement found")
    return models


def spectre_model_line(name: str, typ: str, ordered: list[tuple[str, str]]) -> str:
    parts = ["model %s bsimcmg type=%s" % (name, "n" if typ == "NMOS" else "p")]
    for key, val in ordered:
        if key in DROP_KEYS:
            continue
        parts.append("%s=%s" % (key, spectre_value(key, val)))
    return " ".join(parts)


def convert_text(text: str, src_name: str = "input") -> str:
    lines = ["* Syntax-only adapter of %s; no parameter fitting" % src_name, "simulator lang=spectre"]
    lines += [spectre_model_line(*m) for m in parse_hspice_models(text)]
    lines += ["simulator lang=spice", ""]
    return "\n".join(lines)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("src")
    p.add_argument("dst")
    args = p.parse_args()
    src = Path(args.src)
    try:
        out = convert_text(src.read_text(), src.name)
    except (ConvertError, OSError, ValueError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    Path(args.dst).write_text(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
