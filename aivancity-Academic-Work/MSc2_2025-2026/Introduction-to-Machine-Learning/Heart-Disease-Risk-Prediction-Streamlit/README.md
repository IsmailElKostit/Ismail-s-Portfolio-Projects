# Heart-disease risk prediction with a cost-based threshold and a Streamlit app

| | |
|---|---|
| **Course** | Introduction au Machine Learning (A. N. Sambe) · MSc 2 · March 2026 |
| **Work type** | Individual |
| **Tools** | Python, pandas, scikit-learn (k-NN, logistic regression, pipelines), joblib, Streamlit |

## Objective
Predict heart disease following CRISP-DM, choose a decision threshold from a cost/benefit matrix, explain predictions and deploy a simple app.

## Method
Data understanding, k-NN versus logistic regression, cost matrix and threshold search, patient-level explainability, Streamlit deployment.

## Files in this folder
`notebooks/` (3), `app/streamlit_app.py`, `models/` (pipeline + threshold), `data/HeartDiseaseUCI.csv`, `report/` (6-page report dated 7 Mar 2026).

## Results
Logistic regression retained; best threshold 0.35 by net benefit (as printed in notebook 02).

## My contribution
Individual project.

## AI assistance and provenance
The report's metadata shows it was generated with **python-docx** (programmatically), which is consistent with an AI tool or a script; how it was produced is undocumented. No AI evidence was found for the notebooks or the app.

## Limitations, missing components and exclusions
Dataset: UCI Heart Disease (CC BY 4.0). Instructor brief not published. Run with `pip install -r requirements.txt` then `streamlit run app/streamlit_app.py` (paths may need adjusting).
