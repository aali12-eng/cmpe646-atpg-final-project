#!/bin/bash
# Runs the deterministic ATPG of parts 2-a, 3-a and 4 (A, B) one after another.
cd "$(dirname "$0")"
source /umbc/software/scripts/env_synopsys_txs.sh
for p in "p2a part2" "p3a part3" "p4A part4" "p4B part4"; do
  set -- $p
  echo "$(date '+%F %T') start $1"
  tmax -shell $1_atpg.tcl > ../results/$2/$1.log 2>&1 < /dev/null
  echo "$(date '+%F %T') done  $1 (exit $?)"
done
