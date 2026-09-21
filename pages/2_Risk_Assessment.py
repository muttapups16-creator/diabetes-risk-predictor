"""Single-record educational risk assessment."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.config import FEATURE_IMPORTANCE_PATH, MODEL_BUNDLE_PATH, PROJECT_ROOT, RISK_ORDER
from src.feature_schema import (
    CATEGORICAL_FEATURES,
    FEATURE_GROUPS,
    INTEGER_FEATURES,
    display_label,
)
from src.predictor import load_model_bundle, predict_single
from src.risk_messages import RISK_MESSAGES
from src.ui_helpers import apply_global_styles, render_medical_disclaimer


st.set_page_config(page_title="Risk Assessment", layout="wide")
apply_global_styles(PROJECT_ROOT / "assets" / "styles.css")
st.title("Educational Risk Assessment")
st.write(
    "Enter a complete example record. Defaults come from the median or most common "
    "value in the synthetic training data."
)
render_medical_disclaimer()


@st.cache_resource
def get_bundle():
    return load_model_bundle(MODEL_BUNDLE_PATH)


bundle = get_bundle()
profile = bundle["metadata"]["feature_profile"]
values: dict[str, object] = {}

with st.form("risk_assessment_form"):
    for group_name, features in FEATURE_GROUPS.items():
        with st.expander(group_name, expanded=group_name == "Demographics and measurements"):
            columns = st.columns(2)
            for index, feature in enumerate(features):
                with columns[index % 2]:
                    if feature in CATEGORICAL_FEATURES:
                        details = profile["categorical"][feature]
                        options = details["categories"]
                        default_index = options.index(details["mode"]) if details["mode"] in options else 0
                        values[feature] = st.selectbox(
                            display_label(feature), options, index=default_index, key=feature
                        )
                    else:
                        details = profile["numeric"][feature]
                        if feature in INTEGER_FEATURES:
                            values[feature] = st.number_input(
                                display_label(feature),
                                min_value=int(details["min"]),
                                max_value=int(details["max"]),
                                value=int(round(details["median"])),
                                step=1,
                                key=feature,
                            )
                        else:
                            values[feature] = st.number_input(
                                display_label(feature),
                                min_value=float(details["min"]),
                                max_value=float(details["max"]),
                                value=float(details["median"]),
                                step=0.1,
                                format="%.1f",
                                key=feature,
                            )
    submitted = st.form_submit_button("Estimate risk category", type="primary")

if submitted:
    result = predict_single(values, bundle)
    st.subheader("Model result")
    st.success(f"Predicted category: {result['risk']}")
    st.write(RISK_MESSAGES[result["risk"]])
    probability_frame = pd.DataFrame(
        {"Probability": [result["probabilities"][risk] for risk in RISK_ORDER]},
        index=RISK_ORDER,
    )
    st.bar_chart(probability_frame)
    st.dataframe(
        (probability_frame * 100).rename(columns={"Probability": "Probability (%)"}).round(2),
        width="stretch",
    )
    for warning in result["warnings"]:
        st.warning(warning)

    if FEATURE_IMPORTANCE_PATH.exists():
        importance = pd.read_csv(FEATURE_IMPORTANCE_PATH).head(10)
        st.subheader("Most influential model features overall")
        st.caption(
            "These are global model importance values, not a personal medical explanation."
        )
        st.bar_chart(importance.set_index("feature")["importance_mean"])
