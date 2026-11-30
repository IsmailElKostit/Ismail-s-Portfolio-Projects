# Group project — predictive maintenance ML system for "FYRE & Co"

| | |
|---|---|
| **Course** | Predictive Analytics Project Sprint (G. Caldarini) · MSc 2 · January–March 2026 |
| **Work type** | **Group of 4:** El Mehdi RIADI, Khadija YOUSFI, Ismail EL KOSTIT, Doha FARES |
| **Tools** | Python, pandas, scikit-learn (Random Forest), Weights & Biases, Docker, pytest |

## Objective
Predict industrial equipment failures from sensor data and failure logs, and deliver a production-style ML system (pipeline, model, monitoring, deployment and ethics).

## Method
Data extraction, cleaning and augmentation (`src/data`), feature engineering (`src/features`), training and evaluation with ROC AUC on an imbalanced target (`src/models`), drift and performance monitoring (`src/monitoring`), unit tests, W&B tracking, Dockerfile.

## Files in this folder
`code/` (project tree: `src/`, `tests/`, `reports/evaluation/`, `wandb/`, `Dockerfile`, `requirements.txt`, and `01_first_experiments.ipynb`), `Group_Report_FYRE_and_Co.pdf` (33 pages), `individual-contribution/AWS_Architecture_Ismail_EL_KOSTIT.pdf`.

`code/01_first_experiments.ipynb` is **group work with undocumented individual authorship**; I do not claim to have written it.

## Results
ROC, precision-recall and confusion-matrix figures in `code/reports/evaluation/`. The report notes very high scores and recommends checking for leakage before validation.

## My contribution
Evidenced: (1) the individual **AWS architecture note** (IoT Core, Kinesis, S3 and the downstream ML pipeline); (2) running and debugging the data-pipeline, monitoring and training modules in January 2026 (Gemini export); (3) proposing the team name. The group report credits sections to teammates' initials (ER, KY), not to I. The rest of the code base is the team's collective work and is **not** claimed as individual work.

## AI assistance and provenance
Gemini was used to correct and rewrite modules (Jan 2026), including the instructor's monitoring scaffold, which had errors planted on purpose.

## Limitations, missing components and exclusions
Excluded: raw sensor data (28 MB), predictions (10 MB), trained `.pkl` models, drift-report JSON, logs, the instructor's brief, scenario document, slides and conda guide. The W&B API key that was hard-coded in the original has been removed (`wandb.login()` reads `WANDB_API_KEY`), and the key itself was revoked on 25 Nov 2026. The exploratory notebook `notebooks/02_analyse_exploratoire_raw.ipynb` is **not published**: its file paths indicate it was produced on a teammate's machine, and my authorship is not established.
