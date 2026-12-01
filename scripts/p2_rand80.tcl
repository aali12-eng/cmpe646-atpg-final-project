# Part 2-b/c: 110 random patterns (80% of the part 2-a ATPG pattern count),
# fault simulation, then ATPG for the faults the random patterns did not detect.
set NETLIST ../netlists/circuit_scan1.v
set FF_TYPE S_DFFX1
source common_setup.tcl
add_scan_chains chain1 SI SO
add_pi_constraints 0 SI
add_scan_enables 1 SE
add_pi_constraints 0 SE
run_drc
set_faults -model stuck
add_faults -all

# ---- section b: fault simulation of the random patterns
set_patterns -external ../patterns/p2_rand80.stil
run_simulation -override_differences
set t0 [clock milliseconds]
run_fault_sim
set t1 [clock milliseconds]
echo "WALL_CLOCK_FAULTSIM_SECONDS [format %.2f [expr {($t1 - $t0) / 1000.0}]]"
echo "=== SECTION_B_SUMMARY"
catch {report_summaries}
catch {report_summaries cpu_usage}
catch {write_patterns ../patterns/p2_rand80_with_responses.stil -format stil -replace -external}
write_faults ../results/part2/p2_rand80_faults_all.txt -all -replace
catch {write_faults ../results/part2/p2_rand80_undetected_ND.txt -class ND -replace}
catch {write_faults ../results/part2/p2_rand80_undetected_AU.txt -class AU -replace}
catch {write_faults ../results/part2/p2_rand80_undetected_PT.txt -class PT -replace}
catch {write_faults ../results/part2/p2_rand80_undetected_UD.txt -class UD -replace}

# ---- section c: ATPG only for the faults the random patterns missed
set_patterns -internal
echo "=== SECTION_C_FAULTS_CONSIDERED"
catch {report_summaries faults}
set t0 [clock milliseconds]
run_atpg -auto_compression
set t1 [clock milliseconds]
echo "WALL_CLOCK_TOPUP_ATPG_SECONDS [format %.2f [expr {($t1 - $t0) / 1000.0}]]"
echo "=== SECTION_C_SUMMARY"
catch {report_summaries}
catch {report_summaries cpu_usage}
catch {write_patterns ../patterns/p2_rand80_topup_atpg.stil -format stil -replace}
catch {write_faults ../results/part2/p2_rand80_after_topup_faults_all.txt -all -replace}
exit -force
