# Part 3-b/c: 106 random patterns (80% of the part 3-a ATPG pattern count),
# fault simulation, then ATPG for the faults the random patterns did not detect.
set NETLIST ../netlists/circuit_scan10.v
set FF_TYPE S_DFFX1
source common_setup.tcl
add_scan_chains chain1 SI1 SO1
add_pi_constraints 0 SI1
add_scan_chains chain2 SI2 SO2
add_pi_constraints 0 SI2
add_scan_chains chain3 SI3 SO3
add_pi_constraints 0 SI3
add_scan_chains chain4 SI4 SO4
add_pi_constraints 0 SI4
add_scan_chains chain5 SI5 SO5
add_pi_constraints 0 SI5
add_scan_chains chain6 SI6 SO6
add_pi_constraints 0 SI6
add_scan_chains chain7 SI7 SO7
add_pi_constraints 0 SI7
add_scan_chains chain8 SI8 SO8
add_pi_constraints 0 SI8
add_scan_chains chain9 SI9 SO9
add_pi_constraints 0 SI9
add_scan_chains chain10 SI10 SO10
add_pi_constraints 0 SI10
add_scan_enables 1 SE
add_pi_constraints 0 SE
run_drc
set_faults -model stuck
add_faults -all

# ---- section b: fault simulation of the random patterns
set_patterns -external ../patterns/p3_rand80.stil
run_simulation -override_differences
set t0 [clock milliseconds]
run_fault_sim
set t1 [clock milliseconds]
echo "WALL_CLOCK_FAULTSIM_SECONDS [format %.2f [expr {($t1 - $t0) / 1000.0}]]"
echo "=== SECTION_B_SUMMARY"
catch {report_summaries}
catch {report_summaries cpu_usage}
catch {write_patterns ../patterns/p3_rand80_with_responses.stil -format stil -replace -external}
write_faults ../results/part3/p3_rand80_faults_all.txt -all -replace
catch {write_faults ../results/part3/p3_rand80_undetected_ND.txt -class ND -replace}
catch {write_faults ../results/part3/p3_rand80_undetected_AU.txt -class AU -replace}
catch {write_faults ../results/part3/p3_rand80_undetected_PT.txt -class PT -replace}
catch {write_faults ../results/part3/p3_rand80_undetected_UD.txt -class UD -replace}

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
catch {write_patterns ../patterns/p3_rand80_topup_atpg.stil -format stil -replace}
catch {write_faults ../results/part3/p3_rand80_after_topup_faults_all.txt -all -replace}
exit -force
