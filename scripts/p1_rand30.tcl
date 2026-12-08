# Part 1-b/c: 29 random patterns (30% of the part 1-a ATPG pattern count),
# fault simulation, then ATPG for the faults the random patterns did not detect.
set NETLIST ../netlists/circuit.v
set FF_TYPE DFFX1
source common_setup.tcl
run_drc
set_faults -model stuck
add_faults -all

# ---- section b: fault simulation of the random patterns
set_patterns -external ../patterns/p1_rand30.stil
run_simulation -sequential_update
set t0 [clock milliseconds]
run_fault_sim -sequential
set t1 [clock milliseconds]
echo "WALL_CLOCK_FAULTSIM_SECONDS [format %.2f [expr {($t1 - $t0) / 1000.0}]]"
echo "=== SECTION_B_SUMMARY"
catch {report_summaries}
catch {report_summaries cpu_usage}
catch {write_patterns ../patterns/p1_rand30_with_responses.stil -format stil -replace -external}
write_faults ../results/part1/p1_rand30_faults_all.txt -all -replace
catch {write_faults ../results/part1/p1_rand30_undetected_ND.txt -class ND -replace}
catch {write_faults ../results/part1/p1_rand30_undetected_AU.txt -class AU -replace}
catch {write_faults ../results/part1/p1_rand30_undetected_PT.txt -class PT -replace}
catch {write_faults ../results/part1/p1_rand30_undetected_UD.txt -class UD -replace}

# ---- section c: ATPG only for the faults the random patterns missed
set_patterns -internal
set_atpg -full_seq_atpg -full_seq_time {10 1000000}
echo "=== SECTION_C_FAULTS_CONSIDERED"
catch {report_summaries faults}
set t0 [clock milliseconds]
run_atpg
set t1 [clock milliseconds]
echo "WALL_CLOCK_TOPUP_ATPG_SECONDS [format %.2f [expr {($t1 - $t0) / 1000.0}]]"
echo "=== SECTION_C_SUMMARY"
catch {report_summaries}
catch {report_summaries cpu_usage}
catch {write_patterns ../patterns/p1_rand30_topup_atpg.stil -format stil -replace}
catch {write_faults ../results/part1/p1_rand30_after_topup_faults_all.txt -all -replace}
exit -force
