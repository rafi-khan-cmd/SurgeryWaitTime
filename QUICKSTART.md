# Quick Start Guide

## Getting Started

This guide will help you quickly get started with the Surgery Wait Time Analytics project.

## Prerequisites

1. **Python 3.8+** installed
2. **SQLite3** (usually included with Python)
3. **Power BI Desktop** (for dashboards - optional)
4. **Microsoft PowerPoint** (for presentations - optional)

## Installation

### Step 1: Install Python Dependencies

```bash
pip install -r requirements.txt
```

Or if you need to use system packages:

```bash
pip install -r requirements.txt --break-system-packages
```

### Step 2: Verify Data File

Ensure the Excel data file is in the project root:
- `wait-times-priority-procedures-in-canada-2025-data-tables-en.xlsx`

## Running the ETL Pipeline

### Option 1: Run Complete Pipeline (Recommended)

Run the complete ETL pipeline with a single command:

```bash
python run_etl_pipeline.py
```

This will:
1. Extract data from Excel
2. Clean and validate data
3. Perform statistical analysis
4. Transform and load into SQL database
5. Generate data profiling reports

### Option 2: Run Individual Steps

If you prefer to run steps individually:

```bash
# Step 1: Extract data
python src/etl/01_extract_data.py

# Step 2: Clean data
python src/etl/02_data_cleaning.py

# Step 3: Validate data
python src/etl/03_data_validation.py

# Step 4: Statistical analysis
python src/etl/04_statistical_analysis.py

# Step 5: Transform and load to database
python src/etl/05_transform_and_load.py

# Step 6: Data profiling
python src/etl/06_data_profiling.py
```

## Accessing the Database

### Using SQLite Command Line

```bash
sqlite3 database/surgery_wait_times.db
```

### Example Queries

```sql
-- View all tables
.tables

-- View database schema
.schema

-- Query the main Power BI view
SELECT * FROM v_wait_times_powerbi LIMIT 10;

-- Count records
SELECT COUNT(*) FROM fact_wait_times;

-- View provinces
SELECT * FROM dim_province;

-- View procedures
SELECT * FROM dim_procedure;
```

### Using Python

```python
from sqlalchemy import create_engine
import pandas as pd

# Connect to database
engine = create_engine('sqlite:///database/surgery_wait_times.db')

# Query data
df = pd.read_sql("SELECT * FROM v_wait_times_powerbi LIMIT 100", engine)
print(df.head())
```

## Connecting Power BI

### Step 1: Open Power BI Desktop

### Step 2: Get Data

1. Click **Get Data** → **More...**
2. Select **Database** → **SQL Server database** (or **Other** → **SQLite database**)
3. Enter connection details:
   - **Server**: (leave blank for SQLite)
   - **Database**: `database/surgery_wait_times.db` (for SQLite)
   - Or use SQL Server/PostgreSQL connection string if using those

### Step 3: Load Data

1. Select the view: `v_wait_times_powerbi`
2. Click **Load** (or **Transform Data** to preview first)

### Step 4: Build Dashboards

Refer to `docs/powerbi_guide.md` for detailed dashboard creation instructions.

## Viewing Results

### Output Files

After running the ETL pipeline, check these directories:

1. **data/processed/**: Intermediate processed data files
2. **outputs/reports/**: Statistical analysis reports
3. **outputs/visualizations/**: Generated charts and plots
4. **database/**: SQLite database file

### Key Reports

- `outputs/reports/04_statistical_*.csv`: Statistical analysis results
- `outputs/reports/03_validation_report.csv`: Data validation results
- `outputs/reports/06_profiling_*.csv`: Data profiling reports
- `outputs/visualizations/04_distribution_analysis.png`: Distribution plots

## Documentation

Comprehensive documentation is available in the `docs/` directory:

- **README.md**: Project overview and architecture
- **docs/schema_documentation.md**: Database schema details
- **docs/sql_documentation.md**: SQL views and query documentation
- **docs/powerbi_guide.md**: Power BI dashboard creation guide
- **docs/powerpoint_guide.md**: PowerPoint presentation guide
- **docs/analysis_report.md**: Statistical analysis report template

## Troubleshooting

### Common Issues

1. **ModuleNotFoundError**: Install missing packages with `pip install -r requirements.txt`
2. **Database locked**: Close any other connections to the database
3. **File not found**: Ensure you're running scripts from the project root directory
4. **Memory errors**: The dataset is large - ensure sufficient RAM available

### Getting Help

1. Check the documentation in `docs/`
2. Review error messages in the console output
3. Check log files if generated
4. Verify data file is in the correct location

## Next Steps

1. **Review Data**: Explore the database using SQL queries
2. **Create Dashboards**: Follow `docs/powerbi_guide.md` to create Power BI dashboards
3. **Generate Presentation**: Use `docs/powerpoint_guide.md` to create executive presentation
4. **Analyze Results**: Review `docs/analysis_report.md` for analysis insights
5. **Customize**: Modify scripts and queries for your specific needs

## Project Structure

```
SurgeryWaitTime/
├── data/                      # Data files
│   ├── raw/                   # Raw data (original Excel file)
│   └── processed/             # Processed data files
├── src/                       # Source code
│   ├── etl/                   # ETL scripts
│   ├── sql/                   # SQL scripts
│   │   ├── schema/            # Database schema
│   │   └── views/             # Analytical views
│   └── utils/                 # Utility functions
├── database/                  # SQLite database
├── outputs/                   # Output files
│   ├── reports/               # Analysis reports
│   ├── visualizations/        # Charts and plots
│   └── presentations/         # PowerPoint files
├── docs/                      # Documentation
├── requirements.txt           # Python dependencies
├── run_etl_pipeline.py        # Main pipeline runner
└── README.md                  # Project overview
```

## Support

For questions or issues:
1. Review the documentation
2. Check the code comments
3. Review the example queries in `docs/sql_documentation.md`

Happy analyzing! 🚀

