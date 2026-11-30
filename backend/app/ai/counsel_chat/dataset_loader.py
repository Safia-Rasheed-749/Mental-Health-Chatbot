# -*- coding: utf-8 -*-
"""
=========================================================
Counsel Chat Dataset Loader
Project : AI Mental Health Chatbot (FYP)

Purpose
-------
1. Download Counsel Chat Dataset
2. Save it into CSV
3. Store in datasets/counsel_chat/raw

Author : Shamsa Akram
=========================================================
"""

from datasets import load_dataset
import pandas as pd
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[3]
RAW_DATASET_PATH = BACKEND_DIR / "datasets" / "counsel_chat" / "raw"

# Load dataset
dataset = load_dataset("nbertagnolli/counsel-chat")

train = dataset["train"].to_pandas()

# Create folders
RAW_DATASET_PATH.mkdir(parents=True, exist_ok=True)

# Save CSV
train.to_csv(
    RAW_DATASET_PATH / "train.csv",
    index=False
)

print("=" * 50)
print("Counsel Chat Dataset Saved Successfully")
print("=" * 50)

print("\nFiles Created:")
print("train.csv")

print("\nTotal Samples:", len(train))