#!/bin/bash
# Re-runs every sequential-ATPG experiment WITHOUT the total time limit
# (full_seq_time total = 1,000,000 s, about 11.5 days; 10 s per fault is kept):
#   1. part 1-a full-sequential ATPG
#   2. part 1-b/c random patterns, sized 30/50/80% of the NEW part 1-a pattern count
#   3. part 4-A and 4-B partial-scan ATPG
# Parts 2 and 3 are not rerun: they finished in under a second and never hit a limit.
#
# This can take more than a day. Start it so it survives logging out, e.g.:
#   cd scripts && nohup ./run_unlimited.sh > ../results/run_unlimited.log 2>&1 &
# Watch progress with:
#   tail -f ../results/part1/p1a.log
set -e
cd "$(dirname "$0")"
source /umbc/software/scripts/env_synopsys_txs.sh

# Keep the earlier 1-hour / 30-minute results for comparison in the report.
OLD=../results/time_limited_run
if [ ! -d "$OLD" ]; then
  mkdir -p "$OLD/patterns"
  cp -a ../results/part1 ../results/part4 ../results/summary.md ../results/summary.csv \
        ../results/fault_classes.csv "$OLD/"
  cp -a ../patterns/p1* ../patterns/p4* "$OLD/patterns/"
  echo "$(date '+%F %T') saved time-limited results in $OLD"
fi

echo "$(date '+%F %T') start p1a (no total time limit)"
set +e
tmax -shell part1a_full_seq_atpg.tcl > ../results/part1/p1a.log 2>&1 < /dev/null
echo "$(date '+%F %T') done  p1a (exit $?)"
set -e

# New part 1-a pattern count -> random pattern counts (rounded half up, as before)
N=$(awk '/#internal patterns/ {n=$NF} END {print n}' ../results/part1/p1a.log)
if [ -z "$N" ] || [ "$N" -eq 0 ]; then
  echo "could not read the part 1-a pattern count from p1a.log; stopping"; exit 1
fi
pct() { python3 -c "import math; print(math.floor($N * $1 / 100 + 0.5))"; }
N30=$(pct 30); N50=$(pct 50); N80=$(pct 80)
echo "$(date '+%F %T') part 1-a: $N patterns -> random sets 30%=$N30 50%=$N50 80%=$N80"

set +e
./run_random_parts.sh "1 30 $N30 p1a" "1 50 $N50 p1a" "1 80 $N80 p1a"

for p in p4A p4B; do
  echo "$(date '+%F %T') start $p (no total time limit)"
  tmax -shell ${p}_atpg.tcl > ../results/part4/$p.log 2>&1 < /dev/null
  echo "$(date '+%F %T') done  $p (exit $?)"
done

python3 collect_results.py
echo "$(date '+%F %T') all done; see ../results/summary.md"
