# Complete Guide: Power BI Setup with Parallels Desktop

## 🎯 Step-by-Step Guide for Mac + Parallels Desktop Users

---

## PART 1: Initial Setup (First Time Only)

### Step 1: Install Windows in Parallels

1. **Open Parallels Desktop**

2. **If Windows isn't installed yet:**
   - Parallels will automatically prompt you to install Windows
   - Click "Install Windows"
   - Parallels will guide you through:
     - Downloading Windows 11 (if needed)
     - Creating the VM
     - Installing Windows
   - Follow the wizard - it's very straightforward!

3. **Windows Installation Settings:**
   - Product key: Skip (you can use Windows with watermark)
   - Choose: Windows 11 Home or Pro
   - Create a user account
   - Complete the setup

4. **Windows should now be running in a Parallels window**

✅ **Checkpoint**: You should see Windows desktop in Parallels window

---

### Step 2: Install Power BI Desktop in Windows

1. **In the Windows VM, open Microsoft Edge** (or any browser)

2. **Go to Power BI download page:**
   - URL: https://powerbi.microsoft.com/desktop/
   - Or search "Power BI Desktop download"

3. **Download Power BI Desktop:**
   - Click "Download free" button
   - Choose the appropriate version (usually 64-bit)
   - Wait for download to complete

4. **Install Power BI Desktop:**
   - Open the downloaded file (usually in Downloads folder)
   - Run the installer
   - Click "Install" and wait for installation
   - Click "Launch" when done

5. **First Launch:**
   - Power BI Desktop should open
   - You may see a welcome screen
   - Close any welcome dialogs

✅ **Checkpoint**: Power BI Desktop should be open and ready to use

---

## PART 2: Prepare Your Data

### Step 3: Run ETL Pipeline on Your Mac

**Important**: Do this on your Mac (not in Windows VM)

1. **Open Terminal on your Mac**

2. **Navigate to project directory:**
   ```bash
   cd /Users/rafiulalamkhan/SurgeryWaitTime
   ```

3. **Install dependencies (if not done):**
   ```bash
   pip install -r requirements.txt --break-system-packages
   ```

4. **Run ETL pipeline:**
   ```bash
   python run_etl_pipeline.py
   ```

5. **Wait for completion** (takes about 30 minutes)
   - You'll see progress messages
   - Should end with "ETL Pipeline Completed Successfully"

6. **Verify database was created:**
   ```bash
   ls -lh database/surgery_wait_times.db
   ```
   Should show the database file exists

✅ **Checkpoint**: Database should exist at `database/surgery_wait_times.db`

---

### Step 4: Export Data for Power BI

**Still on your Mac:**

1. **Export data to CSV:**
   ```bash
   python export_for_powerbi.py
   ```

2. **Verify export:**
   ```bash
   ls -lh data/processed/powerbi_export.csv
   ```
   Should show the CSV file

✅ **Checkpoint**: CSV file should exist at `data/processed/powerbi_export.csv`

---

## PART 3: Get Data Into Power BI

### Step 5: Share Files Between Mac and Windows

**Option A: Parallels Shared Folders (Easiest)**

1. **In Windows VM**, open File Explorer
2. **Look for "Mac" in the sidebar** - Parallels automatically shares your Mac files
3. **Navigate to your project:**
   - Mac → Users → rafiulalamkhan → SurgeryWaitTime
   - Then: data → processed → powerbi_export.csv
4. **Copy the CSV file** to Windows Desktop (or Documents folder) for easier access

**Option B: Drag and Drop**

1. **On your Mac**, open Finder
2. **Navigate to**: `data/processed/powerbi_export.csv`
3. **Drag the file** into the Windows VM window
4. **Drop it** on the Windows Desktop

✅ **Checkpoint**: CSV file should be accessible in Windows

---

### Step 6: Import Data Into Power BI

1. **In Power BI Desktop** (in Windows VM)

2. **Get Data:**
   - Click "Get Data" button (top left)
   - OR: Home tab → Get Data → More...

3. **Select Data Source:**
   - Choose "Text/CSV" or "CSV"
   - Click "Connect"

