# Part 4 (second 30%): partial scan, another 160 flip-flops in one chain - ATPG
set NETLIST ../netlists/circuit_pscanB.v
set FF_TYPE {S_DFFX1}
source common_setup.tcl
add_nofaults -module DFFX1   ;# the non-scan flip-flops of partial scan
add_scan_chains chain1 SI SO
add_pi_constraints 0 SI
add_scan_enables 1 SE
add_pi_constraints 0 SE
run_drc
catch {report_scan_chains}
set_faults -model stuck
add_faults -all
report_summaries faults
set_atpg -capture_cycles 10 -full_seq_atpg -full_seq_time {10 1000000}   ;# sequential ATPG for the non-scan cells
set t0 [clock milliseconds]
run_atpg
set t1 [clock milliseconds]
echo "WALL_CLOCK_ATPG_SECONDS [format %.2f [expr {($t1 - $t0) / 1000.0}]]"
catch {report_summaries}
catch {report_summaries cpu_usage}
catch {report_patterns -summary}
write_patterns ../patterns/p4B.stil -format stil -replace
write_faults ../results/part4/p4B_faults_all.txt -all -replace
exit -force
