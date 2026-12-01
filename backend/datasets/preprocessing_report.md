# MindCare AI — Preprocessing Audit

Generated: 2026-12-01 10:49 UTC

This is a summary-only audit. It does not create per-dataset CSV copies or change the historical training files, models, prediction code, or training notebooks.

To regenerate this report, run from the `backend` folder: `.\venv\Scripts\python.exe -m scripts.preprocess_datasets`.

## Cleaning steps

1. Keep the text and label columns as model inputs.
2. Remove rows with missing/non-string text or a missing label.
3. Remove blank text; trim ends and collapse repeated whitespace.
4. Remove repeated normalized `(text, label)` pairs, keeping the first.
5. Preserve case and punctuation. Retain and report same-text conflicts.
6. Preserve official source splits; do not generate or alter model splits.

## Results

| Dataset | Split | Raw rows | Raw columns | Missing cells | Blank text rows removed | Duplicate pairs removed | Total removed | Final rows |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| emotion | train | 16000 | 2 | 0 | 0 | 1 | 1 | 15999 |
| emotion | validation | 2000 | 2 | 0 | 0 | 0 | 0 | 2000 |
| emotion | test | 2000 | 2 | 0 | 0 | 0 | 0 | 2000 |
| stress | train | 2838 | 116 | 0 | 0 | 15 | 15 | 2823 |
| stress | test | 715 | 116 | 0 | 0 | 0 | 0 | 715 |
| depression | all | 7731 | 2 | 0 | 0 | 81 | 81 | 7650 |

## Dataset details

### Emotion — train

- Source: https://huggingface.co/datasets/dair-ai/emotion
- Revision: `local official snapshot; upstream commit not recorded`
- Input file: `data-00000-of-00001.arrow`
- Input SHA-256: `d362b3fb7dabba0613533182e3e0dce2340972e5f90d9ee02783de28bdf8e095`
- Raw shape: **16000 rows × 2 columns**
- Missing values: 0 in every source column
- Blank cells: 0 in every text column
- Fully empty columns: none
- Exact duplicate source rows: **1**
- Repeated text-label pairs removed: **1**
- Rows removed for missing/invalid required fields: **0**
- Blank text rows removed: **0**
- Total removed: **1**; final rows: **15999**
- Extra source columns excluded from model input: **0**
- Label distribution: sadness (0): 4666, joy (1): 5361, love (2): 1304, anger (3): 2159, fear (4): 1937, surprise (5): 572
- Same text with conflicting labels retained: **30**

### Emotion — validation

- Source: https://huggingface.co/datasets/dair-ai/emotion
- Revision: `local official snapshot; upstream commit not recorded`
- Input file: `data-00000-of-00001.arrow`
- Input SHA-256: `b9340600fe4f1fd1805f3a03257d3fc02db28fac909b78d36958cd4f866b4c42`
- Raw shape: **2000 rows × 2 columns**
- Missing values: 0 in every source column
- Blank cells: 0 in every text column
- Fully empty columns: none
- Exact duplicate source rows: **0**
- Repeated text-label pairs removed: **0**
- Rows removed for missing/invalid required fields: **0**
- Blank text rows removed: **0**
- Total removed: **0**; final rows: **2000**
- Extra source columns excluded from model input: **0**
- Label distribution: sadness (0): 550, joy (1): 704, love (2): 178, anger (3): 275, fear (4): 212, surprise (5): 81
- Same text with conflicting labels retained: **2**

### Emotion — test

- Source: https://huggingface.co/datasets/dair-ai/emotion
- Revision: `local official snapshot; upstream commit not recorded`
- Input file: `data-00000-of-00001.arrow`
- Input SHA-256: `3b039c3c9f5b0dd907e302b9e2e0c71278d66865883a3de4509841154aeaa115`
- Raw shape: **2000 rows × 2 columns**
- Missing values: 0 in every source column
- Blank cells: 0 in every text column
- Fully empty columns: none
- Exact duplicate source rows: **0**
- Repeated text-label pairs removed: **0**
- Rows removed for missing/invalid required fields: **0**
- Blank text rows removed: **0**
- Total removed: **0**; final rows: **2000**
- Extra source columns excluded from model input: **0**
- Label distribution: sadness (0): 581, joy (1): 695, love (2): 159, anger (3): 275, fear (4): 224, surprise (5): 66
- Same text with conflicting labels retained: **0**

### Stress — train

- Source: https://huggingface.co/datasets/andreagasparini/dreaddit
- Revision: `f6ef6d27b23bee7d8be1d2e63a9df9f354da950a`
- Input file: `train-00000-of-00001.parquet`
- Input SHA-256: `8f855d163755c21d1fcc955fd46e45f730b97ecce4d3380f84da922cf65369a7`
- Raw shape: **2838 rows × 116 columns**
- Missing values: 0 in every source column
- Blank cells: 0 in every text column
- Fully empty columns: none
- Exact duplicate source rows: **0**
- Repeated text-label pairs removed: **15**
- Rows removed for missing/invalid required fields: **0**
- Blank text rows removed: **0**
- Total removed: **15**; final rows: **2823**
- Extra source columns excluded from model input: **114**
- Label distribution: No Stress (0): 1338, Stress (1): 1485
- Same text with conflicting labels retained: **3**

### Stress — test

- Source: https://huggingface.co/datasets/andreagasparini/dreaddit
- Revision: `f6ef6d27b23bee7d8be1d2e63a9df9f354da950a`
- Input file: `test-00000-of-00001.parquet`
- Input SHA-256: `e190c6be8ad9dee717fee11c4756b935b2996566cc5acbfd86252caa2477bf4b`
- Raw shape: **715 rows × 116 columns**
- Missing values: 0 in every source column
- Blank cells: 0 in every text column
- Fully empty columns: none
- Exact duplicate source rows: **0**
- Repeated text-label pairs removed: **0**
- Rows removed for missing/invalid required fields: **0**
- Blank text rows removed: **0**
- Total removed: **0**; final rows: **715**
- Extra source columns excluded from model input: **114**
- Label distribution: No Stress (0): 346, Stress (1): 369
- Same text with conflicting labels retained: **0**

### Depression — all

- Source: https://www.kaggle.com/datasets/infamouscoder/depression-reddit-cleaned (public Hugging Face mirror: https://huggingface.co/datasets/hugginglearners/reddit-depression-cleaned)
- Revision: `c71fde85d3a85330916731069ebbb3461816404b`
- Input file: `depression_dataset_reddit_cleaned.csv`
- Input SHA-256: `bc5fc11e77b4388c6484f580824900484c2b58f8ed4dce32c6d1cb78c48ed7e9`
- Raw shape: **7731 rows × 2 columns**
- Missing values: 0 in every source column
- Blank cells: 0 in every text column
- Fully empty columns: none
- Exact duplicate source rows: **81**
- Repeated text-label pairs removed: **81**
- Rows removed for missing/invalid required fields: **0**
- Blank text rows removed: **0**
- Total removed: **81**; final rows: **7650**
- Extra source columns excluded from model input: **0**
- Label distribution: No Depression (0): 3889, Depression (1): 3761
- Same text with conflicting labels retained: **0**

## Provenance notes

The public Depression source is already publisher-cleaned. This report measures that released CSV and this project's additional cleaning; it cannot recover removals performed before publication.

The audit CSV outputs previously generated for comparison were not the exact text contents of the historical stress/depression training splits. Only this concise report is retained; the original training files remain unchanged.
