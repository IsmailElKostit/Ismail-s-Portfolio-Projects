# COVID-19 — SQL data exploration and Power BI dashboard

| | |
|---|---|
| **Period** | January–February 2024 (data files dated 30 Jan 2024; SQL script and `.pbix` dated 12 Feb 2024) |
| **Context** | Personal learning project, following Alex Freberg's ("Alex the Analyst") public SQL and Power BI portfolio-project tutorial |
| **Type** | Individual |
| **Tools** | SQL Server, SQL Server Management Studio (T-SQL), Microsoft Excel, Power BI Desktop |

## Objective
Explore global COVID-19 case, death and vaccination data with SQL, then present the key figures in a Power BI dashboard.

## Data
- `data/CovidDeaths.xlsx` (85,172 rows, 59 columns) and `data/CovidVaccinations.xlsx` (85,172 rows, 37 columns): extracts of the **Our World in Data** COVID-19 dataset, split into deaths and vaccinations tables. The workbook metadata shows Alex Freberg as last editor: these are the tutorial's prepared extracts, not files I built from the raw source.
- **Licence:** Our World in Data publishes its data under Creative Commons BY. Data it republishes from third parties (for example, Johns Hopkins University case and death counts) keeps its original licence. **Source:** Our World in Data, "COVID-19 Pandemic", https://ourworldindata.org/coronavirus.

## SQL analysis (`SQLCoronaProject.sql`)
The early exploratory queries are kept as comments:
- likelihood of dying after infection in France;
- countries with the highest infection rate relative to population;
- countries with the highest death count.

The active queries produce the four tables used in Power BI:
1. **Global numbers:** total cases, total deaths and death percentage.
2. **Death count by location and continent.**
3. **Highest infection rate compared to population by country**, using a CTE.
4. **Total cases over time per continent and location.**

Techniques: filtering (`continent IS NOT NULL`), aggregation, type casting, CTEs.

## Power BI dashboard (`CovidProjectPowerBI.pbix`)
One page built on the SQL output tables:
- a "Global Numbers" card (total cases, total deaths, death percentage);
- "Total Death Count by Continent" (column chart);
- "Total Population Infected by Continent" (line chart over time);
- "Total Inflection by Country" (map; the title has a typo for "Infection").

## Provenance
The analysis questions and query structure follow the tutorial. My work was reproducing and adapting it (for example, the France death-likelihood query), running it in SQL Server, and building the Power BI dashboard from the results.

## What I learned
- Importing Excel data into SQL Server and querying it in SSMS.
- Writing aggregations, CTEs and casts for analysis-ready tables.
- Connecting query outputs to Power BI and building a first dashboard.

## Limitations
- **The "Total Death Count by Continent" chart counts records instead of summing deaths** (`CountNonNull` aggregation), so its values do not represent death totals.
- The data is a snapshot from early 2024 and is no longer updated.
- No screenshots of the dashboard are included; open the `.pbix` in Power BI Desktop.
