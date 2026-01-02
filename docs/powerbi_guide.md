# Power BI Dashboard User Guide

## Overview

This guide provides instructions for using the Surgery Wait Time Analytics Power BI dashboards. The dashboards provide comprehensive analysis of surgery wait times across Canada from 2008-2024.

## Connecting to the Database

### Initial Setup

1. **Open Power BI Desktop**
2. **Get Data** → **More...** → **Database** → **SQL Server database** (or **Other** → **SQLite database**)
3. Enter connection details:
   - For SQLite: Select the database file: `database/surgery_wait_times.db`
   - For SQL Server/PostgreSQL: Enter server and database details
4. Select **DirectQuery** or **Import** mode (Import recommended for better performance)

### Recommended Connection

Use the **v_wait_times_powerbi** view as the primary data source:

```sql
SELECT * FROM v_wait_times_powerbi
```

This view provides all necessary columns in a denormalized format optimized for Power BI.

## Data Model Setup

### Recommended Relationships

1. Create relationships between tables if using multiple tables
2. For v_wait_times_powerbi view: No relationships needed (all data denormalized)
3. If using separate dimension tables, create relationships:
   - fact_wait_times[province_id] → dim_province[province_id]
   - fact_wait_times[procedure_id] → dim_procedure[procedure_id]
   - fact_wait_times[time_id] → dim_time[time_id]
   - fact_wait_times[metric_id] → dim_metric[metric_id]

### Key Columns for Relationships

- **Province**: province_name (use as unique identifier or create province_key)
- **Procedure**: procedure_name (use as unique identifier or create procedure_key)
- **Time**: data_year (use as unique identifier)
- **Metric**: metric_name (use as unique identifier)

## Dashboard Pages

### Page 1: Executive Summary Dashboard

**Purpose**: High-level overview of key metrics and trends

**Key Visualizations**:
- **KPIs**: 
  - Average Wait Time (50th Percentile)
  - Target Compliance Percentage
  - Total Procedures Analyzed
- **Map**: Provincial comparison choropleth map
- **Trend Line**: Overall wait time trends over years
- **Top 5 Procedures**: Procedures with longest wait times
- **Alert Indicators**: Red/Yellow/Green status indicators

**Recommended DAX Measures**:
```dax
Avg Wait Time (50th) = 
CALCULATE(
    AVERAGE(v_wait_times_powerbi[indicator_result]),
    v_wait_times_powerbi[metric_name] = "50th_Percentile"
)

Target Compliance % = 
CALCULATE(
    AVERAGE(v_wait_times_powerbi[indicator_result]),
    v_wait_times_powerbi[metric_name] = "Percent_Meeting_Benchmark"
)
```

---

### Page 2: Statistical Analysis Dashboard

**Purpose**: Statistical distributions and analysis

**Key Visualizations**:
- **Histogram**: Distribution of wait times
- **Box Plot**: Wait time distributions by province/procedure
- **Correlation Matrix**: Heatmap showing correlations
- **Statistical Summary Table**: Mean, median, std dev, percentiles
- **Normality Test Results**: Statistical test outputs
- **Outlier Visualization**: Scatter plot with outlier indicators

**Recommended Filters**:
- Province (multi-select)
- Procedure (multi-select)
- Year range slider
- Metric type

---

### Page 3: Provincial Analysis

**Purpose**: Province-level comparisons and drill-down analysis

**Key Visualizations**:
- **Provincial Rankings Table**: Ranked by wait time
- **Comparison Bar Chart**: Side-by-side province comparison
- **Year-over-Year % Change**: Column chart showing YoY changes
- **Province Cards**: Individual province summary cards
- **Box Plots**: Distribution comparison by province

**Drill-Through**: 
- Click province → Navigate to detailed province page
- Click year → Navigate to trend analysis page

