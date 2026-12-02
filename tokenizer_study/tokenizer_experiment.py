# -*- coding: utf-8 -*-
"""
Tokenizer fertility and ROUGE-tokenization experiment
for "Beyond English, Beyond ROUGE" (NLP Journal submission).

WHAT IT DOES
  1. Downloads FLORES-200 (the same 1,012 sentences professionally translated
     into 200 languages) from Meta's public server.
  2. Tokenizes the sentences of 20 languages with 9 widely used tokenizers
     (GPT-4, GPT-4o, mT5, mBART-50, XLM-R, BLOOM, Qwen2.5, ByT5, IndicBART).
  3. Measures, for every tokenizer x language pair:
       - tokens per sentence
       - parity  = tokens(language) / tokens(English) on the same sentences
       - fertility = tokens per whitespace word (not for Chinese/Japanese)
       - characters per token
       - share of unknown (<unk>) tokens
       - effective context: how many FLORES sentences fit in 4,096 tokens
  4. Tests ROUGE scoring: scores each sentence against ITSELF with the
     default `rouge-score` package settings and with a Unicode-aware
     tokenizer. A correct scorer must give 1.0 for identical texts.

HOW TO RUN (Google Colab, recommended)
  1. Open https://colab.research.google.com -> New notebook.
  2. Paste this whole file into one cell and press Run (or Shift+Enter).
  3. It takes about 10-20 minutes. When it finishes, a file named
     tokenizer_results.zip is downloaded (or appears in the Files panel on
     the left; right-click -> Download).
  4. Send tokenizer_results.zip back in the chat.

Nothing here needs a password, an API key or a paid account.
"""

import subprocess, sys

def pip_install(pkgs):
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", *pkgs], check=True)

pip_install(["transformers>=4.40", "sentencepiece", "tiktoken", "rouge-score",
             "pandas", "matplotlib", "protobuf"])

import os, io, json, re, tarfile, platform, time, zipfile, urllib.request, unicodedata
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "tokenizer_results"
os.makedirs(OUT, exist_ok=True)
log_lines = []
def log(msg):
    print(msg, flush=True)
    log_lines.append(msg)

# ---------------------------------------------------------------- 1. data
FLORES_URL = "https://dl.fbaipublicfiles.com/nllb/flores200_dataset.tar.gz"
LANGS = {  # FLORES code: (name, script, resource class following Joshi et al. 2020)
    "eng_Latn": ("English", "Latin", 5),
    "fra_Latn": ("French", "Latin", 5),
    "deu_Latn": ("German", "Latin", 5),
    "spa_Latn": ("Spanish", "Latin", 5),
    "zho_Hans": ("Chinese", "Han", 5),
    "jpn_Jpan": ("Japanese", "Japanese", 5),
    "arb_Arab": ("Arabic", "Arabic", 5),
    "rus_Cyrl": ("Russian", "Cyrillic", 4),
    "tur_Latn": ("Turkish", "Latin", 4),
    "hin_Deva": ("Hindi", "Devanagari", 4),
    "ind_Latn": ("Indonesian", "Latin", 3),
    "ben_Beng": ("Bengali", "Bengali", 3),
    "urd_Arab": ("Urdu", "Perso-Arabic", 3),
    "pes_Arab": ("Persian", "Perso-Arabic", 4),
    "tel_Telu": ("Telugu", "Telugu", 1),
    "mar_Deva": ("Marathi", "Devanagari", 2),
    "npi_Deva": ("Nepali", "Devanagari", 1),
    "swh_Latn": ("Swahili", "Latin", 2),
    "hau_Latn": ("Hausa", "Latin", 2),
    "amh_Ethi": ("Amharic", "Ge'ez", 2),
}
NO_SPACE_LANGS = {"zho_Hans", "jpn_Jpan"}   # whitespace words are not meaningful
SPLIT = "devtest"

log("Downloading FLORES-200 ...")
t0 = time.time()
raw = urllib.request.urlopen(FLORES_URL, timeout=600).read()
sents = {}
with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as tar:
    for m in tar.getmembers():
        for code in LANGS:
            if m.name.endswith(f"{SPLIT}/{code}.{SPLIT}"):
                text = tar.extractfile(m).read().decode("utf-8")
                sents[code] = [unicodedata.normalize("NFC", s) for s in text.split("\n") if s.strip()]
missing = [c for c in LANGS if c not in sents]
log(f"Loaded {len(sents)} languages in {time.time()-t0:.0f}s; missing: {missing}")
n_sent = len(sents["eng_Latn"])
assert all(len(v) == n_sent for v in sents.values()), "FLORES files are not parallel"
log(f"Sentences per language: {n_sent}")

# ---------------------------------------------------------------- 2. tokenizers
import tiktoken
from transformers import AutoTokenizer

TOKENIZERS = {
    "GPT-4 (cl100k_base)":  ("tiktoken", "cl100k_base"),
    "GPT-4o (o200k_base)":  ("tiktoken", "o200k_base"),
    "mT5":                  ("hf", "google/mt5-base"),
    "mBART-50":             ("hf", "facebook/mbart-large-50"),
    "XLM-R":                ("hf", "FacebookAI/xlm-roberta-base"),
    "BLOOM":                ("hf", "bigscience/bloom-560m"),
    "Qwen2.5":              ("hf", "Qwen/Qwen2.5-0.5B"),
    "ByT5 (bytes)":         ("hf", "google/byt5-small"),
    "IndicBART":            ("hf", "ai4bharat/IndicBART"),
}

def load(kind, name):
    if kind == "tiktoken":
        enc = tiktoken.get_encoding(name)
        return (lambda s: enc.encode(s)), None
    tok = AutoTokenizer.from_pretrained(name, use_fast=False) if "IndicBART" in name \
          else AutoTokenizer.from_pretrained(name)
    unk = tok.unk_token_id
    return (lambda s: tok.encode(s, add_special_tokens=False)), unk

