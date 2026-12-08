#!/usr/bin/env python3
# ^ "shebang": lets the file run as ./gen_random_stil.py using whatever python3 is on the PATH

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
# ^ the text above is the "docstring": the program's description; --help prints it

# used in reading command-line options (template, out, -n, --seed)
import argparse
# random-number generator used to make the 0/1 values
import random
# regular expressions: used for searching the STIL header text
import re
#used to call system functions
import sys


# Find a signal group in the STIL header and return its pin names, in order.
# Example header text:   "_pi" = '"GND" + "VDD" + "CK" + "g100" + ... ';
# parse_group(header, "_pi")  ->  ["GND", "VDD", "CK", "g100", ...]
def parse_group(header: str, name: str) -> list[str]:
    # search for:  "<name>" = '<anything>'   (re.S lets '.' also match newlines, since the
    # group spans many lines); group(1) = the text between the single quotes
    m = re.search(r'"%s"\s*=\s*\'(.*?)\'' % re.escape(name), header, re.S)
    # pull every "quoted" pin name out of that text; return [] if the group was not found
    return re.findall(r'"([^"]+)"', m.group(1)) if m else []


# The main program. Returns 0 on success (that becomes the exit code).
def main() -> int:
    # setting up the command-line parser; the docstring above is used as its help text
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    # 1st positional argument: the STIL file TetraMAX wrote (e.g. ../patterns/p1a.stil)
    ap.add_argument("template", help="STIL file written by TetraMAX for this netlist")
    # 2nd positional argument: the random STIL file to create (e.g. ../patterns/p1_rand30.stil)
    ap.add_argument("out", help="random STIL file to write")
    # -n / --patterns: how many random patterns to generate (required, integer)
    ap.add_argument("--patterns", "-n", type=int, required=True, help="number of random patterns")
    # --seed: start value of the random generator; same seed = same patterns every time
    ap.add_argument("--seed", type=int, default=1, help="random seed (default 1)")
    # reading the actual command line; a.template, a.out, a.patterns, a.seed now hold the values
    a = ap.parse_args()

    # open the template STIL file ...
    with open(a.template) as fh:
        # ... and read the whole file into one string
        text = fh.read()
    # finding where TetraMAX's own patterns start; everything before that is the header
    cut = text.find('Pattern "_pattern_"')
    # find() returns -1 if the text is not there: then this is not a usable template
    if cut < 0:
        # stopping with an error message
        sys.exit("template has no 'Pattern \"_pattern_\"' block")
    # keeping only the header (signals, groups, timing, scan chains, procedures); dropping the old patterns
    header = text[:cut]

    # list of all primary INPUT names, in the order a pattern's bit string uses (80 for this circuit)
    pis = parse_group(header, "_pi")
    # list of all primary OUTPUT names (150 for the original circuit, 151 with scan output SO)
    pos = parse_group(header, "_po")
    # both lists are needed to write patterns ...
    if not pis or not pos:
        # ... so stop if either is missing
        sys.exit("could not find the _pi / _po signal groups in the template")

    # constrained ports, from the annotation table TetraMAX writes in the header
    # (header comments look like:  Ann {* SE   0 *}   Ann {* SI   0 *}   from add_pi_constraints)
    # dictionary pin name -> fixed value, e.g. {"SE": "0", "SI": "0"}; stays empty in Part 1
    const = {}
    # finding the block of the header between the "port_name constraint_value" title and its end
    m = re.search(r"port_name\s+constraint_value \*\}(.*?)\n\s*Ann \{\*\s*\*\}", header, re.S)
    # only if that table exists (it does not for the non-scan circuit)
    if m:
        # every line "Ann {* <pin> <0 or 1> *}" in that block gives one constrained pin
        for p, v in re.findall(r"Ann \{\*\s+(\S+)\s+([01])\s+\*\}", m.group(1)):
            # storing the fixed value v for this pin; it never gets a random value
            const[p] = v
    # clocks stay at their off value during "forcePI"; the procedures pulse them
    # dictionary clock name -> off value, e.g. {"CK": "0"}
    clocks = {}
    # clock lines look like:  Ann {* CK   0   100ns   50   80   40 ... *}
    # (name, off value, period, leading edge, trailing edge, measure time - from add_clocks)
    for name, off in re.findall(r"Ann \{\*\s+(\S+)\s+([01])\s+\d+ns\s+\d+\s+\d+\s+\d+", header):
        # storing the clock's off value; a random value would clock the flip-flops at the wrong time
        clocks[name] = off

    # finding every scan chain in the header:
    #   ScanChain "chain1" { ScanLength 534; ScanIn "SI"; ScanOut "SO"; ...
    # -> list of tuples (name, length, scan-in pin, scan-out pin); empty list for Part 1
    chains = re.findall(r'ScanChain\s+"([^"]+)"\s*\{\s*ScanLength\s+(\d+);\s*ScanIn\s+"([^"]+)";\s*ScanOut\s+"([^"]+)";',
                        header)
    # True for Parts 2 and 3 (scan circuit), False for Part 1 (no scan)
    scan = bool(chains)
    # name of TetraMAX's capture procedure (apply inputs, measure outputs, pulse clock);
    # it is called "capture_CK" when the template has one, otherwise plain "capture"
    capture = "capture_CK" if '"capture_CK"' in header else "capture"
    # a non-scan template might have no procedures at all ...
    if not scan and not re.search(r'"%s"\s*\{' % capture, header):
        capture = None                                  # non-scan file without procedures

    # random generator started from the seed, so the same command gives the same patterns
    rng = random.Random(a.seed)

    # Build one random primary-input vector: a string with one character per input pin.
    def pi_vector() -> str:
        # characters collected here, in the _pi order
        bits = []
        # going through every input pin in order
        for p in pis:
            # a clock pin ...
            if p in clocks:
                # ... gets its off value (the capture procedure pulses it later)
                bits.append(clocks[p])
            # a constrained pin (SE, SI in scan circuits) ...
            elif p in const:
                # ... gets its constraint value
                bits.append(const[p])
            # any other input ...
            else:
                # ... gets a random 0 or 1
                bits.append(rng.choice("01"))
        # joining the characters into one string, e.g. "1101101010..."
        return "".join(bits)

    # the output file, built as a list of lines:
    out = [header.rstrip() + "\n",                     # 1) the copied header (trailing blank lines removed)
           'Pattern "_pattern_" {',                    # 2) open the pattern block
           '   W "_default_WFT_";',                    # 3) use the default waveform table (timing) from the header
           # 4) precondition: all inputs 0, outputs not measured (X); \r<N> means "repeat N times"
           '   "precondition all Signals": C { "_pi"=\\r%d 0 ; "_po"=\\r%d X ; }' % (len(pis), len(pos))]
    # if the template has TetraMAX's initialisation macro ...
    if "MacroDefs" in header and '"test_setup"' in header:
        # ... run it once before the first pattern
        out.append('   Macro "test_setup";')
    # expected outputs: "L" (=0) on every output. Only a placeholder: the Tcl script replaces it
    # with the true fault-free values (run_simulation). X would mean "don't measure".
    po_x = "\\r%d L " % len(pos)          # placeholder measures; the Tcl script overrides them
    # writing the requested number of patterns, k = 0, 1, 2, ...
    for k in range(a.patterns):
        # ---- scan circuit (Parts 2, 3): load the chain(s), then capture once
        if scan:
            # one random bit string per chain, as long as the chain (534, or 53/54 for 10 chains),
            # assigned to that chain's scan-in pin: these are the random initial flip-flop values
            loads = " ".join('"%s"=%s;' % (si, "".join(rng.choice("01") for _ in range(int(n))))
                             for _, n, si, _ in chains)
            # read out the PREVIOUS pattern's captured values on each scan-out pin
            # (pattern 0 has nothing to read out yet, so k == 0 gives "")
            unloads = " ".join('"%s"=\\r%s L ;' % (so, n) for _, n, _, so in chains) if k else ""
            # shifting the old result out and the new random state in, at the same time
            out.append('   "pattern %d": Call "load_unload" { %s %s }' % (k, unloads, loads))
            # applying random primary inputs, measuring outputs, pulsing the clock once (capture)
            out.append('   Call "%s" { "_pi"=%s; "_po"=%s; }' % (capture, pi_vector(), po_x))
        # ---- non-scan circuit with a capture procedure (Part 1): one clock cycle per pattern
        elif capture:
            # apply random primary inputs, measure outputs, pulse the clock; the flip-flops
            # keep whatever state the earlier patterns left in them
            out.append('   "pattern %d": Call "%s" { "_pi"=%s; "_po"=%s; }' % (k, capture, pi_vector(), po_x))
        # ---- fallback (template without procedures; not used in this project)
        else:                                           # plain cycle: force PIs, measure POs, pulse clocks
            # one random input vector
            vec = pi_vector()
            # a raw vector: apply inputs and measure outputs
            out.append('   "pattern %d": V { "_pi"=%s; "_po"=%s; }' % (k, vec, po_x))
            # "P" = pulse, for every clock pin
            pulse = " ".join('"%s"=P;' % c for c in clocks)
            # a second raw vector that pulses the clock(s)
            out.append('   V { %s }' % pulse)
    # scan only: one last unload, so the LAST pattern's captured result is also read out and checked
    if scan:
        out.append('   "end %d unload": Call "load_unload" { %s }'
                   % (a.patterns - 1, " ".join('"%s"=\\r%s L ;' % (so, n) for _, n, _, so in chains)))
    # closing the pattern block
    out.append("}")
    # opening the output file for writing ...
    with open(a.out, "w") as fh:
        # ... and write all lines, separated by newlines
        fh.write("\n".join(out) + "\n")
    # short description for the message: e.g. "scan (1 chain(s), 534 cells)" or "non-scan"
    kind = f"scan ({len(chains)} chain(s), {sum(int(c[1]) for c in chains)} cells)" if scan else "non-scan"
    # printing a one-line summary (it appears in the run log), e.g.
    # ../patterns/p1_rand30.stil: 29 random patterns, non-scan, 80 PIs (constrained none, clocks ['CK']), seed 130
    print(f"{a.out}: {a.patterns} random patterns, {kind}, {len(pis)} PIs "
          f"(constrained {const or 'none'}, clocks {list(clocks) or 'none'}), seed {a.seed}")
    # success
    return 0


# run main() only when this file is executed directly (not when it is imported by another script)
if __name__ == "__main__":
    # main()'s return value (0) becomes the program's exit code
    sys.exit(main())
