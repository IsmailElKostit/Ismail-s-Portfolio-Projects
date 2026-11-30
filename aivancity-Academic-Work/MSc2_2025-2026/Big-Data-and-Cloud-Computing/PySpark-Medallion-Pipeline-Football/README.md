# PySpark medallion pipeline on Databricks — international football matches 1993–2017

| | |
|---|---|
| **Course** | Big Data & Cloud Computing (E. Mauffret; tutorial material by M. Altundas) · MSc 2 · December 2025 |
| **Work type** | Individual (guided tutorial) |
| **Tools** | Databricks, PySpark, Delta tables |

## Objective
Build a bronze → silver → gold lakehouse pipeline in PySpark on Databricks and analyse the results.

## Method
01 raw to bronze (load 25 yearly CSVs into Delta), 02 bronze to silver (filtering and typing), 03 silver to gold (per-season, per-team statistics), 04 exploratory analysis.

## Files in this folder
`scripts/01_…` to `04_…` (exported Databricks notebooks, from my submission zip) and `data/` (25 yearly CSV files).

## Results
Gold tables and analysis in the scripts.

## My contribution
My scripts.

## AI assistance and provenance
I used Gemini on 18 Dec 2025 while building the bronze, silver and gold steps (I shared my own gold-layer code).

## Limitations, missing components and exclusions
Step 05 (orchestration) is not in the submission. The six tutorial PDFs are the instructor's and are not published.