rows = []
versions = {"python": platform.python_version()}
for tname, (kind, name) in TOKENIZERS.items():
    try:
        enc, unk = load(kind, name)
    except Exception as e:
        log(f"SKIPPED {tname}: {type(e).__name__}: {str(e)[:150]}")
        continue
    log(f"Tokenizing with {tname} ...")
    eng_total = sum(len(enc(s)) for s in sents["eng_Latn"])
    for code, ss in sents.items():
        ids = [enc(s) for s in ss]
        n_tok = sum(len(x) for x in ids)
        n_chr = sum(len(s) for s in ss)
        n_wrd = sum(len(s.split()) for s in ss)
        n_unk = sum(x.count(unk) for x in ids) if unk is not None else 0
        tps = n_tok / len(ss)
        rows.append({
            "tokenizer": tname, "lang_code": code, "language": LANGS[code][0],
            "script": LANGS[code][1], "joshi_class": LANGS[code][2],
            "tokens_per_sentence": round(tps, 2),
            "parity_vs_english": round(n_tok / eng_total, 3),
            "fertility_tokens_per_word": None if code in NO_SPACE_LANGS else round(n_tok / n_wrd, 3),
            "chars_per_token": round(n_chr / n_tok, 3),
            "unk_rate_percent": round(100 * n_unk / n_tok, 3),
            "sentences_in_4096_tokens": round(4096 / tps, 1),
        })

import transformers, sentencepiece
versions.update({"transformers": transformers.__version__, "tiktoken": tiktoken.__version__,
                 "sentencepiece": sentencepiece.__version__, "pandas": pd.__version__})
df = pd.DataFrame(rows)
df.to_csv(f"{OUT}/fertility_results.csv", index=False)
log(f"Wrote {len(df)} rows to fertility_results.csv")

# summary tables
par = df.pivot(index="language", columns="tokenizer", values="parity_vs_english")
order = [LANGS[c][0] for c in sorted(LANGS, key=lambda c: (-LANGS[c][2], LANGS[c][0]))]
par = par.reindex([l for l in order if l in par.index])
par.to_csv(f"{OUT}/parity_table.csv")
log("\nParity vs English (1.00 = same number of tokens as English):")
log(par.round(2).to_string())

# figure: parity heatmap
fig, ax = plt.subplots(figsize=(11, 8))
im = ax.imshow(par.values, cmap="YlOrRd", aspect="auto", vmin=0.8, vmax=max(4, float(par.max().max())))
ax.set_xticks(range(len(par.columns))); ax.set_xticklabels(par.columns, rotation=40, ha="right", fontsize=9)
ax.set_yticks(range(len(par.index))); ax.set_yticklabels(par.index, fontsize=9)
for i in range(par.shape[0]):
    for j in range(par.shape[1]):
        v = par.values[i, j]
        if pd.notna(v):
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=7)
fig.colorbar(im, ax=ax, label="Tokens relative to English (parity)")
ax.set_title("Tokenizer parity on FLORES-200 devtest (1,012 parallel sentences)")
fig.tight_layout(); fig.savefig(f"{OUT}/parity_heatmap.png", dpi=200); plt.close(fig)

# ---------------------------------------------------------------- 3. ROUGE test
from rouge_score import rouge_scorer

class WhitespaceTokenizer:
    """Unicode-aware: split on whitespace, strip punctuation, keep all scripts."""
    def tokenize(self, text):
        toks = []
        for t in text.split():
            t = "".join(ch for ch in t if not unicodedata.category(ch).startswith("P"))
            if t:
                toks.append(t.lower())
        return toks

default = rouge_scorer.RougeScorer(["rouge1", "rouge2", "rougeL"], use_stemmer=False)
unicode_aware = rouge_scorer.RougeScorer(["rouge1", "rouge2", "rougeL"], use_stemmer=False,
                                         tokenizer=WhitespaceTokenizer())
rr = []
for code, ss in sents.items():
    if code in NO_SPACE_LANGS:
        continue
    sample = ss[:200]
    for label, sc in [("default rouge-score", default), ("Unicode-aware tokenizer", unicode_aware)]:
        r1 = [sc.score(s, s)["rouge1"].fmeasure for s in sample]
        rr.append({"language": LANGS[code][0], "script": LANGS[code][1], "scorer": label,
                   "mean_ROUGE1_identical_texts": round(sum(r1) / len(r1), 3),
                   "share_scored_zero": round(sum(1 for x in r1 if x == 0) / len(r1), 3)})
rdf = pd.DataFrame(rr)
rdf.to_csv(f"{OUT}/rouge_identity_test.csv", index=False)
log("\nROUGE-1 of each sentence against ITSELF (should be 1.000):")
log(rdf.pivot(index="language", columns="scorer", values="mean_ROUGE1_identical_texts").to_string())

# ---------------------------------------------------------------- 4. package
with open(f"{OUT}/run_info.json", "w") as f:
    json.dump({"date_utc": time.strftime("%Y-%m-%d %H:%M", time.gmtime()), "flores_url": FLORES_URL,
               "split": SPLIT, "sentences": n_sent, "versions": versions,
               "tokenizers": TOKENIZERS}, f, indent=2)
with open(f"{OUT}/log.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(log_lines))
with zipfile.ZipFile("tokenizer_results.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for fn in os.listdir(OUT):
        z.write(os.path.join(OUT, fn), arcname=fn)
log("\nDONE. Send tokenizer_results.zip back in the chat.")
try:
    from google.colab import files
    files.download("tokenizer_results.zip")
except Exception:
    pass
