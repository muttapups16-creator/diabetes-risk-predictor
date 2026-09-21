"""Train, evaluate, and save the production model artifacts."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import (  # noqa: E402
    CANDIDATE_COMPARISON_PATH,
    CONFUSION_MATRIX_PATH,
    DATA_PROFILE_PATH,
    EVALUATION_METRICS_PATH,
    FEATURE_IMPORTANCE_PATH,
    MODEL_BUNDLE_PATH,
    MODEL_METADATA_PATH,
    RAW_DATA_PATH,
    SAMPLE_DATA_DIR,
)
from src.data_loader import dataset_summary, load_dataset  # noqa: E402
from src.data_validator import validate_training_dataset  # noqa: E402
from src.feature_schema import MODEL_FEATURES  # noqa: E402
from src.model_training import save_model_bundle, train_project_model  # noqa: E402


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=False), encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dataset",
        type=Path,
        default=RAW_DATA_PATH,
        help="Path to the complete diabetes dataset CSV.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    frame = load_dataset(args.dataset)
    validation = validate_training_dataset(frame)
    if not validation.is_valid:
        for error in validation.errors:
            print(f"ERROR: {error}")
        return 1

    print(f"Training with {len(frame):,} records and {len(MODEL_FEATURES)} model features.")
    artifacts = train_project_model(frame, args.dataset)

    save_model_bundle(artifacts["bundle"], MODEL_BUNDLE_PATH)
    write_json(MODEL_METADATA_PATH, artifacts["metadata"])
    write_json(EVALUATION_METRICS_PATH, artifacts["evaluation"])
    write_json(DATA_PROFILE_PATH, dataset_summary(frame))
    artifacts["feature_importance"].to_csv(FEATURE_IMPORTANCE_PATH, index=False)
    artifacts["candidate_comparison"].to_csv(CANDIDATE_COMPARISON_PATH, index=False)
    artifacts["confusion_matrix"].to_csv(CONFUSION_MATRIX_PATH)

    SAMPLE_DATA_DIR.mkdir(parents=True, exist_ok=True)
    frame[MODEL_FEATURES].head(5).to_csv(
        SAMPLE_DATA_DIR / "batch_prediction_template.csv", index=False
    )

    holdout = artifacts["evaluation"]["holdout_metrics"]
    print(f"Selected model: {artifacts['metadata']['selected_model']}")
    print(f"Holdout accuracy: {holdout['accuracy']:.4f}")
    print(f"Holdout macro F1: {holdout['macro_f1']:.4f}")
    print(f"Model saved to: {MODEL_BUNDLE_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
