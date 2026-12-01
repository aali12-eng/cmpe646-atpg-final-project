# Part 2-a: full scan, ONE scan chain (534 S_DFFX1) - deterministic ATPG
set NETLIST ../netlists/circuit_scan1.v
set FF_TYPE {S_DFFX1}
source common_setup.tcl
add_scan_chains chain1 SI SO
add_pi_constraints 0 SI
add_scan_enables 1 SE
add_pi_constraints 0 SE
run_drc
catch {report_scan_chains}
set_faults -model stuck
add_faults -all
report_summaries faults
set t0 [clock milliseconds]
run_atpg -auto_compression
set t1 [clock milliseconds]
echo "WALL_CLOCK_ATPG_SECONDS [format %.2f [expr {($t1 - $t0) / 1000.0}]]"
catch {report_summaries}
catch {report_summaries cpu_usage}
catch {report_patterns -summary}
write_patterns ../patterns/p2a.stil -format stil -replace
write_faults ../results/part2/p2a_faults_all.txt -all -replace
exit -force
