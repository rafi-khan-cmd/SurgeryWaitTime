# SQL Query Documentation

## Overview

This document describes the SQL views, queries, and stored procedures used in the Surgery Wait Time Analytics platform. All queries are optimized for analytical workloads and designed for use with Power BI and other business intelligence tools.

## Analytical Views

### v_wait_time_summary

**Purpose**: Provides multi-level aggregations with statistical measures for wait times.

**Use Cases**:
- Overall summary statistics by province, procedure, and year
- Average, minimum, maximum, and median wait times
- Record counts for data quality checks

**Key Columns**:
- `province_name`, `procedure_name`, `procedure_category`
- `data_year`, `metric_name`
- `avg_value`, `min_value`, `max_value`, `median_value`
- `record_count`

**Example Query**:
```sql
SELECT * 
FROM v_wait_time_summary 
WHERE province_name = 'Ontario' 
  AND procedure_name = 'Cataract Surgery'
  AND metric_name = '50th_Percentile'
ORDER BY data_year;
```

**Performance Notes**: Uses GROUP BY aggregations. Consider filtering by province/procedure for better performance.

---

### v_provincial_comparison

**Purpose**: Enables cross-province benchmarking with ranking capabilities.

**Use Cases**:
- Compare wait times across provinces
- Identify best/worst performing provinces
- Rank provinces by procedure type

**Key Columns**:
- `province_name`, `procedure_name`, `metric_name`, `data_year`
- `avg_value`, `min_value`, `max_value`
- `province_rank` - Rank (1 = best/lowest wait time)

**Example Query**:
```sql
SELECT * 
FROM v_provincial_comparison 
WHERE procedure_name = 'Cataract Surgery' 
  AND metric_name = '90th_Percentile'
  AND data_year = 2024
ORDER BY province_rank;
```

**Performance Notes**: Uses window functions (RANK) for ranking. Excludes Canada total row.

---

### v_trend_analysis

**Purpose**: Provides time series analysis with moving averages and year-over-year calculations.

**Use Cases**:
- Track wait time trends over time
- Calculate year-over-year changes
- Identify trends and patterns

**Key Columns**:
- `province_name`, `procedure_name`, `metric_name`, `data_year`
- `avg_value` - Average value for the year
- `prev_year_value` - Previous year's value (using LAG)
- `yoy_change` - Absolute change from previous year
- `yoy_percent_change` - Percentage change from previous year
- `moving_avg_3yr` - 3-year moving average

**Example Query**:
```sql
SELECT * 
FROM v_trend_analysis 
WHERE province_name = 'Ontario' 
  AND procedure_name = 'Hip Replacement'
  AND metric_name = '50th_Percentile'
ORDER BY data_year;
```

**SQL Techniques Used**:
- Window functions: `LAG()`, `AVG() OVER()`
- Partitioning by province, procedure, metric
- Ordering by year for time series calculations

---

### v_procedure_rankings

**Purpose**: Ranks procedures by wait times with quartile classifications.

**Use Cases**:
- Identify procedures with longest/shortest wait times
- Classify procedures into quartiles
- Compare procedure performance

**Key Columns**:
- `procedure_name`, `procedure_category`
- `avg_value`, `min_value`, `max_value`
- `rank_by_avg_wait_time` - Rank (1 = longest wait time)
- `quartile` - Quartile classification (1-4, 1 = longest wait times)

**Example Query**:
```sql
SELECT * 
FROM v_procedure_rankings 
WHERE quartile = 4  -- Longest wait times
ORDER BY rank_by_avg_wait_time;
```

**SQL Techniques Used**:
- `RANK()` window function
- `NTILE(4)` for quartile classification
- Aggregations with GROUP BY

---

### v_target_compliance

**Purpose**: Measures performance against targets with gap analysis.

**Use Cases**:
- Check if provinces/procedures meet benchmarks
- Calculate gaps from target values
- Track compliance over time

**Target Benchmarks**:
- 50th Percentile: Target < 30 days
- 90th Percentile: Target < 90 days
- Percent Meeting Benchmark: Target > 80%

**Key Columns**:
- `province_name`, `procedure_name`, `metric_name`, `data_year`
- `actual_value` - Actual metric value
- `target_value` - Target benchmark value
- `meets_target` - 1 if meets target, 0 otherwise
- `gap_from_target` - Difference from target (positive = above target for wait times)

**Example Query**:
```sql
SELECT * 
FROM v_target_compliance 
WHERE meets_target = 0  -- Procedures not meeting targets
ORDER BY gap_from_target DESC;
```

---

### v_statistical_summary

**Purpose**: Pre-calculated statistical measures for faster analysis.

**Use Cases**:
- Quick access to statistical summaries
- Sample size validation
- Distribution analysis

**Key Columns**:
- `province_name`, `procedure_name`, `metric_name`
- `sample_size`, `mean_value`, `median_value`
- `min_value`, `max_value`, `range_value`
- `std_dev` - Standard deviation

**Example Query**:
```sql
SELECT * 
FROM v_statistical_summary 
WHERE province_name = 'Ontario'
ORDER BY std_dev DESC;  -- Highest variability
```

