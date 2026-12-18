# Library Compiler step of build_std_db_ndm.sh: compile each standard-cell Liberty file to .db.
# Run from the work directory: in/<name>.lib -> db/<name>.db.
foreach name $::env(STD_LIBS) {
    if {[catch {read_lib in/${name}.lib} err]} {
        puts "ERROR: read_lib failed for $name: $err"
        exit 1
    }
    # write_lib takes the library name of the Liberty file (library (...) group).
    set fh [open in/${name}.lib r]
    set text [read $fh]
    close $fh
    if {![regexp {library\s*\(\s*([^)\s]+)\s*\)} $text -> libname]} {
        puts "ERROR: no library group in $name"
        exit 1
    }
    if {[catch {write_lib $libname -format db -output db/${name}.db} err]} {
        puts "ERROR: write_lib failed for $name: $err"
        exit 1
    }
}
puts "BUILD_STD_DB_DONE"
exit 0
