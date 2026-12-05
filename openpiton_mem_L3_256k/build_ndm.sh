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
#
# The NDMs are built in the work directory. 2d_hard_ndm/ is replaced only after
# all NDMs are built. If a step fails, 2d_hard_ndm/ does not change.

set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"

export SRAM_MACROS="HDDP_1024X66M4B1 HD_1024X128M8B2 HD_1024X32M8B2 HD_1024X96M8B2 \
HD_16384X72M16B8 HD_4096X64M8B4 RF_128X128M2B1 RF_128X45M4B1 RF_128X46M4B1 RF_256X132M2B1"

WORK=build_ndm_work

fail() {
    echo "ERROR: $1"
    echo "ERROR: 2d_hard_ndm/ is not changed."
    exit 1
}

for tool in lc_shell lm_shell; do
    command -v "$tool" > /dev/null || fail "$tool is not on PATH."
done

rm -rf "$WORK"
mkdir -p "$WORK/ndm"

# The tools do not accept paths with spaces. Copy the tech file into the work directory.
cp "../PnR-Synopsys/Front-side Version/TF/3nm_GAA_FSPR.tf" "$WORK/3nm_GAA_FSPR.tf"

cd "$WORK"
# The tools echo the Tcl source into the log. Match the DONE marker as a full line only.
lc_shell -f ../build_db.tcl > build_db.log 2>&1 || fail "lc_shell failed, see $WORK/build_db.log"
grep -qx BUILD_DB_DONE build_db.log || fail "build_db.tcl did not finish, see $WORK/build_db.log"
lm_shell -f ../build_ndm.tcl > build_ndm.log 2>&1 || fail "lm_shell failed, see $WORK/build_ndm.log"
grep -qx BUILD_NDM_DONE build_ndm.log || fail "build_ndm.tcl did not finish, see $WORK/build_ndm.log"
for m in $SRAM_MACROS; do
    [ -f "ndm/$m.ndm/reflib.ndm" ] || fail "NDM for $m was not written, see $WORK/build_ndm.log"
done
cd ..

# All NDMs are built. Replace 2d_hard_ndm/.
rm -rf 2d_hard_ndm.old
if [ -d 2d_hard_ndm ]; then
    mv 2d_hard_ndm 2d_hard_ndm.old
fi
mv "$WORK/ndm" 2d_hard_ndm
rm -rf 2d_hard_ndm.old

if [ "${KEEP_WORK:-0}" != "1" ]; then
    rm -rf "$WORK"
fi
echo "NDMs written to 2d_hard_ndm/"
