"""Shared test fixtures."""

from __future__ import annotations

import pandas as pd

from src.config import RAW_DATA_PATH
from src.data_loader import load_dataset
from src.feature_schema import MODEL_FEATURES


def full_dataset() -> pd.DataFrame:
    return load_dataset(RAW_DATA_PATH)


def prediction_rows(count: int = 3) -> pd.DataFrame:
    return full_dataset()[MODEL_FEATURES].head(count).copy()
