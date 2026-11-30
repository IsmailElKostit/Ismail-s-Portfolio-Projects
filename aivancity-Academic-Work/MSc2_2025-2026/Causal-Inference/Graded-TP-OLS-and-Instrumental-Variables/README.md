# Graded TP — OLS, control variables and instrumental variables

| | |
|---|---|
| **Course** | Inférence Causale (P.-L. Barbarant) · MSc 2 · November 2025 |
| **Work type** | Individual |
| **Tools** | R, tidyverse, AER, R Markdown |

## Objective
Estimate causal effects with regression: OLS as a difference in means (online versus in-person classes), adding controls (hospital treatment and severity), and IV/2SLS on Angrist & Krueger (1991) returns to schooling.

## Method
Descriptive statistics and densities, manual β₀/β₁, residual checks, regression with and without controls, 2SLS (LATE).

## Files in this folder
`TP.Rmd` (dated 21 Nov 2025) and `donnees/` (`online_classroom.csv`, `hospital_treatment.csv`, `ak91.csv`).

## Results
Written in the Rmd (e.g. treatment coefficient ≈ −7.59 with severity control; LATE ≈ 0.085 on years of schooling).

## My contribution
My R code and submission.

## AI assistance and provenance
**Disclosure:** the written answers were AI-generated (LaTeX-formatted text) and then rewritten with ChatGPT on 21 Nov 2025 to paste into RStudio and sound "human" (ChatGPT export).

## Limitations, missing components and exclusions
Question text is the instructor's. `.RData`, `.RDataTmp` (31 MB) and `.Rhistory` excluded.
