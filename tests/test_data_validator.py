from __future__ import annotations

import json
import unittest

import pandas as pd

from src.config import MODEL_METADATA_PATH
from src.data_validator import validate_prediction_frame, validate_training_dataset
from src.feature_schema import MODEL_FEATURES
from tests.helpers import full_dataset, prediction_rows


class DataValidatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frame = full_dataset()
        cls.metadata = json.loads(MODEL_METADATA_PATH.read_text(encoding="utf-8"))

    def test_complete_training_data_is_valid(self):
        report = validate_training_dataset(self.frame)
        self.assertTrue(report.is_valid)

    def test_missing_training_column_is_invalid(self):
        report = validate_training_dataset(self.frame.drop(columns=[MODEL_FEATURES[0]]))
        self.assertFalse(report.is_valid)
        self.assertIn(MODEL_FEATURES[0], report.errors[0])

    def test_missing_target_class_is_invalid(self):
        reduced = self.frame[self.frame["Diabetes_Risk"] != "Low"]
        report = validate_training_dataset(reduced)
        self.assertFalse(report.is_valid)
        self.assertTrue(any("Low" in error for error in report.errors))

    def test_non_numeric_training_value_is_invalid(self):
        changed = self.frame.head(10).copy()
        changed["BMI"] = changed["BMI"].astype(object)
        changed.loc[changed.index[0], "BMI"] = "invalid"
        report = validate_training_dataset(changed)
        self.assertFalse(report.is_valid)
        self.assertTrue(any("BMI" in error for error in report.errors))

    def test_valid_prediction_frame(self):
        report = validate_prediction_frame(prediction_rows(), self.metadata)
        self.assertTrue(report.is_valid)
        self.assertEqual(list(report.cleaned_data.columns), MODEL_FEATURES)

    def test_empty_prediction_frame_is_invalid(self):
        report = validate_prediction_frame(pd.DataFrame(), self.metadata)
        self.assertFalse(report.is_valid)

    def test_missing_prediction_column_is_invalid(self):
        frame = prediction_rows().drop(columns=["Age"])
        report = validate_prediction_frame(frame, self.metadata)
        self.assertFalse(report.is_valid)
        self.assertTrue(any("Age" in error for error in report.errors))

    def test_unknown_category_is_warning_not_error(self):
        frame = prediction_rows(1)
        frame.loc[frame.index[0], "Diet_Quality"] = "Unknown Category"
        report = validate_prediction_frame(frame, self.metadata)
        self.assertTrue(report.is_valid)
        self.assertTrue(any("Diet_Quality" in warning for warning in report.warnings))

    def test_out_of_range_value_generates_warning(self):
        frame = prediction_rows(1)
        frame.loc[frame.index[0], "Age"] = 150
        report = validate_prediction_frame(frame, self.metadata)
        self.assertTrue(report.is_valid)
        self.assertTrue(any("Age" in warning for warning in report.warnings))


if __name__ == "__main__":
    unittest.main()
