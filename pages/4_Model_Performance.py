"""Model evaluation and transparency page."""

from __future__ import annotations

import json

import pandas as pd
import streamlit as st

from src.config import (
    CANDIDATE_COMPARISON_PATH,
    CONFUSION_MATRIX_PATH,
    EVALUATION_METRICS_PATH,
    FEATURE_IMPORTANCE_PATH,
    MODEL_METADATA_PATH,
    PROJECT_ROOT,
)
from src.ui_helpers import apply_global_styles, render_medical_disclaimer
from src.visualization import confusion_matrix_figure


st.set_page_config(page_title="Model Performance", layout="wide")
apply_global_styles(PROJECT_ROOT / "assets" / "styles.css")
st.title("Model Performance")
render_medical_disclaimer()

evaluation = json.loads(EVALUATION_METRICS_PATH.read_text(encoding="utf-8"))
metadata = json.loads(MODEL_METADATA_PATH.read_text(encoding="utf-8"))
metrics = evaluation["holdout_metrics"]

st.write(f"Selected model: **{evaluation['selected_model']}**")
first, second, third, fourth = st.columns(4)
first.metric("Accuracy", f"{metrics['accuracy']:.1%}")
second.metric("Balanced accuracy", f"{metrics['balanced_accuracy']:.1%}")
third.metric("Macro F1", f"{metrics['macro_f1']:.1%}")
fourth.metric("High-risk recall", f"{metrics['classification_report']['High']['recall']:.1%}")

st.caption(
    f"Evaluation used {evaluation['holdout_records']:,} held-out records. The production "
    "model was then refitted on all 50,000 records."
)

left, right = st.columns(2)
with left:
    matrix = pd.read_csv(CONFUSION_MATRIX_PATH, index_col=0)
    st.pyplot(confusion_matrix_figure(matrix), clear_figure=True)
with right:
    report = pd.DataFrame(metrics["classification_report"]).transpose()
    st.subheader("Classification report")
    st.dataframe(report.round(4), width="stretch")

st.subheader("Candidate comparison")
comparison = pd.read_csv(CANDIDATE_COMPARISON_PATH)
st.dataframe(comparison.round(4), width="stretch")

st.subheader("Five-fold cross-validation")
cross_validation = evaluation["cross_validation"]
cv_frame = pd.DataFrame(cross_validation["scores"])
st.dataframe(cv_frame.round(4), width="stretch")
st.write(
    f"Mean macro F1: **{cross_validation['mean_macro_f1']:.3f}** "
    f"(standard deviation {cross_validation['std_macro_f1']:.3f})"
)

st.subheader("Permutation feature importance")
importance = pd.read_csv(FEATURE_IMPORTANCE_PATH).head(15)
st.bar_chart(importance.set_index("feature")["importance_mean"])
st.caption(
    "Importance measures the average reduction in macro F1 after one feature is shuffled. "
    "It does not establish causation."
)

st.subheader("Model safeguards and limitations")
st.markdown(
    f"""
- The identifier and three target-derived leakage fields were excluded.
- Country, work type, and residence type were excluded to reduce unnecessary proxy variables.
- The `Low` class contains only {metadata['class_distribution']['Low']:,} records and remains the hardest class to estimate.
- The source data is synthetic and does not represent clinical validation or real-world prevalence.
- Predictions must not be used for diagnosis, treatment, screening, insurance, employment, or access decisions.
"""
)
