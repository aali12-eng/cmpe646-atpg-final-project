# Shared setup: read library + netlist, build model, clock, no faults inside flip-flops.
# Usage: set NETLIST / FF_TYPE before sourcing.
read_netlist ../lib/mylib.v -library
read_netlist $NETLIST
run_build_model CUT
add_clocks 0 CK -shift -timing {100 50 80 40}
add_nofaults -module $FF_TYPE
