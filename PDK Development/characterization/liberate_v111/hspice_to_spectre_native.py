#!/usr/bin/env python3
"""Syntax-only HSPICE LEVEL=72 -> Spectre bsimcmg adapter (PR #12 style). No fitting."""
from __future__ import annotations

import re
from pathlib import Path

DROP_KEYS = {"nf", "level"}  # PR #12 native cards omit LEVEL=72 and model-level nf
VERSION_MAP = {"111.2.1": "111.21"}


def parse_hspice_models(path: Path) -> list[tuple[str, str, dict[str, str], list[tuple[str, str]]]]:
    text = path.read_text()
    models = []
    for m in re.finditer(r"\.MODEL\s+(\S+)\s+(NMOS|PMOS)\s*\((.*?)\)", text, re.S | re.I):
        name, typ, body = m.group(1), m.group(2).upper(), m.group(3)
        body = re.sub(r"\n\+", " ", body)
        ordered: list[tuple[str, str]] = []
        params: dict[str, str] = {}
        for km in re.finditer(r"([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([^\s]+)", body):
            key, val = km.group(1).lower(), km.group(2)
            params[key] = val
            ordered.append((key, val))
        models.append((name, typ, params, ordered))
    if not models:
        raise SystemExit(f"No .MODEL blocks in {path}")
    return models


def spectre_model_line(name: str, typ: str, ordered: list[tuple[str, str]]) -> str:
    stype = "n" if typ == "NMOS" else "p"
    parts = [f"model {name} bsimcmg type={stype}"]
    seen = set()
    for key, val in ordered:
        if key in DROP_KEYS or key in seen:
            continue
        seen.add(key)
        if key == "version":
            val = VERSION_MAP.get(val, val)
        parts.append(f"{key}={val}")
    return " ".join(parts)


def convert_file(src: Path, dst: Path) -> None:
    models = parse_hspice_models(src)
    lines = [
        f"* Syntax-only adapter of {src}; no parameter fitting",
        "simulator lang=spectre",
    ]
    for name, typ, _params, ordered in models:
        lines.append(spectre_model_line(name, typ, ordered))
    lines.append("simulator lang=spice")
    lines.append("")
    dst.write_text("\n".join(lines))


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument("src")
    p.add_argument("dst")
    args = p.parse_args()
    convert_file(Path(args.src), Path(args.dst))
