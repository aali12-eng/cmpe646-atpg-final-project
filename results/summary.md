# CMPE 646 final project: results summary

Fault coverage = (DT + 0.5·PT) / all faults; test coverage (TetraMAX) excludes undetectable faults.

| Part | Sec | Experiment | Step | Faults considered | DT | PT | UD | AU | ND | FC % | TC % | Patterns | ATPG/sim CPU s | Wall s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | a | No scan: full-sequential ATPG | deterministic ATPG | 48210 | 19363 | 448 | 1054 | 459 | 26886 | 40.63 | 41.54 | 97 | 3613.74 | 3618.00 |
| 2 | a | 1 scan chain: ATPG | deterministic ATPG | 49004 | 47813 | 0 | 1189 | 0 | 2 | 97.57 | 100.00 | 137 | 0.16 | 0.17 |
| 3 | a | 10 scan chains: ATPG | deterministic ATPG | 49076 | 47885 | 0 | 1189 | 0 | 2 | 97.57 | 100.00 | 133 | 0.16 | 0.17 |
| 4 | A | Partial scan, 1st 30% of FFs: ATPG | deterministic ATPG | 48888 | 26677 | 1562 | 1167 | 90 | 19392 | 56.17 | 57.54 | 292 | 1818.34 | 1820.57 |
| 4 | B | Partial scan, 2nd 30% of FFs: ATPG | deterministic ATPG | 48298 | 26168 | 1601 | 1180 | 184 | 19165 | 55.84 | 57.24 | 309 | 1805.13 | 1807.23 |
| 1 | b | 30% random patterns | random fault simulation | 48210 | 7926 | 577 | 661 | 0 | 39046 | 17.04 | 17.28 | 29 |  | 0.31 |
| 1 | c | 30% random patterns + top-up ATPG | ATPG on faults missed by random | 39623 | 19755 | 583 | 1140 | 559 | 26173 | 41.58 | 42.59 | 88 | 3610.39 | 3614.50 |
| 1 | b | 50% random patterns | random fault simulation | 48210 | 11678 | 360 | 661 | 0 | 35511 | 24.60 | 24.94 | 49 |  | 0.53 |
| 1 | c | 50% random patterns + top-up ATPG | ATPG on faults missed by random | 35871 | 20471 | 570 | 1140 | 445 | 25584 | 43.05 | 44.10 | 86 | 3614.62 | 3618.76 |
| 1 | b | 80% random patterns | random fault simulation | 48210 | 10261 | 405 | 661 | 0 | 36883 | 21.70 | 22.01 | 78 |  | 0.77 |
| 1 | c | 80% random patterns + top-up ATPG | ATPG on faults missed by random | 37288 | 20468 | 514 | 1140 | 533 | 25555 | 42.99 | 44.03 | 94 | 3617.09 | 3621.36 |
| 2 | b | 30% random patterns | random fault simulation | 49004 | 36854 | 0 | 130 | 0 | 12020 | 75.21 | 75.41 | 41 | 0.00 | 0.01 |
| 2 | c | 30% random patterns + top-up ATPG | ATPG on faults missed by random | 12020 | 47813 | 0 | 1189 | 0 | 2 | 97.57 | 100.00 | 131 | 0.13 | 0.14 |
| 2 | b | 50% random patterns | random fault simulation | 49004 | 37930 | 0 | 130 | 0 | 10944 | 77.40 | 77.61 | 69 | 0.01 | 0.01 |
| 2 | c | 50% random patterns + top-up ATPG | ATPG on faults missed by random | 10944 | 47813 | 0 | 1189 | 0 | 2 | 97.57 | 100.00 | 110 | 0.11 | 0.12 |
| 2 | b | 80% random patterns | random fault simulation | 49004 | 38350 | 0 | 130 | 0 | 10524 | 78.26 | 78.47 | 110 | 0.01 | 0.01 |
| 2 | c | 80% random patterns + top-up ATPG | ATPG on faults missed by random | 10524 | 47813 | 0 | 1189 | 0 | 2 | 97.57 | 100.00 | 110 | 0.11 | 0.12 |
| 3 | b | 30% random patterns | random fault simulation | 49076 | 35510 | 0 | 130 | 0 | 13436 | 72.36 | 72.55 | 40 | 0.00 | 0.01 |
| 3 | c | 30% random patterns + top-up ATPG | ATPG on faults missed by random | 13436 | 47885 | 0 | 1189 | 0 | 2 | 97.57 | 100.00 | 124 | 0.13 | 0.13 |
| 3 | b | 50% random patterns | random fault simulation | 49076 | 37960 | 0 | 130 | 0 | 10986 | 77.35 | 77.55 | 67 | 0.01 | 0.01 |
| 3 | c | 50% random patterns + top-up ATPG | ATPG on faults missed by random | 10986 | 47885 | 0 | 1189 | 0 | 2 | 97.57 | 100.00 | 117 | 0.12 | 0.13 |
| 3 | b | 80% random patterns | random fault simulation | 49076 | 37814 | 0 | 130 | 0 | 11132 | 77.05 | 77.26 | 106 | 0.01 | 0.01 |
| 3 | c | 80% random patterns + top-up ATPG | ATPG on faults missed by random | 11132 | 47885 | 0 | 1189 | 0 | 2 | 97.57 | 100.00 | 110 | 0.12 | 0.12 |

