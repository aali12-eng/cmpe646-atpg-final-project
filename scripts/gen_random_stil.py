#!/usr/bin/env python3
"""Random test-pattern generator (CMPE 646 final project, parts 1-b/1-c, 2-b/2-c, 3-b/3-c).

Writes N uniformly random test patterns as a STIL file that TetraMAX can read with
`set_patterns -external`.  The STIL header (signals, signal groups, timing, scan structure
and load/capture procedures) is copied from a pattern file TetraMAX wrote for the same
netlist (e.g. the deterministic patterns of part X-a), so the random file matches the
design exactly; only the pattern data is new.

  scan designs     every pattern = random load of ALL scan cells (initial flip-flop values)
                   + one capture cycle with random primary inputs
  non-scan designs every pattern = one clock cycle with random primary inputs; the state of
                   the flip-flops carries over from pattern to pattern (sequential fault sim)

Primary inputs that TetraMAX reports as constrained (SE, SI... = 0) keep their constraint
value and clock inputs stay at their off value (the capture procedure pulses them).
Expected responses are written as placeholder L measures; the TetraMAX script replaces them
with the fault-free values (run_simulation -override_differences) before fault simulation.
(X would mean "do not measure", and then no fault could ever be detected.)

Usage:
    gen_random_stil.py TEMPLATE.stil OUT.stil --patterns 41 --seed 1
"""
import argparse
import random
import re
import sys


def parse_group(header: str, name: str) -> list[str]:
    m = re.search(r'"%s"\s*=\s*\'(.*?)\'' % re.escape(name), header, re.S)
    return re.findall(r'"([^"]+)"', m.group(1)) if m else []


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("template", help="STIL file written by TetraMAX for this netlist")
    ap.add_argument("out", help="random STIL file to write")
    ap.add_argument("--patterns", "-n", type=int, required=True, help="number of random patterns")
    ap.add_argument("--seed", type=int, default=1, help="random seed (default 1)")
    a = ap.parse_args()

    with open(a.template) as fh:
        text = fh.read()
    cut = text.find('Pattern "_pattern_"')
    if cut < 0:
        sys.exit("template has no 'Pattern \"_pattern_\"' block")
    header = text[:cut]

    pis = parse_group(header, "_pi")
    pos = parse_group(header, "_po")
    if not pis or not pos:
        sys.exit("could not find the _pi / _po signal groups in the template")

    # constrained ports, from the annotation table TetraMAX writes in the header
    const = {}
    m = re.search(r"port_name\s+constraint_value \*\}(.*?)\n\s*Ann \{\*\s*\*\}", header, re.S)
    if m:
        for p, v in re.findall(r"Ann \{\*\s+(\S+)\s+([01])\s+\*\}", m.group(1)):
            const[p] = v
    # clocks stay at their off value during "forcePI"; the procedures pulse them
    clocks = {}
    for name, off in re.findall(r"Ann \{\*\s+(\S+)\s+([01])\s+\d+ns\s+\d+\s+\d+\s+\d+", header):
        clocks[name] = off

    chains = re.findall(r'ScanChain\s+"([^"]+)"\s*\{\s*ScanLength\s+(\d+);\s*ScanIn\s+"([^"]+)";\s*ScanOut\s+"([^"]+)";',
                        header)
    scan = bool(chains)
    capture = "capture_CK" if '"capture_CK"' in header else "capture"
    if not scan and not re.search(r'"%s"\s*\{' % capture, header):
        capture = None                                  # non-scan file without procedures

    rng = random.Random(a.seed)

    def pi_vector() -> str:
        bits = []
        for p in pis:
            if p in clocks:
                bits.append(clocks[p])
            elif p in const:
                bits.append(const[p])
            else:
                bits.append(rng.choice("01"))
        return "".join(bits)

    out = [header.rstrip() + "\n",
           'Pattern "_pattern_" {',
           '   W "_default_WFT_";',
           '   "precondition all Signals": C { "_pi"=\\r%d 0 ; "_po"=\\r%d X ; }' % (len(pis), len(pos))]
    if "MacroDefs" in header and '"test_setup"' in header:
        out.append('   Macro "test_setup";')
    po_x = "\\r%d L " % len(pos)          # placeholder measures; the Tcl script overrides them
    for k in range(a.patterns):
        if scan:
            loads = " ".join('"%s"=%s;' % (si, "".join(rng.choice("01") for _ in range(int(n))))
                             for _, n, si, _ in chains)
            unloads = " ".join('"%s"=\\r%s L ;' % (so, n) for _, n, _, so in chains) if k else ""
            out.append('   "pattern %d": Call "load_unload" { %s %s }' % (k, unloads, loads))
            out.append('   Call "%s" { "_pi"=%s; "_po"=%s; }' % (capture, pi_vector(), po_x))
        elif capture:
            out.append('   "pattern %d": Call "%s" { "_pi"=%s; "_po"=%s; }' % (k, capture, pi_vector(), po_x))
        else:                                           # plain cycle: force PIs, measure POs, pulse clocks
            vec = pi_vector()
            out.append('   "pattern %d": V { "_pi"=%s; "_po"=%s; }' % (k, vec, po_x))
            pulse = " ".join('"%s"=P;' % c for c in clocks)
            out.append('   V { %s }' % pulse)
    if scan:
        out.append('   "end %d unload": Call "load_unload" { %s }'
                   % (a.patterns - 1, " ".join('"%s"=\\r%s L ;' % (so, n) for _, n, _, so in chains)))
    out.append("}")
    with open(a.out, "w") as fh:
        fh.write("\n".join(out) + "\n")
    kind = f"scan ({len(chains)} chain(s), {sum(int(c[1]) for c in chains)} cells)" if scan else "non-scan"
    print(f"{a.out}: {a.patterns} random patterns, {kind}, {len(pis)} PIs "
          f"(constrained {const or 'none'}, clocks {list(clocks) or 'none'}), seed {a.seed}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
