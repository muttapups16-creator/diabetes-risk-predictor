"""Small Streamlit presentation helpers."""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from src.feature_schema import DISPLAY_NAMES
from src.risk_messages import MEDICAL_DISCLAIMER


def apply_global_styles(stylesheet: str | Path) -> None:
    """Load the bundled stylesheet when it is available."""

    path = Path(stylesheet)
    if path.exists():
        st.markdown(f"<style>{path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def readable_feature(feature: str) -> str:
    return DISPLAY_NAMES.get(feature, feature.replace("_", " "))


def render_medical_disclaimer() -> None:
    st.warning(MEDICAL_DISCLAIMER)
