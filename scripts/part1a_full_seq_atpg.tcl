# Part 1-a: full-sequential ATPG, no scan chain
set NETLIST ../netlists/circuit.v
set FF_TYPE DFFX1
source common_setup.tcl
run_drc
set_faults -model stuck
add_faults -all
report_summaries faults
set_atpg -full_seq_atpg -full_seq_time {10 1000000}   ;# 10 s per fault, no practical total limit (~11.5 days)
report_settings atpg
set t0 [clock seconds]
run_atpg
set t1 [clock seconds]
echo "WALL_CLOCK_ATPG_SECONDS [expr {$t1 - $t0}]"
report_summaries
report_summaries cpu_usage
report_faults -summary
report_patterns -summary
write_patterns ../patterns/p1a.stil -format stil -replace
write_faults ../results/part1/p1a_faults_all.txt -all -replace
write_faults ../results/part1/p1a_faults_undetected.txt -class {UD AU ND PT NP} -replace
exit -force
