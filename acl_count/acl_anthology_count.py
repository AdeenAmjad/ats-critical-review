"""
ACL Anthology record count for the review's database query.

Paper: "Beyond English, Beyond ROUGE" (Section 3, Fig. 1).
Query (same as for IEEE Xplore and ACM DL):
  ("text summarization" OR "automatic summarization"
   OR "extractive summarization" OR "abstractive summarization")
Filter: publication years 2000-2025, papers only (whole proceedings volumes excluded).

Data source: the official full ACL Anthology BibTeX export with abstracts,
https://aclanthology.org/anthology+abstracts.bib.gz

How to run in Google Colab: paste this file into one cell and run it.
It writes acl_results.zip, which you then download (Files panel on the left).
"""
import gzip, io, json, re, os, csv, zipfile, datetime, urllib.request, platform
from collections import Counter

URL = "https://aclanthology.org/anthology+abstracts.bib.gz"
PHRASES = ["text summarization", "automatic summarization",
           "extractive summarization", "abstractive summarization"]
UK_PHRASES = [p.replace("summarization", "summarisation") for p in PHRASES]
YEAR_MIN, YEAR_MAX = 2000, 2025
OUT = "acl_results"
os.makedirs(OUT, exist_ok=True)


def download(url):
    print("Downloading", url)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (review count script)"})
    with urllib.request.urlopen(req, timeout=600) as r:
        raw = r.read()
    print(f"  {len(raw)/1e6:.1f} MB compressed")
    return gzip.decompress(raw).decode("utf-8", errors="replace")


def parse_bib(text):
    """Minimal BibTeX parser: yields (entry_type, key, {field: value})."""
    i, n = 0, len(text)
    while True:
        i = text.find("@", i)
        if i < 0:
            return
        m = re.compile(r"@(\w+)\s*\{\s*([^,\s]+)\s*,").match(text, i)
        if not m:
            i += 1
            continue
        etype, key, j = m.group(1).lower(), m.group(2), m.end()
        fields = {}
        while j < n:
            while j < n and text[j] in " \t\r\n,":
                j += 1
            if j < n and text[j] == "}":
                j += 1
                break
            fm = re.compile(r"(\w+)\s*=\s*").match(text, j)
            if not fm:
                break
            name, j = fm.group(1).lower(), fm.end()
            if text[j] == '"':
                depth, k = 0, j + 1
                while k < n and not (text[k] == '"' and depth == 0):
                    depth += {"{": 1, "}": -1}.get(text[k], 0)
                    k += 1
                val, j = text[j + 1:k], k + 1
            elif text[j] == "{":
                depth, k = 1, j + 1
                while k < n and depth:
                    depth += {"{": 1, "}": -1}.get(text[k], 0)
                    k += 1
                val, j = text[j + 1:k - 1], k
            else:
                k = j
                while k < n and text[k] not in ",}\n":
                    k += 1
                val, j = text[j:k], k
            fields[name] = val
        yield etype, key, fields
        i = j


def norm(s):
    s = re.sub(r"[{}\\]", "", s or "")
    return re.sub(r"\s+", " ", s).lower()


def hits(s, phrases):
    return any(p in s for p in phrases)


bib = download(URL)
total = in_window = with_abs = 0
match_ta = match_title = match_uk = 0
by_year = Counter()
rows = []
for etype, key, f in parse_bib(bib):
    if etype == "proceedings":          # volume records, not papers
        continue
    total += 1
    try:
        year = int(re.sub(r"\D", "", f.get("year", ""))[:4])
    except ValueError:
        continue
    if not (YEAR_MIN <= year <= YEAR_MAX):
        continue
    in_window += 1
    title, abstract = norm(f.get("title")), norm(f.get("abstract"))
    if abstract:
        with_abs += 1
    ta = title + " " + abstract
    if hits(ta, UK_PHRASES) and not hits(ta, PHRASES):
        match_uk += 1
    if hits(ta, PHRASES):
        match_ta += 1
        by_year[year] += 1
        in_title = hits(title, PHRASES)
        match_title += in_title
        rows.append({"bibkey": key, "year": year,
                     "title": re.sub(r"[{}\\]", "", f.get("title", "")).strip(),
                     "matched_in": "title" if in_title else "abstract",
                     "venue": re.sub(r"[{}\\]", "", f.get("booktitle") or f.get("journal") or "").strip(),
                     "url": f.get("url", "")})

summary = {
    "date_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M"),
    "source": URL,
    "query_phrases": PHRASES,
    "fields_searched": "title + abstract (exact phrase, case-insensitive)",
    "years": f"{YEAR_MIN}-{YEAR_MAX}",
    "paper_records_in_anthology": total,
    "paper_records_in_years": in_window,
    "records_in_years_with_abstract": with_abs,
    "MATCHES_title_or_abstract": match_ta,
    "matches_in_title": match_title,
    "extra_matches_british_spelling_only (not counted)": match_uk,
    "python": platform.python_version(),
}
with open(f"{OUT}/acl_count_summary.json", "w") as fh:
    json.dump(summary, fh, indent=2)
with open(f"{OUT}/acl_matches.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["bibkey", "year", "title", "matched_in", "venue", "url"])
    w.writeheader()
    w.writerows(sorted(rows, key=lambda r: (r["year"], r["bibkey"])))
with open(f"{OUT}/acl_matches_by_year.csv", "w") as fh:
    fh.write("year,records\n")
    for y in range(YEAR_MIN, YEAR_MAX + 1):
        fh.write(f"{y},{by_year.get(y, 0)}\n")

with zipfile.ZipFile("acl_results.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for name in os.listdir(OUT):
        z.write(f"{OUT}/{name}", name)

print(json.dumps(summary, indent=2))
print("\nDone. Download acl_results.zip and upload it to Claude.")
