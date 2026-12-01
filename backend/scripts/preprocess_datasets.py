from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
from datasets import load_from_disk
from huggingface_hub import snapshot_download


BACKEND_DIR = Path(__file__).resolve().parents[1]
DATASETS_DIR = BACKEND_DIR / "datasets"
REPORT_PATH = DATASETS_DIR / "preprocessing_report.md"

EMOTION_DIR = DATASETS_DIR / "emotion_dair_ai"
EMOTION_URL = "https://huggingface.co/datasets/dair-ai/emotion"
EMOTION_LABELS = {
    "0": "sadness",
    "1": "joy",
    "2": "love",
    "3": "anger",
    "4": "fear",
    "5": "surprise",
}

STRESS_ID = "andreagasparini/dreaddit"
STRESS_REVISION = "f6ef6d27b23bee7d8be1d2e63a9df9f354da950a"
STRESS_URL = "https://huggingface.co/datasets/andreagasparini/dreaddit"
STRESS_DIR = DATASETS_DIR / "stress" / "raw" / "source_snapshot"
STRESS_FILES = {
    "data/train-00000-of-00001.parquet":
        "8f855d163755c21d1fcc955fd46e45f730b97ecce4d3380f84da922cf65369a7",
    "data/test-00000-of-00001.parquet":
        "e190c6be8ad9dee717fee11c4756b935b2996566cc5acbfd86252caa2477bf4b",
}
STRESS_LABELS = {"0": "No Stress", "1": "Stress"}

DEPRESSION_ID = "hugginglearners/reddit-depression-cleaned"
DEPRESSION_REVISION = "c71fde85d3a85330916731069ebbb3461816404b"
DEPRESSION_URL = (
    "https://www.kaggle.com/datasets/infamouscoder/depression-reddit-cleaned "
    "(public Hugging Face mirror: "
    "https://huggingface.co/datasets/hugginglearners/"
    "reddit-depression-cleaned)"
)
DEPRESSION_DIR = DATASETS_DIR / "depression" / "raw" / "source_snapshot"
DEPRESSION_FILE = "depression_dataset_reddit_cleaned.csv"
DEPRESSION_SHA256 = "bc5fc11e77b4388c6484f580824900484c2b58f8ed4dce32c6d1cb78c48ed7e9"
DEPRESSION_LABELS = {"0": "No Depression", "1": "Depression"}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def ensure_snapshot(
    repo_id: str,
    revision: str,
    local_dir: Path,
    expected_files: dict[str, str],
    allow_patterns: list[str],
) -> None:
    local_dir.mkdir(parents=True, exist_ok=True)
    if not all((local_dir / name).is_file() for name in expected_files):
        snapshot_download(
            repo_id=repo_id,
            repo_type="dataset",
            revision=revision,
            local_dir=str(local_dir),
            allow_patterns=allow_patterns,
        )

    for name, expected_hash in expected_files.items():
        path = local_dir / name
        if not path.is_file():
            raise FileNotFoundError(f"Dataset source file is missing: {path}")
        actual_hash = sha256_file(path)
        if actual_hash != expected_hash:
            raise ValueError(
                f"Source checksum mismatch for {path.name}: "
                f"expected {expected_hash}, got {actual_hash}"
            )


def _is_blank(value: Any) -> bool:
    return isinstance(value, str) and not value.strip()


