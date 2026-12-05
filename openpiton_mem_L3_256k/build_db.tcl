# Library Compiler step: compile each SRAM Liberty file to .db.
# Run from the build work directory (see build_ndm.sh).
set macros $::env(SRAM_MACROS)
file mkdir db
foreach m $macros {
    set lib "${m}_tt_0p80v_0p80v_25c"
    if {[catch {read_lib ../2d_hard_lib/${lib}.lib} err]} {
        puts "ERROR: read_lib failed for $lib: $err"
        exit 1
    }
    if {[catch {write_lib $lib -format db -output db/${lib}.db} err]} {
        puts "ERROR: write_lib failed for $lib: $err"
        exit 1
    }
}
puts "BUILD_DB_DONE"
exit 0
