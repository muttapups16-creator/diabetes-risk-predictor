"""Non-clinical explanations displayed with model output."""

RISK_MESSAGES = {
    "Low": (
        "The entered values are most similar to the Low-risk patterns in this "
        "synthetic training dataset."
    ),
    "Moderate": (
        "The entered values are most similar to the Moderate-risk patterns in "
        "this synthetic training dataset."
    ),
    "High": (
        "The entered values are most similar to the High-risk patterns in this "
        "synthetic training dataset."
    ),
}

MEDICAL_DISCLAIMER = (
    "This educational model was trained on synthetic data. It cannot diagnose "
    "diabetes or replace screening, laboratory interpretation, or advice from a "
    "qualified healthcare professional."
)
