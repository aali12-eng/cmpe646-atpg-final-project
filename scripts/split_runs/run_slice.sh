#!/bin/bash
K=$1; export SLICE=$K          ;# usage: run_slice.sh <slice number>
cd "$(dirname "$0")"
source /umbc/software/scripts/env_synopsys_txs.sh
echo "$(date '+%F %T') start slice $K on $(hostname)" > ../results/run_slice_$K.log
tmax -shell p1a_slice.tcl > ../results/p1a_slice_$K.log 2>&1 < /dev/null
echo "$(date '+%F %T') done  slice $K (exit $?)" >> ../results/run_slice_$K.log
