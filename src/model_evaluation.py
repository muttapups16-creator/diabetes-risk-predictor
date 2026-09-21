"""Model evaluation helpers."""

from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)

from src.config import RISK_ORDER


def _python_value(value: Any) -> Any:
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    return value


def evaluate_model(model: Any, features: Any, target: Any) -> dict[str, Any]:
    """Evaluate a fitted classifier with multiclass and class-specific metrics."""

    predictions = model.predict(features)
    report = classification_report(
        target,
        predictions,
        labels=RISK_ORDER,
        output_dict=True,
        zero_division=0,
    )
    serializable_report = {
        str(key): {str(k): _python_value(v) for k, v in value.items()}
        if isinstance(value, dict)
        else _python_value(value)
        for key, value in report.items()
    }
    return {
        "accuracy": float(accuracy_score(target, predictions)),
        "balanced_accuracy": float(balanced_accuracy_score(target, predictions)),
        "macro_f1": float(f1_score(target, predictions, average="macro")),
        "weighted_f1": float(f1_score(target, predictions, average="weighted")),
        "classification_report": serializable_report,
        "confusion_matrix": confusion_matrix(
            target, predictions, labels=RISK_ORDER
        ).astype(int).tolist(),
        "labels": RISK_ORDER,
    }


def comparison_row(name: str, metrics: dict[str, Any]) -> dict[str, Any]:
    """Flatten key metrics for model comparison."""

    report = metrics["classification_report"]
    return {
        "model": name,
        "accuracy": metrics["accuracy"],
        "balanced_accuracy": metrics["balanced_accuracy"],
        "macro_f1": metrics["macro_f1"],
        "weighted_f1": metrics["weighted_f1"],
        "low_recall": report["Low"]["recall"],
        "moderate_recall": report["Moderate"]["recall"],
        "high_recall": report["High"]["recall"],
    }
