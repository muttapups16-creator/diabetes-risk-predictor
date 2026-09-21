from __future__ import annotations

import unittest

import numpy as np

from src.preprocessing import (
    build_linear_preprocessor,
    build_tree_preprocessor,
    transformed_categorical_mask,
)
from tests.helpers import prediction_rows


class PreprocessingTests(unittest.TestCase):
    def test_tree_preprocessor_outputs_one_column_per_feature(self):
        frame = prediction_rows(200)
        transformed = build_tree_preprocessor().fit_transform(frame)
        self.assertEqual(transformed.shape, (200, 33))

    def test_tree_preprocessor_imputes_missing_values(self):
        frame = prediction_rows(200)
        frame.loc[frame.index[0], "Age"] = np.nan
        frame.loc[frame.index[1], "Medication_Adherence"] = np.nan
        transformed = build_tree_preprocessor().fit_transform(frame)
        self.assertFalse(np.isnan(transformed).any())

    def test_linear_preprocessor_expands_categories(self):
        frame = prediction_rows(300)
        transformed = build_linear_preprocessor().fit_transform(frame)
        self.assertEqual(transformed.shape[0], 300)
        self.assertGreater(transformed.shape[1], 33)

    def test_categorical_mask_matches_tree_output(self):
        self.assertEqual(len(transformed_categorical_mask()), 33)
        self.assertEqual(sum(transformed_categorical_mask()), 13)


if __name__ == "__main__":
    unittest.main()
