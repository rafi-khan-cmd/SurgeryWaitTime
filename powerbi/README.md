# Power BI Resources

This folder contains all resources needed to build Power BI dashboards.

## Files in this folder:

1. **DAX_MEASURES.txt** - All DAX measures ready to copy-paste into Power BI
2. **POWER_QUERY_M_SCRIPT.txt** - Power Query M script for data connection
3. **POWERBI_BUILD_GUIDE.md** - Complete step-by-step guide to build all 8 dashboard pages

## Quick Start:

1. **Export data** (if SQLite connection doesn't work):
   ```bash
   python export_for_powerbi.py
   ```

2. **Open Power BI Desktop**

3. **Connect to data**:
   - Option A: Get Data → SQLite database → Select `database/surgery_wait_times.db`
   - Option B: Get Data → Text/CSV → Select `data/processed/powerbi_export.csv`

4. **Add DAX measures**: Copy from `DAX_MEASURES.txt`

5. **Build dashboards**: Follow `POWERBI_BUILD_GUIDE.md`

## Dashboard Pages to Build:

1. Executive Summary (KPIs, map, trends)
2. Statistical Analysis (distributions, box plots)
3. Provincial Analysis (comparisons, rankings)
4. Procedure Analysis (comparisons, categories)
5. Time Series & Trends (YoY, moving averages)
6. Target Performance (gaps, compliance)
7. Cohort Analysis (optional)
8. Data Explorer (table with filters)

## Tips:

- Start with Page 1 (Executive Summary)
- Create measures first before building visuals
- Use the provided DAX measures - they're optimized
- Test filters and interactions as you build
- Format consistently across all pages

For detailed instructions, see **POWERBI_BUILD_GUIDE.md**

