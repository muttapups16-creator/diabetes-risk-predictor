from __future__ import annotations

import json
import unittest

import pandas as pd

from src.config import (
    CANDIDATE_COMPARISON_PATH,
    CONFUSION_MATRIX_PATH,
    EVALUATION_METRICS_PATH,
    LEAKAGE_COLUMNS,
    MODEL_METADATA_PATH,
    RESPONSIBLE_USE_EXCLUSIONS,
)


class ModelArtifactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.metadata = json.loads(MODEL_METADATA_PATH.read_text(encoding="utf-8"))
        cls.evaluation = json.loads(EVALUATION_METRICS_PATH.read_text(encoding="utf-8"))

    def test_leakage_columns_are_excluded(self):
        features = set(self.metadata["model_features"])
        self.assertFalse(features & set(LEAKAGE_COLUMNS))

    def test_proxy_columns_are_excluded(self):
        features = set(self.metadata["model_features"])
        self.assertFalse(features & set(RESPONSIBLE_USE_EXCLUSIONS))

    def test_selected_model_has_strong_macro_f1(self):
        self.assertGreaterEqual(self.evaluation["holdout_metrics"]["macro_f1"], 0.80)

    def test_cross_validation_has_five_folds(self):
        self.assertEqual(self.evaluation["cross_validation"]["folds"], 5)
        self.assertEqual(len(self.evaluation["cross_validation"]["scores"]), 5)

    def test_candidate_comparison_contains_three_models(self):
        comparison = pd.read_csv(CANDIDATE_COMPARISON_PATH)
        self.assertEqual(len(comparison), 3)

    def test_confusion_matrix_matches_holdout_size(self):
        matrix = pd.read_csv(CONFUSION_MATRIX_PATH, index_col=0)
        self.assertEqual(int(matrix.to_numpy().sum()), 10_000)


if __name__ == "__main__":
    unittest.main()
