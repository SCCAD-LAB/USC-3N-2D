"""Small Liberty text helpers (enough for Liberate NLDM output)."""
import re


def block_end(text, open_idx):
    """Index just after the '}' that closes the '{' at open_idx."""
    depth = 0
    for i in range(open_idx, len(text)):
        ch = text[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return i + 1
    raise ValueError("unbalanced braces")


def groups(text, kind):
    """Yield (name, start, end) for each group `kind (name) { ... }` in text (any depth)."""
    pat = re.compile(r"^[ \t]*%s\s*\(\s*([^)]*?)\s*\)\s*\{" % re.escape(kind), re.M)
    for m in pat.finditer(text):
        yield m.group(1), m.start(), block_end(text, m.end() - 1)


def top_groups(text, kind):
    """Like groups(), but skip groups nested inside an earlier match."""
    last = -1
    for name, s, e in groups(text, kind):
        if s >= last:
            yield name, s, e
            last = e


def floats(s):
    return [float(x) for x in s.replace("\\", " ").replace("\n", " ").split(",")]


def table(chunk):
    """Return (index_1, index_2, rows) of one 2-D table group text."""
    i1 = floats(re.search(r'index_1\s*\("([^"]+)"\)', chunk).group(1))
    i2 = floats(re.search(r'index_2\s*\("([^"]+)"\)', chunk).group(1))
    vals = re.search(r"values\s*\((.*?)\);", chunk, re.S).group(1)
    rows = [floats(r) for r in re.findall(r'"([^"]+)"', vals)]
    if len(rows) != len(i1) or any(len(r) != len(i2) for r in rows):
        raise ValueError("table shape mismatch")
    return i1, i2, rows


# Cell names. Characterization (Liberate netlists, cells.py) uses the base name (INVx1).
# The released views use <base>_<STACK>_<VT> (INVx1_FSPR_RVT, INVx1_BPR_LVT).
SUFFIX = re.compile(r"_(?:FSPR|BPR)_(?:RVT|LVT)$")
CELL_HEAD = re.compile(r'^([ \t]*cell[ \t]*\([ \t]*)"?([A-Za-z0-9_]+)"?([ \t]*\)[ \t]*\{[ \t]*\n)', re.M)


def base_name(name):
    """Released cell name -> base name (INVx1_FSPR_LVT -> INVx1); a base name is returned unchanged."""
    return SUFFIX.sub("", name)


def release_name(name, flavor, vt):
    """Base name -> released name (INVx1, fspr, lvt -> INVx1_FSPR_LVT)."""
    return "%s_%s_%s" % (base_name(name), flavor.upper(), vt.upper())


def release_cells(text, flavor, vt):
    """Give every cell group of a Liberty text its released name and set
    threshold_voltage_group ("RVT" / "LVT") as the first attribute of the cell."""
    def sub(m):
        indent = re.match(r"[ \t]*", m.group(1)).group(0)
        return '%s%s%s%s  threshold_voltage_group : "%s";\n' % (
            m.group(1), release_name(m.group(2), flavor, vt), m.group(3), indent, vt.upper())
    text = re.sub(r'^[ \t]*threshold_voltage_group[ \t]*:[^\n]*\n', "", text, flags=re.M)
    return CELL_HEAD.sub(sub, text)


def cells(text):
    """Map cell name -> cell group text."""
    return {n: text[s:e] for n, s, e in top_groups(text, "cell")}


def pins(cell_text):
    """Map pin name -> pin group text (direct pins of the cell)."""
    return {n: cell_text[s:e] for n, s, e in top_groups(cell_text, "pin")}


def attr(chunk, name):
    m = re.search(r"^\s*%s\s*:\s*\"?([^;\"]+)\"?\s*;" % re.escape(name), chunk, re.M)
    return m.group(1).strip() if m else None


def pin_attr(pin_text, name):
    """Attribute of the pin itself, not of nested groups."""
    spans = sorted((s, e) for kind in ("timing", "internal_power") for _, s, e in top_groups(pin_text, kind))
    flat, last = [], 0
    for s, e in spans:
        if s >= last:
            flat.append(pin_text[last:s])
            last = e
    flat.append(pin_text[last:])
    return attr("".join(flat), name)


def transition_tables(pin_text):
    """Yield (related_pin, timing_type, kind, index_1, index_2, rows) for output transition tables."""
    for _, ts, te in top_groups(pin_text, "timing"):
        tm = pin_text[ts:te]
        rp = attr(tm, "related_pin")
        tt = attr(tm, "timing_type") or "combinational"
        for kind in ("rise_transition", "fall_transition"):
            for _, s, e in top_groups(tm, kind):
                i1, i2, rows = table(tm[s:e])
                yield rp, tt, kind, i1, i2, rows


def interp(xs, ys, x):
    """Piecewise-linear interpolation; x must be inside [xs[0], xs[-1]]."""
    if not xs[0] <= x <= xs[-1]:
        raise ValueError("interp outside range: %g not in [%g, %g]" % (x, xs[0], xs[-1]))
    for i in range(len(xs) - 1):
        if xs[i] <= x <= xs[i + 1]:
            t = (x - xs[i]) / (xs[i + 1] - xs[i])
            return ys[i] + t * (ys[i + 1] - ys[i])
    return ys[-1]


def row_at_slew(i1, rows, slew):
    """Table row (over index_2) at input slew `slew`, linear in slew between index points."""
    return [interp(i1, [r[j] for r in rows], slew) for j in range(len(rows[0]))]


def crossing(loads, values, target):
    """First load where values reaches target (linear between points); None if never reached."""
    if values[0] >= target:
        return loads[0]
    for i in range(len(loads) - 1):
        if values[i] < target <= values[i + 1]:
            t = (target - values[i]) / (values[i + 1] - values[i])
            return loads[i] + t * (loads[i + 1] - loads[i])
    return None
