# Part 1-c merge for p1_rand80: random patterns + the 9 top-up slices' patterns, fault classes kept
# from those runs (read_faults -retain_code), then sequential fault simulation against all 48,210 faults
set NETLIST ../netlists/circuit.v
set FF_TYPE DFFX1
source common_setup.tcl
run_drc
set_faults -model stuck
read_faults ../faults/p1_rand80_combined_faults.txt -retain_code
report_summaries faults
set_patterns -external ../patterns/p1_rand80_merged.stil
set t0 [clock seconds]
run_simulation -sequential_update
run_fault_sim -sequential
set t1 [clock seconds]
echo "WALL_CLOCK_FAULTSIM_SECONDS [expr {$t1 - $t0}]"
report_summaries
report_summaries cpu_usage
write_faults ../results/p1_rand80_merged_faults_all.txt -all -replace
exit -force
