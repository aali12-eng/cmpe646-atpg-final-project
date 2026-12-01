# CMPE 646 (VLSI Testing) final project: random vs. deterministic test generation

Compares random-pattern fault simulation with deterministic ATPG (Synopsys TetraMAX,
R-2020.09-SP3) for a 527-flip-flop sequential circuit with no scan, one scan chain,
10 scan chains, and partial scan (30% of the flip-flops).

## Layout

| Folder | Contents |
|---|---|
| `given/` | Assignment (`Final_Project.pdf`), original circuit `circuit.v`, cell library `mylib.v` |
| `lib/` | Cell library used by the scripts |
| `netlists/` | Original and scan-inserted netlists (`scan1`, `scan10`, partial scan `pscanA`/`pscanB`) and their chain orders |
| `scripts/` | Scan insertion, random STIL generation, TetraMAX Tcl scripts, run and collection scripts |
| `patterns/` | ATPG and random test patterns (STIL) |
| `results/` | TetraMAX logs and fault lists per part, plus `summary.md` / `summary.csv` / `fault_classes.csv` |

## Experiments

| Part | Circuit | a: deterministic ATPG | b: random patterns | c: random + top-up ATPG |
|---|---|---|---|---|
| 1 | No scan | `part1a_full_seq_atpg.tcl` | 30 / 50 / 80% of 1a pattern count | `p1_rand*.tcl` |
| 2 | 1 scan chain | `p2a_atpg.tcl` | 30 / 50 / 80% of 2a pattern count | `p2_rand*.tcl` |
| 3 | 10 scan chains | `p3a_atpg.tcl` | 30 / 50 / 80% of 3a pattern count | `p3_rand*.tcl` |
| 4 | Partial scan (two disjoint 30% sets) | `p4A_atpg.tcl`, `p4B_atpg.tcl` | | |

## Reproducing

On a machine with TetraMAX (paths in the scripts are relative to `scripts/`):

```sh
cd scripts
python3 insert_scan.py ...                 # scan-inserted netlists (already in netlists/)
./run_atpg_parts.sh                        # parts 2a, 3a, 4A, 4B
tmax -shell part1a_full_seq_atpg.tcl       # part 1a (full-sequential, up to 1 h)
./run_random_parts.sh "2 30 41 p2a" ...    # random sections: "part pct n_patterns template"
python3 collect_results.py                 # rebuild results/summary.*
```

See [`results/summary.md`](results/summary.md) for the collected numbers.
