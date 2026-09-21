# Model Card

## Model details

- **Project:** Diabetes Risk Prediction and Analytics
- **Version:** 1.0.0
- **Algorithm:** Histogram Gradient Boosting
- **Framework:** Scikit-learn 1.8.0
- **Target:** `Diabetes_Risk`
- **Classes:** Low, Moderate, High
- **Inputs:** 20 numeric and 13 categorical features
- **Training records:** 50,000 synthetic records

## Intended use

The model supports educational demonstrations of multiclass classification, preprocessing, missing-value handling, model evaluation, model packaging, and Streamlit deployment.

## Out-of-scope use

The model must not be used for:

- Medical diagnosis, treatment, screening, or clinical decision-making
- Emergency or triage decisions
- Insurance, employment, credit, or access decisions
- Population-health conclusions or real-world prevalence estimates
- Replacing laboratory testing or qualified professional advice

## Data and preprocessing

Numeric features use median imputation. Categorical features use most-frequent imputation followed by ordinal encoding for the selected tree model. Unknown categories receive a reserved encoded value. The fitted preprocessing and classifier are stored together as one Scikit-learn pipeline.

The following target-derived fields are excluded:

- `Diabetes_Risk_Score`
- `AI_Health_Recommendation`
- `Doctor_Consultation_Needed`

The identifier `Patient_ID` is excluded. Country, work type, and residence type are also excluded to reduce unnecessary proxy variables.

## Evaluation

Evaluation uses a stratified 20% holdout set containing 10,000 records.

| Metric | Result |
|---|---:|
| Accuracy | 0.9371 |
| Balanced accuracy | 0.8276 |
| Macro F1 | 0.8314 |
| Weighted F1 | 0.9382 |
| Low recall | 0.5957 |
| Moderate recall | 0.9501 |
| High recall | 0.9369 |

Five-fold stratified cross-validation produced a mean macro F1 of 0.8297 with a standard deviation of 0.0147.

## Class distribution

| Class | Records | Share |
|---|---:|---:|
| Low | 470 | 0.94% |
| Moderate | 12,937 | 25.87% |
| High | 36,593 | 73.19% |

Explicit training weights reduce the impact of the severe class imbalance. The Low class remains the hardest class and has materially lower recall than Moderate and High.

## Main model signals

Permutation importance ranks fasting blood sugar, HbA1c, age, family history of diabetes, BMI, and systolic blood pressure among the most influential features in the holdout evaluation. Importance is global, model-specific, and non-causal.

## Limitations and risks

- Synthetic relationships may be simpler or less realistic than clinical relationships.
- The class distribution does not represent real-world diabetes prevalence.
- Input ranges are dataset ranges, not universal medical reference ranges.
- Probability outputs are model confidence estimates and are not calibrated clinical risk probabilities.
- Minority-class performance is less stable because only 470 Low records exist.
- Missing-value imputation can conceal how much information was unavailable in a specific record.
- Model performance may not transfer to another dataset, country, population, or data-collection process.

## Monitoring if extended

Any real deployment would require clinical and legal review, external validation, subgroup testing, probability calibration, privacy controls, drift monitoring, documented ownership, and a defined process for handling incorrect results.
