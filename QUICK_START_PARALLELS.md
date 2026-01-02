# Quick Start: Parallels Desktop Setup

## 🚀 Fast Track Guide (Already have Parallels)

If you already have Parallels Desktop installed, here's the quickest path:

---

## STEP 1: Make Sure Windows is Installed (5 min)

1. Open Parallels Desktop
2. If Windows isn't installed:
   - Parallels will prompt you
   - Click "Install Windows"
   - Follow the wizard
   - Skip license key (works with watermark)

---

## STEP 2: Install Power BI Desktop (5 min)

1. In Windows VM, open browser
2. Go to: https://powerbi.microsoft.com/desktop/
3. Download and install
4. Launch Power BI Desktop

---

## STEP 3: Run ETL on Mac (30 min)

**On your Mac terminal:**
```bash
cd /Users/rafiulalamkhan/SurgeryWaitTime
pip install -r requirements.txt --break-system-packages
python run_etl_pipeline.py
```

Wait for completion...

---

## STEP 4: Export Data (2 min)

**Still on Mac:**
```bash
python export_for_powerbi.py
```

---

## STEP 5: Get CSV into Windows (2 min)

**Option A - Drag & Drop:**
- Mac Finder → Navigate to `data/processed/powerbi_export.csv`
- Drag into Windows VM window
- Drop on Desktop

**Option B - Shared Folder:**
- In Windows: File Explorer → Mac → Users → rafiulalamkhan → SurgeryWaitTime → data → processed
- Copy CSV to Windows Desktop

---

## STEP 6: Import into Power BI (2 min)

1. Power BI Desktop → Get Data → Text/CSV
2. Select `powerbi_export.csv` from Desktop
3. Click Load
4. ✅ Data loaded!

---

## STEP 7: Add DAX Measures (10 min)

1. Modeling tab → New Measure
2. Copy from: `powerbi/DAX_MEASURES.txt` (open on Mac)
3. Start with:
   - `Avg Wait Time (50th Percentile)`
   - `YoY % Change`
   - `Meets Target (50th)`

---

## STEP 8: Build First Dashboard (30 min)

1. Add 4 KPI Cards (Card visual):
   - Avg Wait Time
   - 90th Percentile
   - Total Procedures
   - YoY Change

2. Add Line Chart:
   - X: data_year
   - Y: Avg Wait Time (50th Percentile)
   - Title: "Wait Time Trend"

3. Add Bar Chart:
   - Y: province_name
   - X: Avg Wait Time (50th Percentile)
   - Title: "Provinces by Wait Time"

4. Add Slicers:
   - province_name
   - data_year

---

## STEP 9: Publish (10 min)

1. Click "Publish" in Power BI Desktop
2. Sign in to Power BI Service
3. Select workspace
4. Wait for upload
5. Get shareable link

---

## STEP 10: Update GitHub (5 min)

1. Open README.md
2. Add Power BI link at top
3. Git add, commit, push

---

## ⏱️ Total Time: ~2 hours

**Detailed guide:** See `PARALLELS_COMPLETE_GUIDE.md` for step-by-step with screenshots and troubleshooting.

---

**Ready? Start with STEP 3 (Run ETL pipeline on Mac)!** 🚀