4. **Select Your File:**
   - Navigate to where you saved the CSV (Desktop or Documents)
   - Select `powerbi_export.csv`
   - Click "Open"

5. **Preview Data:**
   - You should see a preview of your data
   - Click "Load" (bottom right)
   - Wait for data to load

6. **Verify Data Loaded:**
   - On the right side, you should see "Fields" panel
   - You should see columns like: province_name, procedure_name, data_year, etc.
   - If you see fields listed, data is loaded!

✅ **Checkpoint**: Data should be loaded in Power BI, fields visible in right panel

---

## PART 4: Add DAX Measures

### Step 7: Create Measures Table (Optional but Recommended)

1. **In Power BI Desktop**, go to **Modeling** tab

2. **Create a table for measures:**
   - Click "New Table" (Modeling tab, left side)
   - In the formula bar, type:
   ```dax
   Measures = "Measures"
   ```
   - Press Enter
   - This creates a table to organize your measures

3. **Select the Measures table** (click on it in Fields panel)

---

### Step 8: Add DAX Measures

1. **Open the DAX measures file:**
   - On your Mac, open: `powerbi/DAX_MEASURES.txt`
   - Keep it open for reference

2. **Add First Measure - Average Wait Time:**
   - In Power BI, go to **Modeling** tab
   - Click "New Measure"
   - In the formula bar, paste this:
   ```dax
   Avg Wait Time (50th Percentile) = 
   CALCULATE(
       AVERAGE(v_wait_times_powerbi[indicator_result]),
       v_wait_times_powerbi[metric_name] = "50th_Percentile",
       v_wait_times_powerbi[indicator_result] > 0
   )
   ```
   - Press Enter or click the checkmark
   - Rename if needed (click the measure name in Fields panel)

3. **Add More Key Measures:**
   - Repeat step 2 for these measures (copy from DAX_MEASURES.txt):
     - `Avg Wait Time (90th Percentile)`
     - `YoY % Change`
     - `Meets Target (50th)`
     - `Median Wait Time`

4. **Verify Measures:**
   - Check Fields panel - you should see your measures listed
   - Measures usually have a calculator icon (∑) next to them

✅ **Checkpoint**: You should have at least 3-5 measures created

---

## PART 5: Build Your First Dashboard Page

### Step 9: Create Executive Summary Page

1. **Create New Page:**
   - At the bottom, right-click on existing page tab
   - Select "Rename Page"
   - Name it "Executive Summary"

2. **Add KPI Cards:**

   **Card 1 - Average Wait Time:**
   - In Visualizations panel (right side), click "Card" visual
   - A blank card appears on the canvas
   - Drag `Avg Wait Time (50th Percentile)` measure to the card
   - Format: Click the paint roller icon → Title → Change to "Median Wait Time"
   - Position it in top-left area

   **Card 2 - 90th Percentile:**
   - Click "Card" visual again
   - Drag `Avg Wait Time (90th Percentile)` to it
   - Format title to "90th Percentile Wait Time"
   - Position next to first card

   **Card 3 - Total Procedures:**
   - Click "Card" visual
   - Drag `procedure_name` field to it
   - Right-click → Show value as → "Count distinct"
   - Format title to "Total Procedures"

   **Card 4 - YoY Change:**
   - Click "Card" visual
   - Drag `YoY % Change` measure to it
   - Format title to "Year-over-Year Change"
   - Position next to other cards

3. **Add Trend Line Chart:**
   - Click "Line chart" visual
   - Drag `data_year` to X-axis
   - Drag `Avg Wait Time (50th Percentile)` to Y-axis
   - Format: Add title "Wait Time Trend Over Time"
   - Position below the KPI cards

4. **Add Provincial Comparison:**
   - Click "Bar chart" visual
   - Drag `province_name` to Y-axis
   - Drag `Avg Wait Time (50th Percentile)` to X-axis
   - Sort: Click the "..." menu → Sort by → indicator_result (descending)
   - Format: Add title "Provinces by Average Wait Time"
   - Position next to or below trend chart

5. **Format the Page:**
   - Adjust sizes to fit nicely
   - Use "View" tab → "Gridlines" to align visuals
   - Add page title (Insert → Text box)

