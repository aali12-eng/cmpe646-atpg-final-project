# Part 1-c top-up ATPG for p1_rand30 (random set sized from the merged 1-a, 301 patterns),
# split run: full-sequential ATPG, no total time limit, on one slice of the faults the random patterns missed
set K $env(SLICE)
set NETLIST ../netlists/circuit.v
set FF_TYPE DFFX1
source common_setup.tcl
run_drc
set_faults -model stuck
read_faults ../faults/p1_rand30_slice_$K.txt
report_summaries faults
set_atpg -full_seq_atpg -full_seq_time {10 1000000}
set t0 [clock seconds]
run_atpg
set t1 [clock seconds]
echo "WALL_CLOCK_ATPG_SECONDS [expr {$t1 - $t0}]"
report_summaries
report_summaries cpu_usage
report_patterns -summary
write_patterns ../patterns/p1_rand30_topup_slice_$K.stil -format stil -replace
write_faults ../results/p1_rand30_topup_slice_${K}_faults_all.txt -all -replace
exit -force
