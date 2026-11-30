# Dataset inventory

This directory contains the local training/evaluation data for the three
selected classifiers and the separate CounselChat retrieval corpus.

| Purpose | Dataset/source | Repository path |
| --- | --- | --- |
| Emotion | DAIR-AI Emotion (`dair-ai/emotion`) | `emotion_dair_ai/` |
| Stress | Processed stress training/test data | `stress/processed/clean_train.csv` and `stress/processed/clean_test.csv` |
| Depression | MindCare prepared `depression_v2` splits | `depression_v2/processed/train.csv`, `validation.csv`, and `test.csv` |
| RAG corpus | CounselChat Q&A pairs | `counsel_chat/raw/` and `counsel_chat/processed/` |

## Emotion dataset

The local emotion dataset is downloaded from the public Hugging Face dataset
`dair-ai/emotion` and stored as a Hugging Face `DatasetDict` using
`save_to_disk()` (Arrow files). It preserves the `text` and `label` columns,
the original `train` (16,000), `validation` (2,000), and `test` (2,000) splits,
and the label order `sadness`, `joy`, `love`, `anger`, `fear`, `surprise`.
It is for model training and evaluation; the running chatbot continues to load
the existing production model artifact.

Verified label counts, in the label order above:

| Split | sadness | joy | love | anger | fear | surprise |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| train | 4,666 | 5,362 | 1,304 | 2,159 | 1,937 | 572 |
| validation | 550 | 704 | 178 | 275 | 212 | 81 |
| test | 581 | 695 | 159 | 275 | 224 | 66 |

Run `backend/scripts/download_emotion_dataset.py` from the repository root to
download and verify the local copy. The script refuses to overwrite an existing
destination.

The emotion comparison notebook runs in Google Colab and loads the dataset
directly from Hugging Face using the dataset ID `dair-ai/emotion`. Hugging Face
caches the download in the notebook's experiment directory.

The stress preprocessing script expects the original Dreaddit files at
`stress/raw/dreaddit-train.csv` and `stress/raw/dreaddit-test.csv`; those raw
files are not currently present in this repository.

CounselChat Q&A pairs are kept separately from classifier datasets under
`counsel_chat/`. The modular RAG pipeline can load the processed Q&A file.
PDFs and URLs remain under `../knowledge_base/pdfs/` and
`../knowledge_base/web_urls/urls.txt`; the explicit vector-store rebuild script
continues to use PDFs and URLs only.

Historical GoEmotions-style CSVs and the synthetic independent-test fallback
were removed because they are not used by the selected production workflows.
Keep the remaining dataset paths unchanged; training scripts and comparison
notebooks refer to them directly.
