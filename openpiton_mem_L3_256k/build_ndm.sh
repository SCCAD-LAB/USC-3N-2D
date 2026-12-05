#!/bin/bash
# Build the ICC2 NDM for each OpenPiton SRAM macro.
#
# Inputs : 2d_hard_lef/<macro>.lef, 2d_hard_lib/<macro>_tt_0p80v_0p80v_25c.lib,
#          ../PnR-Synopsys/Front-side Version/TF/3nm_GAA_FSPR.tf
# Output : 2d_hard_ndm/<macro>.ndm
#
# Usage (lc_shell and lm_shell must be on PATH):
#   cd openpiton_mem_L3_256k
#   bash build_ndm.sh
# Set KEEP_WORK=1 to keep the work directory (logs and intermediate .db files).

set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"

export SRAM_MACROS="HDDP_1024X66M4B1 HD_1024X128M8B2 HD_1024X32M8B2 HD_1024X96M8B2 \
HD_16384X72M16B8 HD_4096X64M8B4 RF_128X128M2B1 RF_128X45M4B1 RF_128X46M4B1 RF_256X132M2B1"

WORK=build_ndm_work
rm -rf "$WORK" 2d_hard_ndm
mkdir -p "$WORK" 2d_hard_ndm

# The tools do not accept paths with spaces. Copy the tech file into the work directory.
cp "../PnR-Synopsys/Front-side Version/TF/3nm_GAA_FSPR.tf" "$WORK/3nm_GAA_FSPR.tf"

cd "$WORK"
lc_shell -f ../build_db.tcl > build_db.log 2>&1 || { echo "ERROR: lc_shell failed, see $WORK/build_db.log"; exit 1; }
grep -q BUILD_DB_DONE build_db.log
lm_shell -f ../build_ndm.tcl > build_ndm.log 2>&1 || { echo "ERROR: lm_shell failed, see $WORK/build_ndm.log"; exit 1; }
grep -q BUILD_NDM_DONE build_ndm.log
cd ..

if [ "${KEEP_WORK:-0}" != "1" ]; then
    rm -rf "$WORK"
fi
echo "NDMs written to 2d_hard_ndm/"
