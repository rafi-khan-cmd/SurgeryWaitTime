# Power BI Visualization Suggestions
## Complete Guide for Surgery Wait Time Dashboard

Based on your data columns, here are comprehensive visualization suggestions organized by dashboard pages.

---

## 📊 **DASHBOARD PAGE 1: Executive Summary**

### Top Row - KPI Cards (4 cards)
1. **Median Wait Time (50th Percentile)**
   - Visual: **Card**
   - Field: `wait_time_50th_percentile`
   - Format: Show as days, add trend indicator

2. **90th Percentile Wait Time**
   - Visual: **Card**
   - Field: `wait_time_90th_percentile`
   - Format: Show as days

3. **Target Compliance Rate**
   - Visual: **Card**
   - Field: `percent_meeting_benchmark`
   - Format: Show as percentage

4. **Year-over-Year Change**
   - Visual: **Card**
   - Field: `yoy_pct_change_50th`
   - Format: Show as percentage, color code (green/red)

### Middle Row
5. **Provincial Comparison Bar Chart**
   - Visual: **Clustered Bar Chart** (horizontal)
   - Y-axis: `province_name`
   - X-axis: `wait_time_50th_percentile`
   - Sort: Descending
   - Title: "Wait Times by Province"

6. **Trend Over Time**
   - Visual: **Line Chart**
   - X-axis: `data_year`
   - Y-axis: `wait_time_50th_percentile`
   - Legend: `province_name` (optional, for multi-line)
   - Title: "Wait Time Trends (2008-2024)"

### Bottom Row
7. **Top 10 Procedures Table**
   - Visual: **Table**
   - Columns: `procedure_name`, `wait_time_50th_percentile`, `wait_time_90th_percentile`
   - Sort: By `wait_time_50th_percentile` descending
   - Filter: Top 10

---

## 📊 **DASHBOARD PAGE 2: Provincial Analysis**

### Top Section
8. **Provincial Rankings Heatmap**
   - Visual: **Matrix** (formatted as heatmap)
   - Rows: `province_name`
   - Columns: `data_year`
   - Values: `wait_time_50th_percentile`
   - Conditional Formatting: Background color (green = low, red = high)
   - Title: "Provincial Wait Times Heatmap"

9. **Provincial Rank Comparison**
   - Visual: **Clustered Column Chart**
   - X-axis: `province_name`
   - Y-axis: `provincial_rank_50th`
   - Sort: By rank ascending
   - Title: "Provincial Rankings (1 = Best)"

### Middle Section
10. **Year-over-Year Change by Province**
    - Visual: **Clustered Column Chart**
    - X-axis: `province_name`
    - Y-axis: `yoy_pct_change_50th`
    - Color: Conditional (green = negative/improving, red = positive/worsening)
    - Reference Line: 0
    - Title: "Year-over-Year % Change by Province"

11. **Provincial Performance Score**
    - Visual: **Clustered Bar Chart**
    - Y-axis: `province_name`
    - X-axis: `performance_score_50th`
    - Sort: Descending
    - Title: "Performance Score by Province (0-100)"

### Bottom Section
12. **Provincial Comparison Table**
    - Visual: **Table**
    - Columns: `province_name`, `wait_time_50th_percentile`, `wait_time_90th_percentile`, 
              `provincial_rank_50th`, `yoy_change_50th`, `trend_50th`
    - Sort: By `wait_time_50th_percentile` ascending

---

## 📊 **DASHBOARD PAGE 3: Procedure Analysis**

### Top Section
13. **Procedure Category Breakdown**
    - Visual: **Pie Chart** or **Donut Chart**
    - Legend: `procedure_category`
    - Values: `wait_time_50th_percentile`
    - Title: "Wait Times by Procedure Category"

14. **Procedure Comparison Bar Chart**
    - Visual: **Clustered Bar Chart**
    - Y-axis: `procedure_name`
    - X-axis: `wait_time_50th_percentile`
    - Sort: Descending
    - Title: "Wait Times by Procedure"

### Middle Section
15. **Procedure Heatmap (Procedures × Years)**
    - Visual: **Matrix** (formatted as heatmap)
    - Rows: `procedure_name`
    - Columns: `data_year`
    - Values: `wait_time_50th_percentile`
    - Conditional Formatting: Background color
    - Title: "Procedure Wait Times Over Time"

16. **50th vs 90th Percentile Comparison**
    - Visual: **Clustered Column Chart**
    - X-axis: `procedure_name`
    - Y-axis: `wait_time_50th_percentile` and `wait_time_90th_percentile`
    - Title: "50th vs 90th Percentile by Procedure"

