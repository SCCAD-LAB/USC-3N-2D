#!/usr/bin/env python3
"""Create a one-cell Liberate run that replays the original FSPR or BPR (RVT or LVT) flow
(configure.tcl settings, SKI simulator, include_TT model, NETLIST/<cell>.spf)
with a per-cell load index (index_2 = k * base).

FSPR and BPR differ only in the model card and the SKI (alspice) options.
RVT and LVT differ only in the model card (same netlists and settings).

Usage: make_cell_run.py <src_dir> <run_dir> <cell> <k> [fspr|bpr] [rvt|lvt]   (default: fspr rvt)
"""
import sys
from pathlib import Path

BASE_PF = [0.00036, 0.00072, 0.00144, 0.00288, 0.00576, 0.01152, 0.02304]
SLEW_NS = "0.0025 0.005 0.010 0.020 0.040 0.080 0.160"
# flavor -> (label, model card in <src_dir>/MODEL, alspice_option of the original run)
FLAVORS = {
    "fspr": ("FSPR RVT", "3nm_GAA_FSPR_RVT_v1_v110_with_rvt.sp", "sim_method=trap sim_gmin=1e-14 sim_step=1e-14"),
    "bpr": ("BPR RVT", "3nm_GAA_BPR_RVT_v1_v110_with_rvt.sp", "sim_method=gear sim_gmin=1e-15 sim_step=1e-15"),
    "fspr_lvt": ("FSPR LVT", "3nm_GAA_FSPR_tuned_v3_v110_with_rvt.sp", "sim_method=trap sim_gmin=1e-14 sim_step=1e-14"),
    "bpr_lvt": ("BPR LVT", "3nm_GAA_BPR_LVT_v1_v110_with_rvt.sp", "sim_method=gear sim_gmin=1e-15 sim_step=1e-15"),
}


def ktag(k: float) -> str:
    return ("%g" % k).replace(".", "p")


def main() -> None:
    src, run, cell, k = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[3], float(sys.argv[4])
    flavor = sys.argv[5] if len(sys.argv) > 5 else "fspr"
    vt = sys.argv[6] if len(sys.argv) > 6 else "rvt"
    if vt not in ("rvt", "lvt"):
        raise SystemExit("vt must be rvt or lvt")
    label, card, alspice = FLAVORS[flavor if vt == "rvt" else flavor + "_lvt"]
    run.mkdir(parents=True, exist_ok=True)
    for d in ("LDB", "LIBRARY", "DECK"):
        (run / d).mkdir(exist_ok=True)
    model = src / "MODEL" / card
    (run / "include_TT.sp").write_text("** v110/geomod=2 GAA-converted model (original %s flow)\n.LIB '%s' TT\n" % (label, model))
    idx2 = " ".join("%.6g" % (v * k) for v in BASE_PF)
    tag = ktag(k)
    tcl = f"""# One-cell replay of the original {label} Liberate flow; only index_2 is per cell.
set_operating_condition -voltage 0.7 -temp 25
set_var extsim_deck_dir "{run}/DECK"
set_var extsim_save_failed 1
set_units -timing 1ps -leakage_power 1pw -capacitance 1ff
set_var slew_lower_rise 0.1
set_var slew_upper_rise 0.9
set_var slew_lower_fall 0.1
set_var slew_upper_fall 0.9
set_var measure_slew_lower_rise 0.1
set_var measure_slew_upper_rise 0.9
set_var measure_slew_lower_fall 0.1
set_var measure_slew_upper_fall 0.9
set_var max_transition 0.16e-09
set_var input_output_voltage 1
set_var alspice_option "{alspice}"
# Constraint and min_pulse_width output load: the first point of the base load index (0.36 fF),
# the Liberate default (min) of the original run, so constraints do not depend on k.
set_var constraint_output_load 0.36e-15
define_template -type delay -index_1 {{{SLEW_NS}}} -index_2 {{{idx2}}} delay_template_7x7_x{tag}
define_template -type power -index_1 {{{SLEW_NS}}} -index_2 {{{idx2}}} power_template_7x7_x{tag}
define_template -type constraint -index_1 {{{SLEW_NS}}} -index_2 {{{SLEW_NS}}} constraint_template_7x7
define_cell -input {{A B C D E F S}} -output {{Y Q QN}} -clock {{CK}} -async {{SET RESET}} \\
    -constraint constraint_template_7x7 -delay delay_template_7x7_x{tag} -power power_template_7x7_x{tag} {{{cell}}}
set_var char_mos_term_cap_skip_names {{NMOS_LVT NMOS_RVT PMOS_LVT PMOS_RVT}}
set_var constraint_search_bound 10000e-9
set_var constraint_glitch_peak 0.99
set_var constraint_glitch_peak_internal 0.99
set_var constraint_check_final_state_threshold 0.05
read_spice -format spectre [list {run}/include_TT.sp {src}/NETLIST/{cell}.spf]
char_library -cells {{{cell}}}
write_library -overwrite {run}/LIBRARY/{cell}.lib
puts {label.replace(" ", "_")}_CELL_DONE
exit
"""
    (run / "run.tcl").write_text(tcl)


if __name__ == "__main__":
    main()
