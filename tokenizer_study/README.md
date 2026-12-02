# Tokenizer study (Section 6.3 of the paper)

Measures how many tokens nine tokenizers need for the same FLORES-200 sentences in 20 languages, and tests whether the default `rouge-score` setup scores identical non-Latin sentences correctly.

| File | What it is |
|---|---|
| `tokenizer_experiment.py` | The script (runs in Google Colab; installs its own dependencies and downloads FLORES-200). |
| `fertility_results.csv` | One row per language and tokenizer: parity, fertility, characters per token, unknown-token rate, sentences in 4,096 tokens. |
| `parity_table.csv` | Parity relative to English (source of Table 15). |
| `rouge_identity_test.csv` | ROUGE identity test (source of Table 16). |
| `run_info.json` | Run date (2 December 2026), data source and library versions. |
| `parity_heatmap.png` | Quick-look heatmap of the parity table. |
