from __future__ import annotations

import unittest

import pandas as pd

from src.batch_prediction import csv_download_bytes, run_batch_prediction
from src.config import MODEL_BUNDLE_PATH
from src.predictor import load_model_bundle
from tests.helpers import prediction_rows


class BatchPredictionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = load_model_bundle(MODEL_BUNDLE_PATH)

    def test_batch_adds_probability_columns(self):
        result, warnings = run_batch_prediction(prediction_rows(4), self.bundle)
        self.assertEqual(len(result), 4)
        self.assertIn("Probability_Low", result.columns)
        self.assertIn("Probability_Moderate", result.columns)
        self.assertIn("Probability_High", result.columns)
        self.assertIsInstance(warnings, list)

    def test_csv_download_is_readable(self):
        result, _ = run_batch_prediction(prediction_rows(2), self.bundle)
        payload = csv_download_bytes(result)
        restored = pd.read_csv(pd.io.common.BytesIO(payload))
        self.assertEqual(len(restored), 2)
        self.assertIn("Predicted_Diabetes_Risk", restored.columns)


if __name__ == "__main__":
    unittest.main()
