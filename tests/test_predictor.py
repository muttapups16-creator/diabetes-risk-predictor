from __future__ import annotations

import unittest

from src.config import MODEL_BUNDLE_PATH, RISK_ORDER
from src.predictor import load_model_bundle, predict_frame, predict_single
from tests.helpers import prediction_rows


class PredictorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = load_model_bundle(MODEL_BUNDLE_PATH)

    def test_bundle_contains_pipeline_and_metadata(self):
        self.assertIn("pipeline", self.bundle)
        self.assertIn("metadata", self.bundle)

    def test_single_prediction_has_valid_class(self):
        values = prediction_rows(1).iloc[0].to_dict()
        result = predict_single(values, self.bundle)
        self.assertIn(result["risk"], RISK_ORDER)

    def test_single_probabilities_sum_to_one(self):
        values = prediction_rows(1).iloc[0].to_dict()
        result = predict_single(values, self.bundle)
        self.assertAlmostEqual(sum(result["probabilities"].values()), 1.0, places=6)

    def test_frame_prediction_preserves_row_count(self):
        frame = prediction_rows(5)
        result, report = predict_frame(frame, self.bundle)
        self.assertTrue(report.is_valid)
        self.assertEqual(len(result), 5)
        self.assertIn("Predicted_Diabetes_Risk", result.columns)

    def test_frame_prediction_does_not_mutate_input(self):
        frame = prediction_rows(3)
        original_columns = list(frame.columns)
        predict_frame(frame, self.bundle)
        self.assertEqual(list(frame.columns), original_columns)

    def test_missing_feature_raises_clear_error(self):
        frame = prediction_rows(1).drop(columns=["Age"])
        with self.assertRaisesRegex(ValueError, "Age"):
            predict_frame(frame, self.bundle)


if __name__ == "__main__":
    unittest.main()
