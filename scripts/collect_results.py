#!/usr/bin/env python3
"""Collect every number of the CMPE 646 final project from the TetraMAX logs and fault files.

Reads results/part*/<run>.log and <run>_faults_all.txt and writes
    results/summary.csv          one row per experiment (a, b and c sections of every part)
    results/summary.md           the same as Markdown tables
    results/fault_classes.csv    detailed fault (sub)class counts per experiment
Run from the project folder:  python scripts/collect_results.py
"""
import csv
import os
import re
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")

CLASSES = ["DT", "PT", "UD", "AU", "ND"]
SUB = {"DS": "detected by simulation", "DI": "detected by implication", "DR": "detected robustly",
       "AP": "ATPG-untestable, possibly detected", "NP": "not analyzed, possibly detected",
       "UU": "undetectable unused", "UT": "undetectable tied", "UB": "undetectable blocked",
       "UR": "undetectable redundant", "AN": "ATPG untestable, not detected",
       "NC": "not controlled", "NO": "not observed"}

RUNS = [  # (part, section, tag, log, kind, label)
    ("1", "a", "p1a", "part1/p1a.log", "atpg", "No scan: full-sequential ATPG"),
    ("2", "a", "p2a", "part2/p2a.log", "atpg", "1 scan chain: ATPG"),
    ("3", "a", "p3a", "part3/p3a.log", "atpg", "10 scan chains: ATPG"),
    ("4", "A", "p4A", "part4/p4A.log", "atpg", "Partial scan, 1st 30% of FFs: ATPG"),
    ("4", "B", "p4B", "part4/p4B.log", "atpg", "Partial scan, 2nd 30% of FFs: ATPG"),
]
for part in "123":
    for pct in (30, 50, 80):
        RUNS.append((part, "b/c", f"p{part}_rand{pct}", f"part{part}/p{part}_rand{pct}.log", "random",
                     f"{pct}% random patterns + top-up ATPG"))


def fault_block(text: str, which: int = -1) -> dict:
    """Values of one 'Uncollapsed Stuck Fault Summary Report' in text (default: the last)."""
    blocks = text.split("Uncollapsed Stuck Fault Summary Report")
    if len(blocks) < 2:
        return {}
    b = blocks[1:][which][:1500]
    out = {}
    for code in CLASSES:
        m = re.search(r"\s%s\s+(\d+)" % code, b)
        if m:
            out[code] = int(m.group(1))
    m = re.search(r"total faults\s+(\d+)", b)
    if m:
        out["total"] = int(m.group(1))
    m = re.search(r"test coverage\s+([\d.]+)%", b)
    if m:
        out["tc"] = float(m.group(1))
    return out


def patterns(text: str) -> dict:
    out = {}
    blocks = text.split("Pattern Summary Report")
    if len(blocks) < 2:
        return out
    b = blocks[-1][:1500]
    for key, rx in (("internal", r"#internal patterns\s+(\d+)"), ("external", r"#external patterns \([^)]*\)\s+(\d+)"),
                    ("basic_scan", r"#basic_scan patterns\s+(\d+)"), ("fast_seq", r"#fast_sequential patterns\s+(\d+)"),
                    ("full_seq", r"#full_sequential patterns\s+(\d+)")):
        m = re.search(rx, b)
        if m:
            out[key] = int(m.group(1))
    return out


def last_float(text: str, rx: str):
    m = re.findall(rx, text)
    return float(m[-1]) if m else None


def fault_classes(path: str) -> Counter:
    """Uncollapsed class counts; '--' lines are equivalent to the fault above them."""
    c, prev = Counter(), None
    if not os.path.exists(path):
        return c
    with open(path, errors="replace") as fh:
        for line in fh:
            parts = line.split()
            if len(parts) < 3:
                continue
            cls = parts[1]
            if cls == "--":
                cls = prev
            prev = cls
            if cls:
                c[cls] += 1
    return c


def fc(d: dict):
    """Fault coverage = (DT + 0.5*PT) / all faults (TetraMAX definition, PT credit 50%)."""
    if not d.get("total"):
        return None
    return round(100.0 * (d.get("DT", 0) + 0.5 * d.get("PT", 0)) / d["total"], 2)


