"""CSV batch prediction page."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.batch_prediction import csv_download_bytes, run_batch_prediction
from src.config import MODEL_BUNDLE_PATH, PROJECT_ROOT, SAMPLE_DATA_DIR
from src.predictor import load_model_bundle
from src.ui_helpers import apply_global_styles, render_medical_disclaimer


st.set_page_config(page_title="Batch Prediction", layout="wide")
apply_global_styles(PROJECT_ROOT / "assets" / "styles.css")
st.title("Batch Prediction")
st.write("Upload multiple example records and download model predictions as CSV.")
render_medical_disclaimer()


@st.cache_resource
def get_bundle():
    return load_model_bundle(MODEL_BUNDLE_PATH)


template_path = SAMPLE_DATA_DIR / "batch_prediction_template.csv"
if template_path.exists():
    st.download_button(
        "Download input template",
        data=template_path.read_bytes(),
        file_name="batch_prediction_template.csv",
        mime="text/csv",
    )

uploaded = st.file_uploader("Choose a CSV file", type=["csv"])
if uploaded is not None:
    try:
        input_data = pd.read_csv(uploaded)
    except Exception as error:
        st.error(f"The CSV file could not be read: {error}")
        st.stop()

    st.subheader("Input preview")
    st.dataframe(input_data.head(50), width="stretch")
    if st.button("Run batch prediction", type="primary"):
        try:
            predictions, warnings = run_batch_prediction(input_data, get_bundle())
        except ValueError as error:
            st.error(str(error))
        else:
            for warning in warnings:
                st.warning(warning)
            st.subheader("Prediction summary")
            summary = predictions["Predicted_Diabetes_Risk"].value_counts()
            st.bar_chart(summary)
            st.dataframe(predictions.head(100), width="stretch")
            st.download_button(
                "Download prediction results",
                data=csv_download_bytes(predictions),
                file_name="diabetes_risk_predictions.csv",
                mime="text/csv",
            )
