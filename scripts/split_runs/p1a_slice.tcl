# Part 1-a split run: full-sequential ATPG, no total time limit, on fault slice $env(SLICE) of 8 only (usage: SLICE=K tmax -shell p1a_slice.tcl)
set K $env(SLICE)
# (slice = 1/8 of the faults the 1-hour 1-a run left not detected; the slices do not overlap)
set NETLIST ../netlists/circuit.v
set FF_TYPE DFFX1
source common_setup.tcl
run_drc
set_faults -model stuck
read_faults ../faults/slice_$K.txt
report_summaries faults
set_atpg -full_seq_atpg -full_seq_time {10 1000000}
set t0 [clock seconds]
run_atpg
set t1 [clock seconds]
echo "WALL_CLOCK_ATPG_SECONDS [expr {$t1 - $t0}]"
report_summaries
report_summaries cpu_usage
report_patterns -summary
write_patterns ../patterns/p1a_slice_$K.stil -format stil -replace
write_faults ../results/p1a_slice_${K}_faults_all.txt -all -replace
exit -force
