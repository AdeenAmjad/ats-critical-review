# Beyond English, Beyond ROUGE: evidence and data

This repository holds the supporting material for:

> M. Azhar, A. Amjad, S. U. Khan, M. Nawaz, Y. He, A. Salman.
> *Beyond English, Beyond ROUGE: A Critical Review of Trustworthy Automatic Text Summarization for Low-Resource and Multilingual Languages.*
> Submitted to the *Natural Language Processing Journal* (Elsevier), 2026.

It lets readers and reviewers check every claim in the review against its source.

## Contents

| Path | What it is |
|---|---|
| `evidence_base.csv` | All 195 works cited in the review, one row each: category, year, title, authors, venue, DOI or URL, a Google Scholar title search, and the paper sections that cite it. |
| `evidence_audit.csv` | Evidence-quality coding of the 23 primary studies whose reported results were checked against the full text of the original papers (Section 5.3.5 and Appendix A). |
| `audit_analysis.py` | Reproduces every number in the audit table and figure (Table 12, Fig. 4). |
| `prisma_pipeline.py` | Optional tool for merging, de-duplicating and counting database exports, for anyone who re-runs the search. |
| `search_log.md` | Exact queries, filters and record counts from re-running the database search on 30 November 2026. |

## Evidence base at a glance

| Category | Works |
|---|---:|
| Primary summarization studies | 57 |
| Evaluation and faithfulness | 31 |
| Datasets and benchmarks | 27 |
| Surveys and reviews | 26 |
| Model architectures and background | 17 |
| Explainability | 17 |
| Tokenization and scripts | 14 |
| Context, policy and guidelines | 6 |
| **Total** | **195** |

Of these, 54 were published in 2025–2026, including 25 research works from 2026 (listed in Appendix B of the paper).

## Reproduce the audit statistics

```bash
python audit_analysis.py evidence_audit.csv
```

It needs Python 3.8 or later and only the standard library.

## Columns of `evidence_base.csv`

- `bibkey`: citation key used in the manuscript's BibTeX file
- `category`: role of the work in the review (see the table above)
- `year`, `title`, `authors`, `venue`: bibliographic record
- `doi_or_url`: DOI link or official URL, where one exists
- `scholar_search`: Google Scholar search for the exact title, for works without a DOI
- `cited_in_sections`: sections of the manuscript that cite the work

## Columns of `evidence_audit.csv`

`R1`, `R2`, `RL` and `rouge_numeric` record whether ROUGE-1, ROUGE-2, ROUGE-L and an extractable numeric ROUGE value are reported (1 = yes). `semantic_metric`, `faithfulness_metric` and `human_eval` are coded the same way. `rouge_scale` gives the scale of the reported values, and `note` gives the reported numbers.

## Licence

The data files (`*.csv`, `search_log.md`) are released under CC BY 4.0. The code files (`*.py`) are released under the MIT licence (see `LICENSE`).

## How to cite

See `CITATION.cff`. A DOI will be added once the repository is archived on Zenodo.

Repository: https://github.com/AdeenAmjad/ats-critical-review
