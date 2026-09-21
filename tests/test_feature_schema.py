from __future__ import annotations

import unittest

from src.feature_schema import (
    CATEGORICAL_FEATURES,
    FEATURE_GROUPS,
    MODEL_FEATURES,
    NUMERIC_FEATURES,
    display_label,
)


class FeatureSchemaTests(unittest.TestCase):
    def test_model_feature_count(self):
        self.assertEqual(len(MODEL_FEATURES), 33)

    def test_numeric_and_categorical_features_do_not_overlap(self):
        self.assertFalse(set(NUMERIC_FEATURES) & set(CATEGORICAL_FEATURES))

    def test_groups_cover_every_feature_once(self):
        grouped = [feature for features in FEATURE_GROUPS.values() for feature in features]
        self.assertCountEqual(grouped, MODEL_FEATURES)
        self.assertEqual(len(grouped), len(set(grouped)))

    def test_display_label_includes_unit(self):
        self.assertIn("mg/dL", display_label("Blood_Glucose"))


if __name__ == "__main__":
    unittest.main()