---

### v_wait_time_distribution

**Purpose**: Distribution analysis with binning for histogram creation.

**Use Cases**:
- Create histograms and distribution charts
- Analyze wait time ranges
- Identify common wait time bands

**Key Columns**:
- `province_name`, `procedure_name`, `metric_name`, `data_year`
- `indicator_result` - Actual wait time value
- `wait_time_bin` - Binned category (0-29 days, 30-59 days, etc.)
- `is_outlier` - Outlier flag

**Binning Logic**:
- 0-29 days
- 30-59 days
- 60-89 days
- 90-179 days
- 180-364 days
- 365+ days

**Example Query**:
```sql
SELECT wait_time_bin, COUNT(*) as frequency
FROM v_wait_time_distribution 
WHERE province_name = 'Ontario' 
  AND procedure_name = 'Cataract Surgery'
GROUP BY wait_time_bin
ORDER BY wait_time_bin;
```

---

### v_outlier_analysis

**Purpose**: Identifies and analyzes outliers with z-scores.

**Use Cases**:
- Identify data quality issues
- Understand extreme values
- Data validation

**Key Columns**:
- `province_name`, `procedure_name`, `metric_name`, `data_year`
- `indicator_result` - Outlier value
- `is_outlier` - Always 1 in this view
- `z_score` - Z-score calculation (higher absolute value = more extreme)

**Example Query**:
```sql
SELECT * 
FROM v_outlier_analysis 
ORDER BY ABS(z_score) DESC  -- Most extreme outliers first
LIMIT 100;
```

**SQL Techniques Used**:
- Subqueries for mean and standard deviation calculations
- Z-score formula: (value - mean) / std_dev

---

### v_wait_times_powerbi

**Purpose**: Simplified denormalized view optimized for Power BI connections.

**Use Cases**:
- Primary view for Power BI data model
- Direct column access without joins
- Simplified data model for reporting

**Key Columns**:
- All dimension attributes denormalized (province_name, procedure_name, etc.)
- All fact table measures (indicator_result, is_outlier, etc.)
- Time attributes (data_year, fiscal_year, quarter)

**Example Query**:
```sql
SELECT 
    province_name,
    procedure_name,
    data_year,
    AVG(indicator_result) as avg_wait_time
FROM v_wait_times_powerbi 
WHERE metric_name = '50th_Percentile'
GROUP BY province_name, procedure_name, data_year;
```

**Performance Notes**: This view uses JOINs but is optimized for read-heavy analytical workloads. Power BI can create relationships based on dimension keys.

---

## Common Query Patterns

### Trend Analysis Query

```sql
-- Compare wait times across years for a specific procedure
SELECT 
    province_name,
    data_year,
    AVG(CASE WHEN metric_name = '50th_Percentile' THEN indicator_result END) as median_wait_time,
    AVG(CASE WHEN metric_name = '90th_Percentile' THEN indicator_result END) as p90_wait_time
FROM v_wait_times_powerbi
WHERE procedure_name = 'Cataract Surgery'
  AND province_name = 'Ontario'
GROUP BY province_name, data_year
ORDER BY data_year;
```

### Provincial Comparison Query

```sql
-- Compare provinces for a specific procedure and year
SELECT 
    province_name,
    AVG(CASE WHEN metric_name = '50th_Percentile' THEN indicator_result END) as median_wait_time,
    AVG(CASE WHEN metric_name = '90th_Percentile' THEN indicator_result END) as p90_wait_time
FROM v_wait_times_powerbi
WHERE procedure_name = 'Hip Replacement'
  AND data_year = 2024
  AND province_name != 'Canada'
GROUP BY province_name
ORDER BY median_wait_time;
```

### Top Procedures by Wait Time

```sql
-- Find procedures with longest wait times
SELECT 
    procedure_name,
    procedure_category,
    AVG(indicator_result) as avg_wait_time,
    COUNT(*) as record_count
FROM v_wait_times_powerbi
WHERE metric_name = '50th_Percentile'
  AND data_year = 2024
GROUP BY procedure_name, procedure_category
ORDER BY avg_wait_time DESC
LIMIT 10;
```

---

## SQL Best Practices

1. **Use Views**: Prefer using analytical views over querying fact/dimension tables directly
2. **Filter Early**: Apply WHERE clauses before aggregations for better performance
3. **Index Usage**: Queries automatically use indexes on foreign keys and common filter columns
4. **Avoid SELECT ***: Select only needed columns in production queries
5. **Handle NULLs**: Use COALESCE or CASE statements to handle NULL indicator_result values
6. **Time Filtering**: Always filter by time_id or data_year for time-based analysis

---

## Performance Considerations

- **Indexes**: All foreign keys and common filter columns are indexed
- **Composite Indexes**: Multiple composite indexes support common query patterns
- **View Materialization**: Views are not materialized - they execute queries each time
- **Large Datasets**: For very large result sets, consider pagination or TOP/LIMIT clauses

---

## Future Enhancements

- Stored procedures for parameterized queries
- Materialized views for frequently accessed aggregations
- Partitioning strategies for time-based data
- Additional statistical calculations in views

