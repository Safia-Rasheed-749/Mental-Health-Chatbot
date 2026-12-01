import pandas as pd
import pytest

from scripts.preprocess_datasets import audit_frame


def test_preprocess_frame_removes_invalid_blank_and_normalized_duplicates(tmp_path):
    source = tmp_path / "source.csv"
    source.write_text("source fixture", encoding="utf-8")
    frame = pd.DataFrame(
        {
            "raw_text": [
                "  hello   world ",
                "hello world",
                "   ",
                None,
                "same text",
                "same text",
            ],
            "target": [1, 1, 0, 0, 0, 1],
            "unused": [10, 11, 12, 13, 14, 15],
        }
    )

    details = audit_frame(
        frame,
        dataset="test",
        split="train",
        source_path=source,
        source_url="local fixture",
        source_revision="fixture",
        text_column="raw_text",
        label_column="target",
        label_names={"0": "negative", "1": "positive"},
    )

    assert details["source_rows"] == 6
    assert details["source_columns"] == 3
    assert details["invalid_rows_removed"] == 1
    assert details["blank_text_rows_removed"] == 1
    assert details["duplicate_text_label_pairs_removed"] == 1
    assert details["rows_removed"] == 3
    assert details["rows_after_preprocessing"] == 3
    assert details["conflicting_texts_retained"] == 1
    assert details["columns_excluded_from_model_input"] == 1
    assert details["class_distribution"] == {"1": 2, "0": 1}


def test_preprocess_frame_rejects_labels_outside_the_dataset_mapping(tmp_path):
    source = tmp_path / "source.csv"
    source.write_text("source fixture", encoding="utf-8")
    frame = pd.DataFrame({"text": ["example"], "label": [2]})

    with pytest.raises(ValueError, match="unexpected labels"):
        audit_frame(
            frame,
            dataset="test",
            split="train",
            source_path=source,
            source_url="local fixture",
            source_revision="fixture",
            text_column="text",
            label_column="label",
            label_names={"0": "negative", "1": "positive"},
        )