def audit_frame(
    raw: pd.DataFrame,
    *,
    dataset: str,
    split: str,
    source_path: Path,
    source_url: str,
    source_revision: str,
    text_column: str,
    label_column: str,
    label_names: dict[str, str],
) -> dict[str, Any]:
    required = {text_column, label_column}
    missing_columns = required - set(raw.columns)
    if missing_columns:
        raise ValueError(
            f"{dataset}/{split} is missing required columns: "
            f"{sorted(missing_columns)}"
        )

    unexpected_labels = sorted(
        {
            str(label)
            for label in raw[label_column].dropna().unique()
            if str(label) not in label_names
        }
    )
    if unexpected_labels:
        raise ValueError(
            f"{dataset}/{split} contains unexpected labels: {unexpected_labels}"
        )

    missing_by_column = {
        str(column): int(count)
        for column, count in raw.isna().sum().items()
    }
    blank_by_column = {
        str(column): int(raw[column].map(_is_blank).sum())
        for column in raw.columns
        if pd.api.types.is_object_dtype(raw[column].dtype)
        or pd.api.types.is_string_dtype(raw[column].dtype)
    }
    empty_columns = [
        str(column)
        for column in raw.columns
        if raw[column].isna().all()
        or (
            str(column) in blank_by_column
            and raw[column].isna().sum() + blank_by_column[str(column)] == len(raw)
        )
    ]

    model_rows = raw[[text_column, label_column]].rename(
        columns={text_column: "text", label_column: "label"}
    ).copy()
    exact_duplicate_rows = int(raw.duplicated().sum())
    raw_duplicate_pairs = int(model_rows.duplicated().sum())
    valid_text = model_rows["text"].map(lambda value: isinstance(value, str))
    valid_label = model_rows["label"].notna()
    invalid_mask = ~(valid_text & valid_label)
    invalid_rows_removed = int(invalid_mask.sum())
    cleaned = model_rows.loc[~invalid_mask].copy()

    blank_mask = cleaned["text"].map(_is_blank)
    blank_rows_removed = int(blank_mask.sum())
    cleaned = cleaned.loc[~blank_mask].copy()
    cleaned["text"] = cleaned["text"].str.replace(r"\s+", " ", regex=True).str.strip()

    duplicate_mask = cleaned.duplicated(subset=["text", "label"], keep="first")
    duplicate_pairs_removed = int(duplicate_mask.sum())
    cleaned = cleaned.loc[~duplicate_mask].reset_index(drop=True)

    removed_total = len(raw) - len(cleaned)
    if removed_total != invalid_rows_removed + blank_rows_removed + duplicate_pairs_removed:
        raise AssertionError(f"{dataset}/{split}: row-removal counts do not reconcile.")

    conflicting_texts = (
        cleaned.groupby("text", dropna=False)["label"].nunique(dropna=False).gt(1)
    )
    distribution = cleaned["label"].map(str).value_counts(dropna=False)

    return {
        "dataset": dataset,
        "split": split,
        "source_url": source_url,
        "source_revision": source_revision,
        "source_file": source_path.name,
        "source_sha256": sha256_file(source_path),
        "source_rows": len(raw),
        "source_columns": len(raw.columns),
        "missing_values_by_column": missing_by_column,
        "blank_cells_by_column": blank_by_column,
        "empty_columns": empty_columns,
        "exact_duplicate_rows": exact_duplicate_rows,
        "raw_duplicate_text_label_pairs": raw_duplicate_pairs,
        "invalid_rows_removed": invalid_rows_removed,
        "blank_text_rows_removed": blank_rows_removed,
        "duplicate_text_label_pairs_removed": duplicate_pairs_removed,
        "rows_removed": removed_total,
        "rows_after_preprocessing": len(cleaned),
        "columns_excluded_from_model_input": len(
            [column for column in raw.columns if column not in required]
        ),
        "conflicting_texts_retained": int(conflicting_texts.sum()),
        "label_names": label_names,
        "class_distribution": {
            str(label): int(count) for label, count in distribution.items()
        },
    }


def _record_markdown(record: dict[str, Any]) -> list[str]:
    missing_nonzero = {
        column: count
        for column, count in record["missing_values_by_column"].items()
        if count
    }
    blank_nonzero = {
        column: count
        for column, count in record["blank_cells_by_column"].items()
        if count
    }
    missing_summary = (
        ", ".join(f"{key}: {value}" for key, value in missing_nonzero.items())
        if missing_nonzero
        else "0 in every source column"
    )
    blank_summary = (
        ", ".join(f"{key}: {value}" for key, value in blank_nonzero.items())
        if blank_nonzero
        else "0 in every text column"
    )
    labels = ", ".join(
        f"{name} ({label}): {record['class_distribution'].get(label, 0)}"
        for label, name in record["label_names"].items()
    )
    return [
        f"### {record['dataset'].title()} — {record['split']}",
        "",
        f"- Source: {record['source_url']}",
        f"- Revision: `{record['source_revision']}`",
        f"- Input file: `{record['source_file']}`",
        f"- Input SHA-256: `{record['source_sha256']}`",
        f"- Raw shape: **{record['source_rows']} rows × {record['source_columns']} columns**",
        f"- Missing values: {missing_summary}",
        f"- Blank cells: {blank_summary}",
        f"- Fully empty columns: {record['empty_columns'] or 'none'}",
        f"- Exact duplicate source rows: **{record['exact_duplicate_rows']}**",
        f"- Repeated text-label pairs removed: **{record['duplicate_text_label_pairs_removed']}**",
        f"- Rows removed for missing/invalid required fields: **{record['invalid_rows_removed']}**",
        f"- Blank text rows removed: **{record['blank_text_rows_removed']}**",
        f"- Total removed: **{record['rows_removed']}**; final rows: **{record['rows_after_preprocessing']}**",
        f"- Extra source columns excluded from model input: **{record['columns_excluded_from_model_input']}**",
        f"- Label distribution: {labels}",
        f"- Same text with conflicting labels retained: **{record['conflicting_texts_retained']}**",
        "",
    ]


