# Superstore — sales analysis and visualisation with Python

| | |
|---|---|
| **Period** | February–March 2024 (notebook, script and charts dated 2 Mar 2024) |
| **Context** | Personal learning project |
| **Type** | Individual |
| **Tools** | Python, pandas, Matplotlib, seaborn, Jupyter |

## Objective
Practise exploratory data analysis in pandas on a retail dataset and answer five business questions with tables and charts.

## Data
"Global Superstore" sales data (51,290 order lines, 21 columns, orders from 2011 to 2014): a fictional retail dataset originally provided as Tableau sample data and widely redistributed on Kaggle.

**The dataset is not included in this folder:** the file's metadata names AnalytixLabs (a training provider) as its creator, and neither the specific source nor its licence could be verified. To run the notebook, download a copy of the Global Superstore dataset from Kaggle and save it as `superstore_sales.xlsx` next to the notebook.

## Workflow
1. Load the data and inspect it: first and last rows, shape, column types, missing values (none found) and descriptive statistics.
2. Derive a `month_year` field from the order date.
3. Answer each question with a group-by and a chart or table.

## Questions and results (from the notebook outputs)
| Question | Result |
|---|---|
| What is the overall sales trend? | Monthly sales line chart (`charts/Line Plot.png`). |
| Which are the top 10 products by sales? | Led by *Apple Smart Phone, Full Size* (86,936), then *Cisco Smart Phone, Full Size* (76,442). |
| Which are the most sold products (quantity)? | Led by *Staples* (876 units), then *Cardinal Index Tab, Clear* (337). |
| What is the most preferred ship mode? | Standard Class, by a wide margin (about 31,000 orders), ahead of Second Class, First Class and Same Day. |
| Which are the most profitable category and sub-category? | Technology, led by Copiers (258,568) and Phones (216,717); in Office Supplies, Appliances (141,681). |

## Deliverables in this folder
- `SalesAnalysis.ipynb`: the original notebook, with outputs.
- `Analyse et Visualisation des Ventes avec Pandas.py`: a script export of the notebook, as originally published in this repository.
- `charts/`: the five charts.

## Provenance
The five questions and the code structure closely match a widely shared public Superstore EDA walkthrough. This was a guided learning exercise rather than an original analysis design.

## What I learned
- Loading and auditing a dataset with pandas.
- Grouping, aggregating and sorting to answer business questions.
- Basic Matplotlib and seaborn visualisation.

## Limitations
- Descriptive analysis only: no statistical testing or modelling.
- The script export keeps Jupyter-specific lines (`get_ipython()`), so it runs inside Jupyter or IPython rather than as a plain Python script.
- Figures are monetary units of the fictional dataset.