**Recommended DAX Measures**:
```dax
YoY Change = 
VAR CurrentYear = MAX(v_wait_times_powerbi[data_year])
VAR PreviousYear = CurrentYear - 1
VAR CurrentValue = 
    CALCULATE(
        AVERAGE(v_wait_times_powerbi[indicator_result]),
        v_wait_times_powerbi[data_year] = CurrentYear
    )
VAR PreviousValue = 
    CALCULATE(
        AVERAGE(v_wait_times_powerbi[indicator_result]),
        v_wait_times_powerbi[data_year] = PreviousYear
    )
RETURN CurrentValue - PreviousValue

YoY % Change = 
DIVIDE([YoY Change], [Previous Year Value], 0) * 100
```

---

### Page 4: Procedure Analysis

**Purpose**: Procedure-level analysis and comparisons

**Key Visualizations**:
- **Procedure Category Breakdown**: Pie/donut chart
- **Procedure Comparison Matrix**: Heatmap showing wait times by procedure
- **Wait Time Distribution**: Histogram by procedure
- **Volume vs Wait Time**: Scatter plot with regression line
- **Procedure Trends**: Line chart showing trends over time
- **Procedure Segmentation**: Clustered bar chart

**Recommended Visualizations**:
- Matrix visual for procedure comparisons
- Scatter chart with trend line for volume vs wait time analysis
- Line and clustered column chart for trends

---

### Page 5: Time Series & Trend Analysis

**Purpose**: Temporal analysis and trend identification

**Key Visualizations**:
- **Multi-Series Line Chart**: Trends by province/procedure
- **Time Series Decomposition**: Trend and seasonality components
- **Period-over-Period Analysis**: MoM, YoY comparisons
- **Moving Averages**: 3-year, 5-year moving averages
- **Seasonal Patterns**: Seasonal analysis charts
- **Trend Indicators**: Up/down arrows with annotations

**Recommended DAX Measures**:
```dax
3-Year Moving Average = 
AVERAGEX(
    DATESINPERIOD(
        'Calendar'[Date],
        MAX('Calendar'[Date]),
        -3,
        YEAR
    ),
    [Avg Wait Time]
)

YoY % Change = 
VAR CurrentValue = [Avg Wait Time]
VAR PreviousValue = 
    CALCULATE(
        [Avg Wait Time],
        SAMEPERIODLASTYEAR('Calendar'[Date])
    )
RETURN DIVIDE(CurrentValue - PreviousValue, PreviousValue, 0) * 100
```

---

### Page 6: Target Performance & Benchmarks

**Purpose**: Performance against targets and benchmarks

**Key Visualizations**:
- **Target Compliance Gauge**: Percentage meeting targets
- **Performance Scorecards**: Province/procedure scorecards
- **Benchmark Comparisons**: Actual vs target comparisons
- **Gap Analysis**: Bar chart showing gaps from targets
- **Progress Tracking**: Line chart showing progress over time
- **Performance Indicators**: Traffic light indicators

**Recommended DAX Measures**:
```dax
Meets Target = 
IF(
    [Avg Wait Time] <= [Target Value],
    1,
    0
)

Gap from Target = 
[Avg Wait Time] - [Target Value]

Target Compliance % = 
DIVIDE(
    COUNTROWS(FILTER(v_wait_times_powerbi, [Meets Target] = 1)),
    COUNTROWS(v_wait_times_powerbi),
    0
) * 100
```

---

### Page 7: Cohort & Segmentation Analysis

**Purpose**: Cohort and segmentation analysis

**Key Visualizations**:
- **Cohort Analysis Table**: Cohort retention/performance
- **Cohort Comparisons**: Side-by-side cohort comparisons
- **Segmentation Analysis**: Clustered segments
- **Cohort Trends**: Trend lines by cohort
- **Cross-Cohort Comparisons**: Matrix visualization

---

### Page 8: Detailed Analysis & Data Explorer

**Purpose**: Detailed data exploration and filtering

