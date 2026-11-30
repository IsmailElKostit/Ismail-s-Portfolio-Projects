# Final project — Paris permanent road-traffic counters

| | |
|---|---|
| **Course** | Analyse et transformation des données (N. Menacer, inferred) · MSc 2 · November 2025 (v1) and July 2026 (v2) |
| **Work type** | v1 individual (presumed); **v2 pair work** with Nezar EL MOUTAOUAKIL (my statement) |
| **Tools** | Python, pandas (chunked reading), NumPy, Matplotlib, seaborn, scikit-learn (imputation, encoding), shapely, requests |

## Objective
Clean and analyse a very large open-data file of Paris road-traffic counts: deduplication, imputation, date typing, descriptive statistics, time-series patterns, peak hours, weekday versus weekend.

## Method
Chunked import of an 8.7 GB CSV, column reduction, duplicates and missing values, temporal decomposition, descriptive statistics, time-series plots and heatmaps, categorical encoding; v2 scales the analysis to the full file and adds weather data.

## Files in this folder
`v1-Nov2025/Projet_Final_Ismail_EL_KOSTIT.ipynb`, `v2-Jul2026/analyse_trafic_paris_v2.ipynb`, `data/meteo_paris.csv`.

## Results
See the notebooks' outputs and conclusions.

## My contribution
v1: my notebook. v2: pair project; see AI disclosure.

## AI assistance and provenance
**Disclosure:** v1 contains leftover `[cite_start]` markers from AI-generated text, and I used Gemini for help loading the large file (Nov–Dec 2025). **v2 was largely generated with Claude** (4–5 Jul 2026) from the brief, the shared pair notebook and the professor's feedback; a further request only changed variable names, colours and comments (Claude export).

## Limitations, missing components and exclusions
Source data `comptages-routiers-permanents.csv` (8.7 GB, Paris Open Data, Licence Ouverte) not included; download it from opendata.paris.fr. Brief not recovered. Local Windows paths in v2 outputs were replaced with `<local-path>`.
