"""Prediction API used by the Streamlit pages and tests."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

import joblib
import pandas as pd

from src.config import RISK_ORDER
from src.data_validator import ValidationReport, validate_prediction_frame


def load_model_bundle(path: str | Path) -> dict[str, Any]:
    """Load and validate a serialized model bundle."""

    model_path = Path(path)
    if not model_path.exists():
        raise FileNotFoundError(f"Model bundle not found: {model_path}")
    bundle = joblib.load(model_path)
    if not isinstance(bundle, dict) or "pipeline" not in bundle or "metadata" not in bundle:
        raise ValueError("The model bundle is missing required objects.")
    return bundle


def predict_frame(
    frame: pd.DataFrame,
    bundle: dict[str, Any],
) -> tuple[pd.DataFrame, ValidationReport]:
    """Predict risk classes and probabilities for one or more rows."""

    report = validate_prediction_frame(frame, bundle["metadata"])
    if not report.is_valid or report.cleaned_data is None:
        raise ValueError("; ".join(report.errors))

    pipeline = bundle["pipeline"]
    predictions = pipeline.predict(report.cleaned_data)
    probabilities = pipeline.predict_proba(report.cleaned_data)
    classes = [str(value) for value in pipeline.classes_]

    result = frame.copy()
    result["Predicted_Diabetes_Risk"] = predictions
    probability_map = {name: probabilities[:, index] for index, name in enumerate(classes)}
    for risk in RISK_ORDER:
        values = probability_map.get(risk)
        result[f"Probability_{risk}"] = values if values is not None else 0.0
    return result, report


def predict_single(values: Mapping[str, Any], bundle: dict[str, Any]) -> dict[str, Any]:
    """Predict one record and return a compact result."""

    result, report = predict_frame(pd.DataFrame([dict(values)]), bundle)
    row = result.iloc[0]
    return {
        "risk": str(row["Predicted_Diabetes_Risk"]),
        "probabilities": {
            risk: float(row[f"Probability_{risk}"]) for risk in RISK_ORDER
        },
        "warnings": report.warnings,
    }