**Key Visualizations**:
- **Detailed Data Table**: All data with sorting and filtering
- **Advanced Filters**: Multi-dimensional slicers
- **Export Functionality**: Export to Excel/CSV
- **Drill-Through**: Navigate to other pages
- **Custom Calculations**: User-defined measures

**Recommended Slicers**:
- Province (hierarchy: Province → Region)
- Procedure (hierarchy: Category → Procedure)
- Year range
- Metric type
- Reporting level
- Outlier filter (Yes/No/All)

---

## DAX Measures Reference

### Key Performance Indicators

```dax
Total Procedures = COUNTROWS(v_wait_times_powerbi)

Avg Wait Time (50th Percentile) = 
CALCULATE(
    AVERAGE(v_wait_times_powerbi[indicator_result]),
    v_wait_times_powerbi[metric_name] = "50th_Percentile",
    v_wait_times_powerbi[indicator_result] > 0
)

Avg Wait Time (90th Percentile) = 
CALCULATE(
    AVERAGE(v_wait_times_powerbi[indicator_result]),
    v_wait_times_powerbi[metric_name] = "90th_Percentile",
    v_wait_times_powerbi[indicator_result] > 0
)

Target Compliance = 
CALCULATE(
    AVERAGE(v_wait_times_powerbi[indicator_result]),
    v_wait_times_powerbi[metric_name] = "Percent_Meeting_Benchmark"
)
```

### Time Intelligence Measures

```dax
Previous Year Value = 
CALCULATE(
    [Avg Wait Time (50th Percentile)],
    SAMEPERIODLASTYEAR('Calendar'[Date])
)

YoY Change = 
[Avg Wait Time (50th Percentile)] - [Previous Year Value]

YoY % Change = 
DIVIDE([YoY Change], [Previous Year Value], 0) * 100

YTD Average = 
CALCULATE(
    [Avg Wait Time (50th Percentile)],
    DATESYTD('Calendar'[Date])
)
```

### Statistical Measures

```dax
Median Wait Time = 
MEDIANX(
    FILTER(
        v_wait_times_powerbi,
        v_wait_times_powerbi[metric_name] = "50th_Percentile"
    ),
    v_wait_times_powerbi[indicator_result]
)

Standard Deviation = 
STDEVX.P(
    FILTER(
        v_wait_times_powerbi,
        v_wait_times_powerbi[metric_name] = "50th_Percentile"
    ),
    v_wait_times_powerbi[indicator_result]
)
```

## Best Practices

1. **Use DirectQuery for Large Datasets**: If dataset is large, use DirectQuery mode
2. **Import Mode for Performance**: For better performance, use Import mode and schedule refreshes
3. **Filter Early**: Apply filters at the page/visual level for better performance
4. **Use Aggregations**: Pre-aggregate data at import time for large datasets
5. **Optimize DAX**: Use CALCULATE efficiently, avoid circular dependencies
6. **Visual Best Practices**: 
   - Use appropriate chart types for data
   - Limit data points in visualizations
   - Use bookmarks for navigation
   - Create tooltips with additional context

## Troubleshooting

### Performance Issues

- Check if DirectQuery vs Import mode is appropriate
- Review query performance in Performance Analyzer
- Optimize DAX measures
- Reduce data model size (filter unnecessary data)

### Data Refresh Issues

- Check database connectivity
- Verify credentials
- Review refresh schedule
- Check for data type mismatches

### Visualization Issues

- Verify data types (especially date/number fields)
- Check for NULL values causing issues
- Review DAX measure syntax
- Verify relationships between tables

## Exporting and Sharing

1. **Publish to Power BI Service**: File → Publish → Select workspace
2. **Create App**: Package dashboards into an app for easy sharing
3. **Set Up Data Refresh**: Configure scheduled refreshes in Power BI Service
4. **Share Reports**: Use share functionality or embed in websites/apps

---

For more detailed SQL queries and view definitions, refer to `docs/sql_documentation.md`.