### Bottom Section
17. **Percentile Spread Analysis**
    - Visual: **Clustered Bar Chart**
    - Y-axis: `procedure_name`
    - X-axis: `percentile_spread` (90th - 50th)
    - Title: "Wait Time Spread (90th - 50th Percentile)"

18. **Procedure Volume vs Wait Time**
    - Visual: **Scatter Chart**
    - X-axis: `volume_cases`
    - Y-axis: `wait_time_50th_percentile`
    - Details: `procedure_name`
    - Add trend line
    - Title: "Volume vs Wait Time Relationship"

---

## 📊 **DASHBOARD PAGE 4: Time Series & Trends**

### Top Section
19. **Multi-Province Trend Lines**
    - Visual: **Line Chart**
    - X-axis: `data_year`
    - Y-axis: `wait_time_50th_percentile`
    - Legend: `province_name`
    - Title: "Wait Time Trends by Province"

20. **Multi-Procedure Trend Lines**
    - Visual: **Line Chart**
    - X-axis: `data_year`
    - Y-axis: `wait_time_50th_percentile`
    - Legend: `procedure_name`
    - Title: "Wait Time Trends by Procedure"

### Middle Section
21. **Year-over-Year Change Over Time**
    - Visual: **Clustered Column Chart**
    - X-axis: `data_year`
    - Y-axis: `yoy_pct_change_50th`
    - Color: Conditional (green/red)
    - Reference Line: 0
    - Title: "Year-over-Year % Change Over Time"

22. **Moving Average Trend**
    - Visual: **Line Chart**
    - X-axis: `data_year`
    - Y-axis: `moving_avg_3yr_50th`
    - Legend: `province_name` (optional)
    - Title: "3-Year Moving Average"

### Bottom Section
23. **Trend Indicator Distribution**
    - Visual: **Stacked Column Chart**
    - X-axis: `data_year`
    - Y-axis: Count
    - Legend: `trend_50th` (Improving/Worsening/Stable)
    - Title: "Trend Distribution Over Time"

24. **Cumulative Trends (Area Chart)**
    - Visual: **Area Chart**
    - X-axis: `data_year`
    - Y-axis: `wait_time_50th_percentile`
    - Legend: `province_name`
    - Title: "Cumulative Wait Time Trends"

---

## 📊 **DASHBOARD PAGE 5: Target Performance & Benchmarks**

### Top Section
25. **Target Compliance Gauge**
    - Visual: **Gauge** (if available) or **Card**
    - Value: `percent_meeting_benchmark`
    - Format: Percentage
    - Title: "Target Compliance Rate"

26. **Meets Target Indicator**
    - Visual: **Clustered Column Chart**
    - X-axis: `province_name`
    - Y-axis: `meets_50th_target` (sum or average)
    - Title: "Provinces Meeting 50th Percentile Target"

### Middle Section
27. **Gap from Target Analysis**
    - Visual: **Clustered Bar Chart**
    - Y-axis: `province_name`
    - X-axis: `gap_from_50th_target`
    - Sort: Descending
    - Title: "Gap from 30-Day Target (Days)"

28. **Gap from 90th Target**
    - Visual: **Clustered Bar Chart**
    - Y-axis: `province_name`
    - X-axis: `gap_from_90th_target`
    - Sort: Descending
    - Title: "Gap from 90-Day Target (Days)"

### Bottom Section
29. **Target Performance Matrix**
    - Visual: **Matrix**
    - Rows: `province_name`
    - Columns: `procedure_name`
    - Values: `meets_50th_target`
    - Conditional Formatting: Background color (green = 1, red = 0)
    - Title: "Target Compliance Matrix"

30. **Performance Scorecard**
    - Visual: **Table**
    - Columns: `province_name`, `wait_time_50th_percentile`, `meets_50th_target`, 
              `gap_from_50th_target`, `performance_score_50th`
    - Sort: By `performance_score_50th` descending

---

## 📊 **DASHBOARD PAGE 6: Statistical Analysis**

### Top Section
31. **Wait Time Distribution Histogram**
    - Visual: **Column Chart**
    - X-axis: `wait_time_category` (bins: 0-29, 30-59, etc.)
    - Y-axis: Count
    - Title: "Wait Time Distribution"

32. **Box Plot by Province**
    - Visual: **Box and Whisker Chart** (if available)
    - Category: `province_name`
    - Values: `wait_time_50th_percentile`
    - Title: "Wait Time Distribution by Province"

### Middle Section
33. **Statistical Summary Table**
    - Visual: **Table**
    - Create DAX measures for:
      - Mean: `AVERAGE(wait_time_50th_percentile)`
      - Median: `MEDIAN(wait_time_50th_percentile)`
      - Std Dev: `STDEV.P(wait_time_50th_percentile)`
      - Min: `MIN(wait_time_50th_percentile)`
      - Max: `MAX(wait_time_50th_percentile)`
    - Group by: `province_name` or `procedure_name`

