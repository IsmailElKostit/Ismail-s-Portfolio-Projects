# Awesome Chocolates — Sales Performance Dashboard (Power BI)

| | |
|---|---|
| **Period** | August–September 2023 (course data and brief dated 29–30 Aug 2023; the saved `.pbix` and screenshots are dated 23 Feb 2024) |
| **Context** | ISEP coursework (Business Intelligence with Power BI, TP 2023), supervised by a professor |
| **Type** | Individual, guided practical |
| **Tools** | Microsoft Excel, Power BI Desktop (Power Query, data model, DAX measures) |

## Business context and objective
Awesome Chocolates is a fictional chocolate company. The aim was to turn its raw sales data into an interactive dashboard that a sales manager could use to track revenue, cost, profit and team performance.

## Data
Two Excel workbooks provided by the professor: the main sales data and an extra-data file (salespeople, products, locations). **They are not published here**, because they were supplied for the course and their licence is unknown. Their content is embedded in the `.pbix` model.

## Method
The work followed the professor's step-by-step brief:
1. Load the Excel data into Power BI and set up the data model (sales, people, products, locations).
2. Add the company logo, title and a team slicer.
3. Add a calculated cost column and DAX measures in a dedicated measures table: Total Revenue, Total Cost, Total Profit, Profit %, Profit Target Met?
4. Build the report pages.

## Deliverables in this folder
- `Awesome Chocolates Project.pbix`: the Power BI report, with three pages.
  - **Page 1, "Sales Performance Report":** cards for total revenue, cost, profit and profit %; year-to-date area charts for revenue, cost, profit and profit %; an "Our People" table (salesperson, photo, profit, profit %); an "Our Product" table (revenue, target met); team and date slicers.
  - **Page 2:** amount by geography, profit by salesperson, revenue by category, amount by team.
  - **Page 3, "Forecasting":** total customers by day, total revenue by day and sum of boxes by day, each with Power BI's built-in forecast band.
- `screenshots/Forecasting.png`: page 3. Screenshots of pages 1 and 2 are not published because they display salesperson photos.

## What the dashboard shows
On page 1 (all teams, 2021–2022): total revenue $402.9K, total cost $147.2K, total profit $255.6K. These are figures from the course dataset, not business results.

## What I learned
- Building a star-like data model from flat Excel sheets.
- Writing basic DAX measures and keeping them in a dedicated measures table.
- Designing a one-page KPI report with slicers and conditional indicators.
- Daily trend charts with Power BI's built-in forecasting.

## Limitations
- Guided exercise: the structure and measures follow the professor's brief. The brief (81 pages) is instructor material and is not published.
- "Profit %" is formatted as a currency ($0.6) instead of a percentage.
- The "Our People" table on pages 1 and 2 displays salesperson photos from the course dataset. They remain inside the `.pbix`; no screenshot of them is published.
