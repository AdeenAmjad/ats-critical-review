"""Evidence-quality audit of the detailed-extraction subset.

Reads data/evidence_audit.csv and prints the summary statistics reported in
the evidence-quality audit section (table and figure) of the manuscript.

Usage:  python audit_analysis.py evidence_audit.csv
"""
import csv
import sys
from collections import Counter, defaultdict


def pct(k, n):
    return 100.0 * k / n if n else 0.0


def main(path):
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    n = len(rows)
    b = lambda r, k: r[k].strip() == "1"

    low = {"Low", "Very Low", "Low-Medium", "Medium-Low"}
    groups = {
        "All": rows,
        "Low-resource": [r for r in rows if r["resource_level"] in low],
        "Medium/High": [r for r in rows if r["resource_level"] not in low],
        "Published 2018-2024": [r for r in rows if int(r["year"]) <= 2024],
        "Published 2025-2026": [r for r in rows if int(r["year"]) >= 2025],
    }

    checks = [
        ("Numeric ROUGE value reported", lambda r: b(r, "rouge_numeric")),
        ("ROUGE-1, -2 and -L all reported", lambda r: b(r, "R1") and b(r, "R2") and b(r, "RL")),
        ("ROUGE variant explicitly specified", lambda r: b(r, "rouge_numeric") and (b(r, "R1") or b(r, "R2") or b(r, "RL"))),
        ("Embedding-based semantic metric", lambda r: b(r, "semantic_metric")),
        ("Faithfulness metric", lambda r: b(r, "faithfulness_metric")),
        ("Human evaluation", lambda r: b(r, "human_eval")),
    ]

    print(f"Studies in subset: {n}")
    for g, rs in groups.items():
        print(f"\n== {g} (n={len(rs)}) ==")
        for name, fn in checks:
            k = sum(1 for r in rs if fn(r))
            print(f"{name:40s} {k:3d}  {pct(k, len(rs)):5.1f}%")

    scales = Counter(r["rouge_scale"] for r in rows if b(r, "rouge_numeric"))
    print("\nScales among studies with numeric ROUGE:", dict(scales))

    fam = Counter(r["family"] for r in rows)
    print("Families:", dict(fam))

    # Completeness score: number of the six checks satisfied (0-6)
    for g, rs in groups.items():
        sc = [sum(1 for _, fn in checks if fn(r)) for r in rs]
        print(f"Mean completeness score ({g}): {sum(sc)/len(sc):.2f} / 6")
    for g, rs in groups.items():
        sc = Counter(r["rouge_scale"] for r in rs if b(r, "rouge_numeric"))
        print(f"Scales ({g}): 0-1={sc.get('0-1',0)}, 0-100={sc.get('0-100',0)}, unstated={sc.get('unstated',0)}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "evidence_audit.csv")
