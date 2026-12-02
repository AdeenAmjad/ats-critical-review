"""Evidence-quality audit of the detailed-extraction subset.

Reads data/evidence_audit.csv and prints the summary statistics reported in
the evidence-quality audit section (table and figure) of the manuscript.

Usage:  python scripts/audit_analysis.py data/evidence_audit.csv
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
    by_level = defaultdict(list)
    for r in rows:
        s = sum(1 for _, fn in checks if fn(r))
        by_level[r["resource_level"] in low].append(s)
    for k, v in by_level.items():
        lbl = "Low-resource" if k else "Medium/High"
        print(f"Mean completeness score ({lbl}): {sum(v)/len(v):.2f} / 6")
    allscores = [s for v in by_level.values() for s in v]
    print(f"Mean completeness score (All): {sum(allscores)/len(allscores):.2f} / 6")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/evidence_audit.csv")