def write_report(records: list[dict[str, Any]]) -> None:
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# MindCare AI — Preprocessing Audit",
        "",
        f"Generated: {timestamp}",
        "",
        "This is a summary-only audit. It does not create per-dataset CSV copies "
        "or change the historical training files, models, prediction code, or "
        "training notebooks.",
        "",
        "To regenerate this report, run from the `backend` folder: "
        "`.\\venv\\Scripts\\python.exe -m scripts.preprocess_datasets`.",
        "",
        "## Cleaning steps",
        "",
        "1. Keep the text and label columns as model inputs.",
        "2. Remove rows with missing/non-string text or a missing label.",
        "3. Remove blank text; trim ends and collapse repeated whitespace.",
        "4. Remove repeated normalized `(text, label)` pairs, keeping the first.",
        "5. Preserve case and punctuation. Retain and report same-text conflicts.",
        "6. Preserve official source splits; do not generate or alter model splits.",
        "",
        "## Results",
        "",
        "| Dataset | Split | Raw rows | Raw columns | Missing cells | Blank text rows removed | Duplicate pairs removed | Total removed | Final rows |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for record in records:
        missing_cells = sum(record["missing_values_by_column"].values())
        lines.append(
            f"| {record['dataset']} | {record['split']} | {record['source_rows']} | "
            f"{record['source_columns']} | {missing_cells} | "
            f"{record['blank_text_rows_removed']} | "
            f"{record['duplicate_text_label_pairs_removed']} | "
            f"{record['rows_removed']} | {record['rows_after_preprocessing']} |"
        )
    lines.extend(["", "## Dataset details", ""])
    for record in records:
        lines.extend(_record_markdown(record))
    lines.extend(
        [
            "## Provenance notes",
            "",
            "The public Depression source is already publisher-cleaned. This report "
            "measures that released CSV and this project's additional cleaning; it "
            "cannot recover removals performed before publication.",
            "",
            "The audit CSV outputs previously generated for comparison were not the "
            "exact text contents of the historical stress/depression training splits. "
            "Only this concise report is retained; the original training files remain "
            "unchanged.",
            "",
        ]
    )
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    records: list[dict[str, Any]] = []
    if not EMOTION_DIR.is_dir():
        raise FileNotFoundError(f"Official local emotion dataset not found: {EMOTION_DIR}")
    emotion = load_from_disk(str(EMOTION_DIR))
    if set(emotion.keys()) != {"train", "validation", "test"}:
        raise ValueError(f"Unexpected emotion splits: {sorted(emotion.keys())}")
    for split in ("train", "validation", "test"):
        source_path = EMOTION_DIR / split / "data-00000-of-00001.arrow"
        if not source_path.is_file():
            raise FileNotFoundError(f"Emotion source split file is missing: {source_path}")
        records.append(
            audit_frame(
                emotion[split].to_pandas(),
                dataset="emotion",
                split=split,
                source_path=source_path,
                source_url=EMOTION_URL,
                source_revision="local official snapshot; upstream commit not recorded",
                text_column="text",
                label_column="label",
                label_names=EMOTION_LABELS,
            )
        )

    ensure_snapshot(
        STRESS_ID,
        STRESS_REVISION,
        STRESS_DIR,
        STRESS_FILES,
        ["README.md", "data/*.parquet"],
    )
    for split in ("train", "test"):
        source_path = STRESS_DIR / "data" / f"{split}-00000-of-00001.parquet"
        records.append(
            audit_frame(
                pd.read_parquet(source_path),
                dataset="stress",
                split=split,
                source_path=source_path,
                source_url=STRESS_URL,
                source_revision=STRESS_REVISION,
                text_column="text",
                label_column="label",
                label_names=STRESS_LABELS,
            )
        )

    ensure_snapshot(
        DEPRESSION_ID,
        DEPRESSION_REVISION,
        DEPRESSION_DIR,
        {DEPRESSION_FILE: DEPRESSION_SHA256},
        ["README.md", DEPRESSION_FILE],
    )
    depression_path = DEPRESSION_DIR / DEPRESSION_FILE
    records.append(
        audit_frame(
            pd.read_csv(depression_path),
            dataset="depression",
            split="all",
            source_path=depression_path,
            source_url=DEPRESSION_URL,
            source_revision=DEPRESSION_REVISION,
            text_column="clean_text",
            label_column="is_depression",
            label_names=DEPRESSION_LABELS,
        )
    )

    write_report(records)
    print(f"Preprocessing report: {REPORT_PATH}")


if __name__ == "__main__":
    main()
