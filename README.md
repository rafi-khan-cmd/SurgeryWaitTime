# Surgery Wait Time Analytics

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![SQL](https://img.shields.io/badge/SQL-SQLite-green.svg)
![Power BI](https://img.shields.io/badge/Power%20BI-Desktop-orange.svg)

An end-to-end analysis of surgery wait times for priority procedures across Canada from 2008 to 2024, built on Canadian Institute for Health Information (CIHI) data (about 19,000 records spanning every province). The project takes the raw CIHI extracts, cleans and validates them, loads them into a SQLite star schema, and surfaces the results through SQL analytical views, a Power BI dashboard, and a Streamlit app.

I built it to practice the full data-analyst workflow on a real, messy public dataset: dimensional modelling, SQL that answers actual questions, statistical testing, and reporting that a non-technical reader can follow.

## Tech stack

- **Python** (pandas, numpy, scipy) — extraction, cleaning, validation, and statistical analysis
- **SQLite** — star-schema data warehouse with indexes and analytical views
- **Power BI** — interactive dashboard (`powerbi/surgery_wait_times_dashboard.pbix`)
- **Streamlit** — lightweight alternative dashboard (`dashboard.py`)

## Pipeline

The ETL runs as six ordered steps under `src/etl/`:

1. `01_extract_data.py` — pull the raw CIHI data
2. `02_data_cleaning.py` — standardize and clean
3. `03_data_validation.py` — validate against expected ranges and keys
4. `04_statistical_analysis.py` — descriptive and inferential statistics
5. `05_transform_and_load.py` — model into the star schema and load SQLite
6. `06_data_profiling.py` — profile the loaded warehouse

`run_etl_pipeline.py` runs all six in order.

## Project structure

```
data/processed/          cleaned exports (CSV/summary for Power BI)
src/
  etl/                   the six ordered ETL scripts
  sql/
    schema/              table + index DDL
    views/               analytical views
  utils/                 config and helpers
powerbi/                 .pbix dashboard, DAX measures, build guide, M script
database/                surgery_wait_times.db (SQLite)
outputs/
  presentations/         executive PowerPoint
docs/                    schema, SQL, and analysis documentation
dashboard.py             Streamlit dashboard
export_for_powerbi.py    export helper for Power BI
requirements.txt
```

## Getting started

```bash
pip install -r requirements.txt
python run_etl_pipeline.py
```

That rebuilds the SQLite database from the raw data. To run the Streamlit dashboard afterward:

```bash
pip install -r requirements_dashboard.txt
streamlit run dashboard.py
```

The Power BI dashboard (`powerbi/surgery_wait_times_dashboard.pbix`) opens in Power BI Desktop; `powerbi/POWERBI_BUILD_GUIDE.md` documents how it was built.

### Prerequisites

- Python 3.8+
- SQLite (bundled with Python)
- Power BI Desktop — optional, for the `.pbix` dashboard

## What's in it

- A dimensional (star schema) model over 17 years of wait-time data
- SQL analytical views using CTEs and window functions
- Descriptive and inferential statistics on wait-time trends across provinces and procedures
- A Power BI dashboard with DAX measures, plus a Streamlit equivalent
- Schema, SQL, and analysis documentation under `docs/`

## Data source

Canadian Institute for Health Information (CIHI) — *Wait Times for Priority Procedures in Canada*, 2008–2024.

## Author

Rafiul Alam Khan
[GitHub](https://github.com/rafi-khan-cmd) · [LinkedIn](https://www.linkedin.com/in/rafiul-alam-k-3a20392b0/) · alamkhanrafiul@gmail.com
