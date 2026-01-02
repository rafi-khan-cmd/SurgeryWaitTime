# Power BI Dashboard Build Guide

Complete step-by-step guide to build all 8 dashboard pages in Power BI Desktop.

---

## Prerequisites

1. **Power BI Desktop** installed (free download: https://powerbi.microsoft.com/desktop/)
2. **Database ready**: Run `python run_etl_pipeline.py` first
3. **SQLite ODBC Driver** (for SQLite connection) OR export data to CSV

---

## Step 1: Connect to Data Source

### Option A: Connect to SQLite Database (Recommended)

1. Open Power BI Desktop
2. **Get Data** → **More...** → **Other** → **SQLite database**
3. Browse to: `database/surgery_wait_times.db`
4. Select the view: **v_wait_times_powerbi**
5. Click **Load**

**Note**: If SQLite option doesn't appear, install SQLite ODBC driver or use Option B.

### Option B: Export to CSV and Import

1. Export data from SQLite:
   ```bash
   sqlite3 database/surgery_wait_times.db
   .mode csv
   .headers on
   .output data/powerbi_export.csv
   SELECT * FROM v_wait_times_powerbi;
   .quit
   ```

2. In Power BI Desktop:
   - **Get Data** → **Text/CSV**
   - Select `data/powerbi_export.csv`
   - Click **Load**

### Option C: Use Power Query Script

1. In Power BI Desktop, go to **Transform Data**
2. Click **Advanced Editor**
3. Copy the script from `POWER_QUERY_M_SCRIPT.txt`
4. Modify connection path if needed
5. Click **Done**

---

## Step 2: Data Model Setup

### Verify Data Types

1. Go to **Data** view (left sidebar)
2. Verify column data types:
   - `data_year`: Whole Number
   - `indicator_result`: Decimal Number
   - `province_name`, `procedure_name`, `metric_name`: Text
   - `is_outlier`: Whole Number (0 or 1)

### Create Date Table (Optional but Recommended)

1. **Modeling** tab → **New Table**
2. Enter DAX:
```dax
DateTable = 
ADDCOLUMNS(
    CALENDAR(2008, 2024),
    "Year", YEAR([Date]),
    "Year Name", FORMAT([Date], "YYYY"),
    "Quarter", "Q" & FORMAT([Date], "Q"),
    "Quarter Number", QUARTER([Date])
)
```
3. Create relationship: `DateTable[Year]` → `v_wait_times_powerbi[data_year]`

---

## Step 3: Add DAX Measures

1. Go to **Modeling** tab
2. Click **New Measure**
3. Copy measures from `DAX_MEASURES.txt` one by one
4. Key measures to create first:
   - `Avg Wait Time (50th Percentile)`
   - `Avg Wait Time (90th Percentile)`
   - `YoY Change`
   - `YoY % Change`
   - `Meets Target (50th)`

**Tip**: Create measures in a separate table called "Measures" for organization.

---

## Step 4: Build Dashboard Pages

### Page 1: Executive Summary Dashboard

**Layout**:
- **Top Row**: 4 KPI Cards
  - Avg Wait Time (50th Percentile)
  - Target Compliance %
  - Total Procedures
  - YoY % Change

- **Middle Row**: Map + Trend Chart
  - Left: Choropleth map of Canada (if map visual available)
  - Right: Line chart showing trend over time

- **Bottom Row**: Top Procedures Table
  - Table visual with top 5 procedures by wait time

**Steps**:
1. Create new page: Right-click pages → **New Page** → Rename to "Executive Summary"
2. Add KPI cards: **Visualizations** → **Card**
3. Drag measure to **Fields**
4. Repeat for all KPIs
5. Add line chart: **Line chart** visual
6. Drag `data_year` to X-axis, `Avg Wait Time (50th Percentile)` to Y-axis
7. Add table: **Table** visual
8. Add `procedure_name` and `Avg Wait Time (50th Percentile)`
9. Sort by wait time descending
10. Add top N filter: Show top 5

---

### Page 2: Statistical Analysis Dashboard

**Layout**:
- **Top**: Distribution histogram
- **Middle**: Box plot (if available) or bar chart
- **Bottom**: Statistical summary table

**Steps**:
1. Create new page: "Statistical Analysis"
2. Add histogram:
   - **Column chart** visual
   - `indicator_result` on X-axis (use bins)
   - Count on Y-axis
   - Filter: `metric_name = "50th_Percentile"`
3. Add box plot:
   - **Box and whisker chart** (if available)
   - Or use **Clustered column chart**
   - Group by province or procedure
4. Add table with statistics:
   - Columns: Mean, Median, Std Dev, Min, Max
   - Use DAX measures for calculations

---

### Page 3: Provincial Analysis

**Layout**:
- **Top**: Provincial comparison bar chart
- **Middle**: Provincial rankings table
- **Bottom**: Year-over-year change chart

**Steps**:
1. Create new page: "Provincial Analysis"
2. Add bar chart:
   - **Clustered bar chart**
   - `province_name` on Y-axis
   - `Avg Wait Time (50th Percentile)` on X-axis
   - Sort descending
3. Add rankings table:
   - Use `Provincial Rank` measure
   - Add `province_name`, `Avg Wait Time (50th Percentile)`, `Provincial Rank`
4. Add YoY chart:
   - **Clustered column chart**
   - `province_name` on X-axis
   - `YoY % Change` on Y-axis
   - Add color coding (green for negative, red for positive)

**Drill-through Setup**:
1. Right-click page → **Page Information**
2. Enable **Allow drill through**
3. Create drill-through page (optional)

---

### Page 4: Procedure Analysis

**Layout**:
- **Top**: Procedure category breakdown (pie chart)
- **Middle**: Procedure comparison matrix
- **Bottom**: Volume vs Wait Time scatter plot

**Steps**:
1. Create new page: "Procedure Analysis"
2. Add pie chart:
   - **Pie chart** visual
   - `procedure_category` for legend
   - `Avg Wait Time (50th Percentile)` for values
3. Add matrix:
   - **Matrix** visual
   - Rows: `procedure_name`
   - Columns: `data_year`
   - Values: `Avg Wait Time (50th Percentile)`
   - Format as heatmap (conditional formatting)
4. Add scatter plot:
   - **Scatter chart** visual
   - X-axis: Volume (filter `metric_name = "Volume"`)
   - Y-axis: `Avg Wait Time (50th Percentile)`
   - Details: `procedure_name`
   - Add trend line

---

### Page 5: Time Series & Trend Analysis

**Layout**:
- **Top**: Multi-series line chart
- **Middle**: Year-over-year comparison
- **Bottom**: Moving average chart

**Steps**:
1. Create new page: "Trends"
2. Add multi-line chart:
   - **Line chart** visual
   - `data_year` on X-axis
   - `Avg Wait Time (50th Percentile)` on Y-axis
   - Legend: `province_name` or `procedure_name`
3. Add YoY chart:
   - **Clustered column chart**
   - `data_year` on X-axis
   - `YoY % Change` on Y-axis
   - Add reference line at 0
4. Add moving average:
   - Create `3-Year Moving Average` measure
   - Add to line chart as second Y-axis

---

### Page 6: Target Performance & Benchmarks

**Layout**:
- **Top**: Gauge chart (compliance percentage)
- **Middle**: Gap analysis chart
- **Bottom**: Performance scorecards

**Steps**:
1. Create new page: "Targets & Benchmarks"
2. Add gauge:
   - **Gauge** visual (if available)
   - Value: `Target Compliance %`
   - Target: 80%
3. Add gap analysis:
   - **Clustered bar chart**
   - `province_name` or `procedure_name` on Y-axis
   - `Gap from Target` on X-axis
   - Add reference line at 0
4. Add scorecards:
   - **Multi-row card** visual
   - Add KPIs: `Meets Target (50th)`, `Gap from Target`, etc.

---

### Page 7: Cohort & Segmentation Analysis

**Layout**:
- Cohort analysis table
- Cohort trend lines

**Steps**:
1. Create new page: "Cohorts"
2. Add cohort table:
   - **Matrix** visual
   - Group by year cohorts
   - Show wait time trends
3. Add trend lines:
   - **Line chart** visual
   - Show cohort performance over time

**Note**: This page is optional and depends on data structure.

---

### Page 8: Detailed Analysis & Data Explorer

**Layout**:
- Large data table with filters
- Export functionality

**Steps**:
1. Create new page: "Data Explorer"
2. Add slicers:
   - **Slicer** visual for `province_name` (multi-select)
   - **Slicer** for `procedure_name`
   - **Slicer** for `data_year` (range)
   - **Slicer** for `metric_name`
3. Add data table:
   - **Table** visual
   - Add all relevant columns
   - Enable sorting and filtering
4. Add export button (if using Power BI Service)

---

## Step 5: Add Slicers and Filters

### Common Slicers (Add to all pages):

1. **Province Slicer**:
   - Visual type: **Slicer**
   - Field: `province_name`
   - Style: Dropdown or List (multi-select)

2. **Year Range Slicer**:
   - Visual type: **Slicer**
   - Field: `data_year`
   - Type: Between

3. **Procedure Slicer**:
   - Visual type: **Slicer**
   - Field: `procedure_name`
   - Multi-select enabled

4. **Metric Slicer**:
   - Visual type: **Slicer**
   - Field: `metric_name`
   - Multi-select enabled

**Tip**: Use "Sync slicers" feature to sync slicers across pages.

---

## Step 6: Formatting and Design

### Theme Setup:

1. **View** tab → **Themes** → Choose theme or customize
2. Consistent colors throughout
3. Professional fonts (Calibri, Arial)

### Visual Formatting:

1. **Format** pane (paint roller icon)
2. For each visual:
   - Titles: Clear, descriptive
   - Colors: Consistent palette
   - Fonts: Readable sizes
   - Gridlines: Subtle
   - Legends: Clear positioning

### Page Layout:

1. Use gridlines: **View** → **Gridlines**
2. Align visuals
3. Consistent spacing
4. Professional backgrounds

---

## Step 7: Add Bookmarks (Optional)

1. **View** tab → **Bookmarks pane**
2. Create bookmarks for:
   - Different filter states
   - Navigation
   - Storytelling flow

---

## Step 8: Publish to Power BI Service

1. Click **Publish** button (top right)
2. Sign in to Power BI account (free tier available)
3. Select workspace
4. Wait for upload
5. Get shareable link:
   - Open in Power BI Service
   - **Share** → **Publish to web** (for public link)
   - OR: **Share** → Create shareable link

---

## Quick Reference: Visual Types by Use Case

| Use Case | Visual Type |
|----------|-------------|
| KPIs/Metrics | Card, Multi-row card |
| Trends over time | Line chart |
| Comparisons | Bar chart, Column chart |
| Distributions | Histogram, Box plot |
| Relationships | Scatter chart |
| Parts of whole | Pie chart, Donut chart |
| Heatmaps | Matrix with conditional formatting |
| Maps | Map visual (if data available) |
| Tables | Table, Matrix |
| Filters | Slicer |

---

## Troubleshooting

### Data not loading:
- Check database file path
- Verify SQLite ODBC driver installed
- Try CSV export method

### Measures showing errors:
- Check syntax (DAX is case-sensitive)
- Verify table/column names match
- Check filter context

### Visuals not updating:
- Refresh data: **Home** → **Refresh**
- Check filter relationships
- Verify measures are in correct context

### Performance issues:
- Limit data in import (add filters in Power Query)
- Use DirectQuery for large datasets
- Optimize DAX measures

---

## Next Steps

1. ✅ Build all 8 pages
2. ✅ Test all filters and interactions
3. ✅ Format and polish design
4. ✅ Publish to Power BI Service
5. ✅ Get shareable link
6. ✅ Add link to GitHub README

**Good luck building your dashboards!** 🚀

