"""Shared paths and project settings."""

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_PATH = DATA_DIR / "raw" / "diabetes_risk_prediction_dataset.csv"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
SAMPLE_DATA_DIR = DATA_DIR / "sample"
MODELS_DIR = PROJECT_ROOT / "models"

MODEL_BUNDLE_PATH = MODELS_DIR / "diabetes_risk_pipeline.joblib"
MODEL_METADATA_PATH = MODELS_DIR / "model_metadata.json"
EVALUATION_METRICS_PATH = MODELS_DIR / "evaluation_metrics.json"
FEATURE_IMPORTANCE_PATH = MODELS_DIR / "feature_importance.csv"
CANDIDATE_COMPARISON_PATH = MODELS_DIR / "candidate_comparison.csv"
CONFUSION_MATRIX_PATH = MODELS_DIR / "confusion_matrix.csv"
DATA_PROFILE_PATH = PROCESSED_DATA_DIR / "data_profile.json"

TARGET_COLUMN = "Diabetes_Risk"
RANDOM_STATE = 42
TEST_SIZE = 0.20
RISK_ORDER = ["Low", "Moderate", "High"]

IDENTIFIER_COLUMNS = ["Patient_ID"]
LEAKAGE_COLUMNS = [
    "Diabetes_Risk_Score",
    "AI_Health_Recommendation",
    "Doctor_Consultation_Needed",
]
RESPONSIBLE_USE_EXCLUSIONS = ["Country", "Work_Type", "Residence_Type"]

MODEL_VERSION = "1.0.0"
