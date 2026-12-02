#!/usr/bin/env python3
"""PRISMA 2020 counting pipeline for the ATS review.

Step 1 (merge): read the raw exports from the three libraries, keep records
from Jan 2000 to Feb 2025, remove duplicates and write a screening sheet.

    python prisma_pipeline.py merge --acl acl.bib --ieee ieee.csv --acm acm.bib

    Exports to make (same query in each library):
      ACL Anthology  -> BibTeX of the search results        (acl.bib)
      IEEE Xplore    -> "Export > CSV" of all results        (ieee.csv)
      ACM DL         -> "Export citations > BibTeX"          (acm.bib)

Step 2 (screen): two reviewers fill the columns ta_decision (include/exclude),
ta_reason (E1/E2/E3), ft_decision and ft_reason in screening_sheet.csv.

Step 3 (count): compute every PRISMA number and write prisma_numbers.tex.

    python prisma_pipeline.py count --sheet screening_sheet.csv --identified identified.json
"""
import argparse, csv, json, re, sys, unicodedata
from collections import Counter

YEAR_MIN, YEAR_MAX = 2000, 2025


def norm_title(t):
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode()
    t = re.sub(r"[{}\\]", "", t.lower())
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def parse_bib(path, source):
    text = open(path, encoding="utf-8", errors="ignore").read()
    recs = []
    for entry in re.split(r"\n@", "\n" + text)[1:]:
        def field(name):
            m = re.search(name + r"\s*=\s*[{\"](.+?)[}\"]\s*,?\s*\n", entry, re.I | re.S)
            return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""
        recs.append({"source": source, "title": field("title"), "authors": field("author"),
                     "year": field("year"), "venue": field("booktitle") or field("journal"),
                     "doi": field("doi").lower(), "abstract": field("abstract")})
    return recs


def parse_ieee_csv(path):
    recs = []
    with open(path, encoding="utf-8-sig", errors="ignore") as f:
        for r in csv.DictReader(f):
            recs.append({"source": "IEEE", "title": r.get("Document Title", ""),
                         "authors": r.get("Authors", ""), "year": r.get("Publication Year", ""),
                         "venue": r.get("Publication Title", ""), "doi": (r.get("DOI") or "").lower(),
                         "abstract": r.get("Abstract", "")})
    return recs


def in_window(r):
    try:
        y = int(str(r["year"])[:4])
    except ValueError:
        return False
    return YEAR_MIN <= y <= YEAR_MAX


def merge(args):
    raw = {"ACL": parse_bib(args.acl, "ACL") if args.acl else [],
           "IEEE": parse_ieee_csv(args.ieee) if args.ieee else [],
           "ACM": parse_bib(args.acm, "ACM") if args.acm else []}
    identified = {k: sum(in_window(r) for r in v) for k, v in raw.items()}
    seen, kept, dups = {}, [], 0
    for src in ("ACL", "IEEE", "ACM"):
        for r in raw[src]:
            if not in_window(r):
                continue
            keys = [k for k in (r["doi"], norm_title(r["title"]) + "|" + str(r["year"])[:4]) if k and k != "|"]
            if any(k in seen for k in keys):
                dups += 1
                continue
            for k in keys:
                seen[k] = True
            kept.append(r)
    with open("screening_sheet.csv", "w", newline="", encoding="utf-8") as f:
        cols = ["id", "source", "title", "authors", "year", "venue", "doi", "abstract",
                "ta_decision", "ta_reason", "ft_decision", "ft_reason"]
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for i, r in enumerate(kept, 1):
            w.writerow({"id": i, **r, "ta_decision": "", "ta_reason": "", "ft_decision": "", "ft_reason": ""})
    json.dump({"identified": identified, "duplicates": dups}, open("identified.json", "w"), indent=2)
    print("Identified:", identified, "| duplicates removed:", dups, "| to screen:", len(kept))


def count(args):
    meta = json.load(open(args.identified))
    rows = list(csv.DictReader(open(args.sheet, encoding="utf-8")))
    blank = [r["id"] for r in rows if not r["ta_decision"].strip()]
    if blank:
        sys.exit(f"{len(blank)} records still lack a title/abstract decision (first ids: {blank[:5]})")
    ta_ex = [r for r in rows if r["ta_decision"].strip().lower().startswith("ex")]
    ft = [r for r in rows if r["ta_decision"].strip().lower().startswith("in")]
    ft_ex = [r for r in ft if r["ft_decision"].strip().lower().startswith("ex")]
    inc = [r for r in ft if r["ft_decision"].strip().lower().startswith("in")]
    reasons = Counter(r["ft_reason"].strip() or "unspecified" for r in ft_ex)
    n = {"ACL": meta["identified"]["ACL"], "IEEE": meta["identified"]["IEEE"],
         "ACM": meta["identified"]["ACM"], "Dup": meta["duplicates"], "Screened": len(rows),
         "ExclTA": len(ta_ex), "Full": len(ft), "ExclFT": len(ft_ex), "Included": len(inc)}
    assert n["Screened"] == n["ExclTA"] + n["Full"] and n["Full"] == n["ExclFT"] + n["Included"]
    with open("prisma_numbers_generated.tex", "w") as f:
        for k in ("ACL", "IEEE", "ACM", "Dup", "Screened", "ExclTA", "Full", "ExclFT"):
            f.write(f"\\renewcommand{{\\Prisma{k}}}{{{n[k]:,}}}\n".replace(",", "{,}"))
        f.write(f"\\renewcommand{{\\PrismaIncluded}}{{{n['Included']}}}\n")
    print(json.dumps(n, indent=2), "\nFull-text exclusion reasons:", dict(reasons))
    print("Wrote prisma_numbers_generated.tex: \\input it after prisma_numbers.tex in main.tex")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("merge"); m.add_argument("--acl"); m.add_argument("--ieee"); m.add_argument("--acm")
    c = sub.add_parser("count"); c.add_argument("--sheet", required=True); c.add_argument("--identified", required=True)
    a = p.parse_args()
    merge(a) if a.cmd == "merge" else count(a)
