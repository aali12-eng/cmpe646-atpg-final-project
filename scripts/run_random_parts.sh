#!/bin/bash
# Random-pattern sections (b, c). Arguments: "part pct n template" ...
#   e.g. run_random_parts.sh "2 30 41 p2a" "2 50 69 p2a"
cd "$(dirname "$0")"
source /umbc/software/scripts/env_synopsys_txs.sh
for job in "$@"; do
  set -- $job; part=$1; pct=$2; n=$3; tpl=$4
  tag=p${part}_rand${pct}
  python3 gen_random_stil.py ../patterns/$tpl.stil ../patterns/$tag.stil -n $n --seed $((part * 100 + pct))
  bash make_random_tcl.sh $part $pct $n
  echo "$(date '+%F %T') start $tag"
  tmax -shell $tag.tcl > ../results/part$part/$tag.log 2>&1 < /dev/null
  echo "$(date '+%F %T') done  $tag (exit $?)"
done
