#!/usr/bin/env bash
#=====================================================================
# setup_pdk_root.sh -- Build the PDK_ROOT layout for the sample PnR
# scripts (Innovus and ICC2, Front-side Version) from this repository.
#
# Usage:
#   scripts/setup_pdk_root.sh <PDK_ROOT> [rvt|lvt]
#
# The second argument selects the threshold voltage (default: rvt).
# rvt copies the RVT Liberty (*_rvt_*.lib, *_rvt_*.db) and the NDMs in
# NDM/. lvt copies the LVT Liberty (*_lvt_*.lib, *_lvt_*.db) and the NDM
# in NDM_LVT/. Only one Vt is copied, because the Innovus and ICC2
# scripts load every Liberty file and NDM in their directory, and the
# RVT and LVT libraries have the same cell names. The tie and filler
# add-on files (*_tiefill.*) are copied for both.
#
# The script copies the PDK files from this repository into
# <PDK_ROOT>. It does not make symbolic links, so the result does not
# depend on the repository path (which contains spaces). You can run the
# script from any directory. <PDK_ROOT> is created if it does not exist.
#
# Layout that the script creates:
#   2d_tech_lef/   tech LEF                  (Innovus)
#   2d_lef/        standard-cell LEF         (Innovus)
#   2d_db/         Liberty .lib (Innovus) and .db (ICC2)
#   2d_tch/        QRC techfile + layermap   (Innovus)
#   2d_ndm/        standard-cell NDM         (ICC2)
#   2d_tf/         technology file .tf       (ICC2)
#   2d_tluplus/    TLU+ parasitics           (ICC2)
#   openpiton_mem_L3_256k/                   (OpenPiton only)
#     2d_hard_lef/  2d_hard_lib/  2d_hard_ndm/ (if present)
#
# Git LFS: the .db Liberty file and the SRAM NDMs (2d_hard_ndm/) are
# stored with Git LFS. Run "git lfs pull" before this script. The
# script stops if a file is still an LFS pointer.
#=====================================================================
set -euo pipefail

usage() {
    echo "Usage: $(basename "$0") <PDK_ROOT> [rvt|lvt]" >&2
    echo "  Copies the Front-side PDK files of this repository into <PDK_ROOT>." >&2
    echo "  rvt (default) or lvt selects the Liberty files and the NDM." >&2
}

if [ "$#" -lt 1 ] || [ "$#" -gt 2 ] || [ -z "$1" ] || [ "$1" = "-h" ] || [ "$1" = "--help" ]; then
    usage
    exit 2
fi
VT="${2:-rvt}"
case "$VT" in
    rvt|lvt) ;;
    *) usage; exit 2 ;;
esac

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CAD="$REPO/PnR-Cadence/Front-side Version"
SNP="$REPO/PnR-Synopsys/Front-side Version"
MEM="$REPO/openpiton_mem_L3_256k"

die() { echo "ERROR: $*" >&2; exit 1; }

[ -d "$CAD" ] || die "cannot find '$CAD'. Run the script from a checkout of the repository."
[ -d "$SNP" ] || die "cannot find '$SNP'. Run the script from a checkout of the repository."

# Destination subdirectory and source glob, one pair for each line.
# The glob is relative to the repository root.
SPECS=(
    "2d_tech_lef|PnR-Cadence/Front-side Version/TECH-LEF/*.lef"
    "2d_lef|PnR-Cadence/Front-side Version/LEF/*.lef"
    "2d_db|PnR-Cadence/Front-side Version/LIB/*_${VT}_nldm.lib"
    "2d_db|PnR-Cadence/Front-side Version/LIB/*_tiefill.lib"
    "2d_db|PnR-Synopsys/Front-side Version/LIB_DB/*_${VT}_nldm.db"
    "2d_db|PnR-Synopsys/Front-side Version/LIB_DB/*_tiefill.db"
    "2d_tch|PnR-Cadence/Front-side Version/QRC/*.tch"
    "2d_tch|PnR-Cadence/Front-side Version/QRC/*.layermap"
    "2d_ndm|PnR-Synopsys/Front-side Version/NDM/*_tiefill.ndm"
    "2d_tf|PnR-Synopsys/Front-side Version/TF/*.tf"
    "2d_tluplus|PnR-Synopsys/Front-side Version/ITF/*.tluplus"
)
if [ "$VT" = rvt ]; then
    SPECS+=("2d_ndm|PnR-Synopsys/Front-side Version/NDM/3nm_GAA_FSPR.ndm")