def main() -> int:
    rows, classes = [], []
    for part, sec, tag, log, kind, label in RUNS:
        path = os.path.join(RES, log)
        if not os.path.exists(path):
            continue
        text = open(path, errors="replace").read()
        if kind == "atpg":
            d = fault_block(text)
            p = patterns(text)
            rows.append({"part": part, "section": sec, "experiment": label, "step": "deterministic ATPG",
                         "faults_considered": d.get("total"), **{k: d.get(k) for k in CLASSES},
                         "total_faults": d.get("total"), "test_coverage": d.get("tc"), "fault_coverage": fc(d),
                         "patterns": p.get("internal"), "basic_scan": p.get("basic_scan"),
                         "fast_seq": p.get("fast_seq"), "full_seq": p.get("full_seq"),
                         "cpu_s": last_float(text, r"ATPG CPU time\s+([\d.]+)"),
                         "wall_s": last_float(text, r"\nWALL_CLOCK_ATPG_SECONDS ([\d.]+)")})
            cc = fault_classes(os.path.join(RES, f"part{part}", f"{tag}_faults_all.txt"))
            classes.append({"experiment": tag, **cc})
            continue
        # random-pattern run: section b (fault sim) and section c (top-up ATPG)
        b_txt = text.split("=== SECTION_B_SUMMARY")[-1].split("=== SECTION_C_FAULTS_CONSIDERED")[0] \
            if "=== SECTION_B_SUMMARY" in text else ""
        pre = text.split("=== SECTION_B_SUMMARY")[0]
        c0 = text.split("=== SECTION_C_FAULTS_CONSIDERED")[-1].split("=== SECTION_C_SUMMARY")[0] \
            if "=== SECTION_C_FAULTS_CONSIDERED" in text else ""
        c_txt = text.split("=== SECTION_C_SUMMARY")[-1] if "=== SECTION_C_SUMMARY" in text else ""
        db, pb = fault_block(b_txt), patterns(b_txt)
        m = re.findall(r"Fault simulation completed: #patterns=\d+, CPU time=([\d.]+)", pre)
        rows.append({"part": part, "section": "b", "experiment": label.split(" +")[0], "step": "random fault simulation",
                     "faults_considered": db.get("total"), **{k: db.get(k) for k in CLASSES},
                     "total_faults": db.get("total"), "test_coverage": db.get("tc"), "fault_coverage": fc(db),
                     "patterns": pb.get("external"), "cpu_s": float(m[-1]) if m else None,
                     "wall_s": last_float(text, r"\nWALL_CLOCK_FAULTSIM_SECONDS ([\d.]+)")})
        classes.append({"experiment": f"{tag} (random)", **fault_classes(os.path.join(RES, f"part{part}", f"{tag}_faults_all.txt"))})
        if c_txt:
            d0, dc, pc = fault_block(c0, 0), fault_block(c_txt), patterns(c_txt)   # d0 = before top-up ATPG
            considered = sum(d0.get(k, 0) for k in ("ND", "AU", "PT"))
            rows.append({"part": part, "section": "c", "experiment": label, "step": "ATPG on faults missed by random",
                         "faults_considered": considered, **{k: dc.get(k) for k in CLASSES},
                         "total_faults": dc.get("total"), "test_coverage": dc.get("tc"), "fault_coverage": fc(dc),
                         "patterns": pc.get("internal"), "basic_scan": pc.get("basic_scan"),
                         "fast_seq": pc.get("fast_seq"), "full_seq": pc.get("full_seq"),
                         "cpu_s": last_float(c_txt, r"ATPG CPU time\s+([\d.]+)"),
                         "wall_s": last_float(text, r"\nWALL_CLOCK_TOPUP_ATPG_SECONDS ([\d.]+)")})
            classes.append({"experiment": f"{tag} (+ top-up ATPG)",
                            **fault_classes(os.path.join(RES, f"part{part}", f"{tag}_after_topup_faults_all.txt"))})

    if not rows:
        print("no logs found under", RES)
        return 1
    cols = ["part", "section", "experiment", "step", "faults_considered", "total_faults", "DT", "PT", "UD", "AU",
            "ND", "fault_coverage", "test_coverage", "patterns", "basic_scan", "fast_seq", "full_seq", "cpu_s", "wall_s"]
    with open(os.path.join(RES, "summary.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    sub = sorted({k for c in classes for k in c if k != "experiment"})
    with open(os.path.join(RES, "fault_classes.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, ["experiment"] + sub)
        w.writeheader()
        w.writerows(classes)

    def cell(v):
        return "" if v is None else (f"{v:.2f}" if isinstance(v, float) else str(v))
    md = ["# CMPE 646 final project: results summary", "",
          "Fault coverage = (DT + 0.5·PT) / all faults; test coverage (TetraMAX) excludes undetectable faults.", "",
          "| Part | Sec | Experiment | Step | Faults considered | DT | PT | UD | AU | ND | FC % | TC % | Patterns | ATPG/sim CPU s | Wall s |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append("| " + " | ".join(cell(r.get(k)) for k in ("part", "section", "experiment", "step", "faults_considered",
                                                             "DT", "PT", "UD", "AU", "ND", "fault_coverage",
                                                             "test_coverage", "patterns", "cpu_s", "wall_s")) + " |")
    md += ["", "## Fault classes (uncollapsed)", "",
           "| Experiment | " + " | ".join(sub) + " |", "|---" * (len(sub) + 1) + "|"]
    for c in classes:
        md.append(f"| {c['experiment']} | " + " | ".join(str(c.get(k, 0)) for k in sub) + " |")
    md += ["", "Codes: " + "; ".join(f"{k} = {v}" for k, v in SUB.items() if k in sub)]
    with open(os.path.join(RES, "summary.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")
    print(f"{len(rows)} result rows -> results/summary.csv, summary.md, fault_classes.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
