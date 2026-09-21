"""Interactive exploratory dashboard."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.config import PROJECT_ROOT, RAW_DATA_PATH, RISK_ORDER
from src.data_loader import filtered_dataset, load_dataset
from src.ui_helpers import apply_global_styles, render_medical_disclaimer
from src.visualization import numeric_by_risk_figure, risk_distribution_figure


st.set_page_config(page_title="Data Dashboard", layout="wide")
apply_global_styles(PROJECT_ROOT / "assets" / "styles.css")
st.title("Data Dashboard")
st.write("Explore the 50,000-record synthetic diabetes-risk dataset.")
render_medical_disclaimer()


@st.cache_data
def get_data() -> pd.DataFrame:
    return load_dataset(RAW_DATA_PATH)


data = get_data()
with st.sidebar:
    st.header("Filters")
    selected_genders = st.multiselect(
        "Gender", sorted(data["Gender"].dropna().astype(str).unique())
    )
    selected_countries = st.multiselect(
        "Country", sorted(data["Country"].dropna().astype(str).unique())
    )
    selected_risks = st.multiselect("Risk category", RISK_ORDER)

filtered = filtered_dataset(data, selected_genders, selected_countries, selected_risks)
if filtered.empty:
    st.info("No records match the selected filters.")
    st.stop()

high_rate = (filtered["Diabetes_Risk"] == "High").mean() * 100
first, second, third, fourth = st.columns(4)
first.metric("Filtered records", f"{len(filtered):,}")
second.metric("Average age", f"{filtered['Age'].mean():.1f}")
third.metric("Average BMI", f"{filtered['BMI'].mean():.1f}")
fourth.metric("High-risk records", f"{high_rate:.1f}%")

left, right = st.columns(2)
with left:
    st.pyplot(risk_distribution_figure(filtered), clear_figure=True)
with right:
    variable = st.selectbox(
        "Compare a numeric feature",
        ["BMI", "Blood_Glucose", "HbA1c", "Fasting_Blood_Sugar", "Age"],
    )
    st.pyplot(
        numeric_by_risk_figure(filtered, variable, variable.replace("_", " ")),
        clear_figure=True,
    )

st.subheader("Risk distribution by gender")
gender_table = pd.crosstab(filtered["Gender"], filtered["Diabetes_Risk"]).reindex(
    columns=RISK_ORDER, fill_value=0
)
st.bar_chart(gender_table)

st.subheader("Missing values")
missing = filtered.isna().sum().sort_values(ascending=False)
missing = missing[missing > 0].rename("Missing records")
if missing.empty:
    st.write("No missing values in the filtered records.")
else:
    st.dataframe(missing.to_frame(), width="stretch")

with st.expander("Preview filtered records"):
    st.dataframe(filtered.head(100), width="stretch")