else
    SPECS+=("2d_ndm|PnR-Synopsys/Front-side Version/NDM_LVT/*.ndm")
fi
# OpenPiton SRAM macros. These are optional: the script skips a
# directory that is not in the repository.
for d in 2d_hard_lef 2d_hard_lib 2d_hard_ndm; do
    SPECS+=("openpiton_mem_L3_256k|openpiton_mem_L3_256k/$d")
done

# Step 1: find the sources and check them before copying anything.
SRCS=()
DSTS=()
for spec in "${SPECS[@]}"; do
    dst="${spec%%|*}"
    pat="${spec#*|}"
    dir="$REPO/$(dirname "$pat")"
    base="$(basename "$pat")"
    shopt -s nullglob
    # Quote the directory part, keep the file-name part as a glob.
    found=("$dir"/$base)
    shopt -u nullglob
    matches=()
    for m in "${found[@]}"; do
        [ -e "$m" ] && matches+=("$m")
    done
    if [ "${#matches[@]}" -eq 0 ]; then
        case "$dst" in
            openpiton_mem_L3_256k)
                echo "NOTE: '$pat' is not in this checkout; skipped (OpenPiton only)."
                continue ;;
            *)
                die "no file matches '$pat' in '$REPO'." ;;
        esac
    fi
    for src in "${matches[@]}"; do
        SRCS+=("$src")
        DSTS+=("$dst")
    done
done

is_lfs_pointer() {
    [ "$(head -c 23 -- "$1" 2>/dev/null | tr -d '\000')" = "version https://git-lfs" ]
}

pointers=()
for src in "${SRCS[@]}"; do
    while IFS= read -r -d '' f; do
        if is_lfs_pointer "$f"; then
            pointers+=("${f#"$REPO"/}")
        fi
    done < <(find "$src" -type f -print0)
done
if [ "${#pointers[@]}" -gt 0 ]; then
    echo "ERROR: these files are Git LFS pointers, not the real files:" >&2
    for f in "${pointers[@]}"; do echo "  $f" >&2; done
    echo "Download them first, for example:" >&2
    echo "  cd \"$REPO\" && git lfs pull --include=\"${pointers[0]}\"" >&2
    exit 1
fi

# Step 2: prepare the destination. Do not overwrite existing data.
mkdir -p -- "$1"
DEST="$(cd -- "$1" && pwd)"
for dst in $(printf '%s\n' "${DSTS[@]}" | sort -u); do
    if [ -e "$DEST/$dst" ] && [ -n "$(ls -A -- "$DEST/$dst")" ]; then
        die "'$DEST/$dst' already exists and is not empty. Remove it or use a new PDK_ROOT."
    fi
done

# Step 3: copy.
echo "Repository: $REPO"
echo "PDK_ROOT  : $DEST"
echo "Vt        : $VT"
for i in "${!SRCS[@]}"; do
    src="${SRCS[$i]}"
    dst="$DEST/${DSTS[$i]}"
    mkdir -p -- "$dst"
    cp -R -- "$src" "$dst/"
    echo "  created ${DSTS[$i]}/$(basename "$src")$([ -d "$src" ] && echo /)"
done

if [ ! -d "$DEST/openpiton_mem_L3_256k/2d_hard_ndm" ]; then
    echo "NOTE: openpiton_mem_L3_256k/2d_hard_ndm/ was not created. OpenPiton with ICC2 needs SRAM NDM files;"
    echo "      set HARDNDM to their directory before the ICC2 OpenPiton run."
fi
echo
echo "Done. Use:"
printf '  export PDK_ROOT=%q\n' "$DEST"