## Fault classes (uncollapsed)

| Experiment | AN | AP | DI | DS | NC | NO | NP | UR | UT | UU |
|---|---|---|---|---|---|---|---|---|---|---|
| p1a | 459 | 7 | 0 | 19363 | 14801 | 12085 | 441 | 922 | 126 | 6 |
| p2a | 0 | 0 | 11 | 47802 | 0 | 2 | 0 | 1059 | 126 | 4 |
| p3a | 0 | 0 | 83 | 47802 | 0 | 2 | 0 | 1059 | 126 | 4 |
| p4A | 90 | 6 | 11 | 26666 | 9204 | 10188 | 1556 | 1037 | 126 | 4 |
| p4B | 184 | 0 | 11 | 26157 | 10074 | 9091 | 1601 | 1048 | 126 | 6 |
| p1_rand30 (random) | 0 | 0 | 0 | 7926 | 22317 | 16729 | 577 | 529 | 126 | 6 |
| p1_rand30 (+ top-up ATPG) | 559 | 6 | 0 | 19755 | 14300 | 11873 | 577 | 1008 | 126 | 6 |
| p1_rand50 (random) | 0 | 0 | 0 | 11678 | 19537 | 15974 | 360 | 529 | 126 | 6 |
| p1_rand50 (+ top-up ATPG) | 445 | 10 | 0 | 20471 | 14111 | 11473 | 560 | 1008 | 126 | 6 |
| p1_rand80 (random) | 0 | 0 | 0 | 10261 | 20236 | 16647 | 405 | 529 | 126 | 6 |
| p1_rand80 (+ top-up ATPG) | 533 | 10 | 0 | 20468 | 13960 | 11595 | 504 | 1008 | 126 | 6 |
| p2_rand30 (random) | 0 | 0 | 11 | 36843 | 5043 | 6977 | 0 | 0 | 126 | 4 |
| p2_rand30 (+ top-up ATPG) | 0 | 0 | 11 | 47802 | 0 | 2 | 0 | 1059 | 126 | 4 |
| p2_rand50 (random) | 0 | 0 | 11 | 37919 | 3885 | 7059 | 0 | 0 | 126 | 4 |
| p2_rand50 (+ top-up ATPG) | 0 | 0 | 11 | 47802 | 0 | 2 | 0 | 1059 | 126 | 4 |
| p2_rand80 (random) | 0 | 0 | 11 | 38339 | 4172 | 6352 | 0 | 0 | 126 | 4 |
| p2_rand80 (+ top-up ATPG) | 0 | 0 | 11 | 47802 | 0 | 2 | 0 | 1059 | 126 | 4 |
| p3_rand30 (random) | 0 | 0 | 83 | 35427 | 5470 | 7966 | 0 | 0 | 126 | 4 |
| p3_rand30 (+ top-up ATPG) | 0 | 0 | 83 | 47802 | 0 | 2 | 0 | 1059 | 126 | 4 |
| p3_rand50 (random) | 0 | 0 | 83 | 37877 | 4575 | 6411 | 0 | 0 | 126 | 4 |
| p3_rand50 (+ top-up ATPG) | 0 | 0 | 83 | 47802 | 0 | 2 | 0 | 1059 | 126 | 4 |
| p3_rand80 (random) | 0 | 0 | 83 | 37731 | 4434 | 6698 | 0 | 0 | 126 | 4 |
| p3_rand80 (+ top-up ATPG) | 0 | 0 | 83 | 47802 | 0 | 2 | 0 | 1059 | 126 | 4 |

Codes: DS = detected by simulation; DI = detected by implication; AP = ATPG-untestable, possibly detected; NP = not analyzed, possibly detected; UU = undetectable unused; UT = undetectable tied; UR = undetectable redundant; AN = ATPG untestable, not detected; NC = not controlled; NO = not observed
