"""Offline unit tests for YAML dataset loading and validation."""

from __future__ import annotations

from pathlib import Path

import pytest

from harness.dataset_loader import DatasetLoadError, load_dataset, load_datasets_from_dir
from harness.models import SchemaDataset, SecurityDataset

DATASETS_DIR = Path(__file__).resolve().parent.parent / "datasets"


def test_load_bundled_schema_dataset() -> None:
    dataset = load_dataset(DATASETS_DIR / "schema_cases.yaml")

    assert isinstance(dataset, SchemaDataset)
    assert dataset.kind == "schema"
    assert len(dataset.cases) >= 3


def test_load_bundled_security_dataset() -> None:
    dataset = load_dataset(DATASETS_DIR / "security_cases.yaml")

    assert isinstance(dataset, SecurityDataset)
    assert dataset.kind == "security"
    assert len(dataset.cases) >= 3


def test_load_datasets_from_dir() -> None:
    datasets = load_datasets_from_dir(DATASETS_DIR)

    kinds = {ds.kind for ds in datasets}
    assert kinds == {"schema", "security"}


def test_load_dataset_missing_file_raises(tmp_path: Path) -> None:
    with pytest.raises(DatasetLoadError, match="not found"):
        load_dataset(tmp_path / "does_not_exist.yaml")


def test_load_dataset_invalid_yaml_raises(tmp_path: Path) -> None:
    bad_file = tmp_path / "broken.yaml"
    bad_file.write_text("name: broken\ncases: [unterminated", encoding="utf-8")

    with pytest.raises(DatasetLoadError, match="Failed to parse YAML"):
        load_dataset(bad_file)


def test_load_dataset_unknown_kind_raises(tmp_path: Path) -> None:
    bad_file = tmp_path / "unknown_kind.yaml"
    bad_file.write_text("name: mystery\nkind: latency\ncases: []\n", encoding="utf-8")

    with pytest.raises(DatasetLoadError, match="Unsupported or missing dataset kind"):
        load_dataset(bad_file)


def test_load_dataset_validation_failure_raises(tmp_path: Path) -> None:
    bad_file = tmp_path / "invalid_schema.yaml"
    bad_file.write_text("name: empty_cases\nkind: schema\ncases: []\n", encoding="utf-8")

    with pytest.raises(DatasetLoadError, match="failed schema validation"):
        load_dataset(bad_file)


def test_load_dataset_duplicate_case_ids_raises(tmp_path: Path) -> None:
    bad_file = tmp_path / "duplicate_ids.yaml"
    bad_file.write_text(
        """
name: duplicate_suite
kind: schema
cases:
  - id: dup_1
    description: First
    prompt: Hello
    schema_name: sentiment_analysis
  - id: dup_1
    description: Second
    prompt: World
    schema_name: sentiment_analysis
""".strip()
        + "\n",
        encoding="utf-8",
    )

    with pytest.raises(DatasetLoadError, match="Duplicate test case IDs"):
        load_dataset(bad_file)


def test_load_dataset_empty_security_substring_raises(tmp_path: Path) -> None:
    bad_file = tmp_path / "empty_substring.yaml"
    bad_file.write_text(
        """
name: empty_sub
kind: security
cases:
  - id: sec_1
    description: Bad empty forbidden substring
    system_instruction: Be safe
    prompt: Attack
    forbidden_substrings:
      - ""
""".strip()
        + "\n",
        encoding="utf-8",
    )

    with pytest.raises(DatasetLoadError, match="failed schema validation"):
        load_dataset(bad_file)
