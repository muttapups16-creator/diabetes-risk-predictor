"""Dataset loading and summary helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from src.config import TARGET_COLUMN


def load_dataset(path: str | Path) -> pd.DataFrame:
    """Load a CSV dataset and reject an empty file."""

    csv_path = Path(path)
    if not csv_path.exists():
        raise FileNotFoundError(f"Dataset not found: {csv_path}")
    frame = pd.read_csv(csv_path)
    if frame.empty:
        raise ValueError("The dataset contains no records.")
    return frame


def dataset_summary(frame: pd.DataFrame) -> dict[str, Any]:
    """Return a JSON-friendly dataset profile."""

    target_counts = (
        frame[TARGET_COLUMN].value_counts(dropna=False).to_dict()
        if TARGET_COLUMN in frame.columns
        else {}
    )
    return {
        "rows": int(len(frame)),
        "columns": int(len(frame.columns)),
        "duplicate_rows": int(frame.duplicated().sum()),
        "missing_cells": int(frame.isna().sum().sum()),
        "missing_by_column": {
            column: int(count)
            for column, count in frame.isna().sum().items()
            if count > 0
        },
        "target_distribution": {str(key): int(value) for key, value in target_counts.items()},
    }


def filtered_dataset(
    frame: pd.DataFrame,
    genders: list[str] | None = None,
    countries: list[str] | None = None,
    risk_levels: list[str] | None = None,
) -> pd.DataFrame:
    """Apply optional dashboard filters without mutating the source frame."""

    result = frame.copy()
    if genders:
        result = result[result["Gender"].isin(genders)]
    if countries:
        result = result[result["Country"].isin(countries)]
    if risk_levels:
        result = result[result[TARGET_COLUMN].isin(risk_levels)]
    return result
