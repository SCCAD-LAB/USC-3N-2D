# Library Manager step of build_std_db_ndm.sh: build one NDM per standard-cell library from its
# tech file, cell LEF and .db. Run from the work directory:
#   in/<name>.tf + in/<name>.lef + db/<name>.db -> ndm/<name>.ndm
# Scale factor 20000 = lengthPrecision of the tech files.
foreach name $::env(STD_LIBS) {
    if {[catch {
        create_workspace -technology in/${name}.tf -scale_factor 20000 -flow normal $name
        read_lef in/${name}.lef
        read_db db/${name}.db
        check_workspace
        commit_workspace -output ndm/${name}.ndm
        remove_workspace
    } err]} {
        puts "ERROR: NDM build failed for $name: $err"
        exit 1
    }
}
puts "BUILD_STD_NDM_DONE"
exit 0
