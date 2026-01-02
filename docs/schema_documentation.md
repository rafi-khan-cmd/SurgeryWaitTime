# Database Schema Documentation

## Overview

The Surgery Wait Time Analytics database uses a **star schema** design optimized for analytical queries and business intelligence. The schema consists of one fact table and four dimension tables.

## Schema Diagram

```
fact_wait_times (Fact Table)
    ├── province_id → dim_province
    ├── procedure_id → dim_procedure
    ├── time_id → dim_time
    └── metric_id → dim_metric
```

## Dimension Tables

### dim_province

Geographic dimension containing province information.

| Column | Type | Description |
|--------|------|-------------|
| province_id | INTEGER PRIMARY KEY | Unique identifier for province |
| province_code | TEXT UNIQUE | Short code for province (e.g., 'ALBERTA') |
| province_name | TEXT NOT NULL | Full province name |
| region | TEXT | Regional classification (future use) |
| is_canada_total | INTEGER | 1 if this is the Canada total row, 0 otherwise |
| created_date | TIMESTAMP | Record creation timestamp |
| modified_date | TIMESTAMP | Record modification timestamp |

**Example Values:**
- Alberta, British Columbia, Ontario, Quebec, etc.
- Canada (aggregate row)

**Indexes:**
- Primary key: province_id
- Unique index: province_code
- Index: province_name

---

### dim_procedure

Procedure/indicator dimension containing surgical procedure information.

| Column | Type | Description |
|--------|------|-------------|
| procedure_id | INTEGER PRIMARY KEY | Unique identifier for procedure |
| procedure_code | TEXT UNIQUE | Short code for procedure |
| procedure_name | TEXT NOT NULL | Full procedure name (e.g., 'Cataract Surgery') |
| procedure_category | TEXT | Category grouping (e.g., 'Cancer Surgery', 'Cardiac') |
| priority_level | TEXT | Priority level (future use) |
| created_date | TIMESTAMP | Record creation timestamp |
| modified_date | TIMESTAMP | Record modification timestamp |

**Categories:**
- Cancer Surgery (e.g., Breast Cancer Surgery, Colorectal Cancer Surgery)
- Cardiac (e.g., CABG)
- Ophthalmology (e.g., Cataract Surgery)
- Orthopedics (e.g., Hip Replacement, Knee Replacement)
- Diagnostic (e.g., CT Scan, MRI)
- Other

**Indexes:**
- Primary key: procedure_id
- Unique index: procedure_code
- Index: procedure_name

---

### dim_time

Time/calendar dimension for temporal analysis.

| Column | Type | Description |
|--------|------|-------------|
| time_id | INTEGER PRIMARY KEY | Year value (e.g., 2008, 2009) |
| data_year | INTEGER NOT NULL | Calendar year |
| fiscal_year | TEXT | Fiscal year string (e.g., 'FY2024') |
| quarter | INTEGER | Quarter number (1-4) |
| quarter_name | TEXT | Quarter name (Q1, Q2, Q3, Q4) |
| is_leap_year | INTEGER | 1 if leap year, 0 otherwise |
| created_date | TIMESTAMP | Record creation timestamp |
| modified_date | TIMESTAMP | Record modification timestamp |

**Time Range:** 2008-2024

**Indexes:**
- Primary key: time_id
- Unique index: data_year
- Index: data_year

---

### dim_metric

Metric dimension describing the type of measurement.

| Column | Type | Description |
|--------|------|-------------|
| metric_id | INTEGER PRIMARY KEY | Unique identifier for metric |
| metric_code | TEXT UNIQUE | Short code for metric |
| metric_name | TEXT NOT NULL | Full metric name |
| unit_of_measurement | TEXT NOT NULL | Unit (Days, Number of cases, Proportion) |
| is_percentile | INTEGER | 1 if percentile metric, 0 otherwise |
| percentile_value | INTEGER | Percentile value (50, 90, etc.) |
| created_date | TIMESTAMP | Record creation timestamp |
| modified_date | TIMESTAMP | Record modification timestamp |

**Metrics:**
- 50th Percentile (Median wait time in Days)
- 90th Percentile (90th percentile wait time in Days)
- Percent Meeting Benchmark (Proportion)
- Volume (Number of cases)

