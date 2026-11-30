# -*- coding: utf-8 -*-
"""
=========================================================
Counsel Chat Dataset Preprocessing
Project : AI Mental Health Chatbot (FYP)

Purpose
-------
1. Load Counsel Chat Dataset
2. Remove missing values
3. Remove duplicate rows
4. Clean text
5. Save processed dataset

Author : Shamsa Akram
=========================================================
"""

from pathlib import Path
import re
import pandas as pd

BACKEND_DIR = Path(__file__).resolve().parents[3]
DATASET_DIR = BACKEND_DIR / "datasets" / "counsel_chat"
RAW_DATASET_PATH = DATASET_DIR / "raw" / "train.csv"
PROCESSED_DATASET_PATH = DATASET_DIR / "processed" / "train_processed.csv"

# Load Dataset
df = pd.read_csv(RAW_DATASET_PATH)

# -----------------------------------------------------
# Remove Missing Values
# -----------------------------------------------------

df = df.dropna(
    subset=["questionText", "answerText"]
)

# -----------------------------------------------------
# Remove Duplicates
# -----------------------------------------------------

df = df.drop_duplicates()

# -----------------------------------------------------
# Text Cleaning Function
# -----------------------------------------------------

def clean_text(text):

    text = str(text).lower()

    text = re.sub(r"http\S+", "", text)

    text = re.sub(r"www\S+", "", text)

    text = re.sub(r"\s+", " ", text)

    return text.strip()

# -----------------------------------------------------
# Clean Question
# -----------------------------------------------------

df["questionText"] = df["questionText"].apply(clean_text)

# -----------------------------------------------------
# Clean Answer
# -----------------------------------------------------

df["answerText"] = df["answerText"].apply(clean_text)

# -----------------------------------------------------
# Save Processed Dataset
# -----------------------------------------------------

PROCESSED_DATASET_PATH.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(PROCESSED_DATASET_PATH, index=False)

print("="*50)
print("Counsel Chat Preprocessing Completed")
print("="*50)

print("\nProcessed Samples :", len(df))

print("\nSaved Successfully")

print(f"\n{PROCESSED_DATASET_PATH}")