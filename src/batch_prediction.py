"""Batch prediction workflow."""

from __future__ import annotations

import pandas as pd

from src.predictor import predict_frame


def run_batch_prediction(
    frame: pd.DataFrame, bundle: dict
) -> tuple[pd.DataFrame, list[str]]:
    """Return predictions plus non-blocking validation warnings."""

    result, report = predict_frame(frame, bundle)
    return result, report.warnings


def csv_download_bytes(frame: pd.DataFrame) -> bytes:
    """Serialize prediction results for Streamlit download."""

    return frame.to_csv(index=False).encode("utf-8")
