set NETLIST ../netlists/circuit_scan10.v
set FF_TYPE {S_DFFX1}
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
report_scan_chains
exit -force
