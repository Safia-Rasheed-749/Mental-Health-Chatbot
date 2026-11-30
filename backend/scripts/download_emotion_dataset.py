from collections import Counter
from pathlib import Path

from datasets import load_dataset, load_from_disk


DATASET_ID = "dair-ai/emotion"
BACKEND_DIR = Path(__file__).resolve().parents[1]
DATASET_DIR = BACKEND_DIR / "datasets" / "emotion_dair_ai"
EXPECTED_SPLITS = {
    "train": 16_000,
    "validation": 2_000,
    "test": 2_000,
}
LABEL_NAMES = ["sadness", "joy", "love", "anger", "fear", "surprise"]


def verify_dataset(dataset) -> None:
    missing_splits = set(EXPECTED_SPLITS) - set(dataset)
    if missing_splits:
        raise ValueError(f"Dataset is missing splits: {sorted(missing_splits)}")

    for split, expected_rows in EXPECTED_SPLITS.items():
        rows = dataset[split]
        if len(rows) != expected_rows:
            raise ValueError(
                f"Unexpected {split} row count: {len(rows)} (expected {expected_rows})"
            )
        if not {"text", "label"}.issubset(rows.column_names):
            raise ValueError(f"{split} must contain text and label columns.")

        label_feature = rows.features["label"]
        if getattr(label_feature, "names", None) != LABEL_NAMES:
            raise ValueError(
                f"Unexpected {split} label mapping: "
                f"{getattr(label_feature, 'names', None)}"
            )

        counts = Counter(rows["label"])
        print(
            f"{split}: {len(rows)} rows; "
            f"{dict((LABEL_NAMES[label], counts.get(label, 0)) for label in range(len(LABEL_NAMES)))}"
        )


def main() -> None:
    if DATASET_DIR.exists():
        raise FileExistsError(
            f"Dataset destination already exists: {DATASET_DIR}. "
            "Remove or rename it explicitly before downloading again."
        )

    dataset = load_dataset(DATASET_ID)
    verify_dataset(dataset)

    DATASET_DIR.parent.mkdir(parents=True, exist_ok=True)
    dataset.save_to_disk(str(DATASET_DIR))

    saved_dataset = load_from_disk(str(DATASET_DIR))
    verify_dataset(saved_dataset)
    print(f"Verified local dataset at: {DATASET_DIR}")


if __name__ == "__main__":
    main()
