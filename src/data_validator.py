"""Validation for training data and prediction inputs."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from src.config import RISK_ORDER, TARGET_COLUMN
from src.feature_schema import CATEGORICAL_FEATURES, MODEL_FEATURES, NUMERIC_FEATURES


@dataclass
class ValidationReport:
    """Structured validation result."""

    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    cleaned_data: pd.DataFrame | None = None

    @property
    def is_valid(self) -> bool:
        return not self.errors


def validate_training_dataset(frame: pd.DataFrame) -> ValidationReport:
    """Validate the columns and target needed for model training."""

    report = ValidationReport(cleaned_data=frame.copy())
    required = MODEL_FEATURES + [TARGET_COLUMN]
    missing = [column for column in required if column not in frame.columns]
    if missing:
        report.errors.append("Missing required columns: " + ", ".join(missing))
        return report

    if frame.empty:
        report.errors.append("The training dataset contains no records.")
    if frame.duplicated().any():
        report.warnings.append(f"The dataset contains {int(frame.duplicated().sum())} duplicate rows.")
    if frame[TARGET_COLUMN].isna().any():
        report.errors.append("The target column contains missing values.")

    unexpected_targets = sorted(set(frame[TARGET_COLUMN].dropna().astype(str)) - set(RISK_ORDER))
    if unexpected_targets:
        report.errors.append("Unexpected target values: " + ", ".join(unexpected_targets))
    missing_targets = sorted(set(RISK_ORDER) - set(frame[TARGET_COLUMN].dropna().astype(str)))
    if missing_targets:
        report.errors.append("Target classes not represented: " + ", ".join(missing_targets))

    for column in NUMERIC_FEATURES:
        converted = pd.to_numeric(frame[column], errors="coerce")
        invalid = converted.isna() & frame[column].notna()
        if invalid.any():
            report.errors.append(
                f"{column} contains {int(invalid.sum())} non-numeric value(s)."
            )
        if converted.notna().sum() == 0:
            report.errors.append(f"{column} contains no usable numeric values.")

    for column in CATEGORICAL_FEATURES:
        if frame[column].notna().sum() == 0:
            report.errors.append(f"{column} contains no usable categorical values.")

    return report


def validate_prediction_frame(
    frame: pd.DataFrame,
    metadata: dict[str, Any],
) -> ValidationReport:
    """Validate and align a single or batch prediction frame."""

    report = ValidationReport()
    if frame.empty:
        report.errors.append("The prediction file contains no records.")
        return report

    expected = metadata.get("model_features", MODEL_FEATURES)
    missing = [column for column in expected if column not in frame.columns]
    if missing:
        report.errors.append("Missing required columns: " + ", ".join(missing))
        return report

    cleaned = frame.copy()
    for column in metadata.get("numeric_features", NUMERIC_FEATURES):
        original = cleaned[column]
        converted = pd.to_numeric(original, errors="coerce")
        invalid = converted.isna() & original.notna()
        if invalid.any():
            report.errors.append(
                f"{column} contains {int(invalid.sum())} non-numeric value(s)."
            )
        cleaned[column] = converted

        profile = metadata.get("feature_profile", {}).get("numeric", {}).get(column, {})
        if profile and converted.notna().any():
            below = converted < profile.get("min", float("-inf"))
            above = converted > profile.get("max", float("inf"))
            outside_count = int((below | above).sum())
            if outside_count:
                report.warnings.append(
                    f"{column}: {outside_count} value(s) fall outside the training-data range."
                )

    for column in metadata.get("categorical_features", CATEGORICAL_FEATURES):
        known = set(
            metadata.get("feature_profile", {})
            .get("categorical", {})
            .get(column, {})
            .get("categories", [])
        )
        observed = set(cleaned[column].dropna().astype(str).unique())
        unknown = sorted(observed - known) if known else []
        if unknown:
            report.warnings.append(
                f"{column} contains unseen category value(s): {', '.join(unknown)}."
            )

    report.cleaned_data = cleaned[expected].copy()
    return report
