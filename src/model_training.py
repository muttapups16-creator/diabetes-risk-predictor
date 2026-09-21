"""Candidate comparison, cross-validation, and final model training."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.base import clone
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline

from src.config import (
    LEAKAGE_COLUMNS,
    MODEL_VERSION,
    RANDOM_STATE,
    RESPONSIBLE_USE_EXCLUSIONS,
    RISK_ORDER,
    TARGET_COLUMN,
    TEST_SIZE,
)
from src.feature_schema import CATEGORICAL_FEATURES, MODEL_FEATURES, NUMERIC_FEATURES
from src.model_evaluation import comparison_row, evaluate_model
from src.preprocessing import (
    build_linear_preprocessor,
    build_tree_preprocessor,
    transformed_categorical_mask,
)


CUSTOM_CLASS_WEIGHTS = {"High": 0.5, "Moderate": 1.3, "Low": 20.0}


@dataclass
class Candidate:
    name: str
    pipeline: Pipeline
    use_custom_sample_weights: bool = False


def build_candidates() -> list[Candidate]:
    """Create unfitted, leakage-safe candidate pipelines."""

    return [
        Candidate(
            "Logistic Regression",
            Pipeline(
                [
                    ("preprocessor", build_linear_preprocessor()),
                    (
                        "model",
                        LogisticRegression(
                            max_iter=1_000,
                            class_weight="balanced",
                            random_state=RANDOM_STATE,
                        ),
                    ),
                ]
            ),
        ),
        Candidate(
            "Random Forest",
            Pipeline(
                [
                    ("preprocessor", build_tree_preprocessor()),
                    (
                        "model",
                        RandomForestClassifier(
                            n_estimators=200,
                            max_depth=18,
                            min_samples_leaf=2,
                            class_weight="balanced_subsample",
                            n_jobs=-1,
                            random_state=RANDOM_STATE,
                        ),
                    ),
                ]
            ),
        ),
        Candidate(
            "Histogram Gradient Boosting",
            Pipeline(
                [
                    ("preprocessor", build_tree_preprocessor()),
                    (
                        "model",
                        HistGradientBoostingClassifier(
                            max_iter=220,
                            learning_rate=0.07,
                            max_leaf_nodes=31,
                            min_samples_leaf=25,
                            l2_regularization=0.3,
                            categorical_features=transformed_categorical_mask(),
                            random_state=RANDOM_STATE,
                        ),
                    ),
                ]
            ),
            use_custom_sample_weights=True,
        ),
    ]


def sample_weights(target: pd.Series) -> np.ndarray:
    """Return explicit weights that improve minority-class learning."""

    return target.map(CUSTOM_CLASS_WEIGHTS).astype(float).to_numpy()


def fit_candidate(candidate: Candidate, features: pd.DataFrame, target: pd.Series) -> Pipeline:
    """Fit a candidate, including its optional label-based sample weights."""

    model = clone(candidate.pipeline)
    if candidate.use_custom_sample_weights:
        model.fit(features, target, model__sample_weight=sample_weights(target))
    else:
        model.fit(features, target)
    return model


def compare_candidates(
    train_features: pd.DataFrame,
    test_features: pd.DataFrame,
    train_target: pd.Series,
    test_target: pd.Series,
) -> tuple[Candidate, Pipeline, list[dict[str, Any]], dict[str, dict[str, Any]]]:
    """Train candidates and choose the highest macro-F1 model."""

    candidate_rows: list[dict[str, Any]] = []
    all_metrics: dict[str, dict[str, Any]] = {}
    fitted_models: dict[str, Pipeline] = {}
    definitions = build_candidates()

    for candidate in definitions:
        fitted = fit_candidate(candidate, train_features, train_target)
        metrics = evaluate_model(fitted, test_features, test_target)
        candidate_rows.append(comparison_row(candidate.name, metrics))
        all_metrics[candidate.name] = metrics
        fitted_models[candidate.name] = fitted

    candidate_rows.sort(
        key=lambda row: (row["macro_f1"], row["balanced_accuracy"]), reverse=True
    )
    winner_name = candidate_rows[0]["model"]
    winner_definition = next(item for item in definitions if item.name == winner_name)
    return winner_definition, fitted_models[winner_name], candidate_rows, all_metrics


def cross_validate_candidate(
    candidate: Candidate,
    features: pd.DataFrame,
    target: pd.Series,
    folds: int = 5,
) -> dict[str, Any]:
    """Run stratified cross-validation on the selected candidate."""

    splitter = StratifiedKFold(n_splits=folds, shuffle=True, random_state=RANDOM_STATE)
    fold_rows: list[dict[str, float]] = []
    for train_indices, validation_indices in splitter.split(features, target):
        x_train = features.iloc[train_indices]
        x_valid = features.iloc[validation_indices]
        y_train = target.iloc[train_indices]
        y_valid = target.iloc[validation_indices]
        fitted = fit_candidate(candidate, x_train, y_train)
        metrics = evaluate_model(fitted, x_valid, y_valid)
        fold_rows.append(
            {
                "accuracy": metrics["accuracy"],
                "balanced_accuracy": metrics["balanced_accuracy"],
                "macro_f1": metrics["macro_f1"],
                "weighted_f1": metrics["weighted_f1"],
            }
        )

    result: dict[str, Any] = {"folds": folds, "scores": fold_rows}
    for metric in ["accuracy", "balanced_accuracy", "macro_f1", "weighted_f1"]:
        values = np.array([row[metric] for row in fold_rows])
        result[f"mean_{metric}"] = float(values.mean())
        result[f"std_{metric}"] = float(values.std(ddof=0))
    return result


def calculate_feature_importance(
    fitted_model: Pipeline,
    test_features: pd.DataFrame,
    test_target: pd.Series,
) -> pd.DataFrame:
    """Calculate model-agnostic permutation importance on raw features."""

    result = permutation_importance(
        fitted_model,
        test_features,
        test_target,
        scoring="f1_macro",
        n_repeats=3,
        random_state=RANDOM_STATE,
        n_jobs=-1,
    )
    return (
        pd.DataFrame(
            {
                "feature": MODEL_FEATURES,
                "importance_mean": result.importances_mean,
                "importance_std": result.importances_std,
            }
        )
        .sort_values("importance_mean", ascending=False)
        .reset_index(drop=True)
    )


def feature_profile(frame: pd.DataFrame) -> dict[str, Any]:
    """Build input defaults and data-derived validation ranges."""

    numeric: dict[str, Any] = {}
    for column in NUMERIC_FEATURES:
        series = pd.to_numeric(frame[column], errors="coerce")
        numeric[column] = {
            "min": float(series.min()),
            "max": float(series.max()),
            "median": float(series.median()),
            "missing": int(series.isna().sum()),
        }
    categorical: dict[str, Any] = {}
    for column in CATEGORICAL_FEATURES:
        counts = frame[column].value_counts(dropna=True)
        categorical[column] = {
            "categories": sorted(str(value) for value in counts.index.tolist()),
            "mode": str(counts.index[0]),
            "missing": int(frame[column].isna().sum()),
        }
    return {"numeric": numeric, "categorical": categorical}


def file_sha256(path: str | Path) -> str:
    digest = sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def train_project_model(frame: pd.DataFrame, dataset_path: str | Path) -> dict[str, Any]:
    """Run comparison, evaluation, cross-validation, and full-data refit."""

    features = frame[MODEL_FEATURES].copy()
    target = frame[TARGET_COLUMN].astype(str)
    x_train, x_test, y_train, y_test = train_test_split(
        features,
        target,
        test_size=TEST_SIZE,
        stratify=target,
        random_state=RANDOM_STATE,
    )

    winner, fitted_winner, comparison, all_candidate_metrics = compare_candidates(
        x_train, x_test, y_train, y_test
    )
    holdout_metrics = all_candidate_metrics[winner.name]
    cross_validation = cross_validate_candidate(winner, features, target, folds=5)
    importance = calculate_feature_importance(fitted_winner, x_test, y_test)

    final_model = fit_candidate(winner, features, target)
    trained_at = datetime.now(timezone.utc).isoformat()
    metadata = {
        "project": "Diabetes Risk Prediction and Analytics",
        "model_version": MODEL_VERSION,
        "selected_model": winner.name,
        "trained_at_utc": trained_at,
        "python_compatibility": ">=3.11",
        "scikit_learn_version": sklearn.__version__,
        "dataset_rows": int(len(frame)),
        "dataset_columns": int(len(frame.columns)),
        "dataset_sha256": file_sha256(dataset_path),
        "target_column": TARGET_COLUMN,
        "risk_order": RISK_ORDER,
        "model_features": MODEL_FEATURES,
        "numeric_features": NUMERIC_FEATURES,
        "categorical_features": CATEGORICAL_FEATURES,
        "excluded_identifier_columns": ["Patient_ID"],
        "excluded_leakage_columns": LEAKAGE_COLUMNS,
        "excluded_responsible_use_columns": RESPONSIBLE_USE_EXCLUSIONS,
        "feature_profile": feature_profile(frame),
        "class_distribution": {
            str(key): int(value) for key, value in target.value_counts().items()
        },
        "custom_sample_weights": CUSTOM_CLASS_WEIGHTS,
        "medical_use_warning": (
            "Synthetic educational model. Not validated for diagnosis, treatment, "
            "screening, or clinical decision-making."
        ),
    }
    evaluation = {
        "selected_model": winner.name,
        "selection_metric": "macro_f1",
        "holdout_fraction": TEST_SIZE,
        "holdout_records": int(len(x_test)),
        "training_records": int(len(x_train)),
        "holdout_metrics": holdout_metrics,
        "cross_validation": cross_validation,
        "candidate_comparison": comparison,
    }
    bundle = {
        "pipeline": final_model,
        "metadata": metadata,
        "class_names": [str(value) for value in final_model.classes_],
    }
    return {
        "bundle": bundle,
        "metadata": metadata,
        "evaluation": evaluation,
        "feature_importance": importance,
        "candidate_comparison": pd.DataFrame(comparison),
        "confusion_matrix": pd.DataFrame(
            holdout_metrics["confusion_matrix"], index=RISK_ORDER, columns=RISK_ORDER
        ),
    }


def save_model_bundle(bundle: dict[str, Any], path: str | Path) -> None:
    """Persist a trained model bundle."""

    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, output, compress=3)
