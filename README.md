# Beyond English, Beyond ROUGE: evidence and data

This repository holds the supporting material for:

> M. Azhar, A. Amjad, B. Hussain, M. Sadiq, G. Farid, S. Ali, D. A. Dewi.
> *Beyond English, Beyond ROUGE: A Critical Review of Trustworthy Automatic Text Summarization for Low-Resource and Multilingual Languages.*
> Submitted to the *Natural Language Processing Journal* (Elsevier), 2026.

It lets readers and reviewers check every claim in the review against its source.

## Contents

| Path | What it is |
|---|---|
| `evidence_base.csv` | All 207 works cited in the review, one row each: category, year, title, authors, venue, DOI or URL, a Google Scholar title search, and the paper sections that cite it. |
| `evidence_audit.csv` | Evidence-quality coding of the 23 primary studies whose reported results were checked against the full text of the original papers (Section 5.3.5 and Appendix A). |
| `audit_analysis.py` | Reproduces every number in the audit table and figure (Table 12, Fig. 4). |
| `prisma_pipeline.py` | Optional tool for merging, de-duplicating and counting database exports, for anyone who re-runs the search. |
| `search_log.md` | Exact queries, filters and record counts from re-running the database search (30 November and 2 December 2026). |
| `acl_count/` | Script that counts ACL Anthology records for the query from the official metadata export, with its results (summary, matches by year, list of the 1,139 matching papers). |
| `tokenizer_study/tokenizer_experiment.py` | The tokenizer study (Section 6.3): downloads FLORES-200, tokenizes 20 languages with 9 tokenizers, and runs the ROUGE identity test. Runs in Google Colab. |
| `tokenizer_study/fertility_results.csv` | One row per language and tokenizer (180 rows): tokens per sentence, parity, fertility, characters per token, unknown-token rate, sentences in 4,096 tokens. |
| `tokenizer_study/parity_table.csv` | Parity relative to English, languages by tokenizers (source of Table 15). |
| `tokenizer_study/rouge_identity_test.csv` | Each sentence scored against itself with default `rouge-score` and with a Unicode-aware tokenizer (source of Table 16). |
| `tokenizer_study/run_info.json` | Run date, FLORES-200 source and split, library versions and tokenizer IDs. |
| `tokenizer_study/parity_heatmap.png` | Quick-look heatmap of the parity table produced by the script. |

## Evidence base at a glance

| Category | Works |
|---|---:|
| Primary summarization studies | 57 |
| Evaluation and faithfulness | 31 |
| Datasets and benchmarks | 32 |
| Surveys and reviews | 27 |
| Model architectures and background | 22 |
| Explainability | 17 |
| Tokenization and scripts | 15 |
| Context, policy and guidelines | 6 |
| **Total** | **207** |

Of these, 55 were published in 2025–2026, including 26 research works from 2026 (listed in Appendix B of the paper).

## Reproduce the audit statistics

```bash
python audit_analysis.py evidence_audit.csv
```

It needs Python 3.8 or later and only the standard library.

## Reproduce the tokenizer study

Open `tokenizer_study/tokenizer_experiment.py` in Google Colab (or any machine with internet access) and run it. It installs its own dependencies:

```bash
python tokenizer_study/tokenizer_experiment.py
```

It downloads FLORES-200 from its original source (https://dl.fbaipublicfiles.com/nllb/flores200_dataset.tar.gz) and writes the result files listed above into `tokenizer_results.zip`. The published results were produced on 2 December 2026 with the versions recorded in `run_info.json`. IndicBART expects Devanagari-transliterated input, so its values are kept in the CSV but are not compared in the paper.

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

The data files (`*.csv`, `*.json`, `*.png`, `search_log.md`) are released under CC BY 4.0. The code files (`*.py`) are released under the MIT licence (see `LICENSE`).

## How to cite

See `CITATION.cff`. A DOI will be added once the repository is archived on Zenodo.

Repository: https://github.com/AdeenAmjad/ats-critical-review