✅ **Checkpoint**: You should have a dashboard page with KPIs and charts

---

### Step 10: Add Slicers (Filters)

1. **Add Province Slicer:**
   - Click "Slicer" visual
   - Drag `province_name` to the slicer
   - Position it on the left side or top
   - Format: Style → "Dropdown" or "List"

2. **Add Year Range Slicer:**
   - Click "Slicer" visual
   - Drag `data_year` to the slicer
   - Format: Style → "Between" (for range selection)
   - Position next to province slicer

3. **Test Filters:**
   - Select different provinces
   - Change year range
   - Verify charts update

✅ **Checkpoint**: Filters should work and update all visuals

---

## PART 6: Build Additional Pages

### Step 11: Create Provincial Analysis Page

1. **Add New Page:**
   - Click "+" button at bottom to add new page
   - Rename to "Provincial Analysis"

2. **Add Provincial Comparison Chart:**
   - Line chart: `data_year` vs `Avg Wait Time (50th Percentile)` by `province_name`
   - Add title: "Wait Time Trends by Province"

3. **Add Provincial Rankings Table:**
   - Table visual
   - Add columns: `province_name`, `Avg Wait Time (50th Percentile)`, `YoY % Change`
   - Sort by wait time

4. **Copy Slicers:**
   - Select slicers from previous page
   - Copy (Ctrl+C)
   - Paste on new page
   - Use "Sync slicers" to sync across pages

✅ **Checkpoint**: Second page with provincial analysis

---

### Step 12: Create Procedure Analysis Page

1. **Add New Page:** "Procedure Analysis"

2. **Add Procedure Comparison:**
   - Bar chart: `procedure_name` vs `Avg Wait Time (50th Percentile)`
   - Sort descending
   - Title: "Procedures by Average Wait Time"

3. **Add Procedure Category Breakdown:**
   - Pie chart: `procedure_category` (values: count or average wait time)
   - Title: "Wait Times by Procedure Category"

4. **Add Slicers:** Copy from other pages

✅ **Checkpoint**: Third page with procedure analysis

---

### Step 13: Create Trends Page

1. **Add New Page:** "Trends"

2. **Add Time Series Chart:**
   - Line chart: `data_year` vs `Avg Wait Time (50th Percentile)`
   - Add multiple series by `province_name` or `procedure_name`
   - Title: "Wait Time Trends Over Time"

3. **Add YoY Change Chart:**
   - Column chart: `data_year` vs `YoY % Change`
   - Add reference line at 0
   - Color: Green for negative (improvement), Red for positive

4. **Add Slicers**

✅ **Checkpoint**: Fourth page with trend analysis

---

## PART 7: Finalize and Publish

### Step 14: Format and Polish

1. **Apply Consistent Formatting:**
   - Choose a color scheme (Format → Theme)
   - Apply consistent fonts
   - Align all visuals properly

2. **Add Titles and Labels:**
   - Each visual should have a clear title
   - Axes should be labeled
   - Legends should be clear

3. **Test All Interactions:**
   - Click through all pages
   - Test all slicers
   - Verify filters work correctly
   - Check data looks correct

✅ **Checkpoint**: Dashboard looks professional and all features work

---

### Step 15: Save Your Work

1. **Save the .pbix file:**
   - File → Save As
   - Name it: `SurgeryWaitTime_Dashboard.pbix`
   - Save it somewhere accessible (Desktop or Documents)

2. **Also save a backup:**
   - Copy the file to your Mac (via shared folders)
   - Or save to cloud storage

✅ **Checkpoint**: .pbix file is saved

---

### Step 16: Publish to Power BI Service