**Indexes:**
- Primary key: metric_id
- Unique index: metric_code
- Index: metric_code

---

## Fact Table

### fact_wait_times

Main fact table containing wait time measurements and metrics.

| Column | Type | Description |
|--------|------|-------------|
| fact_id | INTEGER PRIMARY KEY | Unique identifier for fact record |
| province_id | INTEGER NOT NULL | Foreign key to dim_province |
| procedure_id | INTEGER NOT NULL | Foreign key to dim_procedure |
| time_id | INTEGER NOT NULL | Foreign key to dim_time |
| metric_id | INTEGER NOT NULL | Foreign key to dim_metric |
| reporting_level | TEXT | Reporting level (Provincial, Regional) |
| region | TEXT | Region name (if regional data) |
| indicator_result | REAL | The actual metric value (wait time, volume, percentage) |
| is_outlier | INTEGER | 1 if flagged as outlier, 0 otherwise |
| source_system | TEXT | Source system identifier (default: 'CIHI') |
| created_date | TIMESTAMP | Record creation timestamp |
| modified_date | TIMESTAMP | Record modification timestamp |

**Foreign Key Relationships:**
- province_id → dim_province.province_id
- procedure_id → dim_procedure.procedure_id
- time_id → dim_time.time_id
- metric_id → dim_metric.metric_id

**Constraints:**
- Unique constraint: (province_id, procedure_id, time_id, metric_id, reporting_level, region)
- Check constraints on indicator_result (future enhancement)

**Indexes:**
- Primary key: fact_id
- Foreign key indexes: province_id, procedure_id, time_id, metric_id
- Analytical indexes: reporting_level, indicator_result, is_outlier
- Composite indexes: 
  - (time_id, procedure_id)
  - (province_id, time_id)
  - (province_id, procedure_id, time_id)
  - (time_id, metric_id)
  - (time_id, procedure_id, metric_id)
  - (province_id, procedure_id, time_id)
  - (is_outlier, indicator_result)
  - (indicator_result, time_id)

---

## Data Model Relationships

```
dim_province (1) ──< (many) fact_wait_times
dim_procedure (1) ──< (many) fact_wait_times
dim_time (1) ──< (many) fact_wait_times
dim_metric (1) ──< (many) fact_wait_times
```

**Cardinality:**
- One province can have many wait time records
- One procedure can have many wait time records
- One time period can have many wait time records
- One metric type can have many wait time records
- Each fact record belongs to exactly one province, procedure, time, and metric

---

## Analytical Views

The database includes several pre-built analytical views for common queries:

1. **v_wait_time_summary**: Multi-level aggregations with statistical measures
2. **v_provincial_comparison**: Cross-province benchmarking
3. **v_trend_analysis**: Time series with moving averages and YoY calculations
4. **v_procedure_rankings**: Procedure rankings with quartile classifications
5. **v_target_compliance**: Performance against targets with gap analysis
6. **v_statistical_summary**: Pre-calculated statistical measures
7. **v_wait_time_distribution**: Distribution analysis with binning
8. **v_outlier_analysis**: Identified outliers with z-scores
9. **v_wait_times_powerbi**: Simplified view optimized for Power BI connections

See `sql/views/analytical_views.sql` for complete view definitions.

---

## Data Quality Considerations

- **Referential Integrity**: All foreign keys are enforced
- **Data Validation**: Check constraints ensure data quality
- **Outlier Detection**: Outliers are flagged but not removed
- **Audit Trail**: Created and modified timestamps track data lineage
- **Null Handling**: Indicator_result can be NULL (missing data)

---

## Performance Optimizations

- **Indexes**: Comprehensive indexing strategy for common query patterns
- **Star Schema**: Denormalized design optimized for analytical queries
- **Materialized Views**: (Future enhancement) Pre-aggregated data for common queries
- **Partitioning**: (Future enhancement) Time-based partitioning for large datasets

---

## Usage Notes

1. Always join dimension tables to get readable names (province_name, procedure_name, etc.)
2. Use analytical views for common queries instead of querying fact table directly
3. Filter on time_id (year) for time-based analysis
4. Use is_outlier flag to exclude outliers in analysis when needed
5. Check indicator_result IS NOT NULL to filter out missing data

