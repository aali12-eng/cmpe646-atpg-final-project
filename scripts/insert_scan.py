#!/usr/bin/env python3
"""Insert scan chains into the CUT netlist (CMPE 646 final project).

Every selected D flip-flop
    DFFX1 name (.CK(CK), .D(d), .Q(q));
is replaced by the scan flip-flop of mylib.v
    S_DFFX1 name (.CK(CK), .D(d), .SE(SE), .SI(<previous Q in the chain>), .Q(q));
The first flip-flop of each chain gets its SI from a new primary input, and the Q of the
last one drives a new primary output through a BUFX1. One scan enable (SE) is shared.

Ports added:  1 chain  -> inputs SE, SI          output SO
              N chains -> inputs SE, SI1..SIN    outputs SO1..SON

Examples
    insert_scan.py circuit.v circuit_scan1.v  --chains 1                      # Part 2
    insert_scan.py circuit.v circuit_scan10.v --chains 10                     # Part 3
    insert_scan.py circuit.v circuit_pscanA.v --fraction 0.3 --seed 646       # Part 4, set A
    insert_scan.py circuit.v circuit_pscanB.v --fraction 0.3 --seed 647 \
                   --exclude chains_pscanA.txt                                # Part 4, set B
"""
import argparse
import random
import re
import sys

FF = re.compile(r"^DFFX1 (\w+) \(\.CK\(CK\), \.D\((\w+)\), \.Q\((\w+)\)\);$")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inp", help="input netlist (DFFX1 flip-flops)")
    ap.add_argument("out", help="output netlist with scan chains")
    ap.add_argument("--chains", type=int, default=1, help="number of scan chains (default 1)")
    ap.add_argument("--fraction", type=float, default=1.0,
                    help="fraction of ALL flip-flops to scan, chosen at random (default 1.0 = full scan)")
    ap.add_argument("--seed", type=int, default=646, help="random seed for --fraction (default 646)")
    ap.add_argument("--exclude", help="file whose words are flip-flop names that must NOT be scanned")
    ap.add_argument("--list-out", help="write the chains (flip-flop names in shift order) to this file")
    a = ap.parse_args()

    with open(a.inp) as fh:
        lines = fh.read().split("\n")
    ffs = {}
    order_all = []
    for line in lines:
        m = FF.match(line.strip())
        if m:
            ffs[m.group(1)] = m.groups()
            order_all.append(m.group(1))
    if not ffs:
        sys.exit("no DFFX1 instances found")

    excl = set()
    if a.exclude:
        with open(a.exclude) as fh:
            excl = {w for w in fh.read().split() if w in ffs}
    pool = [n for n in order_all if n not in excl]
    if a.fraction >= 1.0:
        chosen = set(pool)
    else:
        k = round(len(order_all) * a.fraction)
        if k > len(pool):
            sys.exit(f"want {k} flip-flops but only {len(pool)} are left after --exclude")
        chosen = set(random.Random(a.seed).sample(pool, k))
    order = [n for n in order_all if n in chosen]          # keep netlist order inside the chain

    n = a.chains
    chains = [order[i * len(order) // n:(i + 1) * len(order) // n] for i in range(n)]
    si = ["SI"] if n == 1 else [f"SI{i + 1}" for i in range(n)]
    so = ["SO"] if n == 1 else [f"SO{i + 1}" for i in range(n)]

    repl, last = {}, []
    for c, chain in enumerate(chains):
        prev = si[c]
        for name in chain:
            _, d, q = ffs[name]
            repl[name] = f"S_DFFX1 {name} (.CK(CK), .D({d}), .SE(SE), .SI({prev}), .Q({q}));"
            prev = q
        last.append(prev)

    out, done_header = [], False
    for line in lines:
        s = line.strip()
        m = FF.match(s)
        if m and m.group(1) in repl:
            out.append(repl[m.group(1)])
            continue
        if not done_header and s.startswith("module CUT ("):
            out.append(line.replace("module CUT (", "module CUT (" + ",".join(["SE"] + si + so) + ",", 1))
            out.append("input SE," + ",".join(si) + ";")
            out.append("output " + ",".join(so) + ";")
            done_header = True
            continue
        if s == "endmodule":
            for c in range(n):
                out.append(f"BUFX1 SCAN_OUT_BUF_{c + 1} (.A({last[c]}), .Y({so[c]}));")
        out.append(line)
    if not done_header:
        sys.exit("module header 'module CUT (' not found")

    with open(a.out, "w") as fh:
        fh.write("\n".join(out))
    if a.list_out:
        with open(a.list_out, "w") as fh:
            for c, chain in enumerate(chains):
                fh.write(f"# chain {c + 1}: {si[c]} -> {so[c]}, length {len(chain)}\n")
                fh.write("\n".join(chain) + "\n")
    lens = ", ".join(str(len(c)) for c in chains)
    print(f"{a.out}: {len(order)} of {len(order_all)} flip-flops scanned in {n} chain(s) "
          f"(lengths {lens}); {len(order_all) - len(order)} left as DFFX1")
    return 0


if __name__ == "__main__":
    sys.exit(main())
