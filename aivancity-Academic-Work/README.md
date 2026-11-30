# aivancity — Academic Work (MSc Data Management, 2024–2026)

<sub>[← Portfolio home](../README.md) · Section 02 of 02 · Previous: [← Early Data Analytics Projects](../Early-Data-Analytics-Projects-2023-2024/)</sub>

Academic record of **Ismail EL KOSTIT** for the MSc Data Management at aivancity School for Technology, Business & Society: MSc 1 (2024–2025) and MSc 2 (2025–2026).

This section contains two things:

- **A complete academic archive.** Every course of both years has a folder, in transcript order in the year indexes. Each recovered student deliverable is filed under its course, simple work included. Where no student work could be recovered, the course folder says so.
- **Selected academic highlights.** A short list for recruiters, below. It is a subset of the archive, chosen on evidence of substance, completeness and my documented contribution.

**Jump to:** [Year indexes](#year-indexes) · [Selected highlights](#selected-academic-highlights) · [How to read this archive](#how-to-read-this-archive) · [What is not published](#what-is-deliberately-not-published) · [Tools](#tools-across-the-archive)

## Year indexes

| Year | Index |
|---|---|
| MSc 1 · 2024–2025 | [MSc1_2024-2025](./MSc1_2024-2025/) (13 courses) |
| MSc 2 · 2025–2026 | [MSc2_2025-2026](./MSc2_2025-2026/) (14 courses) |

---

## Selected academic highlights

| # | Project | Course · year | Type | Why it is selected |
|---|---|---|---|---|
| 1 | [BIC SA — eight financial-analysis methods](./MSc2_2025-2026/Financial-Data-Analysis/BIC-SA-Financial-Analysis/) | Analyse de données financières · MSc 2 | Individual | Complete end-to-end analysis in Excel (KPIs, time series, GDP correlation, forecasting, technical analysis, VaR and portfolio) plus a 14-page defence deck. Individual submission. *The workbook was generated programmatically (openpyxl); method undocumented.* |
| 2 | [Heart-disease risk prediction with a Streamlit app](./MSc2_2025-2026/Introduction-to-Machine-Learning/Heart-Disease-Risk-Prediction-Streamlit/) | Introduction au Machine Learning · MSc 2 | Individual | Full CRISP-DM cycle: k-NN versus logistic regression, a decision threshold chosen from a cost/benefit matrix, patient-level explainability, deployed app and report. *The report file was generated programmatically (python-docx); method undocumented.* |
| 3 | [Vélib' open-data API: extraction, monitoring and visualisation](./MSc2_2025-2026/Web-Data-and-APIs/TP4-Velib-Open-Data-API/) | Web Data & API · MSc 2 | Individual | Working API pipeline: real-time extraction to CSV, station monitoring with alerts, five charts and an interactive map. |
| 4 | [Social listening with BigQuery SQL and Looker Studio](./MSc2_2025-2026/Social-Data-and-Social-Listening/) | Social Data & Social Listening · MSc 2 | Individual | SQL KPIs, cost-aware use of BigQuery AI classification and two dashboards (continuous assessment and final exam). *The instructor flagged a high share of AI-generated text in the continuous-assessment write-up.* |
| 5 | [PySpark medallion pipeline on Databricks](./MSc2_2025-2026/Big-Data-and-Cloud-Computing/PySpark-Medallion-Pipeline-Football/) | Big Data & Cloud Computing · MSc 2 | Individual (guided) | Bronze → silver → gold lakehouse in PySpark with Delta tables over 25 yearly files, then analysis. |
| 6 | [Predictive maintenance ML system (FYRE & Co)](./MSc2_2025-2026/Predictive-Analytics-Project-Sprint/Group-Project-Predictive-Maintenance-FYRE/) | Predictive Analytics Project Sprint · MSc 2 | **Group of 4** | Most complete engineering project: modular pipeline, Random Forest, drift monitoring, W&B, tests, Docker. My evidenced share is limited to an individual AWS architecture note and module debugging; the code base is the team's. |

Also relevant for BI roles: the [Power BI lab book and sales report](./MSc1_2024-2025/Power-BI-Data-Visualisation/) (MSc 1) and the [Looker Studio sales report](./MSc1_2024-2025/Data-Reporting/Looker-Studio-Sales-Report-Final-Exam/) (MSc 1 final exam).

**Not selected, but in the archive:**
- the Paris road-traffic project (v2 is pair work, largely AI-generated);
- the housing-price TP (very likely AI-generated);
- the causal-inference TP (AI-generated written answers);
- the marketing ML group project (individual share undocumented).

---

## How to read this archive

Every project folder has a README with the same sections: course and year, objective, method, files, results, **my contribution**, **AI assistance and provenance**, and **limitations and exclusions**.

Conventions:
- **Individual / Group.** Group work names all members. Only contributions backed by evidence (files, messages, documents) are attributed to me. Otherwise the split is marked *undocumented*.
- **AI assistance.** Where conversation exports (ChatGPT, Claude, Gemini) show that content was generated or rewritten by AI, the README says so explicitly. Where file metadata shows a document was generated programmatically (python-docx, openpyxl, python-pptx, WeasyPrint), that is disclosed too. "No evidence either way" means nothing was found, not that no AI was used.
- **Inferred / uncertain.** Course attributions or dates that rest on timing or content rather than a document are marked as such.
- **Original files.** Files are kept as submitted or saved. The only edits for publication are removal of an instructor's email address, replacement of absolute local paths (`<local-path>`), removal of a hard-coded API key, and the conversion of one Google Docs notebook to Markdown without the grade and instructor comment. Each edit is noted in the project README.

## What is deliberately not published

- **Confidential company material.** The final-year thesis was completed in company under a confidentiality agreement. No content, documents, code or data are published; see [Final-Year-Thesis](./MSc2_2025-2026/Final-Year-Thesis/).
- **Personal data.** The scraped health-practitioner CSV files, grades, private exam material and personal administrative documents are excluded.
- **Instructor material.** Briefs, lab books, course slides, quizzes and tutorial PDFs are excluded. They are copyrighted and not my work.
- **Classmates' work.** Files authored or last edited by other students without evidence of my involvement are excluded. Shared group deliverables are published only with the whole group credited, and my individual contribution is marked as undocumented unless evidence exists.
- **Large or regenerable data.** Datasets over a few MB, or downloadable from a public source, are excluded and their source is given; so are trained model binaries and logs.
- **Out of scope.** Personal projects, professional work, job assessments and pre-aivancity studies are not part of this section.

## Tools across the archive

Python (pandas, NumPy, scikit-learn, Matplotlib, seaborn, Selenium, Streamlit, PySpark) · R (tidyverse, AER) · SQL (BigQuery) · Power BI (Power Query, DAX) · Looker Studio · Excel (including Office Scripts) · Databricks · Weights & Biases · Docker · XML/XPath.

---

[← Back to portfolio home](../README.md) · [← Previous section: Early Data Analytics Projects](../Early-Data-Analytics-Projects-2023-2024/)
