"""Home page for the Diabetes Risk Prediction and Analytics application."""

from __future__ import annotations

import streamlit as st

from src.config import PROJECT_ROOT, RAW_DATA_PATH
from src.data_loader import load_dataset
from src.risk_messages import MEDICAL_DISCLAIMER
from src.ui_helpers import apply_global_styles


st.set_page_config(
    page_title="Diabetes Risk Prediction",
    page_icon=None,
    layout="wide",
)
apply_global_styles(PROJECT_ROOT / "assets" / "styles.css")

st.title("Diabetes Risk Prediction and Analytics")
st.write(
    "Explore a synthetic healthcare dataset, review model performance, and run "
    "educational single-record or batch diabetes-risk predictions."
)

if RAW_DATA_PATH.exists():
    data = load_dataset(RAW_DATA_PATH)
    left, middle, right = st.columns(3)
    left.metric("Patient records", f"{len(data):,}")
    middle.metric("Dataset features", f"{len(data.columns) - 1}")
    right.metric("Risk classes", f"{data['Diabetes_Risk'].nunique()}")

st.warning(MEDICAL_DISCLAIMER)

st.header("Application sections")
sections = [
    ("Data Dashboard", "Explore patterns, distributions, missing values, and risk categories."),
    ("Risk Assessment", "Enter one synthetic or example record and view model probabilities."),
    ("Batch Prediction", "Upload a compatible CSV and download prediction results."),
    ("Model Performance", "Review evaluation metrics, confusion matrix, and feature importance."),
    ("About Project", "Read the dataset, model, license, privacy, and responsible-use notes."),
]
for title, description in sections:
    st.subheader(title)
    st.write(description)

st.header("Recommended workflow")
st.markdown(
    """
1. Start with the **Data Dashboard** to understand the synthetic dataset.
2. Open **Model Performance** to review class imbalance and evaluation results.
3. Use **Risk Assessment** for one educational example.
4. Use **Batch Prediction** for a correctly structured CSV file.
"""
)
