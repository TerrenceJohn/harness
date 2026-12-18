"""YAML evaluation dataset loader with Pydantic v2 validation."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from harness.models import SchemaDataset, SecurityDataset

DatasetType = SchemaDataset | SecurityDataset


class DatasetLoadError(ValueError):
    """Raised when a YAML dataset file cannot be read, parsed, or validated."""


def load_dataset(path: Path | str) -> DatasetType:
    """Load and validate a single YAML dataset file.

    Args:
        path: Path to a ``.yaml`` or ``.yml`` dataset file.

    Returns:
        A validated ``SchemaDataset`` or ``SecurityDataset``.

    Raises:
        DatasetLoadError: If the file is missing, invalid YAML, or fails validation.
    """
    dataset_path = Path(path)
    if not dataset_path.is_file():
        raise DatasetLoadError(f"Dataset file not found: {dataset_path}")

    try:
        raw_content = dataset_path.read_text(encoding="utf-8")
        data: Any = yaml.safe_load(raw_content)
    except (OSError, yaml.YAMLError) as exc:
        raise DatasetLoadError(f"Failed to parse YAML dataset '{dataset_path}': {exc}") from exc

    if not isinstance(data, dict):
        raise DatasetLoadError(
            f"Dataset '{dataset_path}' must contain a top-level YAML mapping"
        )

    kind = data.get("kind")
    try:
        if kind == "schema":
            return SchemaDataset.model_validate(data)
        if kind == "security":
            return SecurityDataset.model_validate(data)
    except ValidationError as exc:
        raise DatasetLoadError(
            f"Dataset '{dataset_path}' failed schema validation: {exc}"
        ) from exc

    raise DatasetLoadError(
        f"Unsupported or missing dataset kind in '{dataset_path}': {kind!r} "
        "(expected 'schema' or 'security')"
    )


def load_datasets_from_dir(directory: Path | str) -> list[DatasetType]:
    """Load and validate all ``*.yaml`` and ``*.yml`` dataset files in a directory."""
    dir_path = Path(directory)
    if not dir_path.is_dir():
        raise DatasetLoadError(f"Dataset directory not found: {dir_path}")

    yaml_files = sorted(
        p for p in dir_path.iterdir() if p.is_file() and p.suffix.lower() in {".yaml", ".yml"}
    )
    return [load_dataset(file_path) for file_path in yaml_files]
