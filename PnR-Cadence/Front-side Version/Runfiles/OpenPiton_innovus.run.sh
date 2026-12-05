#!/bin/bash
# Cadence Innovus launcher for OpenPiton tile (SCCAD Lab release)
#
# Usage:
#   export PDK_ROOT=/path/to/sccad_fspr
#   bash OpenPiton_innovus.run.sh
#
# Required inputs in current working directory:
#   - tile.netlist.v
#   - tile.sdc
#   - tile.pin.tcl                (shipped alongside)
#   - impl/FloorPlan.def          (pre-placed SRAM macros)

set -e
set -o pipefail

if [ -z "${PDK_ROOT:-}" ]; then
    echo "ERROR: set PDK_ROOT before running (e.g. export PDK_ROOT=/path/to/sccad_fspr)"
    exit 1
fi

# Source your Cadence environment here (adapt path to your site):
#   source /tools/software/cadence/setup.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"
mkdir -p impl log RPT

# Source the script inside catch so that a Tcl error stops the tool with exit
# status 1. pipefail returns the innovus status, not the tee status.
innovus -execute 'if {[catch {source OpenPiton_innovus.tcl} err]} { puts "ERROR: OpenPiton_innovus.tcl stopped on an error: $err"; exit 1 }; exit 0' \
    2>&1 | tee innovus.normal2D.log
