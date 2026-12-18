#!/bin/bash
# Build the standard-cell .db files (Library Compiler) and NDMs (IC Compiler II Library Manager)
# of the Synopsys trees from the Liberty, cell LEF and tech file of this repository.
#
# Run it after the Liberty or LEF files change, for example after scripts/rename_cells.py.
#
#   PnR-Synopsys/<side>/LIB_DB/<lib>.lib            -> PnR-Synopsys/<side>/LIB_DB/<lib>.db
#   LIB_DB/*_rvt_nldm.db + LEF/*_rvt.lef + TF/*.tf    -> NDM/3nm_GAA_<STACK>_rvt.ndm
#   LIB_DB/*_lvt_nldm.db + LEF/*_lvt.lef + TF/*.tf    -> NDM_LVT/3nm_GAA_<STACK>_lvt.ndm
#   LIB_DB/*_rvt_tiefill.db + LEF/*_tiefill.lef       -> NDM/3nm_GAA_<STACK>_tiefill.ndm (FSPR only)
#
# Usage (lc_shell and lm_shell must be on PATH):
#   bash scripts/build_std_db_ndm.sh
# Set KEEP_WORK=1 to keep the work directory (logs).
#
# All files are built in a work directory first. The repository files are replaced only after
# every .db and NDM is built. The NDMs of the earlier names (NDM/3nm_GAA_FSPR.ndm,
# NDM/3nm_GAA_BPR.ndm) are removed.

set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
HERE="$REPO/scripts"
WORK="$REPO/build_std_db_ndm_work"

fail() {
    echo "ERROR: $1"
    echo "ERROR: the repository files are not changed."
    exit 1
}

for tool in lc_shell lm_shell; do
    command -v "$tool" > /dev/null || fail "$tool is not on PATH."
done

# name|side|stack|lib (in LIB_DB)|cell LEF (in LEF)|NDM dir. One line per library.
JOBS=(
    "3nm_GAA_FSPR_rvt|Front-side Version|FSPR|3nm_GAA_FSPR_rvt_nldm|3nm_GAA_FSPR_rvt.lef|NDM"
    "3nm_GAA_FSPR_lvt|Front-side Version|FSPR|3nm_GAA_FSPR_lvt_nldm|3nm_GAA_FSPR_lvt.lef|NDM_LVT"
    "3nm_GAA_FSPR_tiefill|Front-side Version|FSPR|3nm_GAA_FSPR_rvt_tiefill|3nm_GAA_FSPR_tiefill.lef|NDM"
    "3nm_GAA_BPR_rvt|Dual-side Version|BPR|3nm_GAA_BPR_rvt_nldm|3nm_GAA_BPR_rvt.lef|NDM"
    "3nm_GAA_BPR_lvt|Dual-side Version|BPR|3nm_GAA_BPR_lvt_nldm|3nm_GAA_BPR_lvt.lef|NDM_LVT"
)
OBSOLETE=(
    "PnR-Synopsys/Front-side Version/NDM/3nm_GAA_FSPR.ndm"
    "PnR-Synopsys/Dual-side Version/NDM/3nm_GAA_BPR.ndm"
)

rm -rf "$WORK"
mkdir -p "$WORK/in" "$WORK/db" "$WORK/ndm"

# The tools do not accept paths with spaces: copy the inputs into the work directory.
NAMES=()
for job in "${JOBS[@]}"; do
    IFS='|' read -r name side stack lib lef ndmdir <<< "$job"
    snp="$REPO/PnR-Synopsys/$side"
    for f in "$snp/LIB_DB/$lib.lib" "$snp/LEF/$lef" "$snp/TF/3nm_GAA_$stack.tf"; do
        [ -f "$f" ] || fail "missing input: ${f#"$REPO"/}"
    done
    cp "$snp/LIB_DB/$lib.lib" "$WORK/in/$name.lib"
    cp "$snp/LEF/$lef" "$WORK/in/$name.lef"
    cp "$snp/TF/3nm_GAA_$stack.tf" "$WORK/in/$name.tf"
    NAMES+=("$name")
done
export STD_LIBS="${NAMES[*]}"

cd "$WORK"
# The tools echo the Tcl source into the log. Match the DONE marker as a full line only.
lc_shell -f "$HERE/build_std_db.tcl" > build_db.log 2>&1 || fail "lc_shell failed, see $WORK/build_db.log"
grep -qx BUILD_STD_DB_DONE build_db.log || fail "build_std_db.tcl did not finish, see $WORK/build_db.log"
lm_shell -f "$HERE/build_std_ndm.tcl" > build_ndm.log 2>&1 || fail "lm_shell failed, see $WORK/build_ndm.log"
grep -qx BUILD_STD_NDM_DONE build_ndm.log || fail "build_std_ndm.tcl did not finish, see $WORK/build_ndm.log"
for name in "${NAMES[@]}"; do
    [ -f "db/$name.db" ] || fail ".db for $name was not written, see $WORK/build_db.log"
    [ -f "ndm/$name.ndm/reflib.ndm" ] || fail "NDM for $name was not written, see $WORK/build_ndm.log"
done
cd "$REPO"

# Everything is built. Replace the repository files.
for job in "${JOBS[@]}"; do
    IFS='|' read -r name side stack lib lef ndmdir <<< "$job"
    snp="PnR-Synopsys/$side"
    cp "$WORK/db/$name.db" "$snp/LIB_DB/$lib.db"
    mkdir -p "$snp/$ndmdir"
    rm -rf "$snp/$ndmdir/$name.ndm"
    cp -R "$WORK/ndm/$name.ndm" "$snp/$ndmdir/$name.ndm"
    echo "  wrote $snp/LIB_DB/$lib.db, $snp/$ndmdir/$name.ndm/"
done
for old in "${OBSOLETE[@]}"; do
    if [ -e "$old" ]; then
        rm -rf "$old"
        echo "  removed $old/ (earlier name)"
    fi
done

if [ "${KEEP_WORK:-0}" != "1" ]; then
    rm -rf "$WORK"
fi
echo "Done."