34. **Percentile Comparison**
    - Visual: **Clustered Column Chart**
    - X-axis: `province_name`
    - Y-axis: `wait_time_50th_percentile` and `wait_time_90th_percentile`
    - Title: "50th vs 90th Percentile Comparison"

### Bottom Section
35. **Outlier Analysis**
    - Visual: **Scatter Chart**
    - X-axis: `data_year`
    - Y-axis: `wait_time_50th_percentile`
    - Details: `province_name`, `procedure_name`
    - Color: `is_outlier` (1 = red, 0 = blue)
    - Title: "Outlier Detection"

---

## 📊 **DASHBOARD PAGE 7: Comparative Analysis**

### Top Section
36. **Provincial vs National Average**
    - Visual: **Clustered Column Chart**
    - X-axis: `province_name`
    - Y-axis: `wait_time_50th_percentile`
    - Add reference line: Average across all provinces
    - Title: "Provincial vs Average"

37. **Procedure Category Comparison**
    - Visual: **Clustered Column Chart**
    - X-axis: `procedure_category`
    - Y-axis: `wait_time_50th_percentile`
    - Title: "Wait Times by Category"

### Middle Section
38. **Latest Year Focus**
    - Visual: **Clustered Bar Chart**
    - Filter: `is_latest_year = 1`
    - Y-axis: `province_name`
    - X-axis: `wait_time_50th_percentile`
    - Title: "Latest Year Performance (2024)"

39. **Historical Comparison**
    - Visual: **Line Chart**
    - X-axis: `data_year`
    - Y-axis: `wait_time_50th_percentile`
    - Legend: `province_name`
    - Filter: Show last 5 years
    - Title: "5-Year Historical Comparison"

### Bottom Section
40. **Ranking Changes Over Time**
    - Visual: **Line Chart**
    - X-axis: `data_year`
    - Y-axis: `provincial_rank_50th`
    - Legend: `province_name`
    - Title: "Provincial Ranking Changes"

---

## 📊 **DASHBOARD PAGE 8: Interactive Explorer**

### All Visualizations with Slicers
41. **Slicers Panel** (Top of page)
    - Province Slicer: `province_name`
    - Procedure Slicer: `procedure_name`
    - Year Slicer: `data_year`
    - Category Slicer: `procedure_category`
    - Trend Slicer: `trend_50th`

42. **Dynamic Summary Cards**
    - Cards that update based on slicer selections
    - Show filtered averages, counts, etc.

43. **Drill-Through Tables**
    - Detailed tables that allow drill-through to specific records
    - Include all key metrics

---

## 🎨 **VISUALIZATION BEST PRACTICES**

### Color Coding
- **Green**: Good performance (low wait times, negative YoY change, meets target)
- **Red**: Poor performance (high wait times, positive YoY change, doesn't meet target)
- **Yellow/Orange**: Warning/moderate performance
- **Blue**: Neutral/reference data

### Formatting Tips
- Use consistent date formatting (YYYY)
- Show wait times as whole numbers (days)
- Use percentage format for percentages
- Add data labels for key values
- Include titles and axis labels
- Add reference lines for targets (30 days, 90 days)

### Interactive Features
- Add slicers to all pages
- Enable cross-filtering between visuals
- Add tooltips with additional context
- Use drill-through for detailed analysis
- Add bookmarks for different views

---

## 📋 **PRIORITY VISUALIZATIONS** (Start Here!)

### Must-Have (Core Dashboard):
1. KPI Cards (4 cards)
2. Provincial Comparison Bar Chart (#5)
3. Trend Line Chart (#6)
4. Top Procedures Table (#7)
5. Provincial Rankings Heatmap (#8)
6. Year-over-Year Change Chart (#10)

### High Value (Add Next):
7. Procedure Category Pie Chart (#13)
8. Procedure Heatmap (#15)
9. Target Compliance Gauge (#25)
10. Gap from Target Analysis (#27)

### Advanced (For Depth):
11. Multi-province Trend Lines (#19)
12. Statistical Summary Table (#33)
13. Latest Year Focus (#38)
14. Scatter Plot Volume vs Wait Time (#18)

---

## 🚀 **QUICK START CHECKLIST**

- [ ] Create 4 KPI cards on first page
- [ ] Add provincial bar chart
- [ ] Add trend line chart
- [ ] Add slicers (province, procedure, year)
- [ ] Format colors (green/red for performance)
- [ ] Add titles and labels to all visuals
- [ ] Test interactivity (slicers affect all charts)
- [ ] Add more pages as needed

---

**Total Suggested Visualizations: 43+**

Start with the Priority list, then expand based on your needs!

