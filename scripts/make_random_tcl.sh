#!/bin/bash
# Writes the TetraMAX scripts for the random-pattern sections (b and c) of parts 1, 2 and 3:
#   1. read the random STIL patterns made by gen_random_stil.py
#   2. run_simulation -override_differences : fill in the fault-free expected responses
#   3. run_fault_sim                         : section b numbers + list of undetected faults
#   4. run_atpg on the faults the random patterns did NOT detect : section c "top-up" numbers
#
# usage: make_random_tcl.sh <part 1|2|3> <percent> <n_patterns>
part=$1; pct=$2
tag=p${part}_rand${pct}
dir=part$part
case $part in
  1) net=circuit.v;        ff=DFFX1;   chains=0;  seq=1 ;;
  2) net=circuit_scan1.v;  ff=S_DFFX1; chains=1;  seq=0 ;;
  3) net=circuit_scan10.v; ff=S_DFFX1; chains=10; seq=0 ;;
esac
S=""; [ $seq = 1 ] && S=" -sequential"
# expected-response fill-in: scan designs use -override_differences; the sequential
# simulator only accepts -sequential_update for that (it rejects -override_differences)
SIM="run_simulation -override_differences"; [ $seq = 1 ] && SIM="run_simulation -sequential_update"
{
echo "# Part $part-b/c: $3 random patterns (${pct}% of the part $part-a ATPG pattern count),"
echo "# fault simulation, then ATPG for the faults the random patterns did not detect."
echo "set NETLIST ../netlists/$net"
echo "set FF_TYPE $ff"
echo "source common_setup.tcl"
if [ $chains = 1 ]; then
  echo "add_scan_chains chain1 SI SO"; echo "add_pi_constraints 0 SI"
elif [ $chains -gt 1 ]; then
  for i in $(seq 1 $chains); do echo "add_scan_chains chain$i SI$i SO$i"; echo "add_pi_constraints 0 SI$i"; done
fi
[ $chains -gt 0 ] && { echo "add_scan_enables 1 SE"; echo "add_pi_constraints 0 SE"; }
cat <<T
run_drc
set_faults -model stuck
add_faults -all

# ---- section b: fault simulation of the random patterns
set_patterns -external ../patterns/$tag.stil
$SIM
set t0 [clock milliseconds]
run_fault_sim$S
set t1 [clock milliseconds]
echo "WALL_CLOCK_FAULTSIM_SECONDS [format %.2f [expr {(\$t1 - \$t0) / 1000.0}]]"
echo "=== SECTION_B_SUMMARY"
catch {report_summaries}
catch {report_summaries cpu_usage}
catch {write_patterns ../patterns/${tag}_with_responses.stil -format stil -replace -external}
write_faults ../results/$dir/${tag}_faults_all.txt -all -replace
catch {write_faults ../results/$dir/${tag}_undetected_ND.txt -class ND -replace}
catch {write_faults ../results/$dir/${tag}_undetected_AU.txt -class AU -replace}
catch {write_faults ../results/$dir/${tag}_undetected_PT.txt -class PT -replace}
catch {write_faults ../results/$dir/${tag}_undetected_UD.txt -class UD -replace}

# ---- section c: ATPG only for the faults the random patterns missed
set_patterns -internal
T
[ $seq = 1 ] && echo "set_atpg -full_seq_atpg -full_seq_time {10 1000000}"
cat <<T
echo "=== SECTION_C_FAULTS_CONSIDERED"
catch {report_summaries faults}
set t0 [clock milliseconds]
run_atpg$([ $seq = 1 ] || echo " -auto_compression")
set t1 [clock milliseconds]
echo "WALL_CLOCK_TOPUP_ATPG_SECONDS [format %.2f [expr {(\$t1 - \$t0) / 1000.0}]]"
echo "=== SECTION_C_SUMMARY"
catch {report_summaries}
catch {report_summaries cpu_usage}
catch {write_patterns ../patterns/${tag}_topup_atpg.stil -format stil -replace}
catch {write_faults ../results/$dir/${tag}_after_topup_faults_all.txt -all -replace}
exit -force
T
} > ${tag}.tcl
echo "wrote ${tag}.tcl"
