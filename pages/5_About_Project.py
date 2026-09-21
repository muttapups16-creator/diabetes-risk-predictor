"""Dataset, license, architecture, and responsible-use information."""

from __future__ import annotations

import streamlit as st

from src.config import PROJECT_ROOT
from src.ui_helpers import apply_global_styles, render_medical_disclaimer


st.set_page_config(page_title="About Project", layout="wide")
apply_global_styles(PROJECT_ROOT / "assets" / "styles.css")
st.title("About the Project")
render_medical_disclaimer()

st.header("Purpose")
st.write(
    "This project demonstrates an end-to-end multiclass machine-learning workflow: "
    "data validation, missing-value handling, preprocessing, model comparison, "
    "evaluation, deployment, batch prediction, and responsible-use communication."
)

st.header("Dataset")
st.write(
    "The project uses the Diabetes Risk Prediction Dataset by Mobeen Fatima. It "
    "contains 50,000 synthetic records and is distributed under CC BY-SA 4.0."
)
st.link_button(
    "Open the Kaggle dataset page",
    "https://www.kaggle.com/datasets/mobeenfatimah/diabetes-risk-prediction-dataset-50k-patients",
)

st.header("Model design")
st.markdown(
    """
- Target: Low, Moderate, or High diabetes-risk category
- Inputs: 20 numeric and 13 categorical variables
- Missing values: median and most-frequent imputation
- Selected algorithm: histogram gradient boosting
- Selection metric: macro F1, supported by balanced accuracy and per-class recall
- Validation: stratified holdout evaluation and five-fold cross-validation
"""
)

st.header("Privacy")
st.write(
    "The bundled data is synthetic. The application does not intentionally save "
    "single-record form inputs or uploaded batch files. Deployment owners remain "
    "responsible for server logs, access controls, retention settings, and local laws."
)

st.header("License")
st.write(
    "Project code is provided under the MIT License. The dataset remains under "
    "CC BY-SA 4.0 and retains its original attribution."
)
