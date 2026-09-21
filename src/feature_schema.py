"""Authoritative model feature schema and display metadata."""

from __future__ import annotations

from collections import OrderedDict


NUMERIC_FEATURES = [
    "Age",
    "Height_cm",
    "Weight_kg",
    "BMI",
    "Waist_Circumference_cm",
    "Blood_Glucose",
    "HbA1c",
    "Fasting_Blood_Sugar",
    "Insulin_Level",
    "Blood_Pressure_Systolic",
    "Blood_Pressure_Diastolic",
    "Total_Cholesterol",
    "HDL",
    "LDL",
    "Triglycerides",
    "Heart_Rate",
    "Exercise_Hours_Per_Week",
    "Daily_Walking_Minutes",
    "Sleep_Hours",
    "Daily_Water_Intake_L",
]

CATEGORICAL_FEATURES = [
    "Gender",
    "Physical_Activity_Level",
    "Diet_Quality",
    "Sugar_Intake_Level",
    "Stress_Level",
    "Smoking_Status",
    "Alcohol_Consumption",
    "Family_History_Diabetes",
    "Hypertension",
    "Heart_Disease",
    "Fatty_Liver",
    "PCOS",
    "Medication_Adherence",
]

MODEL_FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES

FEATURE_GROUPS = OrderedDict(
    {
        "Demographics and measurements": [
            "Age",
            "Gender",
            "Height_cm",
            "Weight_kg",
            "BMI",
            "Waist_Circumference_cm",
        ],
        "Glucose indicators": [
            "Blood_Glucose",
            "HbA1c",
            "Fasting_Blood_Sugar",
            "Insulin_Level",
        ],
        "Cardiovascular and laboratory values": [
            "Blood_Pressure_Systolic",
            "Blood_Pressure_Diastolic",
            "Total_Cholesterol",
            "HDL",
            "LDL",
            "Triglycerides",
            "Heart_Rate",
        ],
        "Lifestyle": [
            "Physical_Activity_Level",
            "Exercise_Hours_Per_Week",
            "Daily_Walking_Minutes",
            "Diet_Quality",
            "Sugar_Intake_Level",
            "Sleep_Hours",
            "Stress_Level",
            "Smoking_Status",
            "Alcohol_Consumption",
            "Daily_Water_Intake_L",
        ],
        "Medical and family history": [
            "Family_History_Diabetes",
            "Hypertension",
            "Heart_Disease",
            "Fatty_Liver",
            "PCOS",
            "Medication_Adherence",
        ],
    }
)

DISPLAY_NAMES = {
    "Age": "Age",
    "Gender": "Gender",
    "Height_cm": "Height",
    "Weight_kg": "Weight",
    "BMI": "Body mass index",
    "Waist_Circumference_cm": "Waist circumference",
    "Blood_Glucose": "Blood glucose",
    "HbA1c": "HbA1c",
    "Fasting_Blood_Sugar": "Fasting blood sugar",
    "Insulin_Level": "Insulin level",
    "Blood_Pressure_Systolic": "Systolic blood pressure",
    "Blood_Pressure_Diastolic": "Diastolic blood pressure",
    "Total_Cholesterol": "Total cholesterol",
    "HDL": "HDL cholesterol",
    "LDL": "LDL cholesterol",
    "Triglycerides": "Triglycerides",
    "Heart_Rate": "Heart rate",
    "Physical_Activity_Level": "Physical activity level",
    "Exercise_Hours_Per_Week": "Exercise per week",
    "Daily_Walking_Minutes": "Daily walking",
    "Diet_Quality": "Diet quality",
    "Sugar_Intake_Level": "Sugar intake level",
    "Sleep_Hours": "Sleep duration",
    "Stress_Level": "Stress level",
    "Smoking_Status": "Smoking status",
    "Alcohol_Consumption": "Alcohol consumption",
    "Family_History_Diabetes": "Family history of diabetes",
    "Hypertension": "Hypertension",
    "Heart_Disease": "Heart disease",
    "Fatty_Liver": "Fatty liver",
    "PCOS": "PCOS",
    "Medication_Adherence": "Medication adherence",
    "Daily_Water_Intake_L": "Daily water intake",
}

UNITS = {
    "Age": "years",
    "Height_cm": "cm",
    "Weight_kg": "kg",
    "BMI": "kg/m2",
    "Waist_Circumference_cm": "cm",
    "Blood_Glucose": "mg/dL",
    "HbA1c": "%",
    "Fasting_Blood_Sugar": "mg/dL",
    "Insulin_Level": "uIU/mL",
    "Blood_Pressure_Systolic": "mmHg",
    "Blood_Pressure_Diastolic": "mmHg",
    "Total_Cholesterol": "mg/dL",
    "HDL": "mg/dL",
    "LDL": "mg/dL",
    "Triglycerides": "mg/dL",
    "Heart_Rate": "bpm",
    "Exercise_Hours_Per_Week": "hours/week",
    "Daily_Walking_Minutes": "minutes/day",
    "Sleep_Hours": "hours/day",
    "Daily_Water_Intake_L": "litres/day",
}

INTEGER_FEATURES = {
    "Age",
    "Blood_Pressure_Systolic",
    "Blood_Pressure_Diastolic",
    "Heart_Rate",
}


def display_label(feature: str) -> str:
    """Return a readable feature label including units when available."""

    label = DISPLAY_NAMES.get(feature, feature.replace("_", " "))
    unit = UNITS.get(feature)
    return f"{label} ({unit})" if unit else label
