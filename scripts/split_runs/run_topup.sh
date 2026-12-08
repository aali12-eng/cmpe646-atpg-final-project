#!/bin/bash
# runs the 1-c top-up slice K of rand30, rand50 and rand80 side by side (3 TetraMAX sessions)
cd "$(dirname "$0")"
source /umbc/software/scripts/env_synopsys_txs.sh
K=$1; export SLICE=$K
echo "$(date '+%F %T') start top-up slice $K (rand30, rand50, rand80) on $(hostname)" > ../results/run_topup.log
for t in 30 50 80; do
  ( tmax -shell p1_rand${t}_topup.tcl > ../results/p1_rand${t}_topup_slice_$K.log 2>&1 < /dev/null
    echo "$(date '+%F %T') done  rand$t slice $K (exit $?)" >> ../results/run_topup.log ) &
  sleep 30
done
wait
echo "$(date '+%F %T') all done  top-up slice $K" >> ../results/run_topup.log
