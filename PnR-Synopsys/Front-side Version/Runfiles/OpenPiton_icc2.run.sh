#!/bin/bash
# Synopsys IC Compiler II launcher for OpenPiton tile (SCCAD Lab release)
#
# Usage:
#   export PDK_ROOT=/path/to/sccad_fspr
#   bash OpenPiton_icc2.run.sh
#
# Required inputs in current working directory:
#   - tile.netlist.v
#   - tile.sdc
#   - tile.pin.tcl                (shipped alongside)
#   - impl/FloorPlan.def          (pre-placed SRAM macros)

set -e

if [ -z "${PDK_ROOT:-}" ]; then
    echo "ERROR: set PDK_ROOT before running (e.g. export PDK_ROOT=/path/to/sccad_fspr)"
    exit 1
fi

# Source your Synopsys environment here (adapt path to your site):
#   source /tools/software/synopsys/setup.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"
mkdir -p impl log log/pnr output/global

# Source the script inside catch so that a Tcl error stops the tool with exit
# status 1. Without this, icc2_shell exits with status 0 after an error.
# Most ICC2 command errors give an empty Tcl result. The real "Error:" line is
# then printed just above the launcher message.
# After an interrupt (Ctrl-C), ICC2 can skip the "exit 1" and go back to its
# prompt. The prompt then reads "exit 1" from stdin, so the launcher does not
# return 0. Normal runs exit from the -x script and do not read stdin.
icc2_shell -output_log_file icc2.normal2D.log \
    -x 'if {[catch {source OpenPiton_icc2.tcl} err]} { if {$err eq ""} { set err "See the Error: message above." }; puts "ERROR: OpenPiton_icc2.tcl stopped on an error. $err"; exit 1 }; exit 0' \
    <<< 'exit 1'
