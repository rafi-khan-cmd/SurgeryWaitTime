# Next Steps After Installing Power BI

## ✅ You've Completed:
- [x] Parallels Desktop installed
- [x] Windows installed
- [x] Power BI Desktop installed

## 🎯 What to Do Now - Step by Step

---

## STEP 1: Prepare Your Data (On Your Mac)

### First, run the ETL pipeline to create your database:

**Open Terminal on your Mac** (not in Windows):

```bash
cd /Users/rafiulalamkhan/SurgeryWaitTime
```

**Install dependencies** (if needed):
```bash
pip install -r requirements.txt --break-system-packages
```

**Run the ETL pipeline:**
```bash
python run_etl_pipeline.py
```

**⏱️ This will take about 30 minutes** - it will:
- Extract data from Excel
- Clean and validate data
- Create SQL database
- Generate reports

**You'll see progress messages.** Wait for it to finish with "ETL Pipeline Completed Successfully"

**✅ Checkpoint**: Once it's done, you should see:
- Database file at: `database/surgery_wait_times.db`
- Reports in: `outputs/reports/`

---

## STEP 2: Export Data to CSV (On Your Mac)

**Still in Terminal on your Mac:**

```bash
python export_for_powerbi.py
```

This creates a CSV file: `data/processed/powerbi_export.csv`

**✅ Checkpoint**: File should exist - you can check with:
```bash
ls -lh data/processed/powerbi_export.csv
```

---

## STEP 3: Copy CSV File to Windows

**Now switch to Windows VM:**

**Option A - Drag and Drop (Easiest):**
1. On your **Mac**, open Finder
2. Navigate to: `Users/rafiulalamkhan/SurgeryWaitTime/data/processed/`
3. Find the file: `powerbi_export.csv`
4. **Drag** the file into your **Windows VM window**
5. **Drop** it on the Windows Desktop

**Option B - Use Shared Folder:**
1. In **Windows VM**, open File Explorer
2. Look in the sidebar for **"Mac"** folder (Parallels creates this automatically)
3. Navigate: Mac → Users → rafiulalamkhan → SurgeryWaitTime → data → processed
4. Copy `powerbi_export.csv`
5. Paste it on Windows Desktop (or Documents folder)

**✅ Checkpoint**: You should see `powerbi_export.csv` on your Windows Desktop

---

## STEP 4: Import Data into Power BI

**In Power BI Desktop (Windows VM):**

1. **Click "Get Data"** button (top left, big button)
   - OR: Home tab → Get Data → More...

2. **Select Data Source:**
   - In the popup, look for **"Text/CSV"** or **"CSV"**
   - Click on it
   - Click **"Connect"**

3. **Select Your File:**
   - Navigate to where you saved the CSV (probably Desktop)
   - Click on `powerbi_export.csv`
   - Click **"Open"**

4. **Preview Window:**
   - You should see a preview of your data with columns like:
     - province_name
     - procedure_name
     - data_year
     - metric_name
     - indicator_result
     - etc.
   - Click **"Load"** button (bottom right)

5. **Wait for Data to Load:**
   - You'll see a loading indicator
   - This takes 30 seconds to a few minutes depending on data size

6. **Verify Data Loaded:**
   - Look at the **right side panel** (Fields panel)
   - You should see a list of all your columns/fields
   - If you see fields like `province_name`, `procedure_name`, etc., **SUCCESS!**

**✅ Checkpoint**: Data is loaded, fields visible in right panel

---

## STEP 5: Add Your First DAX Measure

**In Power BI Desktop:**

1. **Go to "Modeling" tab** (top ribbon)

2. **Click "New Measure"** (left side of Modeling tab)

3. **In the formula bar** (top), paste this:

```dax
Avg Wait Time (50th Percentile) = 
CALCULATE(
    AVERAGE(v_wait_times_powerbi[indicator_result]),
    v_wait_times_powerbi[metric_name] = "50th_Percentile",
    v_wait_times_powerbi[indicator_result] > 0
)
```

4. **Press Enter** or click the checkmark (✓)

5. **You should see** the measure appear in the Fields panel (usually at the top)

**✅ Checkpoint**: Measure created and visible in Fields panel

---

## STEP 6: Build Your First Visualization

**Let's create a simple chart:**

1. **Click on a blank area** of the canvas (the white space)

2. **In the Visualizations panel** (right side), click on **"Card"** visual
   - Looks like a rectangle/square icon

3. **A blank card appears** on the canvas

4. **Drag your measure** from Fields panel:
   - Find `Avg Wait Time (50th Percentile)` in Fields panel
   - **Drag it** onto the card
   - OR: Click the card, then check the box next to the measure

5. **The card should show** a number (average wait time)

6. **Format it:**
   - Click the card
   - Click the **paint roller icon** (Visualizations panel)
   - Under "Title", you can change the title to "Median Wait Time"
   - Under "Data label", you can format the number

**✅ Checkpoint**: You have a KPI card showing average wait time!

---

## STEP 7: Add a Chart

**Let's add a bar chart:**

1. **Click on blank area** of canvas

2. **Click "Clustered bar chart"** visual (in Visualizations panel)

3. **Add fields:**
   - Drag `province_name` to **Y-axis** (or check the box)
   - Drag `Avg Wait Time (50th Percentile)` to **X-axis** (or check the box)

4. **Format:**
   - Click the chart
   - Paint roller icon → Title → Change to "Provinces by Wait Time"
   - The chart should show provinces ranked by wait time

**✅ Checkpoint**: You have a bar chart showing provincial comparisons!

---

## 📚 Next Steps - Build More Dashboards

**You've got the basics working!** Now you can:

1. **Add more measures** from `powerbi/DAX_MEASURES.txt`
2. **Create more pages** (click "+" at bottom to add new page)
3. **Add more visuals** (line charts, tables, etc.)
4. **Add slicers** (filters)

**Follow the complete guide:**
- See `PARALLELS_COMPLETE_GUIDE.md` for detailed instructions
- See `powerbi/POWERBI_BUILD_GUIDE.md` for dashboard building guide
- See `powerbi/DAX_MEASURES.txt` for more measures to add

---

## 🎯 Quick Reference: Where to Find Things

**Files you need:**
- DAX Measures: `powerbi/DAX_MEASURES.txt` (open on Mac, copy to Power BI)
- Build Guide: `powerbi/POWERBI_BUILD_GUIDE.md`
- Complete Guide: `PARALLELS_COMPLETE_GUIDE.md`

**In Power BI:**
- Fields panel: Right side (lists all your data columns)
- Visualizations panel: Right side (chart types)
- Canvas: Center area (where you build visuals)
- Formula bar: Top (for writing DAX)
- Modeling tab: Top ribbon (for creating measures)

---

## 🆘 Troubleshooting

**Data won't load:**
- Check CSV file exists on Windows Desktop
- Try reloading: Right-click data source → Refresh
- Check file path is correct

**Measure shows error:**
- Check column names match exactly (case-sensitive)
- Verify table name is correct
- Check DAX syntax

**Can't find fields:**
- Make sure data loaded successfully
- Check Fields panel (right side)
- Try refreshing data

---

## ✅ Checklist So Far

- [x] Power BI Desktop installed
- [ ] ETL pipeline run on Mac
- [ ] Data exported to CSV
- [ ] CSV copied to Windows
- [ ] Data imported into Power BI
- [ ] First measure created
- [ ] First visualization created

---

**Ready? Start with STEP 1 - Run the ETL pipeline on your Mac!** 🚀

Run this command in Terminal:
```bash
cd /Users/rafiulalamkhan/SurgeryWaitTime && python run_etl_pipeline.py
```

