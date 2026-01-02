# Surgery Wait Time Analytics

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![SQL](https://img.shields.io/badge/SQL-SQLite-green.svg)](https://www.sqlite.org/)
[![PowerBI](https://img.shields.io/badge/Power%20BI-Desktop-orange.svg)](https://powerbi.microsoft.com/)

## Overview

Analysis of surgery wait times for priority procedures across Canada (2008-2024). Includes ETL pipeline, SQL database design, Power BI dashboards, and statistical analysis.

### Power BI Dashboard

- **File**: `powerbi/surgery_wait_times_dashboard.pbix`
- **View**: Download and open in Power BI Desktop
- **Alternative**: Streamlit dashboard available in `dashboard.py`

## Tech Stack

- **Python**: Data extraction, transformation, cleaning, and statistical analysis
- **SQL (SQLite)**: Data warehousing with star schema design
- **Power BI**: Interactive dashboards and visualizations
- **PowerPoint**: Executive presentation of findings (see `outputs/presentations/`)

## Project Structure

```
SurgeryWaitTime/
├── data/
│   └── raw/                          # Raw data files
├── src/
│   ├── etl/
│   │   ├── 01_extract_data.py        # Data extraction
│   │   ├── 02_data_cleaning.py       # Data cleaning
│   │   ├── 03_data_validation.py     # Data validation
│   │   ├── 04_statistical_analysis.py # Statistical analysis
│   │   ├── 05_transform_and_load.py  # Transform and load to SQL
│   │   └── 06_data_profiling.py      # Data profiling
│   ├── sql/
│   │   ├── schema/
│   │   │   ├── 01_create_tables.sql  # Table creation
│   │   │   └── 02_create_indexes.sql # Indexes
│   │   └── views/
│   │       └── analytical_views.sql  # Analytical views
│   └── utils/
│       ├── config.py                 # Configuration
│       └── helpers.py                # Helper functions
├── powerbi/
│   ├── surgery_wait_times_dashboard.pbix  # Complete Power BI dashboard
│   ├── DAX_MEASURES.txt              # DAX measures reference
│   └── POWERBI_BUILD_GUIDE.md        # Dashboard building guide
├── database/
│   └── surgery_wait_times.db         # SQLite database
├── outputs/
│   ├── reports/                      # Analysis reports
│   ├── visualizations/               # Charts and plots
│   └── presentations/                # PowerPoint files
├── docs/
│   ├── schema_documentation.md       # Database schema docs
│   ├── sql_documentation.md          # SQL query documentation
│   └── analysis_report.md            # Statistical analysis report
├── requirements.txt                  # Python dependencies
└── README.md                         # This file

```

## Setup Instructions

### Prerequisites

- Python 3.8+
- SQLite3 (usually included with Python)
- Power BI Desktop (for dashboards - optional)
- Microsoft PowerPoint (for presentations - optional)

### Installation

1. Clone or download this repository
2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Run the complete ETL pipeline:
```bash
python run_etl_pipeline.py
```

Or run individual steps (see QUICKSTART.md for details):
```bash
python src/etl/01_extract_data.py
python src/etl/02_data_cleaning.py
python src/etl/03_data_validation.py
python src/etl/04_statistical_analysis.py
python src/etl/05_transform_and_load.py
python src/etl/06_data_profiling.py
```

## Features

- ETL pipeline for data processing
- Star schema database design
- Statistical analysis and reporting
- SQL analytical views
- Power BI dashboards
- Executive presentation

## Skills Demonstrated

- Data modeling (dimensional/star schema)
- ETL/ELT processes
- Advanced SQL (CTEs, window functions, complex joins)
- Statistical analysis (descriptive, inferential, hypothesis testing)
- Power BI development (DAX, relationships, visualizations)
- Data quality and validation
- Business intelligence and analytics
- Documentation and communication

## Data Source

Canadian Institute for Health Information (CIHI) - Wait Times for Priority Procedures in Canada, 2008-2024

