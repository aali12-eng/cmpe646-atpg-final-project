# Part 1-a split merge: base 97 patterns (1-hour run) + the 8 slice runs' patterns (204),
# fault classes kept from those ATPG runs (read_faults -retain_code), then sequential
# fault simulation of all 301 patterns against all 48,210 faults
set NETLIST ../netlists/circuit.v
set FF_TYPE DFFX1
source common_setup.tcl
run_drc
set_faults -model stuck
read_faults ../faults/p1a_combined_faults.txt -retain_code
report_summaries faults
set_patterns -external ../patterns/p1a_merged_input.stil
set t0 [clock seconds]
run_simulation -sequential_update
run_fault_sim -sequential
set t1 [clock seconds]
echo "WALL_CLOCK_FAULTSIM_SECONDS [expr {$t1 - $t0}]"
report_summaries
report_summaries cpu_usage
write_faults ../results/p1a_merged_faults_all.txt -all -replace
exit -force
