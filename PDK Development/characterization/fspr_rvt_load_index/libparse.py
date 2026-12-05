#!/usr/bin/env python3
"""Minimal Liberty group parser for this library format (one statement per line)."""
import re

class Group:
    __slots__ = ("gtype", "name", "attrs", "children", "start", "end")
    def __init__(self, gtype, name, start):
        self.gtype, self.name, self.attrs, self.children, self.start, self.end = gtype, name, {}, [], start, None
    def find(self, gtype, name=None):
        return [c for c in self.children if c.gtype == gtype and (name is None or c.name == name)]

HDR = re.compile(r"^\s*([A-Za-z_][\w]*)\s*\(([^)]*)\)\s*\{\s*$")
ATTR = re.compile(r"^\s*([A-Za-z_][\w]*)\s*:\s*(.*?)\s*;\s*$")
CATTR = re.compile(r"^\s*([A-Za-z_][\w]*)\s*\((.*)\)\s*;\s*$")

def parse(text):
    lines = text.split("\n")
    root = Group("root", "", 0)
    stack = [root]
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        s = line.strip()
        if not s or s.startswith("/*") or s.startswith("//"):
            i += 1; continue
        m = HDR.match(line)
        if m:
            g = Group(m.group(1), m.group(2).strip().strip('"'), i)
            stack[-1].children.append(g); stack.append(g); i += 1; continue
        if s == "}":
            stack[-1].end = i; stack.pop(); i += 1; continue
        if s.startswith("values ("):
            buf = s
            while not buf.rstrip().endswith(");"):
                i += 1; buf += lines[i].strip()
            nums = re.findall(r'"([^"]*)"', buf)
            rows = [[float(x) for x in r.split(",")] for r in nums]
            stack[-1].attrs["values"] = rows; i += 1; continue
        m = ATTR.match(line)
        if m:
            stack[-1].attrs[m.group(1)] = m.group(2).strip('"'); i += 1; continue
        m = CATTR.match(line)
        if m:
            k, v = m.group(1), m.group(2)
            if k in ("index_1", "index_2", "index_3"):
                stack[-1].attrs[k] = [float(x) for x in v.strip().strip('"').split(",")]
            else:
                stack[-1].attrs.setdefault(k, v)
            i += 1; continue
        i += 1
    return root

def library(text):
    root = parse(text)
    return root.find("library")[0]

def cells(lib):
    return {c.name: c for c in lib.find("cell")}
