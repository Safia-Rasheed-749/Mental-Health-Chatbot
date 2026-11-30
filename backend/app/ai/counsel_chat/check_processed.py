# -*- coding: utf-8 -*-
import pandas as pd
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[3]
DATASET_PATH = (
    BACKEND_DIR
    / "datasets"
    / "counsel_chat"
    / "processed"
    / "train_processed.csv"
)
df = pd.read_csv(DATASET_PATH)

print("="*60)
print("Processed Counsel Chat Dataset")
print("="*60)

print("\nFirst 5 Rows\n")

print(df.head())

print("\nShape")

print(df.shape)

print("\nColumns")

print(df.columns.tolist())

print("\nMissing Values")

print(df.isnull().sum())

print("\nTopics")

print(df["topic"].value_counts())

print("\nSample Question\n")

print(df.iloc[0]["questionText"])

print("\nSample Therapist Response\n")

print(df.iloc[0]["answerText"])