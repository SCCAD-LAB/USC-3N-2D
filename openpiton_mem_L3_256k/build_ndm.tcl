# Library Manager step: build one NDM per SRAM macro from its LEF and .db.
# Run from the build work directory (see build_ndm.sh).
# The scale factor matches the FSPR standard-cell NDM (lengthPrecision 20000).
set macros $::env(SRAM_MACROS)
# Keep the LEF OBS as is in the frame view, so that ICC2 sees the same
# blockages as Innovus. The default for macros (block_all used_layers) blocks
# the full cell except the pin shapes, also the open pin-access strip along the
# pin edge. The default trimming drops OBS outside the cell boundary.
set_app_options -as_user_default -name lib.physical_model.block_all -value false
set_app_options -as_user_default -name lib.physical_model.preserve_metal_blockage -value true
foreach m $macros {
    set lib "${m}_tt_0p80v_0p80v_25c"
    if {[catch {
        create_workspace -technology 3nm_GAA_FSPR.tf -scale_factor 20000 -flow normal $m
        read_lef ../2d_hard_lef/${m}.lef
        read_db db/${lib}.db
        check_workspace
        commit_workspace -output ../2d_hard_ndm/${m}.ndm
        remove_workspace
    } err]} {
        puts "ERROR: NDM build failed for $m: $err"
        exit 1
    }
}
puts "BUILD_NDM_DONE"
exit 0
