# TP4 — Vélib' open-data API: extraction, monitoring, alerting and visualisation

| | |
|---|---|
| **Course** | Web Data & API (N. Menacer) · MSc 2 · March 2026 |
| **Work type** | Individual |
| **Tools** | Python, requests, pandas, Matplotlib, Folium |

## Objective
Consume the Vélib' Métropole real-time open-data API, store snapshots, monitor a station with alerts and visualise availability.

## Method
Step 1: fetch station status and info, then write a CSV. Step 3: periodic monitoring of an empty station with an alert system. Step 4: five charts and an interactive map.

## Files in this folder
`scripts/` (3 steps), `data/velib_data.csv`, `visualisations/` (5 PNG charts + `velib_map.html`).

## Results
Top-15 fullest stations, e-bike versus mechanical split, capacity distribution, fill rate by arrondissement, time evolution, station map.

## My contribution
My scripts and outputs.

## AI assistance and provenance
No evidence either way.

## Limitations, missing components and exclusions
Snapshot data from the run date; re-running the scripts fetches current data. A duplicate working copy (`api/`) was not included.
