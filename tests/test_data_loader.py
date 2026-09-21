from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.config import RAW_DATA_PATH
from src.data_loader import dataset_summary, filtered_dataset, load_dataset
from tests.helpers import full_dataset


class DataLoaderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frame = full_dataset()

    def test_loads_complete_dataset(self):
        self.assertEqual(self.frame.shape, (50_000, 41))

    def test_missing_file_raises(self):
        with self.assertRaises(FileNotFoundError):
            load_dataset(RAW_DATA_PATH.parent / "missing.csv")

    def test_empty_csv_raises(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "empty.csv"
            path.write_text("Age,Gender\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_dataset(path)

    def test_summary_matches_source(self):
        summary = dataset_summary(self.frame)
        self.assertEqual(summary["rows"], 50_000)
        self.assertEqual(summary["duplicate_rows"], 0)
        self.assertEqual(sum(summary["target_distribution"].values()), 50_000)

    def test_filter_does_not_mutate_source(self):
        original_rows = len(self.frame)
        result = filtered_dataset(self.frame, genders=["Female"], risk_levels=["Low"])
        self.assertTrue((result["Gender"] == "Female").all())
        self.assertTrue((result["Diabetes_Risk"] == "Low").all())
        self.assertEqual(len(self.frame), original_rows)


if __name__ == "__main__":
    unittest.main()
