# Diabetes Risk Prediction and Analytics

An end-to-end educational machine-learning project built with Python, Scikit-learn, and Streamlit. It explores a 50,000-record synthetic healthcare dataset, compares multiclass classification models, provides single-record and batch predictions, and documents responsible-use limits.

## Important notice

This application is not a medical device and must not be used for diagnosis, screening, treatment, or clinical decisions. The dataset is synthetic and the model has not been clinically validated.

## Main features

- Interactive data dashboard with gender, country, and risk filters
- Multiclass prediction for `Low`, `Moderate`, and `High` diabetes risk
- Prediction probabilities for one example record
- CSV batch prediction and downloadable results
- Reusable Scikit-learn preprocessing and model pipeline
- Median and most-frequent missing-value imputation
- Leakage-safe feature selection
- Model comparison, holdout evaluation, and five-fold cross-validation
- Confusion matrix, classification report, and permutation importance
- 36 automated tests covering data, preprocessing, artifacts, and predictions
- Four professional Word guides in the `docs` directory

## Model summary

| Item | Result |
|---|---:|
| Selected algorithm | Histogram Gradient Boosting |
| Training dataset | 50,000 synthetic records |
| Model inputs | 33 features |
| Holdout records | 10,000 |
| Holdout accuracy | 93.71% |
| Holdout balanced accuracy | 82.76% |
| Holdout macro F1 | 83.14% |
| Five-fold mean macro F1 | 82.97% |
| High-class recall | 93.69% |
| Moderate-class recall | 95.01% |
| Low-class recall | 59.57% |

The rare `Low` class represents only 0.94% of the dataset. Macro F1 and class-specific recall are therefore more informative than accuracy alone.

## Leakage and responsible-use controls

The model excludes:

- `Patient_ID`, because it is an identifier.
- `Diabetes_Risk_Score`, because it directly determines the target bands.
- `AI_Health_Recommendation`, because every recommendation maps directly to one risk class.
- `Doctor_Consultation_Needed`, because it is strongly target-derived.
- `Country`, `Work_Type`, and `Residence_Type`, because they are unnecessary proxy variables for this educational prediction task.

## Project structure

```text
diabetes-risk-predictor/
├── app.py
├── pages/                     Streamlit application pages
├── src/                       Data, validation, ML, prediction, and chart modules
├── scripts/                   Validation, training, and quality-check commands
├── tests/                     Automated unit and artifact tests
├── data/
│   ├── raw/                   Original CC BY-SA 4.0 dataset
│   ├── sample/                Batch-prediction template
│   └── processed/             Generated dataset profile
├── models/                    Trained pipeline and evaluation artifacts
├── notebooks/                 Guided EDA notebook
├── docs/                      User, architecture, developer, and interview guides
├── assets/                    Streamlit styling
└── .streamlit/                Streamlit theme configuration
```

## Requirements

- Python 3.11 or later
- Windows, macOS, or Linux
- Approximately 250 MB free space for the environment and project

## Setup

From Git Bash, PowerShell, Command Prompt, or a terminal:

```bash
python -m venv .venv
```

Activate the environment.

Git Bash on Windows:

```bash
source .venv/Scripts/activate
```

PowerShell on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

macOS or Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run the application

```bash
streamlit run app.py
```

Streamlit normally opens the application at `http://localhost:8501`.

## Validate the dataset

```bash
python scripts/validate_dataset.py
```

The validator checks required columns, numeric compatibility, target classes, empty fields, duplicate rows, and other conditions needed for training.

## Retrain the model

```bash
python scripts/train_model.py
```

Training performs these steps:

1. Validate the complete source dataset.
2. Create a stratified 80/20 train-test split.
3. Compare logistic regression, random forest, and histogram gradient boosting.
4. Select the highest macro-F1 candidate.
5. Run five-fold stratified cross-validation.
6. Calculate permutation feature importance on held-out data.
7. Refit the selected pipeline on all records.
8. Save the model, metadata, metrics, comparison, confusion matrix, and sample template.

## Run tests

```bash
python -m unittest discover -s tests -v
```

Run compilation, tests, and model-artifact checks together:

```bash
python scripts/run_quality_checks.py
```

## Batch prediction format

Download `data/sample/batch_prediction_template.csv` or use the template button in the application. A batch file must include all 33 model-input columns. Extra columns are retained in the output, while required model columns are validated before prediction.

Prediction output adds:

- `Predicted_Diabetes_Risk`
- `Probability_Low`
- `Probability_Moderate`
- `Probability_High`

## Model artifacts

| File | Purpose |
|---|---|
| `diabetes_risk_pipeline.joblib` | Fitted preprocessing and classifier pipeline |
| `model_metadata.json` | Feature schema, training ranges, categories, versions, and exclusions |
| `evaluation_metrics.json` | Holdout, class-level, candidate, and cross-validation metrics |
| `candidate_comparison.csv` | Side-by-side model comparison |
| `confusion_matrix.csv` | Holdout confusion matrix |
| `feature_importance.csv` | Permutation importance for all model inputs |

## Dataset and license

Dataset: **Diabetes Risk Prediction Dataset (50K patients)** by Mobeen Fatima.

Source: <https://www.kaggle.com/datasets/mobeenfatimah/diabetes-risk-prediction-dataset-50k-patients>

The dataset is licensed under **CC BY-SA 4.0**. Project code is provided under the MIT License. See `LICENSE_AND_USAGE.txt` and `data/DATASET_ATTRIBUTION.md`.

## Documentation

- `01_User_Manual.docx`
- `02_Project_Architecture_Guide.docx`
- `03_Developer_Testing_Project_Report.docx`
- `04_Interview_Career_Guide.docx`
- `MODEL_CARD.md`
- `DATA_DICTIONARY.md`

## Known limitations

- The data is synthetic and may encode simplified or artificial relationships.
- The target distribution is highly imbalanced.
- The Low class has only 470 records and lower recall than the other classes.
- Probability values are model confidence estimates, not clinical probabilities.
- Dataset ranges are used for technical input checks, not medical reference ranges.
- Global feature importance does not explain an individual prediction and does not establish causation.
