# Split runs: one sequential-ATPG run divided over several lab PCs

Full-sequential ATPG (part 1) runs on one CPU only (`tmax2` multithreading ignores
`-full_seq_atpg`). To finish without a time limit, the fault list is split into slices that
do not overlap, each slice runs on its own PC, and the results are merged by fault simulation.

1. `split_faults.py FAULTS.txt K PREFIX`: takes the not-detected faults (NC/NO, each with its
   `--` equivalent faults) of a `write_faults -all` file and splits them round robin into
   `PREFIX_1.txt` .. `PREFIX_K.txt`.
2. Per slice, full-sequential ATPG with `read_faults` instead of `add_faults -all`
   (10 s per fault, no total limit):
   - 1-a: `run_slice.sh K` → `p1a_slice.tcl` (8 slices of the faults the 1-hour 1-a run missed)
   - 1-c: `run_topup.sh K` → `p1_rand{30,50,80}_topup.tcl`, three sessions per PC
     (9 slices of the faults each random set missed)
3. `merge_stil.py OUT tag:file ...`: joins the pattern files into one STIL file (header of
   the first file; labels prefixed with the tag so they stay unique).
   `set_patterns -external ... -append` was not used: it dropped the first file.
4. `merge_faults.py BASE.txt SLICE_1.txt ... OUT.txt`: fault classes of the base run for the
   faults it had already classified + the classes found by the slice runs.
5. `p1a_merge.tcl`, `p1_rand{30,50,80}_merge.tcl`: `read_faults -retain_code`,
   `run_simulation -sequential_update`, `run_fault_sim -sequential` on the merged patterns
   against all 48,210 faults → the reported numbers.

Results (Dec 8, 2026): 1-a 301 patterns, test coverage 48.07 %; 1-c 30/50/80 %:
708/689/749 patterns, 49.25/49.16/48.35 %.
