#!/usr/bin/env python3
"""Prepare (and optionally run) Liberate for one cell.

The input directory must contain run.tcl, cells.sp and model_native.scs.
Only these run.tcl lines are rewritten to point into --work:
extsim_cmd, extsim_deck_dir, extsim_model_include, read_spice and
write_library. With --threads, the char_library -thread value is also set.
Requires Python 3.8 or later.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

INPUT_FILES = ("run.tcl", "cells.sp", "model_native.scs")
PATH_LINES = (
    "set_var extsim_cmd ",
    "set_var extsim_deck_dir ",
    "set_var extsim_model_include ",
    "read_spice -format spice ",
    "write_library -overwrite ",
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def tcl_word(value):
    text = str(value)
    if any(c in text for c in "{}\n\r"):
        raise ValueError("Unsupported character in path: " + text)
    return "{" + text + "}"


def relocate_tcl(source, work, spectre, threads=None):
    """Rewrite the tool and file path lines. Fail if the Tcl shape is unexpected."""
    targets = [
        (r"^set_var extsim_cmd\s+.*$", "set_var extsim_cmd " + tcl_word(spectre)),
        (r"^set_var extsim_deck_dir\s+.*$", "set_var extsim_deck_dir " + tcl_word(work / "DECK")),
        (r"^set_var extsim_model_include\s+.*$", "set_var extsim_model_include " + tcl_word(work / "model_native.scs")),
        (r"^read_spice -format spice\s+.*$", "read_spice -format spice " + tcl_word(work / "cells.sp")),
        (r"^write_library -overwrite\s+.*$", "write_library -overwrite " + tcl_word(work / "candidate.lib")),
    ]
    text = source
    for pattern, replacement in targets:
        text, count = re.subn(pattern, lambda m: replacement, text, flags=re.MULTILINE)
        if count != 1:
            raise ValueError("Expected exactly one line matching " + pattern)
    if threads is not None:
        text, count = re.subn(r"^(char_library\s+.*?-thread\s+)\d+", lambda m: m[1] + str(threads), text, flags=re.MULTILINE)
        if count != 1:
            raise ValueError("Expected one char_library -thread option")
    if re.search(r"(^|[\s;{\[])(source|exec|open|cd)\s", text, re.MULTILINE):
        raise ValueError("run.tcl must not source, exec, open or cd")
    other = "\n".join(line for line in text.splitlines() if not line.startswith(PATH_LINES))
    if re.search(r"(^|[\s;{\[\"'=])[/~]", other, re.MULTILINE):
        raise ValueError("run.tcl has an absolute or home path outside the relocated lines")
    return text


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--inputs", required=True, type=Path, help="Directory with run.tcl, cells.sp, model_native.scs")
    p.add_argument("--work", required=True, type=Path, help="New output directory (must not exist)")
    p.add_argument("--spectre", default=os.environ.get("SPECTRE_BIN", "spectre"))
    p.add_argument("--liberate", default=os.environ.get("LIBERATE_BIN", "liberate"))
    p.add_argument("--threads", type=int)
    p.add_argument("--run", action="store_true", help="Launch Liberate; otherwise only prepare")
    args = p.parse_args()

    if args.threads is not None and not 1 <= args.threads <= 64:
        p.error("--threads must be 1..64")
    work = args.work.absolute()
    if work.exists():
        p.error("--work must be a new directory")
    inputs = args.inputs.resolve()
    missing = [n for n in INPUT_FILES if not (inputs / n).is_file()]
    if missing:
        p.error("missing input file(s) in %s: %s" % (inputs, ", ".join(missing)))
    source = {n: (inputs / n).read_bytes() for n in INPUT_FILES}

    def resolve(exe):
        found = shutil.which(exe)
        if found:
            return os.path.abspath(found)
        return os.path.abspath(exe) if os.sep in exe else exe

    spectre = resolve(args.spectre)
    liberate = resolve(args.liberate)
    if args.run:
        for name, exe in (("--spectre", spectre), ("--liberate", liberate)):
            if not (os.path.isfile(exe) and os.access(exe, os.X_OK)):
                p.error("%s executable not found: %s" % (name, exe))
    try:
        script = relocate_tcl(source["run.tcl"].decode(), work, spectre, args.threads)
    except ValueError as exc:
        p.error(str(exc))

    work.mkdir(parents=True)
    for name in ("cells.sp", "model_native.scs"):
        (work / name).write_bytes(source[name])
    (work / "ORIGINAL_run.tcl").write_bytes(source["run.tcl"])
    (work / "run.tcl").write_text(script)
    (work / "tmp").mkdir()
    command = [liberate, str(work / "run.tcl")]
    receipt = dict(
        stage="prepared",
        created_epoch=time.time(),
        inputs=str(inputs),
        work=str(work),
        command=command,
        input_sha256={n: digest(d) for n, d in source.items()},
        relocated_tcl_sha256=digest(script.encode()),
        note="Only tool and file path lines (and -thread, if given) were rewritten. "
        "Check the Spectre logs for the simulator options that were actually used.",
    )
    (work / "REPRODUCTION.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2), flush=True)
    if not args.run:
        return 0
    env = dict(os.environ, TMPDIR=str(work / "tmp"))
    for key, value in (("OMP_NUM_THREADS", "1"), ("OPENBLAS_NUM_THREADS", "1"), ("LIBERATE_LORDER", "TOKENS"), ("ALTOS_64", "1"), ("CDS_AUTO_64BIT", "ALL")):
        env.setdefault(key, value)
    with (work / "liberate.log").open("wb") as log:
        rc = subprocess.run(command, cwd=work, env=env, stdout=log, stderr=subprocess.STDOUT).returncode
    lib = work / "candidate.lib"
    receipt.update(stage="liberate_finished", liberate_rc=rc, ended_epoch=time.time(), library_written=lib.is_file())
    (work / "REPRODUCTION.json").write_text(json.dumps(receipt, indent=2) + "\n")
    if rc == 0 and not lib.is_file():
        print("Liberate returned 0 but candidate.lib is missing", file=sys.stderr)
        return 1
    return rc


if __name__ == "__main__":
    sys.exit(main())
