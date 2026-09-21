# Dataset Attribution

## Source

- **Title:** Diabetes Risk Prediction Dataset (50K patients)
- **Author:** Mobeen Fatima
- **Platform:** Kaggle
- **Source URL:** <https://www.kaggle.com/datasets/mobeenfatimah/diabetes-risk-prediction-dataset-50k-patients>
- **Version:** 1
- **Accessed:** 2026-09-21

## License

The dataset is distributed under the **Creative Commons Attribution-ShareAlike 4.0 International License (CC BY-SA 4.0)**.

License details: <https://creativecommons.org/licenses/by-sa/4.0/>

The copied CSV remains under the original dataset license. It is not covered by the MIT License that applies to the project code.

## Dataset statement

The source describes the 50,000 records as synthetically generated using statistical rules and healthcare-inspired logic. The dataset does not contain real patient information and must not be used for medical diagnosis or clinical decision-making.

## Changes in this project

- The original CSV is retained in `data/raw` without changes.
- A five-row input template was derived from the model-input columns for demonstrating batch prediction.
- Training excludes the identifier, target-derived fields, and selected proxy variables.
- Aggregated metrics and model artifacts were generated from the dataset.