1. **Create Power BI Account** (if you don't have one):
   - Go to: https://powerbi.microsoft.com (in Windows browser)
   - Click "Sign up free"
   - Use your email to create account
   - Complete signup

2. **Publish from Power BI Desktop:**
   - In Power BI Desktop, click "Publish" button (top right)
   - Sign in with your Power BI account
   - Select workspace (usually "My workspace")
   - Click "Select"
   - Wait for upload (shows progress)

3. **Verify Upload:**
   - Message should say "Success! Your report was published"
   - Click "Open 'SurgeryWaitTime_Dashboard.pbix' in Power BI"

✅ **Checkpoint**: Dashboard is published to Power BI Service

---

### Step 17: Get Shareable Link

1. **In Power BI Service** (browser):
   - Your report should be open
   - Click "Share" button (top right)

2. **Choose Sharing Option:**

   **Option A: Publish to Web (Public Link):**
   - Click "Publish to web"
   - Read and accept terms
   - Click "Create embed code"
   - Copy the link (starts with https://app.powerbi.com/view?...)
   - **This link is public - anyone can view**

   **Option B: Share Link (Requires Sign-in):**
   - Click "Share"
   - Enter email addresses
   - OR click "Get a link"
   - Copy the shareable link
   - **This link requires Power BI account to view**

3. **Save the Link:**
   - Copy it to a text file
   - You'll need it for GitHub README

✅ **Checkpoint**: You have a shareable link to your dashboard

---

## PART 8: Update Your Portfolio

### Step 18: Update GitHub README

**On your Mac:**

1. **Open**: `README.md` in your project

2. **Add Dashboard Link at Top:**
   ```markdown
   ### 📊 [View Interactive Dashboard →](YOUR_POWERBI_LINK_HERE)
   ```
   Replace with your actual Power BI link

3. **Add Portfolio Section:**
   - Open `PORTFOLIO_README_SECTION.md`
   - Copy relevant content
   - Paste into README.md
   - Update the Power BI link

4. **Save the file**

---

### Step 19: Push to GitHub

**On your Mac terminal:**

```bash
cd /Users/rafiulalamkhan/SurgeryWaitTime

# Add all changes
git add .

# Commit
git commit -m "Add Power BI dashboards and portfolio updates"

# Push
git push
```

---

### Step 20: Create LinkedIn Post

1. **Go to LinkedIn** (on Mac or Windows)

2. **Create a Post:**
   - Write about your project
   - Include key achievements
   - Add GitHub link
   - Add Power BI dashboard link
   - Add a screenshot if you have one

3. **Add to LinkedIn Profile:**
   - Profile → Add section → Projects
   - Fill in project details
   - Add links

---

## 🎉 Congratulations!

You've completed the entire setup! You now have:
- ✅ Windows running in Parallels
- ✅ Power BI Desktop installed
- ✅ Data loaded into Power BI
- ✅ Dashboards created
- ✅ Published to Power BI Service
- ✅ Shareable link
- ✅ Updated portfolio

---

## 📋 Quick Reference Checklist

**Setup:**
- [ ] Windows installed in Parallels
- [ ] Power BI Desktop installed
- [ ] ETL pipeline run on Mac
- [ ] Data exported to CSV
- [ ] CSV copied to Windows

**Power BI:**
- [ ] Data imported into Power BI
- [ ] DAX measures added
- [ ] At least 3-4 dashboard pages created
- [ ] Slicers added
- [ ] Dashboard formatted and polished
- [ ] .pbix file saved

**Publishing:**
- [ ] Published to Power BI Service
- [ ] Shareable link obtained
- [ ] GitHub README updated
- [ ] Code pushed to GitHub
- [ ] LinkedIn post created

---

## 🆘 Troubleshooting

**Parallels Issues:**
- Windows slow? Increase RAM allocation in Parallels settings
- Can't share files? Check Parallels → Configure → Options → Sharing
- Need help? Parallels has excellent support

**Power BI Issues:**
- Data not loading? Check CSV file path, verify file exists
- Measures showing errors? Check DAX syntax, verify column names match
- Visuals not updating? Refresh data, check filter context

**Data Issues:**
- Missing data? Run ETL pipeline again
- Wrong data? Check export script output

---

## 💡 Pro Tips

1. **Save frequently** - Power BI can crash (rarely, but save your work)
2. **Test as you build** - Don't wait until the end
3. **Start simple** - Get basic dashboards working, then add complexity
4. **Use templates** - Power BI has built-in themes you can use
5. **Backup your .pbix file** - Copy it to your Mac regularly

---

**You're all set! Follow this guide step by step, and you'll have professional Power BI dashboards ready for your portfolio! 🚀**

