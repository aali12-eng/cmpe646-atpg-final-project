set NETLIST ../netlists/circuit_pscanA.v
set FF_TYPE {S_DFFX1}
source common_setup.tcl
add_nofaults -module DFFX1
add_scan_chains chain1 SI SO
add_pi_constraints 0 SI
add_scan_enables 1 SE
add_pi_constraints 0 SE
run_drc
report_scan_chains
exit -force
