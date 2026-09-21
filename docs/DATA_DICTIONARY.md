# Data Dictionary

The source contains 41 columns. Units describe the dataset fields and do not establish clinical reference ranges.

| Column | Type | Unit or values | Project role |
|---|---|---|---|
| Patient_ID | Integer | Unique identifier | Excluded identifier |
| Age | Numeric | Years | Model input |
| Gender | Category | Female, Male, Other | Model input |
| Country | Category | 25 countries | Dashboard only; excluded proxy |
| Height_cm | Numeric | cm | Model input |
| Weight_kg | Numeric | kg | Model input |
| BMI | Numeric | kg/m2 | Model input |
| Waist_Circumference_cm | Numeric | cm | Model input |
| Blood_Glucose | Numeric | mg/dL | Model input |
| HbA1c | Numeric | % | Model input |
| Fasting_Blood_Sugar | Numeric | mg/dL | Model input |
| Insulin_Level | Numeric | uIU/mL | Model input |
| Blood_Pressure_Systolic | Integer | mmHg | Model input |
| Blood_Pressure_Diastolic | Integer | mmHg | Model input |
| Total_Cholesterol | Numeric | mg/dL | Model input |
| HDL | Numeric | mg/dL | Model input |
| LDL | Numeric | mg/dL | Model input |
| Triglycerides | Numeric | mg/dL | Model input |
| Heart_Rate | Integer | bpm | Model input |
| Physical_Activity_Level | Category | Low, Moderate, High | Model input |
| Exercise_Hours_Per_Week | Numeric | Hours per week | Model input |
| Daily_Walking_Minutes | Numeric | Minutes per day | Model input |
| Diet_Quality | Category | Poor, Average, Healthy | Model input |
| Sugar_Intake_Level | Category | Low, Moderate, High | Model input |
| Sleep_Hours | Numeric | Hours per day | Model input |
| Stress_Level | Category | Low, Moderate, High | Model input |
| Smoking_Status | Category | Never, Former, Current | Model input |
| Alcohol_Consumption | Category | Never, Occasionally, Frequently | Model input |
| Family_History_Diabetes | Category | Yes, No | Model input |
| Hypertension | Category | Yes, No | Model input |
| Heart_Disease | Category | Yes, No | Model input |
| Fatty_Liver | Category | Yes, No | Model input |
| PCOS | Category | Yes, No | Model input |
| Medication_Adherence | Category | Poor, Average, Good | Model input |
| Work_Type | Category | Business, Government, Private, Retired, Student | Dashboard only; excluded proxy |
| Residence_Type | Category | Rural, Urban | Dashboard only; excluded proxy |
| Daily_Water_Intake_L | Numeric | Litres per day | Model input |
| Diabetes_Risk_Score | Integer | 13 to 100 | Excluded target-derived field |
| AI_Health_Recommendation | Category | Generated recommendation | Excluded target-derived field |
| Doctor_Consultation_Needed | Category | Yes, No | Excluded target-derived field |
| Diabetes_Risk | Category | Low, Moderate, High | Prediction target |

## Missing values

The source intentionally includes missing values for preprocessing practice. Missing values occur in Age, Height, Weight, Blood Glucose, HbA1c, Total Cholesterol, HDL, LDL, Triglycerides, Physical Activity Level, Exercise Hours, Daily Walking Minutes, Sleep Hours, and Medication Adherence.

The production pipeline learns imputation values from training data and applies the same transformations during prediction.
